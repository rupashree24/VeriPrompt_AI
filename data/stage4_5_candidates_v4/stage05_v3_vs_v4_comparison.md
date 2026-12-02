# Stage 05 V3 vs V4 comparison

V4 is a candidate dataset, not verified ground truth. V2/V3 artifacts are read-only; no source approval or human-review decision was made.

## Summary

- V3 claims: 81
- V4 claims: 81
- Scheme counts: Agriculture Infrastructure Fund (SCH039): 27; PM Vishwakarma (SCH067): 32; PMAY Urban 2.0 (SCH072): 22
- Unchanged wording: 73 (this includes the 5 unchanged claims flagged for verification)
- Rewritten: 8
- Human/source-owner verification required: 5
- Primary evidence traceable: 81/81
- Supplemental evidence records: 14; failures: 0
- All automated checks passed: True

## Rewritten claims

| Claim ID | V3 wording | V4 wording | Reason / evidence additions |
|---|---|---|---|
| `S05-V2-002-01` | Any individual willing to avail the benefits of the Scheme, may register on the portal www.pmvishwakarma.gov.in. | An eligible person may register for PM Vishwakarma through the portal. | Applied claim-specific rewrite recommendation from pm_vishwakarma_claim_audit.csv; original V3 primary evidence and provenance retained; supporting source excerpts recorded separately. Supplemental evidence: 1 source excerpt(s). |
| `S05-V2-003-01` | a toolkit incentive of upto Rs. 15,000 will be provided to the beneficiary after Skill Verification at the start of Basic Training. | A toolkit incentive of up to Rs. 15,000 is provided after Skill Assessment at the start of Basic Training through e-RUPI/e-vouchers for use at designated centres to procure improved toolkits. | Applied claim-specific rewrite recommendation from pm_vishwakarma_claim_audit.csv; original V3 primary evidence and provenance retained; supporting source excerpts recorded separately. Supplemental evidence: 1 source excerpt(s). |
| `S05-V2-008-02` | A skilled beneficiary who maintains a standard loan account may receive the second loan tranche if they have adopted digital transactions in their business OR have undergone Advanced Skill Training. | A skilled beneficiary is eligible for the second loan tranche only after availing and fully repaying the first tranche, maintaining a standard loan account, and either adopting digital transactions in their business or undergoing Advanced Training; the second tranche cannot be granted before six months after first-tranche disbursement. | Applied claim-specific rewrite recommendation from pm_vishwakarma_claim_audit.csv; original V3 primary evidence and provenance retained; supporting source excerpts recorded separately. Supplemental evidence: 2 source excerpt(s). |
| `S05-V2-009-03` | A registrant must work in the unorganized sector on a self-employment basis. | A registrant must work in the unorganized or informal sector on a self-employment basis. | Applied claim-specific rewrite recommendation from pm_vishwakarma_claim_audit.csv; original V3 primary evidence and provenance retained; supporting source excerpts recorded separately. Supplemental evidence: 1 source excerpt(s). |
| `S05-V2-010-02` | A beneficiary must not have taken a similar Central or State credit-based self-employment or business-development loan in the previous five years. | A beneficiary must not have availed a similar Central or State credit-based loan for self-employment or business development in the past five years, calculated from the loan sanction date; fully repaid PM SVANidhi or MUDRA loans are an exception. | Applied claim-specific rewrite recommendation from pm_vishwakarma_claim_audit.csv; original V3 primary evidence and provenance retained; supporting source excerpts recorded separately. Supplemental evidence: 1 source excerpt(s). |
| `S05-V2-013-01` | The beneficiaries need to produce documents like Aadhaar, mobile number, bank details, ration card mandatorily for the registration. | Registration requires Aadhaar, a mobile number, bank details and a ration card; if the beneficiary has no ration card, they must provide Aadhaar numbers for all family members, and additional information may be required. | Applied claim-specific rewrite recommendation from pm_vishwakarma_claim_audit.csv; original V3 primary evidence and provenance retained; supporting source excerpts recorded separately. Supplemental evidence: 4 source excerpt(s). |
| `S05-V2-079-01` | A person who has repaid a PM SVANidhi or Mudra loan can apply for PM Vishwakarma. | A person who has fully repaid a PM SVANidhi or MUDRA loan may apply for PM Vishwakarma, subject to the Scheme's other eligibility criteria. | Applied claim-specific rewrite recommendation from pm_vishwakarma_claim_audit.csv; original V3 primary evidence and provenance retained; supporting source excerpts recorded separately. Supplemental evidence: 1 source excerpt(s). |
| `S05-V2-087-01` | Artisans and craftspeople engaged in one of the 18 trades listed in the PM Vishwakarma Guidelines are eligible. | Engagement in one of the 18 trades listed in the PM Vishwakarma Guidelines is one eligibility condition, subject to the Scheme's other criteria. | Applied claim-specific rewrite recommendation from pm_vishwakarma_claim_audit.csv; original V3 primary evidence and provenance retained; supporting source excerpts recorded separately. Supplemental evidence: 3 source excerpt(s). |

