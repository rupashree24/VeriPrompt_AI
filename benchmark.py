"""Stage 06 benchmark runner. Refuses candidate or unreviewed datasets."""
import argparse
from difflib import SequenceMatcher
import hashlib
import json
import platform
import random
import subprocess
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from modules.prompts import STRATEGIES

EXPERIMENT_CONFIG = {
    "strategies": STRATEGIES,
    "strategy_order": "seeded permutation independently counterbalanced per question and repetition; seed and order index are recorded",
    "retrieval": "one query per question, top_k=5; evidence supplied only to RAG strategies",
    "generator": "same configured Gemini model and temperature=0; self-verification uses two calls",
    "metrics": ["faithfulness_proxy", "contradiction_proxy", "unsupported_rate", "citation_coverage", "citation_precision", "answer_relevance_proxy", "reference_claim_coverage_proxy", "latency_seconds", "token_usage"],
    "human_metrics": ["answer_correctness", "evidence_relevance", "evidence_faithfulness", "citation_correctness", "answer_completeness", "abstention_appropriateness"],
    "cost": "Not estimated: provider pricing is not configured. Token counts are recorded.",
}


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def normalized_question(text):
    return " ".join(str(text).casefold().split())


def _source_page_text(path):
    if path.suffix.lower() == ".pdf":
        import fitz
        with fitz.open(path) as pdf:
            return {i + 1: page.get_text() for i, page in enumerate(pdf)}
    if path.suffix.lower() in (".txt", ".md"):
        return {1: path.read_text(encoding="utf-8")}
    raise ValueError(f"Unsupported source document format: {path.suffix}")


def validate_disjoint_questions(questions, demonstrations):
    qids = [q.get("id", q.get("question_id")) for q in questions]
    dids = [d.get("id", d.get("question_id")) for d in demonstrations]
    if any(x is None for x in qids + dids) or len(set(qids)) != len(qids) or len(set(dids)) != len(dids):
        raise ValueError("Evaluation and few-shot records must have unique IDs")
    if set(qids) & set(dids):
        raise ValueError("Few-shot/evaluation question ID overlap")
    eval_questions = {normalized_question(q["question"]) for q in questions}
    demo_questions = {normalized_question(d["question"]) for d in demonstrations}
    if eval_questions & demo_questions:
        raise ValueError("Few-shot/evaluation question overlap")
    if any(SequenceMatcher(None, eq, dq).ratio() >= 0.9 for eq in eval_questions for dq in demo_questions):
        raise ValueError("Potential near-duplicate few-shot/evaluation question leakage")
    eval_groups = {q.get("leakage_group_id") for q in questions if q.get("leakage_group_id")}
    demo_groups = {d.get("leakage_group_id") for d in demonstrations if d.get("leakage_group_id")}
    if eval_groups & demo_groups:
        raise ValueError("Few-shot/evaluation leakage_group_id overlap")


def _approved_record(obj, kind):
    if obj.get("template_status"):
        raise ValueError(f"{kind} is a template, not an approved dataset")
    if obj.get("review_status") not in ("approved", "human_approved"):
        raise ValueError(f"{kind} must have human review_status approved")


@dataclass(frozen=True)
class ValidatedInputs:
    manifest: dict
    questions: list
    demonstrations: list
    content_hash: str
    _seal: object = field(repr=False, compare=False)


_VALIDATION_SEAL = object()


