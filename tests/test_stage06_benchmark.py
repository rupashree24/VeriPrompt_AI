import hashlib
import json
import shutil
from pathlib import Path

import pytest

import benchmark
from modules.prompts import RAG_STRATEGIES, STRATEGIES, generate_answer, make_prompt


def write_json(path, value):
    path.write_text(json.dumps(value), encoding="utf-8")
    return path


@pytest.fixture
def stage06_workspace(request):
    root = Path(__file__).parent / "fixtures" / "_stage06_runtime_tests"
    name = request.node.name.replace("[", "_").replace("]", "_")
    work = root / name
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    yield work
    shutil.rmtree(work, ignore_errors=True)


def approved_inputs(tmp_path):
    corpus = tmp_path / "corpus"
    corpus.mkdir()
    source = corpus / "approved.txt"
    source.write_text("Approved source passage.", encoding="utf-8")
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    manifest = {
        "approval_status": "approved", "approved_by": "Reviewer A",
        "documents": [{"file": source.name, "sha256": digest, "scheme_id": "S1",
                       "source_document_id": "DOC1", "source_url": "https://example.gov/doc",
                       "page_or_page_range": "1", "approval_status": "approved", "approved_by": "Reviewer A"}],
    }
    evidence = [{"text": "Approved source passage.", "source_document_id": "DOC1",
                 "document_hash": digest, "source_url": "https://example.gov/doc", "page": 1}]
    question = {"id": "held-1", "question": "What does the approved rule say?", "answerable": True,
                "reference_answer": "The approved rule says this.", "reference_claims": ["The approved rule says this."],
                "evidence": evidence, "review_status": "approved", "reviewer": "Reviewer B", "leakage_group_id": "g1"}
    demo = {"id": "demo-1", "question": "How is another rule described?", "answerable": True,
            "reference_answer": "It is described in its source.", "reference_claims": ["It is described in its source."],
            "evidence": evidence, "review_status": "approved", "reviewer": "Reviewer C", "leakage_group_id": "g2"}
    questions = {"review_status": "approved", "split": "held_out", "questions": [question]}
    demos = {"review_status": "approved", "split": "few_shot_development", "examples": [demo]}
    return corpus, manifest, questions, demos


def validate_fixture(tmp_path, corpus, manifest, questions, demos):
    source_manifest = write_json(tmp_path / "manifest.json", manifest)
    question_path = write_json(tmp_path / "questions.json", questions)
    demo_path = write_json(tmp_path / "demos.json", demos)
    return benchmark.validate_inputs(corpus, source_manifest, question_path, demo_path)


def test_approved_input_passes_and_unapproved_document_blocks(stage06_workspace):
    tmp_path = stage06_workspace
    corpus, manifest, questions, demos = approved_inputs(tmp_path)
    assert validate_fixture(tmp_path, corpus, manifest, questions, demos).questions[0]["id"] == "held-1"
    manifest["documents"][0]["approval_status"] = "pending"
    with pytest.raises(ValueError, match="human approval"):
        validate_fixture(tmp_path, corpus, manifest, questions, demos)


def test_hash_mismatch_blocks(stage06_workspace):
    tmp_path = stage06_workspace
    corpus, manifest, questions, demos = approved_inputs(tmp_path)
    manifest["documents"][0]["sha256"] = "0" * 64
    with pytest.raises(ValueError, match="hash mismatch"):
        validate_fixture(tmp_path, corpus, manifest, questions, demos)


def test_evidence_passage_must_match_its_approved_source_page(stage06_workspace):
    tmp_path = stage06_workspace
    corpus, manifest, questions, demos = approved_inputs(tmp_path)
    questions["questions"][0]["evidence"][0]["text"] = "A made-up passage."
    with pytest.raises(ValueError, match="does not match its cited source page"):
        validate_fixture(tmp_path, corpus, manifest, questions, demos)


def test_unreviewed_question_and_missing_evaluation_data_block(stage06_workspace):
    tmp_path = stage06_workspace
    corpus, manifest, questions, demos = approved_inputs(tmp_path)
    questions["questions"][0]["review_status"] = "pending"
    with pytest.raises(ValueError, match="needs ID, question"):
        validate_fixture(tmp_path, corpus, manifest, questions, demos)
    questions["questions"] = []
    with pytest.raises(ValueError, match="questions, and few-shot"):
        validate_fixture(tmp_path, corpus, manifest, questions, demos)


