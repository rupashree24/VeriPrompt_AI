# Stage 3 executable pipeline
Extract this ZIP into the existing project root. Keep data/scheme_collection/raw and manifest.json from your pilot. The included review.csv is the preliminary review, not final approval. Output goes to data/stage3_generated, leaving previous Stage 3 untouched.

Recommended Python 3.11 or 3.12 if Python 3.14 lacks compatible ML wheels. Install with python -m pip install -r requirements-stage3.txt.

1. python run_stage3.py --demo --skip-index (offline extraction and integrity validation)
2. python run_stage3.py --demo (downloads embedding model on first use and builds FAISS)
3. python run_stage3.py --demo --llm (optional Gemini extraction; requires existing modules/llm.py and GEMINI_API_KEY in .env; may make many API calls)
4. Review stage3_pipeline/review.csv. Only mark approved after checking actual source, scope and policy currency; provide effective_date, human reviewer and notes. For historical evidence use historical_approved and --historical. Historical and current records are mixed only when explicitly requested; use version-specific queries. Replace obsolete sources via Stage 2, then add matching new hash/URL review entries. Do not edit original PDFs or hashes. For corrupt pages obtain a clean official PDF or manually verify a transcription against original; this code quarantines corrupt pages, not automatic OCR.
5. `python run_stage3.py` (strict mode; refuses to build index if no approved pages). The Knowledge Base Manager can rebuild with the configured chunk size, overlap and embedding model; the CLI options are `--chunk-size`, `--chunk-overlap` and `--embedding-model`. Demo index is not research-approved. Rebuild after changes. A failed run can leave old index files; use only outputs from successful runs.

Search: python -c "from stage3_pipeline.build_index import search; print([(r['source_url'],r['page'],r['score']) for r in search('PM Vishwakarma minimum age')])"

Independent retrieval evaluation: call validate_kb.evaluate_retrieval with a list of objects {question: string, evidence: [{sha256: string, page: integer}]}. HTML page 1 is a synthetic locator. Hit rate and recall are page-level, not answer correctness. No benchmark questions included yet.

Offline extraction is keyword-based candidate generation; exact quote matching does not prove semantic relevance or correctness. Review facts before ground-truth use. Empty fields mean no extracted evidence. No automatic policy currency verification. The Streamlit app now has a Government schemes source option and uses these chunks/index directly; offline app mode uses TF-IDF over the same chunks, while live mode loads the FAISS index. The bundled index remains a candidate/demo index until the review ledger is completed and strict Stage 3 is rerun.
