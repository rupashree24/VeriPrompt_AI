# Stage 04 V2 Question Review (Human Review Pending)

## Scope and status

This review covers all 60 questions in the preserved Stage 04 V2 candidate file. The input JSON was not modified. Each candidate's exact evidence passage was matched to its stored scheme/hash/page record in the local Stage 3 extracted pages. Reference answers match their stored evidence strings. These structural checks do not establish source approval, answer completeness, policy currency, or human ground truth.

No question, source, or reference answer is human-approved. `human_answer_label`, reviewer and review-date columns in the CSV remain blank. Candidate answer texts are reproduced without promoting them to ground truth.

## Aggregate checks

- Candidate questions: **60**; unique IDs: **60**; exact normalized duplicate questions: **0**.
- Evidence matches source/hash/page: **60/60**; reference answer equals evidence: **60/60**.
- Existing language screen passed: **60/60**; answer-leakage flags: **0**.
- Near-duplicate screening uses SequenceMatcher ≥0.80. High-similarity pairs are reported per row; opposite loan-status questions remain distinct propositions and must not be deduplicated.
- Scheme counts: SCH039: 23; SCH067: 21; SCH072: 16
- Topic counts: administration: 2; age: 1; application_procedure: 12; benefits: 17; effective_date: 1; eligibility: 10; exclusions: 7; geography: 3; historical_policy_event: 1; income: 3; policy_announcement: 1; required_documents: 2

The distribution is candidate coverage, not a balanced or representative sample. The groups contain 23 AIF, 21 PM Vishwakarma and 16 PMAY-U 2.0 questions. Some topic types occur only in one scheme; this reflects available candidate evidence and does not establish full scheme/topic coverage.

## Review observations

All questions are grammatically well-formed interrogatives in the existing screen and none contains the source answer value according to the existing leakage screen. Most are concise and independently answerable from the quoted passage, subject to complete-context qualifications below. A high lexical similarity score is not itself a duplicate: for example, the PM Vishwakarma outstanding-loan and fully-repaid-loan questions ask opposite eligibility cases.

### Items requiring revision or close human review

- **S04-CAND-003** (SCH067, benefits): Guidelines use Skill Assessment terminology and specify e-RUPI/e-vouchers usable at designated centres; FAQ wording differs.
- **S04-CAND-004** (SCH067, benefits): FAQ and Guidelines name different payment rails (Aadhaar Enabled Payment System vs APBS); keep channel detail pending clarification.
- **S04-CAND-008** (SCH067, benefits): Reference passage omits first-tranche availing and repayment, standard-account condition, digital OR Advanced Training, and the six-month interval in the Guidelines.
- **S04-CAND-011** (SCH067, eligibility): FAQ gives an 18-year age floor for unmarried children; the Guidelines family definition omits it. Hold answer wording pending clarification.
- **S04-CAND-013** (SCH067, required_documents): Include the no-ration-card substitute (Aadhaar details of family members) and do not imply the listed documents are exhaustive.
- **S04-CAND-015** (SCH072, benefits): Rental, purchase and construction are program-level options across different verticals; avoid implying each vertical offers every mode.
- **S04-CAND-016** (SCH072, eligibility): No-pucca-house/category rule is not the complete eligibility test; retain the 20-year prior-allotment exclusion and relevant family definition.
- **S04-CAND-019** (SCH072, income): At exactly ₹3 lakh, literal EWS and LIG wording overlaps; do not resolve the boundary by assumption.
- **S04-CAND-020** (SCH072, income): At exactly ₹6 lakh, literal LIG and MIG wording overlaps; do not resolve the boundary by assumption.
- **S04-CAND-022** (SCH072, benefits): Reference answer should include the 120 sqm carpet-area limit and distinguish combined qualifying limits from guaranteed eligibility.
- **S04-CAND-023** (SCH072, benefits): Five yearly instalments are credited through the PLI against loan principal under §10.2; include that mechanism if asking how paid.
- **S04-CAND-027** (SCH072, exclusions): Balance-transfer exclusion applies even when subsidy was not claimed from the first PLI; the word “again” can mislead.
- **S04-CAND-035** (SCH039, application_procedure): FAQ Q29 scopes the bank-change rejection/fresh-application process to after loan sanction; put that scope in the question.
- **S04-CAND-038** (SCH039, application_procedure): PMU remark/resubmission advice is specifically for an application marked pending information.
- **S04-CAND-045** (SCH039, eligibility): Include the 29 August 2024 sanction cutoff and exclude standalone secondary-processing units.
- **S04-CAND-046** (SCH039, geography): The 25-project rule is not universal; private-sector scope, exempt entities and same-location ₹2 crore aggregate cap need coverage.
- **S04-CAND-055** (SCH039, eligibility): FAQ exception list is narrower than Guidelines §8; confirm whether it is exhaustive before using as a complete list.
- **S04-CAND-065** (SCH039, eligibility): Guidelines list scheduled commercial and scheduled cooperative banks; preserve “scheduled.”
- **S04-CAND-075** (SCH067, exclusions): FAQ PMEGP exclusion conflicts with the Guidelines' five-year sanction-date rule; keep reference answer pending source-owner clarification.
- **S04-CAND-087** (SCH067, eligibility): Trade-list membership is one eligibility condition, not sufficient by itself; the Guidelines say the list may be updated.
- **S04-CAND-090** (SCH067, benefits): Guarantee is graded and portfolio-based with tranche-specific limits; avoid implying full individual-loan coverage.
- **S04-CAND-092** (SCH067, application_procedure): FAQ-listed CSC/MSME-DFO/DIC help channels have not been live-verified.
- **S04-CAND-094** (SCH067, application_procedure): Ladakh Aadhaar address-update instruction is FAQ-only and may be operationally time-sensitive; current procedure unverified.
- **S04-V2-015-GEO** (SCH072, geography): PMAY-U 2.0 concerns urban areas; the question should not imply rural coverage.

### Cross-document and version questions

- **PM Vishwakarma:** FAQ and Guidelines differ on payment rail terminology, PMEGP exclusion timing, family definition/child age, Skill Verification versus Skill Assessment, second-tranche prerequisites, and current help procedures. Preserve unresolved issues; do not rewrite answers to silently choose a source.
- **AIF:** bank-change scope, PMU pending-information condition, 29 August 2024 secondary-processing cutoff, project/location limits, institution qualifiers, and wider project-count exceptions affect several questions.
- **PMAY-U 2.0:** the September 2024 PDF is locally hash-consistent, but no later amendment was checked. Income thresholds overlap literally at ₹3 lakh and ₹6 lakh; the ISS eligibility bundle includes a 120 sqm carpet limit and associated amount/date/exclusion conditions.
- Source approvals remain Pending across schemes. Current policy status cannot be established from the local files alone.

## Recommendation

Use the CSV as a review queue, not as a test set. Human reviewers should validate each source version and question-answer pair, add full relevant conditions, resolve source-owner questions, and assign an answerability label. No held-out evaluation set or approved reference answers currently exists.

## Complete row-by-row review

The accompanying CSV contains all 60 individual rows, source traceability, leakage and similarity screens, recommendation, issue note, and blank human-review fields.