@pytest.mark.parametrize("mode", ["id", "normalized", "near", "group"])
def test_few_shot_overlap_blocks(stage06_workspace, mode):
    tmp_path = stage06_workspace
    corpus, manifest, questions, demos = approved_inputs(tmp_path)
    q, d = questions["questions"][0], demos["examples"][0]
    if mode == "id":
        d["id"] = q["id"]
    elif mode == "normalized":
        d["question"] = "  WHAT   DOES THE APPROVED RULE SAY? "
    elif mode == "near":
        d["question"] = "What does the approved rule say"
    else:
        d["leakage_group_id"] = q["leakage_group_id"]
    with pytest.raises(ValueError, match="overlap|leakage"):
        validate_fixture(tmp_path, corpus, manifest, questions, demos)


def test_cli_fails_readiness_before_engine_factory_or_api(stage06_workspace):
    tmp_path = stage06_workspace
    corpus, manifest, questions, demos = approved_inputs(tmp_path)
    manifest["approval_status"] = "pending"
    manifest_path = write_json(tmp_path / "manifest.json", manifest)
    question_path = write_json(tmp_path / "questions.json", questions)
    demo_path = write_json(tmp_path / "demos.json", demos)

    def forbidden_engine(**kwargs):
        pytest.fail("Engine was constructed before readiness checks passed")

    args = ["--folder", str(corpus), "--source-manifest", str(manifest_path),
            "--questions", str(question_path), "--few-shot-examples", str(demo_path),
            "--output-dir", str(tmp_path / "out")]
    with pytest.raises(ValueError, match="named human approval"):
        benchmark.main(args, engine_factory=forbidden_engine)


def test_all_six_strategies_are_invokable_and_keep_prompt_differences():
    class FakeLLM:
        def __init__(self):
            self.prompts = []

        def generate(self, prompt):
            self.prompts.append(prompt)
            return "draft" if len(self.prompts) == 1 else "verified"

    evidence = [{"chunk_id": "C1", "text": "source fact"}]
    llm = FakeLLM()
    outputs = {strategy: generate_answer(llm, "Question?", strategy, evidence,
                                        [{"question": "Demo?", "answer": "Demo answer."}])
               for strategy in STRATEGIES}
    assert len(outputs) == 6
    assert outputs["Self-verification RAG"] == "verified"
    assert len(llm.prompts) == 7  # one additional verification pass
    assert "source fact" not in make_prompt("Question?", "Zero-shot", evidence)
    assert "source fact" not in make_prompt("Question?", "Few-shot", evidence)
    assert "Demo answer." in make_prompt("Question?", "Few-shot", evidence, [{"answer": "Demo answer."}])
    assert "source fact" in make_prompt("Question?", "Standard RAG", evidence)
    assert "only the supplied evidence" in make_prompt("Question?", "Evidence-constrained RAG", evidence).lower()
    assert "verify each factual statement" in make_prompt("Question?", "Self-verification RAG", evidence).lower()
    assert RAG_STRATEGIES == set(STRATEGIES[3:])
    assert evidence == [{"chunk_id": "C1", "text": "source fact"}]


def test_benchmark_run_executes_every_strategy_with_consistent_rows(stage06_workspace):
    class FakeEngine:
        demo = False

        def __init__(self):
            self.calls = []

        def run(self, question, strategy, references=None, demonstrations=None):
            self.calls.append((question, strategy, references, demonstrations))
            return {"metrics": {"fake_score": 1}, "answer": "ok"}

    engine = FakeEngine()
    corpus, manifest, questions, demos = approved_inputs(stage06_workspace)
    readiness = validate_fixture(stage06_workspace, corpus, manifest, questions, demos)
    qs, demos = readiness.questions, readiness.demonstrations
    rows, details = benchmark.run(engine, qs, repeats=2, demonstrations=demos, order_seed=9, readiness=readiness)
    assert len(rows) == len(details) == 12
    assert set(rows["strategy"]) == set(STRATEGIES)
    assert set(rows["repeat"]) == {0, 1}
    assert set(rows["order_index"]) == set(range(6))
    assert all(call[0] == qs[0]["question"] and call[2] == qs[0]["reference_claims"] for call in engine.calls)
    assert all(call[3] == [{"question": "How is another rule described?", "answer": "It is described in its source."}] for call in engine.calls)
    assert all(d["question_id"] == "held-1" and "repeat" in d for d in details)


