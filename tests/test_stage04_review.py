import csv
import hashlib
import json

from research_datasets.review_stage04_v2 import INPUT, OUT, build


def test_stage04_v2_review_covers_all_60_without_modifying_baseline():
    before = hashlib.sha256(INPUT.read_bytes()).hexdigest()
    report = build()
    with (OUT / "stage04_question_review_v2.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    questions = json.loads(INPUT.read_text(encoding="utf-8"))
    assert len(rows) == len(questions) == 60
    assert len({row["question_id"] for row in rows}) == 60
    assert {row["question_id"] for row in rows} == {row["question_id"] for row in questions}
    assert all(row["source_approval_recommendation"] == "Pending" for row in rows)
    assert all(row["human_answer_label"] == row["reviewer"] == row["review_date"] == row["review_notes"] == "" for row in rows)
    assert all(row["evidence_matches_cited_page"] == "True" for row in rows)
    assert all(row["reference_answer_matches_evidence"] == "True" for row in rows)
    assert report["traceable"] == 60
    assert hashlib.sha256(INPUT.read_bytes()).hexdigest() == before
