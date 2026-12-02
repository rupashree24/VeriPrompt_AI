# Stage 05 V4 source review pack

This pack is a human review aid for the five unique `(scheme_id, source_url, document_hash)` combinations referenced by all 81 records in `stage05_claim_candidates_v4.json`. It does not approve sources, verify current policy status, or change V4 claim statuses.

## Pack files

- `source_checklist.csv` — one row per unique referenced source, with the requested metadata and blank human review decision fields.
- `claim_source_map.csv` — source-to-scheme grouping and exact dependent V4 claim IDs.
- `local_hash_verification.csv` — V4 recorded hash, `document_audit.json` hash, and recomputed SHA-256 of the corresponding raw file.
- `pm_vishwakarma_existing_audit.md` — verbatim copy of the existing V3 PM Vishwakarma source audit, including its unresolved issues.

## Source inventory

| Scheme | Document | Dependent V4 claims | Version/publication information available locally |
|---|---|---:|---|
| SCH039 — Agriculture Infrastructure Fund | Scheme Guidelines for Central Sector Scheme of Financing Facility | 10 | Revised scheme guidelines, September 2024, as stated on the PDF cover |
| SCH039 — Agriculture Infrastructure Fund | FAQs webpage | 15 | No publication/version date identified in the local HTML or document audit |
| SCH039 — Agriculture Infrastructure Fund | Scheme Overview webpage | 2 | No publication/version date identified in the local HTML or document audit |
| SCH067 — PM Vishwakarma | Frequently Asked Questions webpage | 32 | No publication/version date identified in the local HTML or document audit |
| SCH072 — PMAY-U 2.0 | Scheme Guidelines, Housing for All Mission | 22 | September 2024, as stated on the PDF cover |
| **Total** | **5 unique referenced documents** | **81** | |

The PM Vishwakarma Guidelines PDF discussed in the attached existing audit is a comparison source used by that earlier audit. No V4 claim references that PDF's URL/hash, so it is not counted as a sixth V4 source and has no checklist row.

## Hash verification

For each source, the local raw file was selected by the full SHA-256 hash used as its filename. The recomputed local hash matches both the V4 `document_hash` and the corresponding `document_audit.json` `sha256` value for **5 of 5** referenced sources. The audit records are still `pending_review`; a byte-level hash match establishes local file integrity against those records, not official authenticity or current-version status.

Retrieval dates in the checklist are the calendar dates from `document_audit.json` `retrieved_at` timestamps (2026-11-30). They are not publication dates. PDF dates and titles are transcribed from local covers; webpage titles/publishers are identified from the saved HTML title/banner. Missing dates are left blank instead of inferred. The official URL field is copied from the matching claim and audit metadata; `official_source_verified` remains blank for a human to check.

## How to review each source

1. Open the exact local file listed in `local_hash_verification.csv` and independently verify its SHA-256. Confirm the file corresponds to the listed URL and publisher using an authoritative government channel. Record the result in `official_source_verified` and explain how you checked it in `review_notes`.
2. Check whether a newer or superseding notice, guideline, FAQ, amendment, or corrigendum exists. Record the date/version and evidence used in `current_version_verified` and `review_notes`. A retrieval date or file creation timestamp is not a policy date.
3. Read the entire source, then inspect the dependent claims in `claim_source_map.csv` against their stored evidence passages and page numbers in the V4 dataset. Note scope, exceptions, effective dates, and conflicts in `review_notes`; do not resolve ambiguity by assumption.
4. Complete `content_reviewed`, reviewer, review date, and review decision only after review. Keep a decision at the source level separate from claim-level human labels and from any earlier candidate audit.
5. For PM Vishwakarma, read `pm_vishwakarma_existing_audit.md` before deciding. Preserve and explicitly resolve or retain its FAQ-versus-Guidelines conflicts. Its earlier claim assessments are context only; they do not approve a source or update V4.

All review decision/status columns are intentionally blank. The PM Vishwakarma row's `review_notes` contains only the documented existing audit findings, with a reference to the complete copied audit; it is not a new review decision. The other rows' review fields, including notes, are blank.
