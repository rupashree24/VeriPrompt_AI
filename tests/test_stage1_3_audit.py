"""Offline structural and retrieval regression checks for Stages 1–3."""
import csv
import hashlib
import json
from pathlib import Path

from modules.claim_verifier import LocalVerifier, verify_claim
from modules.retriever import LocalRetriever

ROOT = Path(__file__).resolve().parents[1]


def test_scheme_catalog_ids_and_dataset_mappings_are_consistent():
    with (ROOT / "dataset_builder/scheme_catalog.csv").open(encoding="utf-8-sig", newline="") as f:
        catalogue = list(csv.DictReader(f))
    ids = [row["scheme_id"] for row in catalogue]
    assert len(ids) == 100
    assert len(set(ids)) == 100
    assert all(row["scheme_name"] and row["category"] and row["source_candidate_url"] for row in catalogue)

    question_rows = json.loads((ROOT / "data/stage4_5_candidates_v2/stage04_question_candidates_v2.json").read_text(encoding="utf-8"))
    claim_rows = json.loads((ROOT / "data/stage4_5_candidates_v4/stage05_claim_candidates_v4.json").read_text(encoding="utf-8"))
    known = set(ids)
    assert {row["scheme_id"] for row in question_rows} <= known
    assert {row["scheme_id"] for row in claim_rows} <= known
    assert {row["scheme_id"] for row in question_rows} == {"SCH039", "SCH067", "SCH072"}
    assert {row["scheme_id"] for row in claim_rows} == {"SCH039", "SCH067", "SCH072"}


def test_collected_file_hashes_match_recorded_hashes_after_reconciliation():
    records = json.loads((ROOT / "data/stage3_generated/document_audit.json").read_text(encoding="utf-8"))
    raw = ROOT / "data/scheme_collection/raw"
    assert len(records) == 10
    for record in records:
        path = raw / f"{record['sha256']}.{record['format']}"
        assert path.is_file()
        assert hashlib.sha256(path.read_bytes()).hexdigest() == record["sha256"]


def test_sch023_integrity_resolution_preserves_provenance_and_review_gate():
    expected = "86a818e575568659e95d9510fd77e92318110a485b049c6a7384a4a2585317a9"
    resolution_path = ROOT / "data/scheme_collection/quarantine/SCH023_source_integrity_resolution.json"
    resolution = json.loads(resolution_path.read_text(encoding="utf-8"))
    raw = ROOT / "data/scheme_collection/raw" / f"{expected}.html"
    quarantine = ROOT / resolution["quarantined_copy"]
    with __import__("zipfile").ZipFile(ROOT / "scheme_collection.zip") as archive:
        archived = archive.read(f"raw/{expected}.html")
    assert hashlib.sha256(archived).hexdigest() == expected
    assert raw.read_bytes() == archived
    assert hashlib.sha256(quarantine.read_bytes()).hexdigest() == resolution["original_mismatched_working_sha256"]
    assert resolution["original_mismatched_working_sha256"] == "3afe3cc57aca2905a2b2a5c80415663da883145c87efa03c787d2d27fb9f6fde"
    manifest = json.loads((ROOT / "data/scheme_collection/manifest.json").read_text(encoding="utf-8-sig"))
    source = next(row for row in manifest if row["scheme_id"] == "SCH023")
    assert source["sha256"] == expected
    assert source["requested_url"] == resolution["manifest_url"]
    assert source["status"] == "pending_review"
    audit = json.loads((ROOT / "data/stage3_generated/document_audit.json").read_text(encoding="utf-8"))
    audit_source = next(row for row in audit if row["scheme_id"] == "SCH023")
    assert audit_source["integrity"] == "reconciled"
    assert audit_source["status"] == "pending_review"
    assert audit_source["integrity_resolution_ref"].endswith("SCH023_source_integrity_resolution.json")
    assert resolution["policy_currency"] == "unverified"
    assert resolution["downstream_dependencies"] == {
        "clean_pages": 1, "held_pages": 1, "eligible_pages": 0, "chunks": 0,
        "facts": 0, "facts_v2_experimental": 0, "facts_v3_test": 0,
        "stage04_v2_questions": 0, "stage05_v4_claims": 0,
    }


def test_retrieval_preserves_scheme_hash_page_and_unknown_claim_abstains():
    chunks = json.loads((ROOT / "data/stage3_generated/chunks.json").read_text(encoding="utf-8"))
    retriever = LocalRetriever(chunks)
    examples = [
        ("Agriculture Infrastructure Fund credit guarantee eligible borrower loan up to 2 crore", "SCH039"),
        ("PM Vishwakarma minimum age registration 18 years", "SCH067"),
        ("PMAY Urban 2.0 interest subsidy maximum NPV 8.5 percent discount rate", "SCH072"),
    ]
    for question, scheme_id in examples:
        found = retriever.search(question, k=5)
        assert found and found[0]["scheme_id"] == scheme_id
        assert found[0]["sha256"] and found[0]["source_url"] and found[0]["page"] > 0
        assert found[0]["chunk_id"]

    claim = {"claim": "The Moon is made of blue cheese.", "citations": []}
    report = verify_claim(claim, retriever, LocalVerifier(), generation_evidence=[])
    assert report["label"] == "Insufficient evidence"
    assert report["retrieval_error"] is None
    assert all("chunk_id" in row and "sha256" in row and "page" in row for row in report["evidence"])
