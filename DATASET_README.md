# Stage 2 — Government scheme collection
Copy dataset_builder and requirements-collection.txt into the existing repository root. Python 3.11 recommended.

```
pip install -r requirements-collection.txt
python dataset_builder/run_pipeline.py --limit 5
```
Inspect data/scheme_collection/manifest.json, raw/, text/, discovered_links.json and review_queue.csv. The catalogue is a candidate list, not verified policy evidence. Generic portals may yield navigation or login pages. JavaScript-only pages and scanned PDFs require manual handling. Non-government domains are deliberately blocked even if legitimate; obtain a government-hosted alternative. No login, CAPTCHA bypass or recursive crawling is attempted.

Add scheme-specific PDF/FAQ URLs to dataset_builder/source_overrides.csv (scheme_id,url; multiple rows per scheme allowed). These replace the catalogue URL for that scheme. Review discovered links manually before adding. Run without --limit for all 100 schemes. Each run replaces manifest and review queue; preserve previous review files separately. Raw files are deduplicated by SHA-256. Exact duplicates only; near duplicates need manual review. Retrieval time is not policy effective date.

Copy review_queue.csv to reviewed.csv. Inspect the actual document and confirm scheme identity, authority, applicability, effective date and version. Set decision to approved only for suitable evidence; enter reviewer and notes, and effective_date if known. Reject generic or obsolete material. Check reuse terms before redistribution.

```
python dataset_builder/run_pipeline.py --export-reviewed reviewed.csv
```
Approved documents are flat PDF/TXT files compatible with the existing preprocessing module. Export into a fresh approved_documents directory (remove or archive previous exports first). approved_metadata.json maps hashes to URLs and schemes. Once reviewed, archive the old cybersecurity corpus and copy approved files into data/documents; rebuild the vector index. Existing preprocessing does not yet propagate source metadata, so add that integration before formal experiments. Do not use the old cybersecurity questions or few-shot examples for government-scheme evaluation.

No live downloads or source approvals are included in this package. Stage 3 will require running collection and reviewing the results. The target is 100–150 relevant documents, not 100 portal homepages.
