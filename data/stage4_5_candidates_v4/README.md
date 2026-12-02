# Stage 05 V4 candidate dataset

This directory contains a V4 revision of the complete Stage 05 candidate set. It is not a ground-truth dataset. No Gemini/API calls were made.

## Files

- `stage05_claim_candidates_v4.json`: 81 candidate claims with all V3 fields, stable IDs, V4 change metadata, and supplemental source excerpts for the eight audit-directed rewrites.
- `stage05_human_review_v4.csv`: all claims/provenance and blank human decision columns.
- `stage05_v3_vs_v4_comparison.md`: changes, counts, verification holds, and comparison results.
- `stage05_v4_validation_report.json`: machine-readable checks and preserved V2/V3 hash manifests.

## Review state

All candidate labels and review statuses are inherited from V3. Five claims are flagged with `human_verification_required=true`; no labels or sources are promoted. CSV human fields (`human_label`, `source_approved`, `reviewer`, `review_date`, `review_notes`) are blank.

Eight PM Vishwakarma claims were rewritten per the V3 source audit. Original primary evidence, URL, hash, scheme, and page remain present; new supporting excerpts are separately traceable. Nineteen audit-sound PM Vishwakarma claims retain their wording. AIF and PMAY-U claims remain unchanged.

Automated validation: PASS; 81 claims across 3 schemes.

## Rebuild

Run `python research_datasets/build_stage05_v4.py` from the repository root. The builder reads V2/V3 and source-page artifacts and writes only this V4 directory.
