# VeriPrompt AI
Claim-level fact checking and comparative prompt engineering using RAG.

## Quick start (Python 3.11)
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
Offline fixture mode needs no API key or model downloads. It uses TF-IDF, exact matching and a curated AES contradiction rule. Its fixed answer is intentionally erroneous and independent of the question; do not use it for scientific prompt comparisons. For a smaller offline install: `pip install streamlit pandas scikit-learn pytest`.

## Live mode
Copy `.env.example` to `.env` and set your Gemini API key and available model ID. Obtain a key from https://aistudio.google.com/apikey. Never commit `.env`. First live run downloads embedding and NLI models; CPU is supported but may be slow. API usage may incur charges.
```bash
python main.py --folder data/full_documents --question "What is the AES block size?"
streamlit run app.py
```
Uncheck Offline fixture mode in the dashboard. Select a strategy or enter your own answer for verification.

## Corpus and datasets
The repository currently includes only `tests/fixtures/fixture.txt`, a two-sentence AES smoke-test corpus. It is not a complete standard or a research corpus. The previously documented `data/documents`, `data/questions.json`, and `data/ground_truth.json` starter files are not present in this checkout. Demo mode defaults to the local fixture; the dashboard reports when research evaluation files are missing. Download public full standards with `python collect.py`, then use `--folder data/full_documents` or set the dashboard corpus directory. Review downloaded documents and revise annotations to match the chosen corpus. For research, create independently reviewed questions and labels, then separate development, calibration and held-out sets. RAGTruth is not bundled or automatically evaluated.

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
| Dashboard | app.py: corpus, fact checker, comparison and analytics |

## Evaluation
```bash
python benchmark.py --repeats 1 --folder data/approved_documents --source-manifest data/approved_source_manifest.json --questions data/held_out_questions.json --few-shot-examples data/reviewed_few_shot.json --output-dir results/stage06_pilot
```
The benchmark fails closed unless the exact source corpus, held-out questions, and disjoint few-shot examples have named human approval and traceable evidence. Those approved files do not currently exist; the command above is an example for a later approved run, not a command to run against candidate data. No Stage 06 experiment has been executed. The dashboard fixture comparison is only a UI smoke test and must not be reported as an experiment.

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
Offline tests exercise the local fixture only. Live Gemini, model downloads, FAISS and Streamlit browser execution require validation on your machine. The dashboard reads a local corpus directory rather than providing file upload. The system is an academic prototype, not a guarantee of factual truth. Do not submit fixture scores as experimental findings.
