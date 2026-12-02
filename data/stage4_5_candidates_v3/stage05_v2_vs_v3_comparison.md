# Stage 05 V2 versus V3 comparison

V2 is preserved as the read-only baseline. V3 is written to `data/stage4_5_candidates_v3/`. No Gemini calls were made. All V3 candidates remain pending human review; no source approval or candidate label was promoted.

## Summary

- V2 claims: 85
- V3 claims: 81
- Merges: 4 (four pairs reduced the row count by four)
- Rewrites: 10 claim rows rewritten; their original evidence and provenance remain attached.
- Evidence traceability: 81/81 claims matched exact stored source text by document hash, page, scheme ID, and URL after whitespace normalization.
- Human review status preserved for all V3 rows: True
- Unsupported/Contradicted labels generated: False

## Approved merges

| V2 positions | V2 claim IDs | V3 claim ID | Merged V3 wording |
|---|---|---|---|
| 11, 12 | S05-V2-008-02, S05-V2-008-03 | S05-V2-008-02 | A skilled beneficiary who maintains a standard loan account may receive the second loan tranche if they have adopted digital transactions in their business OR have undergone Advanced Skill Training. |
| 48, 49 | S05-V2-040-01, S05-V2-040-02 | S05-V2-040-01 | To apply for an AIF loan, complete the application form available on the portal AND upload a copy of the Detailed Project Report (DPR). |
| 62, 63 | S05-V2-061-01, S05-V2-061-02 | S05-V2-061-01 | The AIF source states that reduced post-harvest inefficiencies lead to a larger share of produce reaching the market and hence to better quality and prices for consumers. |
| 67, 68 | S05-V2-069-01, S05-V2-069-02 | S05-V2-069-01 | The National, State, and District Level Monitoring Committees are to ensure real-time monitoring AND effective feedback about implementation of the proposed scheme. |

Each merge combines records with identical evidence and source metadata. Both source claim IDs and baseline claim IDs are retained in the merged V3 record.

## Rewrites

| V2 position | Claim ID | V2 wording | V3 wording |
|---:|---|---|---|
| 4 | S05-V2-004-01 | PM Vishwakarma credits one rupee for each eligible digital transaction, up to 100 transactions per month. | Each eligible digital transaction earns a Re. 1 incentive, up to 100 eligible transactions per month. |
| 5 | S05-V2-004-02 | The PM Vishwakarma digital-transaction incentive is credited monthly to a beneficiary's bank account through DBT using Aadhaar Enabled Payment System. | Under PM Vishwakarma, the digital-transaction incentive is credited monthly to the beneficiary's bank account through DBT using Aadhaar Enabled Payment System. |
| 13 | S05-V2-009-01 | A person may register for PM Vishwakarma as an artisan or craftsperson working with hands and tools. | Working with hands and tools is one condition for registration under PM Vishwakarma as an artisan or craftsperson. |
| 29 | S05-V2-021-01 | The maximum release of PMAY-U 2.0 interest subsidy is INR 1.80 lakh. | For eligible beneficiaries with a loan tenure of more than five years, the PMAY-U 2.0 interest-subsidy provision sets a maximum release of INR 1.80 lakh. |
| 30 | S05-V2-021-02 | The maximum NPV of the PMAY-U 2.0 interest subsidy is INR 1.50 lakh at an 8.5 percent discount rate. | For eligible beneficiaries with a loan tenure of more than five years, the PMAY-U 2.0 interest-subsidy provision sets a maximum NPV of INR 1.50 lakh at an 8.5 percent discount rate. |
| 32 | S05-V2-022-01 | Households with income up to INR 9 lakh are within the cited PMAY-U 2.0 interest-subsidy limit. | Under the combined PMAY-U 2.0 subsidy eligibility provision, the household-income threshold is up to INR 9 lakh; it applies alongside the stated loan, property, and subsidy terms and does not alone establish eligibility. |
| 33 | S05-V2-022-02 | The cited PMAY-U 2.0 subsidy provision covers loan values up to INR 25 lakh for properties valued up to INR 35 lakh. | Under the same combined PMAY-U 2.0 subsidy eligibility provision, the loan-value threshold is up to INR 25 lakh for property valued up to INR 35 lakh; these limits apply alongside the stated income and subsidy terms. |
| 34 | S05-V2-022-03 | The cited PMAY-U 2.0 provision offers a 4 percent subsidy on the first INR 8 lakh for a tenure up to 12 years. | Under the same combined PMAY-U 2.0 subsidy eligibility provision, the benefit is a 4 percent subsidy on the first INR 8 lakh for a tenure up to 12 years, subject to the stated income, loan, and property thresholds. |
| 80 | S05-V2-090-01 | Loans sanctioned and disbursed to PM Vishwakarma beneficiaries are eligible for guarantee coverage under the scheme. | All loans sanctioned and disbursed to PM Vishwakarma beneficiaries under the Scheme are eligible for guarantee coverage. |
| 85 | S05-V2-097-02 | The Union Budget announcement set a five-year period for addressing the housing needs of urban poor and middle-class families under PMAY-U 2.0. | The Union Budget announcement set the next five years as the period for addressing the housing needs of the one crore urban poor and middle-class families under PMAY-U 2.0. |

