import json

from modules.claim_extractor import local_claims
from modules.claim_verifier import verify_claim
from modules.hallucination import verify_answer
from modules.prompts import STRATEGIES, make_prompt


class FakeRetriever:
    def __init__(self, rows=None, fail=False):
        self.rows = rows or []
        self.fail = fail

    def search(self, query, k=5):
        if self.fail:
            raise RuntimeError("retrieval offline")
        return self.rows


class FakeVerifier:
    def pair(self, claim, evidence):
        if "both sides" in evidence.casefold():
            return "Supported", 0.91
        if "directly conflicts" in evidence:
            return "Contradicted", 0.93
        if claim.casefold() in evidence.casefold():
            return "Supported", 0.99
        return "Unsupported", 0.65


class FakeLLM:
    def generate(self, prompt, json_output=False):
        assert json_output is True
        return json.dumps({"claims": [
            {"claim": "The age limit is 18 years.", "citations": ["C1"]},
            {"claim": "The application is online.", "citations": ["C2"]},
        ]})


def evidence(text, chunk_id="C1"):
    return {"chunk_id": chunk_id, "text": text, "source": "scheme.pdf", "page": 2, "source_url": "https://example.gov/source.pdf"}


def test_prompt_strategies_are_distinct_and_context_is_scoped():
    rows = [evidence("The benefit is 40 percent.")]
    prompts = [make_prompt("What is the benefit?", s, rows) for s in STRATEGIES]
    assert len(set(prompts)) == 6
    assert "The benefit is 40 percent." not in prompts[0]
    assert "The benefit is 40 percent." not in prompts[2]
    assert "[C1]" in prompts[3]
    assert "only the supplied evidence" in prompts[4].lower()


def test_benchmark_requires_disjoint_few_shot_examples():
    from benchmark import run

    class LiveShapeOnly:
        demo = False

    questions = [{"id": "held-out-1", "question": "Question?"}]
    try:
        run(LiveShapeOnly(), questions, demonstrations=[{"id": "held-out-1"}])
    except ValueError as exc:
        assert "overlap" in str(exc)
    else:
        raise AssertionError("overlapping few-shot example was not rejected")


def test_multiple_claims_are_split_and_citations_stay_attached():
    claims = local_claims("The first rule applies. [C1] The second rule applies. [C2]")
    assert [c["claim"] for c in claims] == ["The first rule applies.", "The second rule applies."]
    assert [c["citations"] for c in claims] == [["C1"], ["C2"]]


def test_llm_extracts_atomic_claims_from_a_compound_sentence():
    report = verify_answer("The age limit is 18 years and the application is online.",
        FakeRetriever([evidence("The age limit is 18 years."), evidence("The application is online.", "C2")]),
        FakeVerifier(), [evidence("The age limit is 18 years."), evidence("The application is online.", "C2")], llm=FakeLLM())
    assert report["summary"]["claim_count"] == 2
    assert all(row["label"] == "Supported" for row in report["claims"])


def test_supported_claim_and_source_traceability():
    row = verify_claim({"claim": "The benefit is 40 percent.", "citations": ["C1"]},
                       FakeRetriever([evidence("The benefit is 40 percent.")]), FakeVerifier(), [evidence("The benefit is 40 percent.")])
    assert row["label"] == "Supported"
    assert row["citation_status"] == "valid"
    assert row["evidence"][0]["page"] == 2
    assert row["evidence"][0]["source_url"].endswith("source.pdf")


def test_contradicted_unsupported_and_citation_errors():
    contradicted = verify_claim({"claim": "The benefit is 10 percent.", "citations": []},
        FakeRetriever([evidence("The source directly conflicts with a 10 percent benefit.")]), FakeVerifier(), [])
    unsupported = verify_claim({"claim": "A benefit exists.", "citations": ["C99"]}, FakeRetriever([]), FakeVerifier(), [])
    assert contradicted["label"] == "Contradicted"
    assert contradicted["citation_status"] == "missing"
    assert unsupported["label"] == "Insufficient evidence"
    assert unsupported["citation_status"] == "invalid_reference"


def test_conflicting_evidence_is_explicit():
    retriever = FakeRetriever([evidence("Both sides support the reported rule."), evidence("The source directly conflicts with the reported rule.", "C2")])
    result = verify_claim({"claim": "The rule applies.", "citations": []}, retriever, FakeVerifier(), [])
    assert result["label"] == "Conflicting evidence"
    assert result["conflict"] is True


def test_empty_malformed_answer_and_retrieval_failure():
    empty = verify_answer("", FakeRetriever(), FakeVerifier())
    malformed = verify_answer(None, FakeRetriever(), FakeVerifier())
    failed = verify_answer("A factual claim.", FakeRetriever(fail=True), FakeVerifier())
    assert empty["status"] == "Invalid answer"
    assert malformed["status"] == "Invalid answer"
    assert failed["summary"]["retrieval_failures"] == 1
    assert failed["claims"][0]["label"] == "Insufficient evidence"


def test_nli_neutral_and_below_threshold_scores_are_insufficient_evidence():
    from modules.claim_verifier import NLIVerifier

    verifier = NLIVerifier.__new__(NLIVerifier)
    verifier.threshold = 0.8
    verifier.model = lambda *_args, **_kwargs: [[{"label": "neutral", "score": 0.99}]]
    assert verifier.pair("claim", "unrelated evidence") == ("Insufficient evidence", 0.99)
    verifier.model = lambda *_args, **_kwargs: [[{"label": "entailment", "score": 0.62}, {"label": "neutral", "score": 0.38}]]
    label, score = verifier.pair("claim", "weak match")
    assert label == "Insufficient evidence"
    assert score == 0.62


def test_classifier_keeps_insufficient_and_conflicting_classes_separate():
    from modules.evaluation import classification_metrics

    result = classification_metrics(
        ["Supported", "Insufficient Evidence", "Conflicting Evidence"],
        ["Supported", "Insufficient evidence", "Conflicting evidence"],
    )
    assert result["accuracy"] == 1.0
    assert len(result["confusion_matrix"]) == 5
    assert result["per_class"]["Insufficient evidence"]["support"] == 1
    assert result["per_class"]["Conflicting evidence"]["support"] == 1


def test_benchmark_rejects_nonpositive_repeats_before_engine_construction():
    import benchmark

    def forbidden_engine(**_kwargs):
        raise AssertionError("Engine must not be constructed for an invalid repeat count")

    try:
        benchmark.main(["--repeats", "0", "--source-manifest", "missing", "--questions", "missing", "--few-shot-examples", "missing"], engine_factory=forbidden_engine)
    except ValueError as exc:
        assert "repeats must be at least 1" in str(exc)
    else:
        raise AssertionError("nonpositive repeats should fail")


def test_review_dataset_outputs_are_not_ground_truth():
    from research_datasets.build_stage4_5_candidates import run
    report = run()
    assert report["source_documents_human_approved"] == 0
    assert report["stage04_validated_final_rows"] == 0
    assert report["stage05_verified_ground_truth_rows"] == 0
    rows = json.loads(__import__("pathlib").Path("data/stage4_5_candidates/stage04_question_candidates.json").read_text(encoding="utf-8"))
    assert all(row["verification_status"] == "needs_human_review" for row in rows)
