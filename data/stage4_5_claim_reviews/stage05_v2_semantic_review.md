# Stage 05 V2 semantic redundancy and logic review

Review date: 2026-12-02

Baseline: `data/stage4_5_candidates_v2/stage05_claim_candidates_v2.json` (85 records; SHA-256 `a3935ff09b57f295572426afa6d47f0183941627d3689d7f6b833a60db23fc4e`).

This report is advisory. It does not edit the baseline, remove candidates, assign Unsupported/Contradicted labels, or change source-approval or human-review statuses. Candidate labels and statuses remain pending human review. Evidence traceability means the stored passage matches text on the stored source document/page; it is not an independent adjudication of truth or approval.

## Group findings

### Claims 4, 5

Claims 4 and 5 state different propositions: the incentive rate/cap and its monthly DBT/Aadhaar-enabled payment mechanism. "Monthly" overlaps, but neither claim duplicates the other. Retain as separate facts and rewrite for cleaner separation: #4 should state INR 1 per eligible transaction, capped at 100 per month; #5 should state monthly credit to the beneficiary bank account through DBT using AePS.

**Recommendation:** Rewrite both; retain as separate claims.

| Position | Claim ID | Current claim | Exact evidence passage | Evidence trace |
|---:|---|---|---|---|
| 4 | `S05-V2-004-01` | PM Vishwakarma credits one rupee for each eligible digital transaction, up to 100 transactions per month. | An amount of Re. 1 per eligible digital transaction (upto a maximum of 100 eligible transaction) monthly will be credited to the beneficiary&#8217;s bank account in DBT mode through Aadhaar Enabled Payment System. | Exact normalized passage found; [https://pmvishwakarma.gov.in/Home/FAQ](https://pmvishwakarma.gov.in/Home/FAQ), p. 1; SHA-256 `354709b1bcbd13c42cba986721097120afab75743ab0ac6a6bebe7a3306009c5` |
| 5 | `S05-V2-004-02` | The PM Vishwakarma digital-transaction incentive is credited monthly to a beneficiary's bank account through DBT using Aadhaar Enabled Payment System. | An amount of Re. 1 per eligible digital transaction (upto a maximum of 100 eligible transaction) monthly will be credited to the beneficiary&#8217;s bank account in DBT mode through Aadhaar Enabled Payment System. | Exact normalized passage found; [https://pmvishwakarma.gov.in/Home/FAQ](https://pmvishwakarma.gov.in/Home/FAQ), p. 1; SHA-256 `354709b1bcbd13c42cba986721097120afab75743ab0ac6a6bebe7a3306009c5` |

### Claims 10, 11, 12

Claim 10 gives the second-tranche amount ceiling. Claims 11 and 12 share skilled-beneficiary and standard-account prerequisites, while digital transactions OR Advanced Skill Training are alternative qualifying routes. The source logic is (skilled AND standard account) AND (digital transactions OR Advanced Skill Training).

**Recommendation:** Retain 10. Merge 11-12 into one claim preserving the shared prerequisites and explicit OR.

