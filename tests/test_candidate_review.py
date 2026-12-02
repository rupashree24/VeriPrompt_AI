import csv
import json
from pathlib import Path

from research_datasets.review_stage4_5_candidates import (
    OUT,
    _baseline_hashes,
    answer_leakage,
    claim_checks,
    duplicate_pairs,
    question_checks,
    run,
)


def test_versioned_review_preserves_baseline_and_covers_all_100():
    before = _baseline_hashes()
    report = run()
    after = _baseline_hashes()
    assert before == after
    assert report["baseline_files_preserved"] is True
    assert report["stage04"]["baseline_rows_inspected"] == 100
    assert report["stage05"]["baseline_rows_inspected"] == 100
    with (OUT / "stage04_question_comparison_v2.csv").open(encoding="utf-8-sig", newline="") as f:
        q_review = list(csv.DictReader(f))
    with (OUT / "stage05_claim_comparison_v2.csv").open(encoding="utf-8-sig", newline="") as f:
        c_review = list(csv.DictReader(f))
    assert len(q_review) == len(c_review) == 100
    assert sum(bool(row["improved_question"]) for row in q_review) + sum(bool(row.get("supplemental_question")) for row in q_review) == report["stage04"]["v2_candidate_rows"]
    candidates = json.loads((OUT / "stage04_question_candidates_v2.json").read_text(encoding="utf-8"))
    assert all(row["evidence_traceable"] is True for row in candidates)
    assert all(not row["malformed_question"] and not row["answer_leakage"] and not row["source_quote_or_locator"] for row in candidates)


def test_question_checks_detect_answer_values_and_quoted_fragments():
    assert answer_leakage("What is the INR 5 lakh threshold?", "The limit is INR 5 lakh.", "Sample scheme")["values"]
    checks = question_checks("What does the source say about 'annual income from INR 3 lakh up to INR 6 lakh'?",
                             "LIG is defined as households with annual income from INR 3 lakh up to INR 6 lakh.",
                             "Sample scheme")
    assert checks["answer_leakage"] is True
    assert checks["answer_leakage_fragments"]
    assert checks["source_quote_or_locator"] is True
    assert question_checks("At what annual-income level does a household enter EWS?", "Income eligibility is specified.", "Sample scheme")["interrogative"] is True
    assert question_checks("According to the source document, how may consumers benefit?", "Consumers may benefit.", "Sample scheme")["interrogative"] is True


def test_question_screen_rejects_malformed_and_duplicate_questions():
    malformed = question_checks("The scheme offers an amount.", "The scheme offers INR 5 lakh.", "Sample scheme")
    assert malformed["well_formed"] is False
    exact, near = duplicate_pairs(["What is the annual income limit for EWS?", "What is the annual income limit for EWS?", "What is the annual income limit for LIG?"], ["a", "b", "c"], threshold=0.8)
    assert len(exact) == 1
    assert near


def test_claim_checks_flag_compounds_and_validate_evidence_metadata():
    row = {"source_url": "https://example.gov/source.pdf", "document_hash": "abc", "page_number": 4}
    compound = "The scheme offers a loan, and households can submit an application."
    result = claim_checks(compound, compound, compound, row)
    assert result["possible_compound"] is True
    coordinated_subject = "The committee and the lending entity ensure current asset data is online."
    result = claim_checks(coordinated_subject, coordinated_subject, coordinated_subject, row)
    assert result["possible_compound"] is False
    assert result["evidence_traceable"] is True
    assert claim_checks("A claim is stated clearly.", "A different passage.", "Source text.", row)["evidence_traceable"] is False


def test_split_claims_keep_exact_source_and_remain_pending():
    rows = json.loads((OUT / "stage05_claim_candidates_v2.json").read_text(encoding="utf-8"))
    baseline = json.loads(Path("data/stage4_5_candidates/stage05_claim_candidates.json").read_text(encoding="utf-8"))
    source = next(row for row in baseline if row["claim_id"] == "S05-S-CAND-008")
    split = [row for row in rows if row["baseline_claim_id"] == source["claim_id"]]
    assert len(split) == 3
    assert all(row["evidence"] == source["evidence"] for row in split)
    assert all(row["source_url"] == source["source_url"] and row["document_hash"] == source["document_hash"] and row["page_number"] == source["page_number"] for row in split)
    assert all(row["label_status"] == "candidate_needs_human_review" and row["reviewer_label"] == "" for row in rows)
    assert not any(row["candidate_label"] in {"Unsupported", "Contradicted"} for row in rows)


def test_all_v2_claims_trace_back_to_the_same_scheme_page_and_url():
    claims = json.loads((OUT / "stage05_claim_candidates_v2.json").read_text(encoding="utf-8"))
    pages = json.loads(Path("data/stage3_generated/eligible_pages.json").read_text(encoding="utf-8"))
    by_hash_page = {(page["sha256"], page["page"]): page for page in pages}
    normalize = lambda text: " ".join(text.split()).casefold()
    for claim in claims:
        page = by_hash_page[(claim["document_hash"], claim["page_number"])]
        assert page["scheme_id"] == claim["scheme_id"]
        assert page["source_url"] == claim["source_url"]
        assert normalize(claim["evidence"]) in normalize(page["text"])


def test_lig_mig_near_duplicate_is_kept_as_distinct_thresholds():
    report = json.loads((OUT / "stage4_5_comparison_report_v2.json").read_text(encoding="utf-8"))
    pairs = report["stage05"]["v2_near_duplicate_investigation"]
    assert len(pairs) == 2
    assert {pair["disposition"] for pair in pairs} == {"retain_as_distinct_category_claims", "retain_as_distinct_mechanism_claims"}
    assert report["stage05"]["verified_label_counts"] == {"Supported": 0, "Unsupported": 0, "Contradicted": 0}
