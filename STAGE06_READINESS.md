# Stage 06 prompt experiment readiness audit

## Status

No valid Stage 06 experiment can run yet. The repository does not contain an approved corpus manifest, human-approved evaluation question set, human-reviewed evidence-grounded answers, or approved few-shot examples. The Stage 06 human-rating CSV is header-only. The V4 Stage 05 claims and Stage 04 questions are candidate records, not verified reference data, and must not be used as ground truth. The available source review records contain no human approval. Consequently there is also no approved held-out test set.

Blank, explicitly non-approved review templates are in `research_datasets/stage06_templates/`. They provide the required source manifest, held-out questions, few-shot examples, experiment manifest, and human-rating structure. Their empty state is intentional.

## Six implemented strategies

All six are declared in `modules/prompts.py` and passed through `Engine.run`:

1. **Zero-shot** asks for a concise answer from model knowledge, with uncertainty when unsure. It receives no retrieved evidence in its generation prompt.
2. **Few-shot** adds demonstrations as answer-format guidance and instructs the model not to copy their content. It receives no retrieved evidence. Only this strategy uses demonstrations.
3. **CoT-style** requests internal fact/consistency checking, forbids disclosure of private chain-of-thought, and asks for a short checkable justification. It receives no retrieved evidence.
4. **Standard RAG** receives top-5 retrieved chunks and is asked to use relevant evidence, cite supported claims, and disclose incomplete or conflicting evidence.
5. **Evidence-constrained RAG** receives the same top-5 chunks, is told to use only that evidence for factual claims and cite every factual sentence, and to abstain for insufficient/conflicting evidence.
6. **Self-verification RAG** receives the same evidence and first drafts under evidence constraints, then makes a second generation call to check claims against that evidence and correct the answer. It costs two generation calls per run, unlike the other strategies.

These are six strategy packages, not a clean prompt-wording ablation: evidence availability differs between the first three and last three, few-shot alone has demonstrations, and self-verification gets a second model pass. The demo UI uses canned fixture outputs and must not be presented as a performance comparison.

## Fairness audit

| Dimension | Current behavior | Assessment |
|---|---|---|
| Questions | One supplied list passed to each strategy | Same questions in principle; previous runner did not validate the dataset schema or its human-review state |
| Corpus and retrieval | One Engine/retriever, default top-k 5; retrieval is done for every strategy but generation evidence is supplied only to RAG | Same retrieval source in principle; no approved experiment corpus exists. A manifest-backed loader now preserves source/document/hash/page metadata; without a manifest metadata is unavailable. |
| Generator | Same configured Gemini model and temperature 0 within one Engine | Same if configuration is unchanged; prior manifest recorded only a generic environment setting, not resolved model ID |
| Generation calls | The answer prompt uses one call for strategies 1–5 and two for strategy 6. The live engine also uses the same Gemini claim-extraction call after every answer. | Unequal answer-generation budget and latency by design; recorded token usage includes answer generation and claim extraction |
| Evaluation | Same code path, but mostly automated proxies (NLI support/contradiction, embedding relevance, reference-claim coverage) | No human-approved references exist. Citation metrics for non-RAG are structurally inapplicable because no generation evidence is supplied |
| Repetitions | Every question/strategy receives the same positive repeat count | Strategy order is now independently seeded per question/repetition and the order index is stored to reduce systematic order effects |
| Few-shot leakage | Old check compared IDs only | Insufficient: did not check normalized duplicate questions or shared paraphrase/leakage groups; demos were not checked for approval |
| Traceability | CSV had question IDs, but raw detail entries lacked question/repeat IDs | Hard to map raw outputs to their experimental unit; initial generation passages were not recorded in result details |

Automated scores are proxies, not benchmark ground truth. `answerable` is stored but not used to score abstention. Estimated cost was listed but not computed because no provider pricing schedule is configured.

## Framework changes

- `benchmark.py` now requires explicit source manifest, held-out question, and few-shot input files. It checks human approval markers, reference answer/evidence passage matches on the cited source page, corpus file hashes, unique IDs, and overlap by ID, normalized question, near-duplicate similarity, and leakage group **before Engine construction**. `run()` requires the sealed, unchanged input bundle returned by that check, so a direct call or post-review mutation cannot silently bypass readiness.
- It records per-output question and repeat IDs, seeded strategy permutation and order index, source/question/example/code hashes, corpus hashes, resolved generator model, generation parameters, embedding model, retrieval top-k, chunk settings, repository revision, and Python version.
- It rejects nonpositive repetition counts and keeps the offline fixture from being used as a real benchmark.
- `main.Engine.run` returns both the retrieval set and the context supplied to generation, allowing the result details to trace what each strategy saw. When initialized from the validated source manifest, preprocessing carries scheme ID, source document ID, source URL, document hash, policy date, page, and chunk citation ID into retrieved evidence.
- Self-verification wording now clearly says not to resolve conflicts by guessing.

## Remaining blockers and limitations

1. Human source owners must approve the exact corpus documents and applicability/version metadata; every file hash must match the manifest.
2. Reviewers must create evidence-grounded, independently answerable evaluation questions with reference answers/claims, answerability labels, exact passages, and a held-out split.
3. Reviewers must approve a separate few-shot development set and attest that it is disjoint from evaluation and prompt-development data by ID, normalized question, and leakage group.
4. A human evaluation rubric and blinding procedure need approval; automatic proxy metrics alone are insufficient.
5. Generic corpus folders have no approval metadata. For formal runs, use the source-manifest path; the loader and engine metadata propagation have offline regression coverage.
6. Prompt packages intentionally differ in context and inference budget. A fair report must describe that design and must not interpret citation metrics as comparable for strategies without context.
7. Cost remains unestimated until an explicit, dated pricing basis is configured. No pricing was inferred here.

The runner intentionally fails closed on the blank templates and candidate-only inputs. No experiment was run, and no API call was made.

## Offline follow-up — 2 December 2026

- Read-only validation found the approved-source metadata loader preserves scheme ID, source document ID, URL, hash, policy date and page through chunks and engine evidence output. This resolves the earlier metadata-drop note above; this report otherwise records the original readiness audit.
- The only corpus present for dashboard smoke testing is `tests/fixtures/fixture.txt`. The expected `data/documents`, `data/questions.json` and `data/ground_truth.json` are absent. No source manifest, approved held-out questions, reviewed reference answers or approved few-shot set is available, so readiness remains blocked and no prompt experiment was run.
- Stage 3 local lexical retrieval returned the expected scheme for 3 representative queries, but this is not a semantic evaluation. A separate source audit found one stale SCH023 SHA-256 record; see `STAGE1_3_AUDIT.md`.
- Full offline suite: **56 passed**. Streamlit AppTest loaded the dashboard and completed a Fact checker interaction with no app exceptions. Neither check called Gemini or downloaded a model.