def test_benchmark_run_rejects_unvalidated_or_changed_inputs(stage06_workspace):
    class MustNotRun:
        demo = False
        def run(self, *args, **kwargs):
            pytest.fail("generation started without an unchanged readiness bundle")

    corpus, manifest, questions, demos = approved_inputs(stage06_workspace)
    readiness = validate_fixture(stage06_workspace, corpus, manifest, questions, demos)
    with pytest.raises(ValueError, match="exact input bundle"):
        benchmark.run(MustNotRun(), readiness.questions, demonstrations=readiness.demonstrations)
    readiness.questions[0]["question"] += " changed after approval"
    with pytest.raises(ValueError, match="exact input bundle"):
        benchmark.run(MustNotRun(), readiness.questions, demonstrations=readiness.demonstrations, readiness=readiness)


def test_document_loader_preserves_reviewed_source_metadata(stage06_workspace):
    tmp_path = stage06_workspace
    from modules.preprocessing import load_documents, create_chunks

    (tmp_path / "source.txt").write_text("Reviewed evidence.", encoding="utf-8")
    manifest = {"documents": [{"file": "source.txt", "scheme_id": "S1", "source_document_id": "DOC1",
                               "source_url": "https://example.gov/source", "sha256": "abc123", "policy_date": "2026-01-01"}]}
    page = load_documents(tmp_path, manifest)[0]
    chunk = create_chunks([page])[0]
    assert {key: chunk[key] for key in ("source", "scheme_id", "source_document_id", "source_url", "document_hash", "policy_date", "page")} == {
        "source": "source.txt", "scheme_id": "S1", "source_document_id": "DOC1", "source_url": "https://example.gov/source",
        "document_hash": "abc123", "policy_date": "2026-01-01", "page": 1,
    }


def test_engine_returns_retrieval_generation_context_and_citation_metadata(monkeypatch):
    import main as engine_module

    evidence = [{"chunk_id": "C1", "text": "Fact.", "source": "source.pdf", "scheme_id": "S1",
                 "source_document_id": "DOC1", "source_url": "https://example.gov/doc", "document_hash": "hash", "page": 3}]
    class Retriever:
        def search(self, query):
            return [dict(evidence[0])]
        def similarity(self, a, b):
            return 0.5
    class Verifier:
        def pair(self, a, b):
            return "Supported", 1.0
    engine = engine_module.Engine.__new__(engine_module.Engine)
    engine.demo = False
    engine.llm = None
    engine.retriever = Retriever()
    engine.verifier = Verifier()
    monkeypatch.setattr(engine_module, "generate_answer", lambda *args, **kwargs: "Fact. [C1]")
    monkeypatch.setattr(engine_module, "verify_answer", lambda answer, retriever, verifier, supplied, llm=None: {"claims": [], "supplied": supplied})

    results = {strategy: engine.run("Question?", strategy) for strategy in STRATEGIES}
    rag = results["Standard RAG"]
    non_rag = results["Zero-shot"]
    assert len({tuple(sorted(result)) for result in results.values()}) == 1
    assert all(result["retrieved_evidence"][0]["source_document_id"] == "DOC1" for result in results.values())
    assert all((bool(result["generation_evidence"])) == (strategy in RAG_STRATEGIES) for strategy, result in results.items())
    assert rag["retrieved_evidence"][0]["source_document_id"] == "DOC1"
    assert rag["generation_evidence"][0]["page"] == 3
    assert rag["verification"]["supplied"][0]["chunk_id"] == "C1"
    assert non_rag["retrieved_evidence"] == evidence
    assert non_rag["generation_evidence"] == []
    assert set(rag) == set(non_rag)
