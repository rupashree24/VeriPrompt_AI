# Stage 05 V4 Consolidated Claim Review

## Status and method

This report consolidates the AIF and PMAY claim reviews and the existing PM Vishwakarma claim-by-claim source audit for all 81 V4 claims. The candidate dataset, V4 human-review CSV and prior V2/V3 files are inputs only. Recommendations are not human labels or approvals. Each row in the companion CSV retains the original claim/evidence/source metadata, carries a recommended label and correction note, and leaves the human decision/reviewer fields blank.

AIF recommendations come from `aif_final_claim_review.md` and `aif_final_claim_decisions.csv`; PMAY recommendations come from the analogous PMAY final review; PM Vishwakarma claim scope/evidence comes from `pm_vishwakarma_existing_audit.md` and `pm_vishwakarma_claim_audit.csv`, checked against the actual V4 wording and its supplemental evidence for the eight V4 rewrites. The PM Vishwakarma labels below are recommendations, not source-owner determinations. All source approval statuses remain Pending.

## Consolidated recommendation counts

- Total V4 candidates: **81**.
- Scheme counts: AIF 27; PM Vishwakarma 32; PMAY-U 2.0 22.
- Recommended labels: **Insufficient Evidence: 15; Supported: 66.**
- Unsupported: **0**; Contradicted: **0**. No negative label was invented to balance the classes. No candidate has a verified human label.
- Source approval recommendation status in each claim row: **Pending**.

Current data has no human-verified examples for any class. Because no Unsupported or Contradicted claim is established by the local reviews, Stage 05 is not a balanced labeled evaluation set. To build those classes, reviewers must inspect the complete approved current source corpus and document either a material absence of support or an explicit conflicting passage. Additional human work is necessary before ground-truth evaluation.

## Source-level recommendations

| Source | Dependent V4 claims | Human recommendation | Reason |
|---|---:|---|---|
| AIF Scheme Overview | 2 | Approve with limitations (recommendation only; approval remains Pending) | High-level source; historical APMC extension and broad guarantee ceiling supported; current policy status unverified. |
| AIF FAQs | 15 | Hold (recommendation only; approval remains Pending) | Project limits, operational routes and eligibility qualifiers require reconciliation with Guidelines. |
| AIF Scheme Guidelines (September 2024) | 10 | Hold (recommendation only; approval remains Pending) | Project/location scope and post-FY2025-26 disbursement status unresolved. |
| PM Vishwakarma FAQ | 32 | Hold (recommendation only; approval remains Pending) | Source audit identifies unresolved policy wording conflicts and undated operational guidance. |
| PM Vishwakarma Guidelines v3.0 | 32 | Approve with limitations (recommendation only; approval remains Pending) | Local file integrity and detailed terms are stronger; current edition is unverified. |
| PMAY-U 2.0 Scheme Guidelines (September 2024) | 22 | Pending (recommendation only; approval remains Pending) | Hash-consistent local source; later amendments and current status were not established. |

## Material issues preserved

- **AIF:** same-location aggregate cap versus different-location project cap; private-sector project-count scope and exception list; bank-change routes and 75-day trigger; secondary-processing sanction cutoff; guarantee route/fee terms; scheduled participating-bank qualifiers; and the FY2025–26 disbursement schedule remain matters for official/human confirmation.
- **PM Vishwakarma:** FAQ/Guidelines differ on payment-rail naming, PMEGP exclusion duration, family/child age definition and selected operational procedures. The V4 rewrites add Guidelines-supported first-tranche repayment and six-month requirements for second tranche, the informal-sector alternative, the fully repaid-loan exception, and necessary-condition scope for trade eligibility. The five existing human-verification holds remain unresolved; v3.0 currentness is unverified.
- **PMAY-U 2.0:** income-band boundaries at ₹3 lakh and ₹6 lakh; full ISS combined limits (including carpet area); balance-transfer condition; 01.09.2024 sanction AND disbursal rule; and September 2024 currentness remain unresolved.
- **Provenance:** source hashes establish local byte integrity only. A separate Stage 1–3 audit identifies a stale/mismatched SCH023 document-audit hash; this does not affect the three V4 schemes but must be resolved before relying on that source elsewhere.

## Review procedure

Use `stage05_final_human_review_template_v4.csv` for actual reviewer decisions. For each claim, confirm current source version and complete context, decide the human label using the chosen evidence corpus, record source approval independently, and fill reviewer/date/notes only when a real person completes review. Do not copy recommendation fields into human decision fields without review.

The consolidated decisions CSV is a recommendation ledger, not the human-review form. The original V4 CSV remains the baseline template and was not changed.
