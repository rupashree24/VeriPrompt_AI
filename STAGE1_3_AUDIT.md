# Stages 1–3 Audit

Audit performed offline on 2 December 2026. This report distinguishes structural checks from semantic validation and source approval. No `.env` content was accessed.

## Stage 1 — Scheme catalogue

- `dataset_builder/scheme_catalog.csv` contains **100 records with 100 unique scheme IDs**. Required identity/classification fields (ID, name, category, government level, jurisdiction, department candidate, discovery and source candidate URLs) are populated. No duplicate IDs were detected.
- The source and scheme status columns are uniformly `pending_scheme_level_review` and `not_checked`. All **100** effective dates, retrieval dates and evidence URLs are blank. There is no description column, so the catalogue does not contain evidence-backed scheme descriptions.
- The six schemes represented in the Stage 3 extraction map to catalogue records. Stage 04 and V4 claim datasets use SCH039, SCH067 and SCH072, and those IDs/names match the candidate catalogue and extracted scheme records.
- The PMAY catalogue URL is a candidate scheme landing URL, while the collected guideline is a PDF on `pmaymis.gov.in`; the extraction manifest links the PDF to SCH072 explicitly. Neither URL was live-verified. This is not enough evidence to replace the catalog URL or to claim an incorrect scheme assignment.
- No metadata was promoted or edited: 100/100 entries still need human scheme-level review. Unsupported descriptions, effective dates or approval decisions were not invented.

## Stage 2 — Collected source documents

- The source manifest and document audit each contain **10** documents and their scheme/hash pairs agree. The raw directory contains **10 non-empty files**, with no duplicate actual file hashes.
- Recomputed bytes now match the recorded SHA-256 for **10 of 10** documents. SCH023 manifest and filename expected hash is `86a818e575568659e95d9510fd77e92318110a485b049c6a7384a4a2585317a9`; the restored local raw file matches it. The prior working copy hashed to `3afe3cc57aca2905a2b2a5c80415663da883145c87efa03c787d2d27fb9f6fde` because Git `core.autocrlf=true` converted the LF-only tracked Git blob to CRLF on checkout. The exact original captured bytes were recovered from `scheme_collection.zip` and the mismatched checkout copy was preserved under `data/scheme_collection/quarantine/`. See `data/scheme_collection/quarantine/SCH023_source_integrity_resolution.json`. The audit status is `reconciled`, not a silent approval; SCH023 remains `pending_review` and policy currency remains unverified.
- The document-audit entries have no live URL checks. `pending_review` is recorded for every source. Some local files expose a document version/date (AIF Guidelines September 2024, PMAY-U 2.0 Guidelines September 2024, PM Vishwakarma Guidelines v3.0); several HTML pages have no publication or update date. Retrieval timestamps are not publication dates. Current policy status is unverified for all sources.
- Source URLs are preserved in the manifest and are associated with scheme IDs. Byte hashes establish local integrity only; they do not prove the live URL serves the same version or that the document is the currently controlling policy.

## Stage 3 — Knowledge base and retrieval

- The generated Stage 3 set reports **322 clean pages**, **127 eligible pages**, **441 chunks**, and **1,035 candidate facts** across six extracted schemes. The stored index configuration says 441 vectors at dimension 384. The generator's structural validation reports unique chunk IDs, matching index count and evidence-grounded extraction records.
- Chunks retain scheme ID/name, source URL, hash, page and chunk ID. They do not carry a stable source-document ID or source-approval record; the hash/source key is the current document identifier. The Stage 06 approved-source ingestion path can add source IDs and approval metadata from a reviewed manifest, but those inputs do not currently exist.
- Offline retrieval smoke checks using the local TF-IDF `LocalRetriever` returned a top-ranked chunk from the expected scheme for representative AIF, PM Vishwakarma and PMAY-U 2.0 questions (**3/3**). This is a lexical smoke check, not a semantic retrieval benchmark or a validation of all 1,035 extracted facts.
- An unrelated claim against the local corpus returns **Insufficient evidence** in the deterministic local verifier. This confirms the abstention path structurally, not the live NLI model's accuracy.
- The vector/index builder and chunk metadata were inspected; no live embedding model or API was invoked. No independent, human-labeled retrieval set exists, so semantic retrieval recall, precision and faithfulness were not measured.
- The earlier SCH023 mismatch was traced to Git line-ending conversion and reconciled against the byte-exact source capture in the repository archive. The dependent clean/held page retains the expected hash; SCH023 has no eligible pages, chunks, facts, Stage 04 questions or Stage 05 claims. It remains excluded from approved-source use because source approval and policy currency are unverified.

## Reproducible checks added

`tests/test_stage1_3_audit.py` checks catalogue ID/mapping integrity, verifies the reconciled SCH023 archive/raw/quarantine provenance and downstream dependency counts, exercises representative local retrieval across the three V4 schemes, and verifies the insufficient-evidence path and returned metadata.

## Human decisions / unresolved work

1. Have a human verify that the official publisher accepts the cited landing page and confirm current policy status. The captured bytes are hash-reconciled locally, but this is not a live source verification. Rebuild Stage 3 outputs only if a fresh extraction is needed; current SCH023 extraction is held and has no chunks/facts.
2. Review the 100 scheme identities/categories/source mappings and add source-backed descriptions and effective dates only after source-owner review.
3. Verify each source's official identity and current policy version; no live source check was performed.
4. Obtain independent query/evidence relevance judgments before reporting Stage 3 semantic retrieval metrics.