## Human/source-owner verification holds

The five claims below retain their V3 wording and candidate labels. They remain pending human review, are not source-approved, and are not resolved by assumption.

| Claim ID | Claim | Unresolved issue |
|---|---|---|
| `S05-V2-004-02` | Under PM Vishwakarma, the digital-transaction incentive is credited monthly to the beneficiary's bank account through DBT using Aadhaar Enabled Payment System. | FAQ says Aadhaar Enabled Payment System; Guidelines v3.0 says Aadhaar Payment Bridge System (APBS). Source owner must reconcile terminology. |
| `S05-V2-011-01` | The registration and benefits under the Scheme shall be restricted to one member of the family. | FAQ Q22 sets an age floor for unmarried children; Guidelines v3.0 family definition does not. Human interpretation required. |
| `S05-V2-075-01` | A person who has availed a PMEGP loan cannot apply for PM Vishwakarma. | FAQ Q24 sounds like a permanent PMEGP exclusion; FAQ eligibility text and Guidelines v3.0 describe a five-year lookback from sanction. Source owner must clarify. |
| `S05-V2-092-01` | People may visit Common Service Centres, MSME Development and Facilitation Offices, or District Industry Centres to resolve PM Vishwakarma queries. | Verify that the listed MSME-DFO/DIC/CSC help channels remain current. |
| `S05-V2-094-01` | A Ladakh resident whose Aadhaar shows a Jammu and Kashmir address should update the Aadhaar address to Ladakh before enrolling through a CSC. | Verify the Ladakh Aadhaar address-update instruction against the current portal/CSC procedure. |

## Other claims

The 19 audit-sound PM Vishwakarma claims retain exact V3 wording. The 49 AIF/PMAY-U 2.0 claims are unchanged in claim text and all original V3 fields; no new corrections were introduced for those schemes.

## Validation results

| Check | Result |
|---|---|
| V4 contains all 81 V3 claims | PASS |
| V4 contains all three schemes | PASS |
| Every V4 claim has a unique non-empty ID | PASS |
| Every V4 record retains required V3 fields and provenance | PASS |
| All primary evidence matches its stored source hash/page/URL/scheme | PASS |
| All supplemental evidence for rewrites matches its stored source | PASS |
| Rewritten claims preserve stable IDs and original claim text lineage | PASS |
| All eight rewrites map to audit recommendations | PASS |
| All five unresolved claims remain flagged and pending | PASS |
| All 19 audit-sound claims retain original wording | PASS |
| Human review/approval fields are blank; labels and source status remain unpromoted | PASS |
| No Unsupported or Contradicted labels were generated | PASS |
| No exact duplicates or new near-duplicate pairs were introduced | PASS |
| V3 AIF and PMAY-U claims remain unchanged | PASS |
| Atomicity metadata remains single-proposition and rewrite logic is scoped | PASS |
| V2 and V3 file hashes unchanged after output generation | PASS |

### Duplicate screening

Exact duplicate scan compares normalized full claim text. Near duplicates use SequenceMatcher similarity >= 0.86 as a review heuristic.

- V3 exact duplicate pairs: 0
- V4 exact duplicate pairs: 0
- V3 near duplicate pairs: 4
- V4 near duplicate pairs: 4
- Newly introduced near duplicate pairs: 0

### V3 hash verification

Every file hash in the V3 directory was captured before generation and compared after generation.

- V3 files unchanged: True
- V2 files unchanged: True

| V3 file | SHA-256 |
|---|---|
| `pm_vishwakarma_claim_audit.csv` | `d5151e56842206b4701b0f1322a7b5b80c6bbd284b3cfb11e188614a25975bbc` |
| `pm_vishwakarma_source_audit.md` | `8bf7e0c91493e5547a78b25ae04ea3f1b4307d8fdb58df33b503043139820e00` |
| `stage05_claim_candidates_v3.json` | `8c302d6c19ea090389f833bdfa932e076f150b2f4953f67a286237da34589bf4` |
| `stage05_human_review_v3.csv` | `22bfa08c831579c9a9aef2c4882ff1dba9989274f1cb8dcc23452251c1896f07` |
| `stage05_v2_vs_v3_comparison.md` | `21de2da08842ad2455ef5b957ee29b96ca61ac169795f01872b10bf7d41c5c4b` |

The full V2 manifest is also recorded in `stage05_v4_validation_report.json`.

## Unresolved limits

- The source audit does not establish that Guidelines v3.0 remains current. V4 records remain candidates; human review must confirm version currency before policy use.
- The FAQ/Guidelines differences on PMEGP time scope, family child age, and AePS/APBS terminology remain held for source-owner review.
- Supplemental excerpts support the rewritten wording but do not change source approval status or the original V3 evidence fields.