| Position | Claim ID | Current claim | Exact evidence passage | Evidence trace |
|---:|---|---|---|---|
| 10 | `S05-V2-008-01` | The second PM Vishwakarma loan tranche is up to INR 2,00,000. | The second Loan Tranche of upto Rs. 2,00,000/- will be available to skilled beneficiaries who maintain a standard loan account and have adopted digital transactions in their business or have undergone Advanced Skill Training. | Exact normalized passage found; [https://pmvishwakarma.gov.in/Home/FAQ](https://pmvishwakarma.gov.in/Home/FAQ), p. 1; SHA-256 `354709b1bcbd13c42cba986721097120afab75743ab0ac6a6bebe7a3306009c5` |
| 11 | `S05-V2-008-02` | A skilled beneficiary who maintains a standard loan account and has adopted digital transactions in their business may receive the second loan tranche. | The second Loan Tranche of upto Rs. 2,00,000/- will be available to skilled beneficiaries who maintain a standard loan account and have adopted digital transactions in their business or have undergone Advanced Skill Training. | Exact normalized passage found; [https://pmvishwakarma.gov.in/Home/FAQ](https://pmvishwakarma.gov.in/Home/FAQ), p. 1; SHA-256 `354709b1bcbd13c42cba986721097120afab75743ab0ac6a6bebe7a3306009c5` |
| 12 | `S05-V2-008-03` | A skilled beneficiary who maintains a standard loan account and has undergone Advanced Skill Training may receive the second loan tranche. | The second Loan Tranche of upto Rs. 2,00,000/- will be available to skilled beneficiaries who maintain a standard loan account and have adopted digital transactions in their business or have undergone Advanced Skill Training. | Exact normalized passage found; [https://pmvishwakarma.gov.in/Home/FAQ](https://pmvishwakarma.gov.in/Home/FAQ), p. 1; SHA-256 `354709b1bcbd13c42cba986721097120afab75743ab0ac6a6bebe7a3306009c5` |

### Claims 13, 14, 15, 16, 17

Claims 13-15 unpack one set of registration eligibility conditions; they are not duplicates. The source requires work with hands/tools AND engagement in a listed traditional trade AND unorganized-sector self-employment. Claim 13 wording risks implying that hands/tools alone suffices; rewrite it as one condition. Claims 16 and 17 are distinct, conjunctive requirements: engagement in the trade on registration date AND no similar credit-based loan in the prior five years.

**Recommendation:** Rewrite 13 to mark it as one condition; retain 14-17 with the joint-condition scope explicit.

| Position | Claim ID | Current claim | Exact evidence passage | Evidence trace |
|---:|---|---|---|---|
| 13 | `S05-V2-009-01` | A person may register for PM Vishwakarma as an artisan or craftsperson working with hands and tools. | An artisan or craftsperson working with hands and tools and engaged in one of the above family-based traditional trades, in unorganized sector on self-employment basis, shall be eligible for registration under PM Vishwakarma. | Exact normalized passage found; [https://pmvishwakarma.gov.in/Home/FAQ](https://pmvishwakarma.gov.in/Home/FAQ), p. 1; SHA-256 `354709b1bcbd13c42cba986721097120afab75743ab0ac6a6bebe7a3306009c5` |
| 14 | `S05-V2-009-02` | A registrant must be engaged in one of the listed family-based traditional trades. | An artisan or craftsperson working with hands and tools and engaged in one of the above family-based traditional trades, in unorganized sector on self-employment basis, shall be eligible for registration under PM Vishwakarma. | Exact normalized passage found; [https://pmvishwakarma.gov.in/Home/FAQ](https://pmvishwakarma.gov.in/Home/FAQ), p. 1; SHA-256 `354709b1bcbd13c42cba986721097120afab75743ab0ac6a6bebe7a3306009c5` |
| 15 | `S05-V2-009-03` | A registrant must work in the unorganized sector on a self-employment basis. | An artisan or craftsperson working with hands and tools and engaged in one of the above family-based traditional trades, in unorganized sector on self-employment basis, shall be eligible for registration under PM Vishwakarma. | Exact normalized passage found; [https://pmvishwakarma.gov.in/Home/FAQ](https://pmvishwakarma.gov.in/Home/FAQ), p. 1; SHA-256 `354709b1bcbd13c42cba986721097120afab75743ab0ac6a6bebe7a3306009c5` |
| 16 | `S05-V2-010-01` | A PM Vishwakarma beneficiary must be engaged in the concerned trade on the date of registration. | The beneficiary should be engaged in the trade concerned on the date of registration and should not have availed loans under similar credit-based schemes of Central Government or State Government for self-employment/ business development, e.g. PMEGP, PM SVANidhi, Mudra, in the past 5 years. | Exact normalized passage found; [https://pmvishwakarma.gov.in/Home/FAQ](https://pmvishwakarma.gov.in/Home/FAQ), p. 1; SHA-256 `354709b1bcbd13c42cba986721097120afab75743ab0ac6a6bebe7a3306009c5` |
| 17 | `S05-V2-010-02` | A beneficiary must not have taken a similar Central or State credit-based self-employment or business-development loan in the previous five years. | The beneficiary should be engaged in the trade concerned on the date of registration and should not have availed loans under similar credit-based schemes of Central Government or State Government for self-employment/ business development, e.g. PMEGP, PM SVANidhi, Mudra, in the past 5 years. | Exact normalized passage found; [https://pmvishwakarma.gov.in/Home/FAQ](https://pmvishwakarma.gov.in/Home/FAQ), p. 1; SHA-256 `354709b1bcbd13c42cba986721097120afab75743ab0ac6a6bebe7a3306009c5` |

### Claims 29, 30, 31, 32, 33, 34

Claims 29-31 concern distinct subsidy ceiling metrics and loan-tenure applicability: maximum release INR 1.80 lakh, maximum NPV INR 1.50 lakh at 8.5%, and tenure over five years. Claims 32-34 express separate dimensions of another eligibility/benefit statement: household income up to INR 9 lakh, loan up to INR 25 lakh for property up to INR 35 lakh, and 4% subsidy on the first INR 8 lakh for up to 12 years. These are not semantic duplicates; income, loan, and property thresholds jointly qualify eligibility, while rate/base/tenure specify the benefit. Keep the two evidence statements distinct and avoid combining their terms absent clear section-level confirmation. Rewrite each as scoped to the applicable cited provision so stand-alone claims do not lose qualifiers.

**Recommendation:** Retain all six; rewrite for scope and qualifier completeness.

| Position | Claim ID | Current claim | Exact evidence passage | Evidence trace |
|---:|---|---|---|---|
| 29 | `S05-V2-021-01` | The maximum release of PMAY-U 2.0 interest subsidy is INR 1.80 lakh. | A maximum release of interest subsidy of &#8377;1.80 lakh having maximum NPV of &#8377;1.50 lakh (at Discount Rate of 8.5%) shall be provided to eligible beneficiaries having a loan tenure of more than five years. | Exact normalized passage found; [https://pmaymis.gov.in/PMAYMIS2_2024/Operational-Guidelines-of-PMAY-U-2.pdf](https://pmaymis.gov.in/PMAYMIS2_2024/Operational-Guidelines-of-PMAY-U-2.pdf), p. 37; SHA-256 `74c4f6724f6645f08463e9b09009edd3ddd720739bf2a13af0f4bf22fea4b0f3` |
| 30 | `S05-V2-021-02` | The maximum NPV of the PMAY-U 2.0 interest subsidy is INR 1.50 lakh at an 8.5 percent discount rate. | A maximum release of interest subsidy of &#8377;1.80 lakh having maximum NPV of &#8377;1.50 lakh (at Discount Rate of 8.5%) shall be provided to eligible beneficiaries having a loan tenure of more than five years. | Exact normalized passage found; [https://pmaymis.gov.in/PMAYMIS2_2024/Operational-Guidelines-of-PMAY-U-2.pdf](https://pmaymis.gov.in/PMAYMIS2_2024/Operational-Guidelines-of-PMAY-U-2.pdf), p. 37; SHA-256 `74c4f6724f6645f08463e9b09009edd3ddd720739bf2a13af0f4bf22fea4b0f3` |
| 31 | `S05-V2-021-03` | The cited PMAY-U 2.0 interest-subsidy provision applies to eligible beneficiaries with a loan tenure longer than five years. | A maximum release of interest subsidy of &#8377;1.80 lakh having maximum NPV of &#8377;1.50 lakh (at Discount Rate of 8.5%) shall be provided to eligible beneficiaries having a loan tenure of more than five years. | Exact normalized passage found; [https://pmaymis.gov.in/PMAYMIS2_2024/Operational-Guidelines-of-PMAY-U-2.pdf](https://pmaymis.gov.in/PMAYMIS2_2024/Operational-Guidelines-of-PMAY-U-2.pdf), p. 37; SHA-256 `74c4f6724f6645f08463e9b09009edd3ddd720739bf2a13af0f4bf22fea4b0f3` |
| 32 | `S05-V2-022-01` | Households with income up to INR 9 lakh are within the cited PMAY-U 2.0 interest-subsidy limit. | Households having income up to &#8377;9 lakh, loan value up to &#8377;25 lakh for property value up to &#8377;35 lakh would be eligible for a subsidy at 4.0 % on first &#8377;8 lakh for a tenure up to 12 years. | Exact normalized passage found; [https://pmaymis.gov.in/PMAYMIS2_2024/Operational-Guidelines-of-PMAY-U-2.pdf](https://pmaymis.gov.in/PMAYMIS2_2024/Operational-Guidelines-of-PMAY-U-2.pdf), p. 37; SHA-256 `74c4f6724f6645f08463e9b09009edd3ddd720739bf2a13af0f4bf22fea4b0f3` |
| 33 | `S05-V2-022-02` | The cited PMAY-U 2.0 subsidy provision covers loan values up to INR 25 lakh for properties valued up to INR 35 lakh. | Households having income up to &#8377;9 lakh, loan value up to &#8377;25 lakh for property value up to &#8377;35 lakh would be eligible for a subsidy at 4.0 % on first &#8377;8 lakh for a tenure up to 12 years. | Exact normalized passage found; [https://pmaymis.gov.in/PMAYMIS2_2024/Operational-Guidelines-of-PMAY-U-2.pdf](https://pmaymis.gov.in/PMAYMIS2_2024/Operational-Guidelines-of-PMAY-U-2.pdf), p. 37; SHA-256 `74c4f6724f6645f08463e9b09009edd3ddd720739bf2a13af0f4bf22fea4b0f3` |
| 34 | `S05-V2-022-03` | The cited PMAY-U 2.0 provision offers a 4 percent subsidy on the first INR 8 lakh for a tenure up to 12 years. | Households having income up to &#8377;9 lakh, loan value up to &#8377;25 lakh for property value up to &#8377;35 lakh would be eligible for a subsidy at 4.0 % on first &#8377;8 lakh for a tenure up to 12 years. | Exact normalized passage found; [https://pmaymis.gov.in/PMAYMIS2_2024/Operational-Guidelines-of-PMAY-U-2.pdf](https://pmaymis.gov.in/PMAYMIS2_2024/Operational-Guidelines-of-PMAY-U-2.pdf), p. 37; SHA-256 `74c4f6724f6645f08463e9b09009edd3ddd720739bf2a13af0f4bf22fea4b0f3` |

### Claims 48, 49

The source presents two steps in one application instruction: complete the portal form AND upload a DPR copy. They are distinct actions but form one conjunctive process.

**Recommendation:** Merge into one claim explicitly requiring both portal form completion and DPR upload.

| Position | Claim ID | Current claim | Exact evidence passage | Evidence trace |
|---:|---|---|---|---|
| 48 | `S05-V2-040-01` | An AIF loan application is submitted using a form available on the portal. | Thereafter, you can apply for loan by filling an application form available on the portal and uploading a copy of Detailed Project Report (DPR). | Exact normalized passage found; [https://agriinfra.dac.gov.in/Home/FAQs](https://agriinfra.dac.gov.in/Home/FAQs), p. 1; SHA-256 `e288286a9ec4572d53fa80e07d0bd87825a47fff34af1d72e96c250740afe163` |
| 49 | `S05-V2-040-02` | An AIF loan applicant uploads a copy of the Detailed Project Report with the application. | Thereafter, you can apply for loan by filling an application form available on the portal and uploading a copy of Detailed Project Report (DPR). | Exact normalized passage found; [https://agriinfra.dac.gov.in/Home/FAQs](https://agriinfra.dac.gov.in/Home/FAQs), p. 1; SHA-256 `e288286a9ec4572d53fa80e07d0bd87825a47fff34af1d72e96c250740afe163` |

### Claims 62, 63

These are parts of one causal chain, not independent benefits: reduced post-harvest inefficiencies lead to a larger share reaching market and hence better quality and prices for consumers.

**Recommendation:** Merge or rewrite as one claim preserving the source causal sequence and "hence" relationship.

| Position | Claim ID | Current claim | Exact evidence passage | Evidence trace |
|---:|---|---|---|---|
| 62 | `S05-V2-061-01` | The AIF source states that reduced post-harvest inefficiencies can allow a larger share of produce to reach the market. | Consumers - With reduced inefficiencies in post-harvest ecosystem, key benefit for consumers will be a larger share of produce reaching the market and hence, better quality and prices. | Exact normalized passage found; [https://agriinfra.dac.gov.in/Content/DocAttachment/FINALSchemeGuidelinesAIF.pdf](https://agriinfra.dac.gov.in/Content/DocAttachment/FINALSchemeGuidelinesAIF.pdf), p. 5; SHA-256 `5c8e75a3e2ecfd0aea93ff04abf29788d20b26cf05148f3d12a214f3c9e665da` |
| 63 | `S05-V2-061-02` | The AIF source identifies better quality and prices as potential consumer benefits of reduced post-harvest inefficiencies. | Consumers - With reduced inefficiencies in post-harvest ecosystem, key benefit for consumers will be a larger share of produce reaching the market and hence, better quality and prices. | Exact normalized passage found; [https://agriinfra.dac.gov.in/Content/DocAttachment/FINALSchemeGuidelinesAIF.pdf](https://agriinfra.dac.gov.in/Content/DocAttachment/FINALSchemeGuidelinesAIF.pdf), p. 5; SHA-256 `5c8e75a3e2ecfd0aea93ff04abf29788d20b26cf05148f3d12a214f3c9e665da` |

### Claims 67, 68

Real-time monitoring and effective implementation feedback are distinct functions joined by "and," not duplicates. The exact excerpt is fragmentary ("committees to ensure..."); avoid strengthening it to say committees themselves "provide" feedback unless surrounding source context supports that reading.

**Recommendation:** Retain as two duties or merge with the excerpt exact "ensure" framing; human-check PDF context before strengthening agency.

| Position | Claim ID | Current claim | Exact evidence passage | Evidence trace |
|---:|---|---|---|---|
| 67 | `S05-V2-069-01` | National, State, and District Level Monitoring Committees ensure real-time monitoring of the proposed AIF scheme. | 14 Monitoring framework The National, State and District Level Monitoring Committees to ensure real-time monitoring and effective feed-back about the implementation of the proposed scheme. | Exact normalized passage found; [https://agriinfra.dac.gov.in/Content/DocAttachment/FINALSchemeGuidelinesAIF.pdf](https://agriinfra.dac.gov.in/Content/DocAttachment/FINALSchemeGuidelinesAIF.pdf), p. 13; SHA-256 `5c8e75a3e2ecfd0aea93ff04abf29788d20b26cf05148f3d12a214f3c9e665da` |
| 68 | `S05-V2-069-02` | National, State, and District Level Monitoring Committees provide implementation feedback for the proposed AIF scheme. | 14 Monitoring framework The National, State and District Level Monitoring Committees to ensure real-time monitoring and effective feed-back about the implementation of the proposed scheme. | Exact normalized passage found; [https://agriinfra.dac.gov.in/Content/DocAttachment/FINALSchemeGuidelinesAIF.pdf](https://agriinfra.dac.gov.in/Content/DocAttachment/FINALSchemeGuidelinesAIF.pdf), p. 13; SHA-256 `5c8e75a3e2ecfd0aea93ff04abf29788d20b26cf05148f3d12a214f3c9e665da` |

### Claims 80, 81

Guarantee coverage and the beneficiary fee waiver are distinct, related benefits joined by "and." The FAQ answer is affirmative for the loans under the scheme; claim 80 should preserve its universal scope rather than leaving "loans" unqualified.

**Recommendation:** Rewrite 80 to preserve the FAQ all-loans scope; retain 81 separately.

| Position | Claim ID | Current claim | Exact evidence passage | Evidence trace |
|---:|---|---|---|---|
| 80 | `S05-V2-090-01` | Loans sanctioned and disbursed to PM Vishwakarma beneficiaries are eligible for guarantee coverage under the scheme. | Yes, the loans are eligible for guarantee coverage under the Scheme and the beneficiary is not required to pay any guarantee fee for the loans. | Exact normalized passage found; [https://pmvishwakarma.gov.in/Home/FAQ](https://pmvishwakarma.gov.in/Home/FAQ), p. 1; SHA-256 `354709b1bcbd13c42cba986721097120afab75743ab0ac6a6bebe7a3306009c5` |
| 81 | `S05-V2-090-02` | PM Vishwakarma beneficiaries do not have to pay a guarantee fee for eligible loans. | Yes, the loans are eligible for guarantee coverage under the Scheme and the beneficiary is not required to pay any guarantee fee for the loans. | Exact normalized passage found; [https://pmvishwakarma.gov.in/Home/FAQ](https://pmvishwakarma.gov.in/Home/FAQ), p. 1; SHA-256 `354709b1bcbd13c42cba986721097120afab75743ab0ac6a6bebe7a3306009c5` |

### Claims 84, 85

The claims express different components of one announced target: the population (one crore urban poor and middle-class families) and the five-year horizon for addressing their housing needs. Partial overlap is appropriate; neither is a duplicate.

**Recommendation:** Retain both; rewrite 85 to link the time horizon explicitly to the same one-crore-family target.

| Position | Claim ID | Current claim | Exact evidence passage | Evidence trace |
|---:|---|---|---|---|
| 84 | `S05-V2-097-01` | The Union Budget announcement stated that PMAY-U 2.0 would address the housing needs of one crore urban poor and middle-class families. | In the Union Budget 2024, Hon&#8217;ble Finance Minister announced that under PMAY-U 2.0, housing needs of 1 crore urban poor and middle-class families will be addressed in the next 5 years. | Exact normalized passage found; [https://pmaymis.gov.in/PMAYMIS2_2024/Operational-Guidelines-of-PMAY-U-2.pdf](https://pmaymis.gov.in/PMAYMIS2_2024/Operational-Guidelines-of-PMAY-U-2.pdf), p. 5; SHA-256 `74c4f6724f6645f08463e9b09009edd3ddd720739bf2a13af0f4bf22fea4b0f3` |
| 85 | `S05-V2-097-02` | The Union Budget announcement set a five-year period for addressing the housing needs of urban poor and middle-class families under PMAY-U 2.0. | In the Union Budget 2024, Hon&#8217;ble Finance Minister announced that under PMAY-U 2.0, housing needs of 1 crore urban poor and middle-class families will be addressed in the next 5 years. | Exact normalized passage found; [https://pmaymis.gov.in/PMAYMIS2_2024/Operational-Guidelines-of-PMAY-U-2.pdf](https://pmaymis.gov.in/PMAYMIS2_2024/Operational-Guidelines-of-PMAY-U-2.pdf), p. 5; SHA-256 `74c4f6724f6645f08463e9b09009edd3ddd720739bf2a13af0f4bf22fea4b0f3` |

## Review summary

- Claims reviewed: 26 of 85, across the requested groups.
- Evidence check: exact passage containment after whitespace normalization; see each claim row.
- Main logic risks: shared prerequisites plus OR alternatives in 11-12; joint eligibility conditions in 13-17 and 32-34; causal/conjunctive relationships in 48-49, 62-63, 67-68, and 80-81.
- No automated claim removal or status/label change was performed. Recommended merges/rewrites remain subject to human review of the source context.
