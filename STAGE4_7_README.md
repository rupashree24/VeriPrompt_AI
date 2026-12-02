# Stages 04â€“07: current status

This repository contains review candidates and offline experiment infrastructure. No candidate review field has been promoted to a human-approved answer, claim, source or experiment result.

## Stage 04 â€” Question candidates

Stage 04 V2 has 60 questions across SCH039 (23), SCH067 (21) and SCH072 (16). The read-only review utility is `research_datasets/review_stage04_v2.py`. It writes its row-by-row review to `data/stage4_5_candidates_v2/review/`. All 60 exact evidence passages and candidate answers match the stored local source page; the existing language screen passes all 60 and its answer-leakage screen flags none. Exact normalized question duplicates: zero. Similarity screening reports a high-similarity opposite-status PM Vishwakarma pair (outstanding versus repaid loan), which must remain distinct. These are structural and editorial recommendations, not human-approved ground truth. The human review fields remain blank.

The review notes identify missing or disputed context including AIF project/location caps, bank-change scope and secondary-processing date; PMAY eligibility bundle, income boundaries and subsidy release; and PM Vishwakarma family, prior-loan, tranche and service-channel qualifications.

## Stage 05 â€” V4 claims

V4 contains 81 candidates: AIF 27, PM Vishwakarma 32 and PMAY-U 2.0 22. Scheme-specific claim reviews are in `data/stage4_5_candidates_v4/source_review/`. The consolidated review utility is `research_datasets/consolidate_stage05_v4_review.py`; outputs are a recommendation ledger and a separate blank human-review template in that directory.

Current recommended labels are 66 Supported and 15 Insufficient Evidence; no Unsupported or Contradicted recommendations were manufactured. All 81 records remain candidate labels, all human review fields are blank, and all source approval status fields remain Pending. The recommendations do not establish ground truth. See `stage05_consolidated_claim_review_v4.md` for source-level recommendations and unresolved issues.

## Stage 06 â€” Prompt experiments

The six prompt strategies and a readiness-gated runner are implemented. The runner requires a named human-approved source manifest, a held-out human-reviewed question/answer/evidence set, approved few-shot development examples, and no overlap by ID, normalized question, near-duplicate text or leakage group. It validates file hashes and exact evidence passage/page matches before constructing `Engine` or making generation calls.

No approved source manifest, held-out questions, reference answers, or few-shot set exists in the repository. Therefore no live or simulated comparison result is reported. The offline fixture comparison is not a research experiment. Repetitions are seeded and strategy order is randomized per question/repeat; self-verification intentionally costs a second generation pass. Citation metrics are not comparable to non-RAG strategies without generation context, and prompt packages also differ in evidence/context budget.

## Stage 07 â€” Claim verification

The engine returns claim-level Supported, Contradicted, Insufficient evidence, and Conflicting evidence outcomes, citation validity, retrieved and generation-supplied evidence, source/page metadata, retrieval/extraction errors, and summary counts. Neutral or below-threshold NLI results now remain Insufficient evidence rather than being collapsed to Unsupported. Classification metrics preserve all five review classes (including Unsupported and Conflicting evidence) and report per-class values when labels are supplied.

No human-labeled calibration or held-out claim set exists. No accuracy, precision, recall, F1, confusion matrix, false-positive or false-negative rate is claimed. The local fixture verifier is a deterministic smoke-test baseline, not a calibrated model.

## Offline checks

Run from the repository root with the existing virtual environment:

```powershell
.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider
```

`pytest.ini` limits discovery to `tests/` and excludes temporary directories, including inaccessible scratch directories observed at repository root. Tests use fake/local components only. They do not invoke Gemini, download models or validate live policy currency. A Stage 1â€“3 structural/source audit is in `STAGE1_3_AUDIT.md`; the consolidated final state and test results are in `STAGE1_7_COMPLETION_REPORT.md`.

