# Stage 06 human-review templates (blank)

These files define required input fields only. They contain no example questions, answers, labels, approved sources, few-shot examples, or experiment results. Do not populate them from Stage 04 question candidates or Stage 05 V4 claims without independent human source and answer review.

## Files

- `approved_source_manifest_template.json`: enumerate exact local source files, hashes, URLs, scheme IDs, version/effective-date information, and named human approval.
- `evaluation_questions_template.json`: held-out questions with human-reviewed reference answers/claims and exact source passages.
- `few_shot_examples_template.json`: separately approved examples for prompt demonstrations. Keep question IDs, canonical/leakage groups, and answer content disjoint from all evaluation questions.
- `human_evaluation_template.csv`: blind human ratings for each question/strategy/repeat output; include answer and evidence so reviewers can judge without looking up hidden strategy identity.
- `experiment_manifest_template.json`: run configuration and artifact hashes to copy into each run directory.

## Required record fields

Use the empty arrays as insertion points; do not treat these templates as data.

- Each `documents[]` entry needs `file`, `sha256`, `scheme_id`, `source_document_id`, `source_url`, `page_or_page_range`, `policy_date`, `approval_status`, `approved_by`, and `approval_date`.
- Each `questions[]` and `examples[]` record needs `id`, `question`, `reference_answer`, `reference_claims` (atomic strings), `evidence` (exact passage plus document ID, URL, hash, and page), `review_status`, `reviewer`, `review_date`, and `leakage_group_id`. Evaluation questions also need `answerable` and `split: held_out`.
- Question and example records must cite the approved manifest's document IDs and match the exact source hash and page. Few-shot answers must be human-reviewed against their own evidence.
- The benchmark currently expects these JSON records and rejects template markers. It does not establish approval itself.

## Gate rules

1. A source is eligible only after its exact SHA-256, applicability/version, reviewer, approval decision, and effective-date status have been reviewed. A `candidate_accept`, `hold`, retrieval timestamp, or V4 audit recommendation is not human approval.
2. Every evaluation question and few-shot example needs its own human-review decision and evidence-grounded answer. Empty templates are intentionally invalid benchmark inputs.
3. Evaluation rows must use a held-out split. Demonstrations and prompt-development questions must be disjoint by ID, normalized question, and `leakage_group_id`.
4. Do not use V4 claims or Stage 04 questions as labels or references unless independently reviewed and approved for this experiment.
5. Do not run the live benchmark until all gates pass and API/model cost is separately reviewed.

The template schemas support offline preparation only. They do not certify any source or label.
