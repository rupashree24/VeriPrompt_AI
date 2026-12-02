from __future__ import annotations

import csv
import json
import unittest

from research_datasets.build_stage05_v4 import (
    HUMAN_HOLDS,
    REWRITES,
    V2_DIR,
    V3_DIR,
    V3_JSON,
    V4_CSV,
    V4_JSON,
    V3_FIELDS,
    _dir_hashes,
    _page_index,
    _claim_pairs,
    build_v4,
    validate_v4,
)


class TestStage05V4(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v2_before = _dir_hashes(V2_DIR)
        cls.v3_before = _dir_hashes(V3_DIR)
        cls.v4_before = _dir_hashes(V4_JSON.parent)
        cls.report = build_v4(write_outputs=False)
        cls.v2_after = _dir_hashes(V2_DIR)
        cls.v3_after = _dir_hashes(V3_DIR)
        cls.v4_after = _dir_hashes(V4_JSON.parent)
        cls.v3 = json.loads(V3_JSON.read_text(encoding="utf-8"))
        cls.v4 = json.loads(V4_JSON.read_text(encoding="utf-8"))
        cls.v3_by_id = {row["claim_id"]: row for row in cls.v3}
        cls.v4_by_id = {row["claim_id"]: row for row in cls.v4}

    def test_v2_and_v3_files_are_unchanged(self):
        self.assertEqual(self.v2_before, self.v2_after)
        self.assertEqual(self.v3_before, self.v3_after)
        self.assertTrue(self.report["v2_files_unchanged"])
        self.assertTrue(self.report["v3_files_unchanged"])

    def test_validation_builder_does_not_rewrite_v4_baseline(self):
        self.assertEqual(self.v4_before, self.v4_after)

    def test_v4_is_complete_and_contains_all_three_schemes(self):
        self.assertEqual(len(self.v4), 81)
        self.assertEqual(self.report["scheme_counts"], {"SCH039": 27, "SCH067": 32, "SCH072": 22})
        self.assertEqual(set(self.v4_by_id), set(self.v3_by_id))
        self.assertEqual(len(self.v4_by_id), 81)

    def test_all_claims_have_required_metadata_and_traceable_primary_and_supplemental_evidence(self):
        page_index = _page_index()
        for row in self.v4:
            self.assertTrue(all(field in row for field in V3_FIELDS))
            self.assertTrue(row["evidence"].strip())
            self.assertTrue(row["source_url"] and row["document_hash"] and row["scheme_id"])
            source_page = page_index[(str(row["document_hash"]), str(row["page_number"]), row["source_url"], row["scheme_id"])]
            self.assertIn(" ".join(row["evidence"].split()).casefold(), " ".join(source_page["text"].split()).casefold())
            for extra in row.get("supplemental_evidence", []):
                extra_page = page_index[(str(extra["document_hash"]), str(extra["page_number"]), extra["source_url"], extra["scheme_id"])]
                self.assertIn(" ".join(extra["evidence"].split()).casefold(), " ".join(extra_page["text"].split()).casefold())
        self.assertEqual(self.report["primary_evidence_traceable_count"], 81)
        self.assertEqual(self.report["supplemental_trace_failures"], [])

    def test_eight_rewrites_keep_ids_original_text_and_follow_audit_logic(self):
        self.assertEqual({r["claim_id"] for r in self.v4 if r["v4_change_type"] == "rewritten"}, set(REWRITES))
        for cid, expected in REWRITES.items():
            row = self.v4_by_id[cid]
            self.assertEqual(row["claim"], expected)
            self.assertEqual(row["previous_claim_id"], cid)
            self.assertEqual(row["previous_claim_text"], self.v3_by_id[cid]["claim"])
            self.assertTrue(row["supplemental_evidence"])
            for field, value in self.v3_by_id[cid].items():
                if field != "claim":
                    self.assertEqual(row[field], value)
        tranche = self.v4_by_id["S05-V2-008-02"]["claim"].casefold()
        self.assertIn("availing and fully repaying the first tranche", tranche)
        self.assertIn("maintaining a standard loan account", tranche)
        self.assertIn("either adopting digital transactions", tranche)
        self.assertIn("or undergoing advanced training", tranche)
        self.assertIn("six months after first-tranche disbursement", tranche)

    def test_sound_claims_keep_wording_and_five_holds_remain_unresolved(self):
        sound = {r["claim_id"] for r in self.v3 if r["scheme_id"] == "SCH067"} - set(REWRITES) - set(HUMAN_HOLDS)
        self.assertEqual(len(sound), 19)
        for cid in sound:
            self.assertEqual(self.v4_by_id[cid]["claim"], self.v3_by_id[cid]["claim"])
        self.assertEqual({r["claim_id"] for r in self.v4 if r["human_verification_required"]}, set(HUMAN_HOLDS))
        for cid in HUMAN_HOLDS:
            row = self.v4_by_id[cid]
            self.assertEqual(row["claim"], self.v3_by_id[cid]["claim"])
            self.assertEqual(row["candidate_label"], self.v3_by_id[cid]["candidate_label"])
            self.assertEqual(row["label_status"], "candidate_needs_human_review")
            self.assertEqual(row["source_approval_status"], self.v3_by_id[cid]["source_approval_status"])

    def test_aif_and_pmayu_claim_records_are_unchanged(self):
        for old in self.v3:
            if old["scheme_id"] != "SCH067":
                new = self.v4_by_id[old["claim_id"]]
                for key, value in old.items():
                    self.assertEqual(new.get(key), value)
                self.assertEqual(new["v4_change_type"], "unchanged")

    def test_review_csv_is_complete_and_decision_fields_are_blank(self):
        with V4_CSV.open("r", encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 81)
        self.assertEqual([r["claim_id"] for r in rows], [r["claim_id"] for r in self.v4])
        for row in rows:
            for field in ("human_label", "source_approved", "reviewer", "review_date", "review_notes"):
                self.assertEqual(row[field], "")

    def test_no_prohibited_labels_or_duplicates_and_all_validation_checks_pass(self):
        self.assertTrue(self.report["all_checks_passed"])
        self.assertTrue(all(check["passed"] for check in self.report["checks"]))
        self.assertTrue(all(r["label_status"] == "candidate_needs_human_review" for r in self.v4))
        self.assertFalse(any(r["candidate_label"] in {"Unsupported", "Contradicted"} for r in self.v4))
        exact, _ = _claim_pairs(self.v4)
        self.assertEqual(exact, [])
        self.assertEqual(self.report["new_near_duplicate_pairs"], [])
        self.assertTrue(all(r["atomicity_status"] == "single_proposition_candidate" for r in self.v4))
        self.assertTrue(validate_v4(self.v3, self.v4)["all_checks_passed"])


if __name__ == "__main__":
    unittest.main()