def _input_bundle_hash(manifest, questions, demonstrations):
    serialized = json.dumps([manifest, questions, demonstrations], sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def validate_inputs(corpus_dir, source_manifest_path, questions_path, few_shot_path):
    """Validate approvals and leakage before constructing an Engine or making calls."""
    manifest = json.loads(Path(source_manifest_path).read_text(encoding="utf-8"))
    questions_data = json.loads(Path(questions_path).read_text(encoding="utf-8"))
    demos_data = json.loads(Path(few_shot_path).read_text(encoding="utf-8"))
    if manifest.get("template_status"):
        raise ValueError("source manifest is a template, not an approved corpus manifest")
    _approved_record(questions_data, "evaluation question set")
    _approved_record(demos_data, "few-shot set")
    if manifest.get("approval_status") not in ("approved", "human_approved") or not manifest.get("approved_by"):
        raise ValueError("Source manifest needs named human approval")
    if questions_data.get("split") != "held_out" or demos_data.get("split") != "few_shot_development":
        raise ValueError("Evaluation and few-shot datasets must use held_out and few_shot_development splits")
    questions = questions_data.get("questions", [])
    demos = demos_data.get("examples", [])
    docs = manifest.get("documents", [])
    if not questions or not demos or not docs:
        raise ValueError("Approved corpus documents, evaluation questions, and few-shot examples are all required")
    corpus_root = Path(corpus_dir).resolve()
    manifest_files = set()
    docs_by_id = {}
    source_pages = {}
    for i, doc in enumerate(docs):
        if doc.get("approval_status") not in ("approved", "human_approved") or not doc.get("approved_by"):
            raise ValueError(f"Source document record {i} lacks explicit human approval")
        required_doc_fields = ("scheme_id", "source_document_id", "source_url", "page_or_page_range", "sha256")
        if any(not doc.get(field) for field in required_doc_fields):
            raise ValueError(f"Source document record {i} lacks required provenance metadata")
        if doc["source_document_id"] in docs_by_id:
            raise ValueError("Source document IDs must be unique")
        docs_by_id[doc["source_document_id"]] = doc
        rel = Path(doc.get("file", ""))
        if rel.is_absolute() or ".." in rel.parts or len(rel.parts) != 1:
            raise ValueError(f"Invalid corpus-relative file path in source manifest: {doc.get('file', '')}")
        path = (corpus_root / rel).resolve()
        if corpus_root not in path.parents:
            raise ValueError(f"Source file escapes corpus directory: {doc.get('file', '')}")
        manifest_files.add(rel.as_posix())
        if not path.is_file() or sha256_file(path) != doc.get("sha256"):
            raise ValueError(f"Approved corpus file missing or hash mismatch: {doc.get('file', '')}")
        source_pages[doc["source_document_id"]] = _source_page_text(path)
    actual_files = {p.relative_to(corpus_root).as_posix() for p in corpus_root.rglob("*") if p.is_file() and p.suffix.lower() in (".pdf", ".txt", ".md")}
    if actual_files != manifest_files:
        raise ValueError("Corpus directory contains unlisted or missing readable source documents")
    for label, rows in (("evaluation question", questions), ("few-shot example", demos)):
        for i, row in enumerate(rows):
            if not row.get("id") or not row.get("question") or not row.get("reviewer") or row.get("review_status") not in ("approved", "human_approved"):
                raise ValueError(f"{label} {i} needs ID, question, named reviewer, and approved review_status")
            if not row.get("reference_answer") or not row.get("reference_claims") or not row.get("evidence"):
                raise ValueError(f"{label} {row.get('id')} needs a human-reviewed reference answer, atomic reference_claims, and exact evidence")
            if not isinstance(row["reference_claims"], list) or not all(isinstance(c, str) and c.strip() for c in row["reference_claims"]):
                raise ValueError(f"{label} {row['id']} reference_claims must be a non-empty list of strings")
            if not isinstance(row["evidence"], list) or not row["evidence"]:
                raise ValueError(f"{label} {row['id']} evidence must be a non-empty list")
            for evidence in row["evidence"]:
                source_id = evidence.get("source_document_id")
                doc = docs_by_id.get(source_id)
                if (not doc or evidence.get("document_hash") != doc["sha256"]
                        or evidence.get("source_url") != doc["source_url"]
                        or not evidence.get("text") or not evidence.get("page")):
                    raise ValueError(f"{label} {row['id']} evidence lacks traceable passage, page, or matching approved source hash")
                try:
                    page_number = int(evidence["page"])
                except (TypeError, ValueError):
                    raise ValueError(f"{label} {row['id']} evidence page must be a page number") from None
                source_text = source_pages[source_id].get(page_number, "")
                if " ".join(str(evidence["text"]).split()) not in " ".join(source_text.split()):
                    raise ValueError(f"{label} {row['id']} evidence passage does not match its cited source page")
    validate_disjoint_questions(questions, demos)
    return ValidatedInputs(manifest, questions, demos, _input_bundle_hash(manifest, questions, demos), _VALIDATION_SEAL)


def run(engine, questions, repeats=1, demonstrations=None, order_seed=0, readiness=None):
    if engine.demo:
        raise ValueError("Offline fixture cannot compare actual prompting strategies")
    if repeats < 1:
        raise ValueError("repeats must be at least 1")
    if not questions or not demonstrations:
        raise ValueError("Formal comparison requires approved questions and few-shot examples")
    validate_disjoint_questions(questions, demonstrations)
    if (not isinstance(readiness, ValidatedInputs)
            or readiness._seal is not _VALIDATION_SEAL
            or readiness.questions is not questions
            or readiness.demonstrations is not demonstrations
            or readiness.content_hash != _input_bundle_hash(readiness.manifest, questions, demonstrations)):
        raise ValueError("run() requires the exact input bundle returned by validate_inputs()")
    rows, details = [], []
    for q in questions:
        for repeat in range(repeats):
            order = list(STRATEGIES)
            random.Random(f"{order_seed}|{q.get('id', q.get('question_id'))}|{repeat}").shuffle(order)
            for order_index, strategy in enumerate(order):
                started = time.perf_counter()
                clean_demos = [{"question": d["question"], "answer": d.get("reference_answer", d.get("answer", ""))} for d in demonstrations]
                result = engine.run(q["question"], strategy, references=q.get("reference_claims", []), demonstrations=clean_demos)
                qid = q.get("id", q.get("question_id"))
                scheme_id = q.get("scheme_id", "Unspecified")
                category = q.get("topic", q.get("category", "Unspecified"))
                details.append({"question_id": qid, "scheme_id": scheme_id, "question_category": category, "repeat": repeat, "order_index": order_index, **result})
                rows.append({"question_id": qid, "scheme_id": scheme_id, "question_category": category, "strategy": strategy, "repeat": repeat, "order_index": order_index, "answerable": q.get("answerable"), "latency_seconds": time.perf_counter() - started, **result["metrics"]})
    return pd.DataFrame(rows), details


def _git_revision():
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
    except Exception:
        return "unavailable"


def main(argv=None, engine_factory=None):
    p = argparse.ArgumentParser()
    p.add_argument("--repeats", type=int, default=1)
    p.add_argument("--folder", default="data/documents")
    p.add_argument("--source-manifest", required=True)
    p.add_argument("--questions", required=True)
    p.add_argument("--few-shot-examples", required=True)
    p.add_argument("--output-dir", default="results")
    p.add_argument("--order-seed", type=int, default=0)
    a = p.parse_args(argv)
    if a.repeats < 1:
        raise ValueError("repeats must be at least 1")
    # Preflight runs before Engine construction (which may initialize remote services).
    readiness = validate_inputs(a.folder, a.source_manifest, a.questions, a.few_shot_examples)
    source_manifest, questions, demonstrations = readiness.manifest, readiness.questions, readiness.demonstrations
    if engine_factory is None:
        from main import Engine
        engine_factory = Engine
    e = engine_factory(folder=a.folder, source_manifest=source_manifest)
    df, details = run(e, questions, a.repeats, demonstrations, a.order_seed, readiness=readiness)
    out = Path(a.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    df.to_csv(out / "evaluation_results.csv", index=False)
    (out / "details.json").write_text(json.dumps(details, indent=2), encoding="utf-8")
    code_files = ["benchmark.py", "main.py", "modules/prompts.py", "modules/preprocessing.py", "modules/retriever.py", "modules/embeddings.py", "modules/llm.py", "modules/claim_extractor.py", "modules/claim_verifier.py", "modules/hallucination.py", "modules/evaluation.py"]
    config = {**EXPERIMENT_CONFIG, "created_at_utc": datetime.now(timezone.utc).isoformat(), "repository_revision": _git_revision(), "python_version": platform.python_version(), "repeats": a.repeats, "order_seed": a.order_seed, "code_file_sha256": {name: sha256_file(Path(__file__).resolve().parent / name) for name in code_files}, "source_manifest_sha256": sha256_file(a.source_manifest), "questions_sha256": sha256_file(a.questions), "few_shot_sha256": sha256_file(a.few_shot_examples), "corpus_document_sha256": {doc["file"]: doc["sha256"] for doc in source_manifest["documents"]}, "generator_model": getattr(e.llm, "model", "unknown"), "generation_parameters": getattr(e.llm, "generation_parameters", {"temperature": 0}), "embedding_model": "sentence-transformers/all-MiniLM-L6-v2", "retrieval_top_k": 5, "chunk_words": 120, "chunk_overlap_words": 25}
    (out / "experiment_config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")
    print(df.groupby("strategy").mean(numeric_only=True))


if __name__ == "__main__":
    main()
