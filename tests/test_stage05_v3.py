from __future__ import annotations

import json
import unittest
from pathlib import Path

from research_datasets.create_stage05_v3 import (
    PAGES_PATH,
    V2_PATH,
    V3_PATH,
    build,
    evidence_trace,
    v2_manifest,
)

ROOT = Path(__file__).resolve().parents[1]


def load_v3():
    return json.loads(V3_PATH.read_text(encoding="utf-8"))


def by_id(rows):
    return {row["claim_id"]: row for row in rows}


class TestStage05V3(unittest.TestCase):
    def test_stage05_v3_preserves_baseline_and_generates_81_pending_claims(self):
        before = v2_manifest()
        report = build()
        after = v2_manifest()
        v2 = json.loads(V2_PATH.read_text(encoding="utf-8"))
        v3 = load_v3()
        assert before == after == report["v2_file_sha256"]
        assert len(v2) == 85
        assert len(v3) == 81
        assert report["v2_baseline_unchanged"] is True
        assert all(row["label_status"] == "candidate_needs_human_review" for row in v3)
        assert all(row["source_approval_status"] == "candidate_accept" for row in v3)
        assert not any(row["candidate_label"] in {"Unsupported", "Contradicted"} for row in v3)
        assert len({row["claim_id"] for row in v3}) == len(v3)


    def test_approved_merge_logic_and_source_provenance_are_preserved(self):
        rows = by_id(load_v3())
        tranche = rows["S05-V2-008-02"]
        assert tranche["merged_from_claim_ids"] == ["S05-V2-008-02", "S05-V2-008-03"]
        assert "skilled beneficiary" in tranche["claim"]
        assert "standard loan account" in tranche["claim"]
        assert "digital transactions" in tranche["claim"]
        assert "OR" in tranche["claim"] and "Advanced Skill Training" in tranche["claim"]

        application = rows["S05-V2-040-01"]
        assert application["merged_from_claim_ids"] == ["S05-V2-040-01", "S05-V2-040-02"]
        assert "form available on the portal" in application["claim"]
        assert "AND" in application["claim"] and "upload" in application["claim"] and "DPR" in application["claim"]

        consumer = rows["S05-V2-061-01"]
        assert consumer["merged_from_claim_ids"] == ["S05-V2-061-01", "S05-V2-061-02"]
        assert "reduced post-harvest inefficiencies" in consumer["claim"]
        assert "larger share" in consumer["claim"] and "hence" in consumer["claim"]
        assert "better quality and prices" in consumer["claim"]

        committees = rows["S05-V2-069-01"]
        assert committees["merged_from_claim_ids"] == ["S05-V2-069-01", "S05-V2-069-02"]
        assert "ensure real-time monitoring" in committees["claim"]
        assert "AND effective feedback" in committees["claim"]
        assert "provide implementation feedback" not in committees["claim"]

        v2 = json.loads(V2_PATH.read_text(encoding="utf-8"))
        for row in (tranche, application, consumer, committees):
            for field in ("evidence", "source_url", "scheme_id", "document_hash", "page_number", "policy_date", "candidate_label", "label_status", "source_approval_status"):
                assert row[field] == v2[next(i for i, item in enumerate(v2) if item["claim_id"] == row["merged_from_claim_ids"][0])][field]
            assert row["merged_from_baseline_claim_ids"]


    def test_rewrites_preserve_scope_and_evidence_and_untouched_claims_stay_unchanged(self):
        v2 = json.loads(V2_PATH.read_text(encoding="utf-8"))
        v3 = by_id(load_v3())
        expected = {
            4: "eligible digital transaction", 5: "credited monthly", 13: "one condition",
            29: "loan tenure of more than five years", 30: "loan tenure of more than five years",
            32: "does not alone establish eligibility", 33: "income and subsidy terms",
            34: "subject to the stated income, loan, and property thresholds",
            80: "All loans sanctioned and disbursed", 85: "one crore urban poor and middle-class families",
        }
        merge_positions = {11, 12, 48, 49, 62, 63, 67, 68}
        rewritten_positions = set(expected)
        for position, phrase in expected.items():
            original = v2[position - 1]
            revised = v3[original["claim_id"]]
            assert phrase.casefold() in revised["claim"].casefold()
            assert revised["evidence"] == original["evidence"]
            for field, value in original.items():
                if field != "claim":
                    assert revised[field] == value
        for position, original in enumerate(v2, start=1):
            if position in merge_positions or position in rewritten_positions:
                continue
            revised = v3[original["claim_id"]]
            assert revised["claim"] == original["claim"]
            assert revised["evidence"] == original["evidence"]
            assert revised == original


    def test_every_v3_claim_has_exact_traceable_evidence_and_no_exact_duplicates(self):
        rows = load_v3()
        pages = json.loads(PAGES_PATH.read_text(encoding="utf-8"))
        assert evidence_trace(rows, pages) == []
        normalized = [" ".join(row["claim"].casefold().split()) for row in rows]
        assert len(normalized) == len(set(normalized))


    def test_comparison_report_investigates_near_duplicates_and_revised_metrics(self):
        report = build()
        dispositions = {(row["left"], row["right"]): row["disposition"] for row in report["near_duplicate_dispositions"]}
        assert dispositions[("S05-V2-019-01", "S05-V2-020-01")] == "retain as distinct categories"
        assert dispositions[("S05-V2-058-01", "S05-V2-058-03")] == "retain as distinct mechanisms"
        assert dispositions[("S05-V2-021-01", "S05-V2-021-02")] == "retain as distinct subsidy metrics"
        assert report["v3_exact_duplicate_pairs"] == []
        assert report["evidence_trace_failures"] == []
