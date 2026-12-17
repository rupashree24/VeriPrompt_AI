# VeriPrompt AI
Claim-level fact checking and comparative prompt engineering using RAG.

## Quick start (Python 3.11 or 3.12)
From the repository root:
```bash
python -m venv .venv
```
Windows PowerShell: `.venv\Scripts\Activate.ps1` (or use `.venv\Scripts\python.exe` directly). Linux/macOS: `source .venv/bin/activate`.
```bash
pip install -r requirements.txt
python main.py --demo
python -m pytest -q
streamlit run app.py
```
If PowerShell cannot find `streamlit`, launch it through the venv: `.venv\Scripts\python.exe -m streamlit run app.py`.

For Windows with the Python launcher, use `py -3.11 -m venv .venv`, then `./.venv/Scripts/python.exe -m pip install -r requirements.txt` and `./.venv/Scripts/python.exe -m streamlit run app.py`. Recreate `.venv` if it points to a Python installation that has been removed or is inaccessible.

The dashboard defaults to the bundled **Government scheme knowledge base** and provides nine pages: Overview, Ask & Verify, Prompt Comparison Lab, Evidence Explorer, Claim Verification, Dataset Manager, Knowledge Base Manager, Experiment History, and Settings & About. These pages reuse the Stage 1–7 data and modules. The current checkout has 100 scheme catalogue records, 441 indexed chunks, 60 Stage 4 question candidates, and 81 Stage 5 claim candidates. It does not contain 100 approved evaluation questions, 300 reviewed claims, or completed experiment results. The dashboard reports actual available counts and uses N/A when results do not exist. Bundled sources and labels remain candidates pending human review. Fast fact-check mode uses local claim splitting and three passages; Thorough mode uses Gemini claim extraction and five passages. Fast mode can miss compound claims. The AES fixture remains available by choosing **My document folder** and entering `tests/fixtures`; its fixed answer is only a UI smoke test.

## Gemini setup
Create `.env` in the repository root, beside `app.py`, by copying `.env.example`. Set `GEMINI_API_KEY=your_key_here` and optionally `GEMINI_MODEL=gemini-3.5-flash-lite`. Get a key from https://aistudio.google.com/apikey. In the dashboard, turn off **Offline mode** to enable generation and live NLI verification. Restart Streamlit after changing `.env`. Never paste the key into the dashboard or commit `.env`; it is gitignored. First live run downloads embedding and NLI models; CPU is supported but may be slow. API usage may incur charges. The Gemini client retries transient 429/5xx service responses once; persistent service unavailability still needs another try later.
```bash
python main.py --folder data/full_documents --question "What is the AES block size?"
streamlit run app.py
```
For Government schemes (Stage 3), the live app reuses the generated Stage 3 FAISS index. For another corpus, choose My document folder and enter its path. Review and approve source documents before treating answers as current policy.

## Corpus and datasets
The repository includes a government scheme collection and Stage 3 generated index, as well as the AES smoke-test fixture. Stage 4/5 records remain review candidates. The approved source manifest, held-out questions and disjoint few-shot set required for a formal benchmark are not currently present. Review downloaded documents and annotations before use. For research, create independently reviewed questions and labels, then separate development, calibration and held-out sets. RAGTruth is not bundled or automatically evaluated.

## Architecture and phases
| Phase | Implementation |
|---|---|
| Corpus | collect.py, data/ |
| Preprocessing | modules/preprocessing.py: page extraction, overlapping chunks and source IDs |
| Embeddings | modules/embeddings.py: MiniLM, normalized vectors, persisted FAISS index and metadata |
| Retrieval | modules/retriever.py: cosine similarity search |
| LLM | modules/llm.py: Gemini API, token accounting |
| Prompting | modules/prompts.py: zero-shot, few-shot, CoT-style, standard RAG, evidence-constrained RAG, two-pass self-verification RAG |
| Claim extraction | modules/claim_extractor.py: JSON atomic claims and citations |
| Verification | modules/claim_verifier.py: independent claim retrieval, DeBERTa NLI, conflict flags and citation validation |
| Metrics | modules/evaluation.py and main.py |
| Experiment | benchmark.py |
| Dashboard | app.py and modules/dashboard_data.py: nine integrated research pages, uploads/review gates, evidence, comparison, datasets and history |

## Evaluation
```bash
python benchmark.py --repeats 1 --folder data/approved_documents --source-manifest data/approved_source_manifest.json --questions data/held_out_questions.json --few-shot-examples data/reviewed_few_shot.json --output-dir results/stage06_pilot
```
The benchmark fails closed unless the exact source corpus, held-out questions, and disjoint few-shot examples have named human approval and traceable evidence. Those approved files do not currently exist; the command above is an example for a later approved run, not a command to run against candidate data. No Stage 06 experiment has been executed in the bundled repository. Exploratory dashboard comparisons should not be presented as formal experiments.

Faithfulness counts supported claims; contradiction, unsupported, insufficient-evidence and conflict rates are reported separately. The hallucination field is a contradiction proxy and does not classify insufficient evidence as false. Citation coverage counts claims with citations; valid coverage counts claims with at least one supporting citation from supplied generation context. Answer relevance is embedding cosine similarity (TF-IDF in demo); completeness is a proxy based on reference claims entailed by extracted claims. Zero extracted claims is an abstention proxy, not a definitive refusal classifier. Latency includes extraction and verification; tokens include generator and extractor API usage. Verifier evaluation reports accuracy, macro precision, recall, F1 and confusion matrix. Threshold 0.8 is a starting heuristic, not calibrated confidence. Pairwise NLI may miss multi-hop evidence. Use human evaluation to validate automatic scores. The same corpus and top-five retrieval configuration are used for all strategies, but only RAG strategies receive context during generation. Few-shot examples must be separated from held-out questions for formal experiments.

## Stages 04–07

See [STAGE1_3_AUDIT.md](STAGE1_3_AUDIT.md), [STAGE4_7_README.md](STAGE4_7_README.md), and [STAGE1_7_COMPLETION_REPORT.md](STAGE1_7_COMPLETION_REPORT.md) for current implementation status, source drift, candidate review packs, experiment readiness, offline tests and remaining human decisions. Candidate data and source recommendations are not human-approved ground truth.

## GitHub
Create an empty repository named VeriPrompt-AI on GitHub, then run:
```bash
git init
git add .
git commit -m "Initial VeriPrompt AI implementation"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/VeriPrompt-AI.git
git push -u origin main
```
## Limitations
Offline tests exercise local components only. Live Gemini, model downloads, FAISS and Streamlit browser execution require validation on your machine. The dashboard reads the bundled Stage 3 index, a local corpus directory, or documents added through Knowledge Base Manager. Stage 4/5 data remain review candidates and the Stage 6 benchmark stays gated until approved inputs exist. The system is an academic prototype, not a guarantee of factual truth. Do not submit fixture or candidate scores as experimental findings.
