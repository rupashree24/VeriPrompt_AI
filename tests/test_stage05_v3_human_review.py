from __future__ import annotations

import csv
import json
import unittest
from pathlib import Path

from research_datasets.create_stage05_v3_human_review import (
    CSV_FIELDS,
    HUMAN_FIELDS,
    SOURCE_FIELDS,
    V3_CSV,
    V3_JSON,
    create_review_csv,
)


class TestStage05V3HumanReviewCsv(unittest.TestCase):
    def test_csv_has_81_rows_complete_source_fields_and_blank_review_fields(self):
        result = create_review_csv()
        claims = json.loads(V3_JSON.read_text(encoding="utf-8"))
        with V3_CSV.open("r", encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))

        self.assertEqual(result["row_count"], 81)
        self.assertEqual(len(rows), 81)
        self.assertEqual(list(rows[0].keys()), CSV_FIELDS)
        self.assertTrue(result["headers_valid"])
        self.assertEqual(result["missing_claim_id_rows"], [])
        self.assertEqual(result["duplicate_claim_ids"], [])
        self.assertEqual(result["nonblank_human_review_fields"], [])
        self.assertTrue(all(not row[field].strip() for row in rows for field in HUMAN_FIELDS))
        self.assertEqual([row["claim_id"] for row in rows], [claim["claim_id"] for claim in claims])

        by_id = {claim["claim_id"]: claim for claim in claims}
        for row in rows:
            claim = by_id[row["claim_id"]]
            for field in SOURCE_FIELDS:
                self.assertEqual(row[field], str(claim.get(field, "")))

