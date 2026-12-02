import csv
import hashlib
import json

from research_datasets.consolidate_stage05_v4_review import BASE, REVIEW, build


def test_stage05_consolidated_outputs_are_complete_and_not_human_approved():
    v4_path = BASE / "stage05_claim_candidates_v4.json"
    before = hashlib.sha256(v4_path.read_bytes()).hexdigest()
    summary = build()
    with (REVIEW / "stage05_consolidated_claim_decisions_v4.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    with (REVIEW / "stage05_final_human_review_template_v4.csv").open(encoding="utf-8-sig", newline="") as f:
        template = list(csv.DictReader(f))
    claims = json.loads(v4_path.read_text(encoding="utf-8"))
    assert len(rows) == len(template) == len(claims) == 81
    assert len({r["claim_id"] for r in rows}) == len({r["claim_id"] for r in template}) == 81
    assert {r["claim_id"] for r in rows} == {r["claim_id"] for r in claims}
    assert all(r["recommended_source_approval_status"] == "Pending" for r in rows)
    assert all(not r[k].strip() for r in template for k in ("human_label", "source_approved", "reviewer", "review_date", "review_notes"))
    assert summary["label_counts"] == {"Supported": 66, "Insufficient Evidence": 15}
    assert all(r["candidate_label_unchanged"] == "Supported" for r in rows)
    assert hashlib.sha256(v4_path.read_bytes()).hexdigest() == before