## Duplicate and near-duplicate scan

Exact duplicates require identical normalized claim text. Near duplicates use `difflib.SequenceMatcher` similarity >= 0.86; this is a screening heuristic and not a semantic adjudication.

- V2 exact duplicate pairs: 0
- V3 exact duplicate pairs: 0
- V2 near-duplicate pairs (>= 0.86): 3
- V3 near-duplicate pairs (>= 0.86): 4

### v2 near duplicate pairs threshold 0 86

- S05-V2-019-01 / S05-V2-020-01 / 0.962
- S05-V2-058-01 / S05-V2-058-02 / 0.873
- S05-V2-058-01 / S05-V2-058-03 / 0.902

### v3 near duplicate pairs threshold 0 86

- S05-V2-019-01 / S05-V2-020-01 / 0.962
- S05-V2-021-01 / S05-V2-021-02 / 0.868
- S05-V2-058-01 / S05-V2-058-02 / 0.873
- S05-V2-058-01 / S05-V2-058-03 / 0.902

### Near-duplicate dispositions

| Claims | Decision | Reason |
|---|---|---|
| S05-V2-019-01 / S05-V2-020-01 | retain as distinct categories | LIG and MIG have different income bands; overlapping wording does not make the categories duplicates. |
| S05-V2-058-01 / S05-V2-058-02 | retain as distinct mechanisms | Interest subvention and incentives through convergence are separate mechanisms named in the evidence. |
| S05-V2-058-01 / S05-V2-058-03 | retain as distinct mechanisms | Interest subvention and credit guarantees are separate mechanisms named in the evidence. |
| S05-V2-021-01 / S05-V2-021-02 | retain as distinct subsidy metrics | The release cap and NPV cap (including its discount rate) are different measures in the same provision; shared eligibility and tenure qualifiers are required. |

## Baseline V2 file hashes

The following manifest was recorded before generation and matched again immediately after generation. The V2 files were not written by this process.

| File | SHA-256 |
|---|---|
| `README.md` | `605bdab88d6b6f174a7c5e6d1fb72158aca7856efb2ad374223ef945708aebdf` |
| `stage04_human_review_v2.csv` | `7c21865ea339fc00d92a726ac1567a2db629bde4c0b1a341a2b3bea143a9a795` |
| `stage04_question_candidates_v2.json` | `7e0d5dbefbabacd81564713aa412405ba0b286c01f90224427c667bb7266eebc` |
| `stage04_question_comparison_v2.csv` | `bdad1f0f796af38723484e2cbee7f4cd41c9c79cc44c3d2bffe03f9b6d6d2b53` |
| `stage05_claim_candidates_v2.json` | `a3935ff09b57f295572426afa6d47f0183941627d3689d7f6b833a60db23fc4e` |
| `stage05_claim_comparison_v2.csv` | `44de3735c8ed60d968a1bf45991bc685a906aa3a0d265f027a93abb2d4ff2e60` |
| `stage05_human_review_v2.csv` | `92b58d04d597d6919a68b6cdfb39156772e63d76eb916eed841e6a15d9793e7a` |
| `stage4_5_comparison_report_v2.json` | `621a19423937f46f491175acba5bcd80aaaf0e989900ef83d09378c789da5870` |

**V2 baseline unchanged:** True
