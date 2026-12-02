from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
V3_JSON = ROOT / "data" / "stage4_5_candidates_v3" / "stage05_claim_candidates_v3.json"
V3_CSV = ROOT / "data" / "stage4_5_candidates_v3" / "stage05_human_review_v3.csv"

SOURCE_FIELDS = [
    "claim_id",
    "baseline_claim_id",
    "scheme_id",
    "claim",
    "evidence",
    "source_url",
    "document_hash",
    "page_number",
    "policy_date",
]
HUMAN_FIELDS = ["human_label", "source_approved", "reviewer", "review_date", "review_notes"]
CSV_FIELDS = SOURCE_FIELDS + HUMAN_FIELDS


def create_review_csv() -> dict[str, Any]:
    claims = json.loads(V3_JSON.read_text(encoding="utf-8"))
    rows = []
    for claim in claims:
        row = {field: claim.get(field, "") for field in SOURCE_FIELDS}
        row.update({field: "" for field in HUMAN_FIELDS})
        rows.append(row)
    V3_CSV.parent.mkdir(parents=True, exist_ok=True)
    with V3_CSV.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=CSV_FIELDS, extrasaction="raise")
        writer.writeheader()
        writer.writerows(rows)
    return validate_review_csv()


def validate_review_csv(path: Path = V3_CSV) -> dict[str, Any]:
    with path.open("r", encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    ids = [row.get("claim_id", "") for row in rows]
    missing_ids = [index + 2 for index, value in enumerate(ids) if not value.strip()]
    duplicate_ids = sorted({value for value in ids if value and ids.count(value) > 1})
    nonblank_human_fields = [
        {"claim_id": row.get("claim_id", ""), "fields": [field for field in HUMAN_FIELDS if row.get(field, "").strip()]}
        for row in rows
        if any(row.get(field, "").strip() for field in HUMAN_FIELDS)
    ]
    result = {
        "row_count": len(rows),
        "expected_row_count": 81,
        "missing_claim_id_rows": missing_ids,
        "duplicate_claim_ids": duplicate_ids,
        "nonblank_human_review_fields": nonblank_human_fields,
        "headers_valid": list(rows[0].keys()) == CSV_FIELDS if rows else False,
    }
    if result["row_count"] != result["expected_row_count"]:
        raise ValueError(f"Expected 81 CSV rows, found {result['row_count']}")
    if missing_ids or duplicate_ids:
        raise ValueError(f"CSV claim IDs invalid: missing rows={missing_ids}, duplicates={duplicate_ids}")
    if nonblank_human_fields:
        raise ValueError("Human-review fields must all be blank initially")
    if not result["headers_valid"]:
        raise ValueError("CSV header does not match the required field list")
    return result


if __name__ == "__main__":
    print(json.dumps(create_review_csv(), indent=2))
