# Stage 05 V4 - AIF source review

## Scope and review method

This is a local-document human-review preparation report for the three Agriculture Infrastructure Fund (AIF) sources cited by the 27 SCH039 claims in Stage 05 V4. The V4 candidate JSON, V4 human-review CSV, source checklist, and source files were read only. No V4/V3/V2 claim labels, source approvals, or human-review fields were changed. The recommendations below are recommendations only, not approvals or human labels.

The complete saved HTML text for both webpages and all 18 physical pages of the AIF Guidelines PDF were inspected. Each V4 stored evidence passage was checked for whitespace-normalized exact text presence in its cited local source and stored page (27/27 matches). HTML page references below mean the single captured HTML page; the more useful locator is its FAQ question or named section. PDF page references are physical PDF pages; the printed number agrees for the cited pages.

## What identity, integrity, support, and currency mean here

- **Source identity:** URL, scheme, title, publisher markings, and the local file association were compared across the V4 row, source checklist, and `document_audit.json`. Publisher/title descriptions below come from saved page banners/footers or PDF cover text. The recorded URLs are on the scheme's government site, but this review did not make a live URL or certificate check; the checklist official-source field remains blank.
- **Integrity:** current local SHA-256 was recomputed. All three files match both their V4 `document_hash` and the audit-record `sha256`; `document_audit.json` reports integrity `pass` and status `pending_review`. This proves byte consistency with the stored records, not authenticity or policy currency.
- **Semantic support:** all 27 stored passages occur in the specified source/page. That text-match check does not by itself prove that the claim has all qualifiers or that a passage entails a broader paraphrase. The claim notes below discuss scope.
- **Policy currency:** no live source check was made. The saved AIF web pages display Last updated on 24 October 2026; this is a date stated by the saved page, not independent confirmation that the current rules are in force. The PDF cover says revised September 2024. The Guidelines' listed loan-disbursement schedule ended by FY 2025-26, before the 2026-11-30 retrieval; whether it was extended or superseded is unresolved.

## Summary of dependent claims

| Source | Dependent claim count |
|---|---:|
| Scheme Guidelines for Central Sector Scheme of Financing Facility under Agriculture Infrastructure Fund - `https://agriinfra.dac.gov.in/Content/DocAttachment/FINALSchemeGuidelinesAIF.pdf` | 10 |
| FAQs / Frequently asked questions - `https://agriinfra.dac.gov.in/Home/FAQs` | 15 |
| Scheme Overview - `https://agriinfra.dac.gov.in/Home/SchemeOverview` | 2 |
| **Total** | **27** |

### Cross-document consistency and unresolved policy questions

1. **APMC extension:** Overview section and Guidelines section 1 (PDF p.3) agree that the benefit was extended to APMCs following the 1 February 2021 budget announcement and Cabinet-approved modification.
2. **Secondary processing:** FAQ Q22 and Guidelines section 6 (PDF pp.7-8) are consistent on integrated primary/secondary units and exclusion of standalone secondary processing. FAQ Q22 supplies an effective cut-off: projects sanctioned on or after 29 August 2024; that is omitted from V4 claim `S05-V2-045-01`.
3. **Project limits:** FAQ Q14's 25-project rule and exception text do not fully align in scope with Guidelines section 8 (PDF p.11). The Guidelines describe the 25-project cap for private-sector entities and list additional exempt entity classes. They also expressly cap multiple projects in one location at an aggregate INR 2 crore. V4 `S05-V2-046-02` drops the FAQ's different-location condition; V4 `S05-V2-055-01` carries the FAQ exceptions but not the broader Guidelines list. This is a material clarification point, not a conclusion about which document controls.
4. **Guarantee/collateral:** Overview, FAQ Q17 and Guidelines section 5 (PDF p.6) align on guarantee availability for eligible borrowers up to INR 2 crore and Government payment of the fee. The Guidelines add the FPO guarantee facility and reimbursement path; FAQ Q17 also states fee support for a maximum of seven years. None of these passages makes coverage automatic for every loan below the ceiling.
5. **Subsidy versus convergence:** FAQ Q2 says AIF itself has no capital/margin subsidy. FAQ Q16 and Guidelines section 13 (PDF pp.12-13) allow grants/subsidies under other schemes to be converged, and capital subsidy counts as promoter contribution with a 10% minimum under the Guidelines. These are compatible when "under AIF" is kept distinct from "available to an AIF project through another scheme."
6. **Lender selection:** FAQ Q31 says lenders choose borrower criteria under their own policy while considering viability. Guidelines section 17 (PDF p.13) adds consultation with NABARD, monitoring committees and PMUs and avoiding NPA. The FAQ claim is narrower; the documents need not conflict if the consultation requirements are read as additional scheme governance.
7. **Timelines and rates:** Overview and Guidelines state operation from 2020-21 to 2032-33 and loan disbursement in six years; the Guidelines specify completion by FY 2025-26. AIF web pages in the local snapshot display an October 2026 update date, but no local record explains the post-FY2025-26 disbursement status. FAQ Q1 mentions a 9% ROI cap while Guidelines section 11 (PDF p.12) describes a negotiated/circulated lending-rate cap without a numeric 9% value; confirm whether the FAQ figure remains operative.
8. **Application steps:** FAQ Q27/Q28/Q29/Q32 gives operational sequencing (PMU verification, automatic routing, bank formalities, a 75-day no-action option, and rejection/fresh application for a bank change). The stored claims reproduce individual steps, but the exact start point for the 75-day clock and interaction with required bank rejection should be clarified.

### Questions for official clarification

- Is the 25-project limit restricted to private-sector applicants? Which entity classes are exempt, including direct cooperatives, FPOs and SHGs that appear in Guidelines section 8 but not the FAQ Q14 exception sentence?
- Does the INR 2 crore benefit cap apply per project or per location when an entity has multiple projects at the same location? How should "different location" and the distinct LGD code test be applied?
- Does a 75-day no-action bank-change option start on verification, after the verification SMS, or another event? Must the selected/current bank reject the application before the fresh application in every such case?
- Is the 9% ROI cap in FAQ Q1 still operative, and how does it relate to the negotiated lending-rate cap in Guidelines section 11?
- For FAQ Q17's fee payment "for a maximum period of 7 Years," what is the applicable duration and is it identical for the CGTMSE and FPO guarantee routes?
- Does the integrated secondary-processing eligibility cutoff of 29 August 2024 remain controlling, and are there subsequent amendments to project eligibility?
- Given the Guidelines' end-FY2025-26 loan-disbursement timetable, what later official amendment or notice governs disbursement after that date while the scheme is stated to operate through 2032-33?
- Should FAQ Q31's "own policy" selection criteria be read subject to the consultations and NPA-avoidance criteria in Guidelines section 17?

## Source 1 - AIF Scheme Overview

**Source ID:** `SRC-SCH039-8473140ce757`  
**Scheme / title:** SCH039 - Scheme Overview  
**Publisher:** Department of Agriculture & Farmers Welfare, Government of India (saved page banner/footer)  
**Type:** HTML webpage, one captured page  
**URL:** https://agriinfra.dac.gov.in/Home/SchemeOverview  
**Available date/version:** The saved page footer says Last updated on 24 October 2026; this is a page-update assertion, not a policy publication/effective date.  
**Retrieval date:** 2026-11-30T13:22:15.940794+00:00 (from `document_audit.json`)  
**Dependent claims:** 2  
**Local file / hash:** `data/scheme_collection/raw/8473140ce7572b62f354f3a2e45d78e6c9fec700b21d77b194d2dcc6bb8165c4.html`; recomputed `8473140ce7572b62f354f3a2e45d78e6c9fec700b21d77b194d2dcc6bb8165c4` ; matches V4 and document audit: **yes**  
**Audit status:** `pending_review`; integrity `pass`; issues `[]`  
**Purpose and coverage:** High-level scheme overview: origin and financing facility, extension to APMCs, broad credit-guarantee and interest-subvention arrangements, scheme operating period, and objectives. It is not a complete lender/borrower operational manual.

### Claim-by-claim evidence mapping

#### `S05-V2-043-01`

**Original V4 wording:** AIF benefits were extended to Agricultural Produce Market Committees in a budget announcement dated 1 February 2021.

**Exact supporting passage from the V4 evidence field:**

> Subsequently, in the budget announcement made on 01.02.2021, it was decided to extend the benefit of the scheme to APMCs.

**Source location:** Scheme Overview section, APMC extension paragraph (stored V4 page 1).

**Review observation:** The overview directly supports this historical statement. Guidelines section 1 (PDF p.3) independently repeats the 1 February 2021 budget-announcement extension to APMCs and Cabinet-approved modifications.

#### `S05-V2-048-01`

**Original V4 wording:** AIF credit-guarantee coverage is available to eligible borrowers for loans up to INR 2 crore.

**Exact supporting passage from the V4 evidence field:**

> Credit guarantee coverage will be available for eligible borrowers from this financing facility under Credit Guarantee Fund Trust for Micro and Small Enterprises (CGTMSE) scheme for loans up to ₹ 2 crore.

**Source location:** Scheme Overview section, credit-guarantee paragraph (stored V4 page 1).

**Review observation:** The overview supports availability for eligible borrowers up to INR 2 crore under CGTMSE. The same paragraph says the Government pays the fee and describes an alternative FPO guarantee facility under the FPO promotion scheme. Guidelines section 5 (PDF p.6) elaborates both the FPO facility and reimbursement route. The claim does not say coverage is automatic or universal; retain "eligible borrowers."

### Issues requiring human attention

- Claim `S05-V2-043-01` is historical and is independently echoed in Guidelines section 1; it does not establish the current operational status of APMCs or the scheme.
- Claim `S05-V2-048-01` captures only the guarantee ceiling/eligible-borrower concept. The same source paragraph includes Government-paid fees and an FPO-specific facility; detailed borrower/product eligibility belongs to Guidelines section 5.
- The page itself states a last-updated date of 24 October 2026, while local retrieval is 30 November 2026. A saved timestamp does not verify that the page remains current or that the statements are policy-effective.

**Recommendation -  Approve with limitations (recommendation only).** The two cited propositions are directly present and locally hash-consistent. Limit use to those narrow statements; verify the live official page/version and apply the eligible-borrower and FPO coverage limits before relying on the guarantee paragraph.

## Source 2 - AIF FAQs

**Source ID:** `SRC-SCH039-e288286a9ec4`  
**Scheme / title:** SCH039 - FAQs / Frequently asked questions  
**Publisher:** Department of Agriculture & Farmers Welfare, Government of India (saved page banner/footer)  
**Type:** HTML FAQ webpage, one captured page  
**URL:** https://agriinfra.dac.gov.in/Home/FAQs  
**Available date/version:** The saved page footer says Last updated on 24 October 2026; this is a page-update assertion, not a policy publication/effective date.  
**Retrieval date:** 2026-11-30T13:22:19.927447+00:00 (from `document_audit.json`)  
**Dependent claims:** 15  
**Local file / hash:** `data/scheme_collection/raw/e288286a9ec4572d53fa80e07d0bd87825a47fff34af1d72e96c250740afe163.html`; recomputed `e288286a9ec4572d53fa80e07d0bd87825a47fff34af1d72e96c250740afe163` ; matches V4 and document audit: **yes**  
**Audit status:** `pending_review`; integrity `pass`; issues `[]`  
**Purpose and coverage:** Operational question-and-answer page covering benefits, eligible entities, online application and DPR, appraisal, loan limits, project counts, collateral/guarantee, project eligibility, application corrections, bank routing and bank changes. The page is a concise FAQ, not a substitute for the detailed Guidelines or complete eligibility/project lists.

### Claim-by-claim evidence mapping

#### `S05-V2-032-01`

**Original V4 wording:** After an AIF application is submitted, the PMU verifies it.

**Exact supporting passage from the V4 evidence field:**

> After submission, next step is application verification by PMU.

**Source location:** FAQ Q27: I submitted my application. What do I do next? (stored V4 page 1).

**Review observation:** The saved FAQ supports PMU verification as the next step. The same answer adds that verification triggers an SMS; the applicant then goes to the bank and completes formalities. This claim covers only the PMU step.

#### `S05-V2-033-01`

**Original V4 wording:** After verification, an AIF application is automatically sent to the applicant's selected bank.

**Exact supporting passage from the V4 evidence field:**

> After verification, your application goes to your selected bank automatically.

**Source location:** FAQ Q28: My application is verified. What do I do next? (stored V4 page 1).

**Review observation:** The saved FAQ says the application goes automatically to the selected bank after verification. It also tells the applicant to contact that bank and complete formalities; that follow-up is not in the claim.

#### `S05-V2-034-01`

**Original V4 wording:** An AIF applicant may be offered the option to change banks after 75 days if the application receives no action following verification.

**Exact supporting passage from the V4 evidence field:**

> If no action has been taken on your application post verification ,you will get an option to change your bank after 75 days.

**Source location:** FAQ Q32: My application is verified but bank is not taking any action. What should I do? (stored V4 page 1).

**Review observation:** The saved FAQ supports an option after 75 days without action post-verification. It does not make clear from which exact event the 75-day clock runs. Read with Q29: a bank change requires rejection by the current bank and a fresh application. Ask whether that same sequence applies to the 75-day option.

#### `S05-V2-035-01`

**Original V4 wording:** For an AIF bank change, the applicant's current bank must reject the application.

**Exact supporting passage from the V4 evidence field:**

> In case of change in bank, your current bank has to reject your application; afterwards you need to apply fresh for your preferred bank.

**Source location:** FAQ Q29: Can I change my bank/bank branch after loan sanction? (stored V4 page 1).

**Review observation:** Supported by the stored FAQ passage as a bank-change condition. Q29 separately distinguishes changing a bank from changing a branch; branch changes are handled by contacting the bank and proceeding as instructed.

#### `S05-V2-035-02`

**Original V4 wording:** After the current bank rejects the application, the applicant must submit a fresh application to the preferred bank.

**Exact supporting passage from the V4 evidence field:**

> In case of change in bank, your current bank has to reject your application; afterwards you need to apply fresh for your preferred bank.

**Source location:** FAQ Q29: Can I change my bank/bank branch after loan sanction? (stored V4 page 1).

**Review observation:** Supported by the stored FAQ passage. "Fresh" application is stated; the answer does not specify whether records/documents can be reused. Keep distinct from the branch-change route in Q29.

#### `S05-V2-038-01`

**Original V4 wording:** Applicants should address the PMU's remark and resubmit the AIF application after making the requested changes.

**Exact supporting passage from the V4 evidence field:**

> Refer to the remark made by the PMU and then resubmit your application after making required changes.

**Source location:** FAQ Q23: What does it mean when my application status says pending information? (stored V4 page 1).

**Review observation:** FAQ Q23 applies specifically to a "pending information" status: the application or DPR has missing/incorrect information. The claim omits that trigger and calls the PMU remark "requested changes"; reviewers should retain the status condition.

#### `S05-V2-039-01`

**Original V4 wording:** The AIF lending institution appraises the project and decides whether to sanction or reject the loan based on project viability.

**Exact supporting passage from the V4 evidence field:**

> The lending institute will appraise the project and decide whether to sanction the loan or reject the application based on viability of project.

**Source location:** FAQ Q6, application process / lending institute appraisal paragraph (stored V4 page 1).

**Review observation:** The FAQ attributes appraisal and sanction/rejection decision to the lending institution and says project viability is the basis. FAQ Q31 adds that lenders set eligible-borrower selection criteria under their own policies; Guidelines section 17 further requires consultation with NABARD, monitoring committees and PMUs and consideration of NPA avoidance.

#### `S05-V2-040-01`

**Original V4 wording:** To apply for an AIF loan, complete the application form available on the portal AND upload a copy of the Detailed Project Report (DPR).

**Exact supporting passage from the V4 evidence field:**

> Thereafter, you can apply for loan by filling an application form available on the portal and uploading a copy of Detailed Project Report (DPR).

**Source location:** FAQ Q6: How can I apply to AIF? (stored V4 page 1).

**Review observation:** The AND relationship is explicit: fill the portal form and upload a DPR. This is not the complete application sequence: Q6 first describes online registration with mobile/Aadhaar and OTP credentials, and then lender appraisal. Avoid implying the two actions alone guarantee an application or loan.

#### `S05-V2-044-01`

**Original V4 wording:** The Agri Infrastructure Fund Scheme does not provide a capital or margin subsidy.

**Exact supporting passage from the V4 evidence field:**

> There is no capital or margin subsidy available under Agri Infra Fund Scheme.

**Source location:** FAQ Q2: Is there any capital subsidy/margin subsidy available under AIF? (stored V4 page 1).

**Review observation:** FAQ Q2 supports no capital/margin subsidy under AIF itself. It must not be read to mean no subsidy can support an AIF project: FAQ Q16 and Guidelines section 13 (PDF pp.12-13) permit convergence with other schemes; a capital subsidy counts toward promoter contribution, with a 10% minimum project-cost contribution in the Guidelines.

#### `S05-V2-045-01`

**Original V4 wording:** Secondary-processing units integrated with primary-processing units are eligible under the expanded AIF scheme.

**Exact supporting passage from the V4 evidence field:**

> After progressive expansion of AIF scheme, secondary processing units integrated with primary processing units are now eligible under AIF .

**Source location:** FAQ Q22: What do I do if my unit has both primary and secondary processing activities? (stored V4 page 1).

**Review observation:** The claim is directionally supported but omits material scope: FAQ Q22 limits this eligibility to projects sanctioned on or after 29 August 2024 and says standalone secondary-processing units remain ineligible. Guidelines section 6 (PDF pp.7-8) lists integrated primary/secondary processing and explicitly excludes standalone secondary processing. Preserve the date and exclusion in any claim intended to state the full rule.

#### `S05-V2-046-01`

**Original V4 wording:** An AIF applicant may establish up to 25 projects at different locations with distinct village or town LGD codes.

**Exact supporting passage from the V4 evidence field:**

> An applicant can put up to 25 projects in different locations (different physical boundary of a village or town having a distinct LGD (Local Government Directory) code) and each of such projects will be eligible under the scheme for loan up-to ₹ 2 crore.

**Source location:** FAQ Q14: How many projects can I put up? (stored V4 page 1).

**Review observation:** FAQ Q14 supports up to 25 projects at different locations, with each location a different physical village/town boundary and distinct LGD code. Its next sentence gives exceptions. Guidelines section 8 (PDF p.11) describes the 25-project restriction as applying to private-sector entities such as farmers, agri-entrepreneurs and start-ups, and gives a broader exception set. The claim's broad "an AIF applicant" wording may overstate who is subject to the cap.

#### `S05-V2-046-02`

**Original V4 wording:** Each eligible AIF project may receive a loan up to INR 2 crore.

**Exact supporting passage from the V4 evidence field:**

> An applicant can put up to 25 projects in different locations (different physical boundary of a village or town having a distinct LGD (Local Government Directory) code) and each of such projects will be eligible under the scheme for loan up-to ₹ 2 crore.

**Source location:** FAQ Q14: How many projects can I put up? (stored V4 page 1).

**Review observation:** The quoted FAQ sentence links the INR 2 crore amount to each of the projects in different locations. Guidelines section 8 (PDF p.11) says multiple projects in one location have an overall INR 2 crore cap, while projects in different locations can each have a loan up to INR 2 crore. The claim omits the location condition and could be read too broadly.

#### `S05-V2-049-01`

**Original V4 wording:** Under AIF, collateral is not required for eligible loans up to INR 2 crore.

**Exact supporting passage from the V4 evidence field:**

> For loans upto ₹2 crores, Credit guarantee coverage will be available for eligible borrowers under Credit Guarantee Fund Trust for Micro and Small Enterprises (CGTMSE) scheme, hence no collateral is required.

**Source location:** FAQ Q17: What is the collateral requirement for loan? (stored V4 page 1).

**Review observation:** FAQ Q17 supports no collateral for loans up to INR 2 crore because guarantee coverage is available to eligible borrowers under CGTMSE. It also states that the Government pays the coverage fee for a maximum of seven years. The claim's "eligible loans" is less precise than "eligible borrowers"; it should not imply every borrower/loan under the amount ceiling is covered.

#### `S05-V2-053-01`

**Original V4 wording:** AIF participating lending institutions set borrower-selection criteria under their own policies while considering project viability.

**Exact supporting passage from the V4 evidence field:**

> Participating lending institutions will decide criteria for selection of eligible borrower as per their own policy, keeping in mind the viability of the projects.

**Source location:** FAQ Q31: What are the criteria for selection of eligible borrowers? (stored V4 page 1).

**Review observation:** FAQ Q31 supports lender discretion under its own policy while considering project viability. Guidelines section 17 (PDF p.13) adds consultation with NABARD, monitoring committees and PMUs, and avoiding NPA. Not necessarily contradictory, but the FAQ alone is incomplete for the full selection process.

#### `S05-V2-055-01`

**Original V4 wording:** AIF's 25-project limit does not apply to State agencies, national and State federations of cooperatives, federations of FPOs, or federations of SHGs.

**Exact supporting passage from the V4 evidence field:**

> Limitation of 25 projects is not applicable to state agencies, national and state federations of cooperatives, federations of FPOs and federation of SHGs.

**Source location:** FAQ Q14, exception sentence on the 25-project limitation (stored V4 page 1).

**Review observation:** The claim accurately reflects FAQ Q14's exception list. Guidelines section 8 (PDF p.11) gives a broader set, expressly including cooperatives, FPOs and SHGs in addition to the listed federations and state agencies. This difference should be resolved before treating the FAQ exception list as exhaustive.

### Issues requiring human attention

- Claim `S05-V2-045-01` omits the 29 August 2024 sanction-date cutoff and the explicit standalone-secondary exclusion in FAQ Q22.
- Claims `S05-V2-046-01`, `S05-V2-046-02`, and `S05-V2-055-01` need the FAQ's own location/entity context and reconciliation with Guidelines section 8: private-sector scope, same-location aggregate cap, and broader exception set.
- Claim `S05-V2-049-01` should state that the protection is for eligible borrowers under the specified guarantee route; FAQ Q17 also gives a maximum seven-year fee-support period.
- Claim `S05-V2-053-01` gives the FAQ's own-policy/viability summary but does not capture the consultation and NPA-avoidance terms in Guidelines section 17.
- Claim `S05-V2-044-01` must distinguish the absence of an AIF-funded capital/margin subsidy from permitted convergence with other schemes.
- Claim `S05-V2-040-01` captures the AND between portal form and DPR upload, but not prior online registration/OTP or later appraisal; do not represent it as sufficient for sanction.
- Claims `S05-V2-032-01` through `S05-V2-039-01` are operational steps whose context matters. Q23 applies to a pending-information status; Q27 adds SMS/bank formalities; Q28 directs the applicant to contact the bank; Q29 distinguishes bank from branch change; Q32 leaves the 75-day clock's start event unstated.
- The FAQ footer's 24 October 2026 "Last updated" date is the only local page-date evidence; it does not independently establish current policy. `document_audit.json` is dated 30 November 2026 and leaves the source pending review.

**Recommendation -  Hold (recommendation only).** Stored passages are text-present and support the central propositions, but several claims omit material scope and FAQ/Guidelines differences affect project caps, exemptions, secondary-processing conditions and lender criteria. Obtain official clarification and check for a post-October-2026 version before source approval.

## Source 3 - AIF Scheme Guidelines

**Source ID:** `SRC-SCH039-5c8e75a3e2ec`  
**Scheme / title:** SCH039 - Scheme Guidelines for Central Sector Scheme of Financing Facility under Agriculture Infrastructure Fund  
**Publisher:** Department of Agriculture & Farmers Welfare, Ministry of Agriculture & Farmers Welfare, Government of India (PDF cover)  
**Type:** PDF scheme guidelines, 18 physical pages  
**URL:** https://agriinfra.dac.gov.in/Content/DocAttachment/FINALSchemeGuidelinesAIF.pdf  
**Available date/version:** Cover states Revised Scheme Guidelines - September 2024. PDF metadata creation/modification timestamp is 13 September 2024; that timestamp is not treated as a policy date.  
**Retrieval date:** 2026-11-30T13:22:21.863669+00:00 (from `document_audit.json`)  
**Dependent claims:** 10  
**Local file / hash:** `data/scheme_collection/raw/5c8e75a3e2ecfd0aea93ff04abf29788d20b26cf05148f3d12a214f3c9e665da.pdf`; recomputed `5c8e75a3e2ecfd0aea93ff04abf29788d20b26cf05148f3d12a214f3c9e665da` ; matches V4 and document audit: **yes**  
**Audit status:** `pending_review`; integrity `pass`; issues `[]`  
**Purpose and coverage:** Detailed revised Central Sector Scheme guidelines: rationale/objectives, implementation period, budgetary support, eligible projects and beneficiaries, per-entity/location project limits, participating institutions, interest-rate governance, project-management/PMU roles, convergence, monitoring, PFMS and borrower selection. The complete 18-page local PDF was inspected.

### Claim-by-claim evidence mapping

#### `S05-V2-058-01`

**Original V4 wording:** The AIF document identifies interest subvention as a way to support priority-sector lending for currently unviable projects.

**Exact supporting passage from the V4 evidence field:**

> Government - Government will be able to direct priority sector lending in the currently unviable projects by supporting through interest subvention, incentive through convergence and credit guarantee.

**Source location:** PDF p.4, printed p.4, section 3 Objectives of the Scheme, subsection b Government (stored V4 page 4).

**Review observation:** The exact sentence supports interest subvention as one of three Government support routes. It is an objective/rationale statement about directing priority-sector lending, not an individual entitlement or a promise that a specific project is currently unviable.

#### `S05-V2-058-02`

**Original V4 wording:** The AIF document identifies incentives through convergence as a way to support priority-sector lending for currently unviable projects.

**Exact supporting passage from the V4 evidence field:**

> Government - Government will be able to direct priority sector lending in the currently unviable projects by supporting through interest subvention, incentive through convergence and credit guarantee.

**Source location:** PDF p.4, printed p.4, section 3 Objectives of the Scheme, subsection b Government (stored V4 page 4).

**Review observation:** The exact sentence supports convergence incentives as one of three Government support routes. It is an objective/rationale statement, not a guarantee of a grant for a particular applicant.

#### `S05-V2-058-03`

**Original V4 wording:** The AIF document identifies credit guarantees as a way to support priority-sector lending for currently unviable projects.

**Exact supporting passage from the V4 evidence field:**

> Government - Government will be able to direct priority sector lending in the currently unviable projects by supporting through interest subvention, incentive through convergence and credit guarantee.

**Source location:** PDF p.4, printed p.4, section 3 Objectives of the Scheme, subsection b Government (stored V4 page 4).

**Review observation:** The exact sentence supports credit guarantee as one of three Government support routes. It is an objective/rationale statement, not proof that every borrower/project receives a guarantee; eligibility and limits are detailed in section 5.

#### `S05-V2-061-01`

**Original V4 wording:** The AIF source states that reduced post-harvest inefficiencies lead to a larger share of produce reaching the market and hence to better quality and prices for consumers.

**Exact supporting passage from the V4 evidence field:**

> Consumers - With reduced inefficiencies in post-harvest ecosystem, key benefit for consumers will be a larger share of produce reaching the market and hence, better quality and prices.

**Source location:** PDF p.5, printed p.5, section 3 Objectives of the Scheme, subsection e Consumers (stored V4 page 5).

**Review observation:** The sentence is explicitly a stated expected consumer benefit in the scheme objectives. It supports the source's causal rationale; it is not an observed outcome or a guarantee of market quality/prices.

#### `S05-V2-063-01`

**Original V4 wording:** Central or State government agencies and local bodies may structure viable projects on their own or as PPP projects to attract investment in agricultural infrastructure.

**Exact supporting passage from the V4 evidence field:**

> - Central/State Government Agencies or local bodies will be able to structure viable projects on their own or PPP projects for attracting investment in agriculture infrastructure.

**Source location:** PDF p.5, printed p.5, section 3 Objectives of the Scheme, subsection b Government (stored V4 page 5).

**Review observation:** The exact sentence supports the stated role of central/state agencies or local bodies in structuring viable projects themselves or as PPPs to attract investment. This is an objective/possible role, not an eligibility or financing guarantee.

#### `S05-V2-065-01`

**Original V4 wording:** The listed commercial and cooperative banks, RRBs, small-finance banks, NBFCs, and NCDC may participate in the AIF facility after signing an MoU with NABARD/DA&FW.

**Exact supporting passage from the V4 evidence field:**

> 9 Participating institutions All scheduled commercial banks scheduled cooperative banks, Regional Rural Banks (RRBs), Small Finance Banks, Non-Banking Financial Companies (NBFCs) and National Cooperative Development Corporation (NCDC) may participate to provide this financing facility, after signing of Memorandum of Understanding (MoU) with National Bank for Agriculture & Rural Development (NABARD)/DA&FW.

**Source location:** PDF p.11, printed p.11, section 9 Participating institutions (stored V4 page 11).

**Review observation:** The list is conditional: the named institutions "may participate" after signing an MoU with NABARD/DA&FW. The candidate says commercial/cooperative banks but omits "scheduled"; retain the scheduled-bank qualifiers to avoid widening the class.

#### `S05-V2-067-01`

**Original V4 wording:** Central and State PMUs prepare AIF project reports with indicative unit costs to guide beneficiaries and lending entities.

**Exact supporting passage from the V4 evidence field:**

> Project reports with indicative unit costs will be prepared by Central and State PMUs for guidance of beneficiaries and lending entities.

**Source location:** PDF p.12, printed p.12, section 12 Project Management and handholding support (stored V4 page 12).

**Review observation:** The exact text supports Central and State PMUs preparing project reports with indicative unit costs to guide beneficiaries/lending entities. The source adds that the reports are to be available on the online platform.

#### `S05-V2-069-01`

**Original V4 wording:** The National, State, and District Level Monitoring Committees are to ensure real-time monitoring AND effective feedback about implementation of the proposed scheme.

**Exact supporting passage from the V4 evidence field:**

> 14 Monitoring framework The National, State and District Level Monitoring Committees to ensure real-time monitoring and effective feed-back about the implementation of the proposed scheme.

**Source location:** PDF p.13, printed p.13, section 14 Monitoring framework (stored V4 page 13).

**Review observation:** The exact sentence places real-time monitoring AND effective implementation feedback within the committees' remit. The next sentence says committees are set up under Annexure A. Candidate preserves both outcomes; this is not evidence that every committee independently performs all feedback activity.

#### `S05-V2-071-01`

**Original V4 wording:** The District Monitoring Committee and the lending entity ensure that current information about geotagged assets is available on the online portal.

**Exact supporting passage from the V4 evidence field:**

> The District Monitoring Committee and respective lending entity shall ensure that updated information on such geo tagged assets is available on the online portal.

**Source location:** PDF p.13, printed p.13, section 14 Monitoring framework (stored V4 page 13).

**Review observation:** The exact source identifies both the District Monitoring Committee and respective lending entity as responsible for ensuring updated geo-tagged-asset information on the online portal. "Current information" is a reasonable paraphrase of "updated information."

#### `S05-V2-072-01`

**Original V4 wording:** AIF funds disbursed by lending entities to beneficiaries must go to an Aadhaar-linked bank account.

**Exact supporting passage from the V4 evidence field:**

> Disbursal of funds by lending entities to beneficiaries under this scheme shall be in Aadhaar linked bank account.

**Source location:** PDF p.13, printed p.13, section 16 Linkage with PFMS (stored V4 page 13).

**Review observation:** Section 16 expressly concerns disbursal of funds to beneficiaries. Keep this limited to disbursement account routing; it does not establish Aadhaar-linked account as an application or eligibility condition.

### Issues requiring human attention

- The document's identity and September 2024 revision date are visible on the cover; its PDF metadata title is the generic "MergedFile," so the cover title, not that metadata title, is used here.
- Section 4 (PDF p.5) says the scheme operates 2020-21 through 2032-33, but loan disbursement was to finish by end FY2025-26. The stored record was retrieved 30 November 2026; no later amendment/status document was in scope. Current effect is unresolved.
- Section 8 (PDF p.11) is more precise than FAQ Q14: it caps multiple projects at the same location in aggregate at INR 2 crore, allows up to INR 2 crore at each different location, limits the 25-project ceiling to private-sector entities, and lists broader exempt classes. These terms are essential to interpreting claims 046-01, 046-02 and 055-01.
- Section 5 (PDF p.6) defines guarantee/fee scope, eligible borrowers, INR 2 crore ceiling and FPO alternatives. It does not state in that paragraph the FAQ's seven-year maximum guarantee-fee duration; confirm the applicable route and duration.
- Section 9 requires scheduled commercial/cooperative banks and other named lenders to sign an MoU before participation. Claim `S05-V2-065-01` should preserve "scheduled" for the bank classes.
- Section 17 (PDF p.13) adds consultation and NPA-avoidance elements to lender selection criteria; reconcile with the shorter FAQ Q31 wording.
- Section 16 states Aadhaar-linked accounts for beneficiary disbursal. Claim `S05-V2-072-01` is appropriately about disbursal only; it must not be broadened to application eligibility.

**Recommendation -  Hold (recommendation only).** The PDF is complete as a local 18-page file, hash-consistent, and directly supports the cited passages. Hold source approval until an authorized source owner confirms whether this September 2024 revision and its FY2025-26 disbursement schedule remain current or were amended.

## Claim inventory and review boundary

This report maps **27 claims**: 2 Overview, 15 FAQ, and 10 Guidelines claims. All 27 stored evidence passages were found verbatim after whitespace normalization on the cited local page. Exact passage presence is not a human source approval and does not cure omitted qualifiers.

The source checklist remains unchanged. No approval field, current-version field, content-review field, reviewer, date, or decision was entered. These are review recommendations only; the candidate labels and pending human-review statuses in V4 remain untouched.

## Verbatim contextual sections inspected

The following relevant full FAQ answers and Guidelines/overview clauses are extracted from the local source files. These passages preserve surrounding conditions for claim interpretation; they do not create additional V4 claims. Whitespace is normalized for readability.

### FAQ Q1

> 1. What are AIF benefits? For loans upto ₹2 Cr, AIF provides 3 % interest subvention with a cap of 9% on ROI ,credit guarantee support by way of payment of CGTMSE fee.

### FAQ Q2

> 2. Is there any capital subsidy/ margin subsidy available under AIF? There is no capital or margin subsidy available under Agri Infra Fund Scheme.

### FAQ Q6

> 6. How can I apply to AIF? Application process is completely online. Go to the AIF portal. Register with mobile phone number and aadhar number to receive an OTP to generate your login credentials. Thereafter, you can apply for loan by filling an application form available on the portal and uploading a copy of Detailed Project Report (DPR). This application will be verified by Central PMU at Ministry and will then be automatically received by the lending institution opted by you on the portal. The lending institute will appraise the project and decide whether to sanction the loan or reject the application based on viability of project. After the disbursal of loan, interest subvention and credit guarantee fee will be released by GOI to the lending institution based on the claim submitted by them. (A detailed video demonstrating the entire application process is available on portal in English and Hindi)

### FAQ Q14

> 14. How many projects can I put up? An applicant can put up to 25 projects in different locations (different physical boundary of a village or town having a distinct LGD (Local Government Directory) code) and each of such projects will be eligible under the scheme for loan up-to ₹ 2 crore. Limitation of 25 projects is not applicable to state agencies, national and state federations of cooperatives, federations of FPOs and federation of SHGs.

### FAQ Q16

> 16. I am eligible in another centre/scheme. Can I still avail AIF benefits? AIF scheme can be converged with any other central/state capital subsidy or subvention scheme, thus you can avail benefits under both the schemes.

### FAQ Q17

> 17. What is the collateral requirement for loan? For loans upto ₹2 crores, Credit guarantee coverage will be available for eligible borrowers under Credit Guarantee Fund Trust for Micro and Small Enterprises (CGTMSE) scheme, hence no collateral is required. The fee for this coverage will be paid by the Government for a maximum period of 7 Years.

### FAQ Q22

> 22. What do I do if my unit has both primary and secondary processing activities? After progressive expansion of AIF scheme, secondary processing units integrated with primary processing units are now eligible under AIF . This eligibility criteria applies to projects sanctioned on or after 29-August-2024 . However, standalone secondary processing units are still not eligible under AIF. For more details , visit https://agriinfra.dac.gov.in/Home/EligibleProjects

### FAQ Q23

> 23. What does it mean when my application status says ‘pending information’? It means that either your application or DPR lacks certain information or has wrong information. Refer to the remark made by the PMU and then resubmit your application after making required changes.

### FAQ Q27

> 27. I submitted my application. What do I do next? After submission, next step is application verification by PMU. When your application is verified, you will receive an SMS notifying you of the same. Thereafter, you go to your bank and complete the necessary formalities with the bank.

### FAQ Q28

> 28. My application is verified. What do I do next? After verification, your application goes to your selected bank automatically. You contact your bank and complete the necessary formalities with the bank.

### FAQ Q29

> 29. Can I change my bank/bank branch after loan sanction? In case of change in bank, your current bank has to reject your application; afterwards you need to apply fresh for your preferred bank. In case you want to change the branch, contact your bank and proceed as instructed.

### FAQ Q31

> 31. What are the criteria for selection of eligible borrowers? Participating lending institutions will decide criteria for selection of eligible borrower as per their own policy, keeping in mind the viability of the projects.

### FAQ Q32

> 32. My application is verified but bank is not taking any action. What should I do? If no action has been taken on your application post verification ,you will get an option to change your bank after 75 days. Beneficiary Corner Beneficiary Registration Benefit Under Other Schemes Common Users DCCBs MoU with Banks Scheme Guidelines Interest Rates Related Links Krishi Katha Krishi Nivesh Portal Loan Application Process Video (English) Loan Application Process Video (Hindi) Download Krishi Mapper Home | Support | FAQ | Sitemap | Website Policies | Web Information Manager This website belongs to and Website Content Managed by Department of Agriculture & Farmers Welfare Visitor Counter : Total Visitor : 3617969 | Today:6573 Last updated on 24,Oct,2026

### Overview, APMC extension paragraph

> Subsequently, in the budget announcement made on 01.02.2021, it was decided to extend the benefit of the scheme to APMCs. Accordingly, modifications in the scheme were carried out with the approval of Cabinet to make it more inclusive.

### Overview, credit guarantee paragraph

> Credit guarantee coverage will be available for eligible borrowers from this financing facility under Credit Guarantee Fund Trust for Micro and Small Enterprises (CGTMSE) scheme for loans up to ₹ 2 crore. The fee for this coverage will be paid by the Government. In case of FPOs the credit guarantee may be availed from the facility created under FPO promotion scheme of DA&FW.

### Guidelines section 1, APMC extension (PDF p.3)

> Subsequently, in the budget announcement made on 01.02.2021, it was decided to extend the benefit of the scheme to APMCs. Accordingly, modifications in the scheme were carried out with the approval of Cabinet to make it more inclusive.

### Guidelines section 3, Government objectives (PDF pp.4-5)

> b. Government - Government will be able to direct priority sector lending in the currently unviable projects by supporting through interest subvention, incentive through convergence and credit guarantee. This will initiate the cycle of innovation and 5 private sector investment in agriculture. - Due to improvements in post-harvest infrastructure, government will further be able to reduce national food wastage percentage thereby enable agriculture sector to become competitive with current global levels. - Central/State Government Agencies or local bodies will be able to structure viable projects on their own or PPP projects for attracting investment in agriculture infrastructure.

### Guidelines section 3, Consumer objective (PDF p.5)

> e. Consumers - With reduced inefficiencies in post-harvest ecosystem, key benefit for consumers will be a larger share of produce reaching the market and hence, better quality and prices. Overall, the investment via the financing facility in agriculture infrastructure will benefit all the stakeholders in the eco-system.

### Guidelines section 4, implementation period (PDF p.5)

> 4 Implementation Period of Scheme The Scheme will be operational from 2020-21 to 2032-33. Loan disbursement under the scheme will complete in six years, i.e. by the end of Financial Year 2025-26. As on 30th June 2024, ₹43,391 crores have been sanctioned, out of which ₹28,171 crores have been disbursed under the scheme. Remaining ₹71,829 crores out of ₹1 lakh crores will be disbursed during the remaining period between 2024-25 and 2025-26. Repayment period covered under the financing facility will be for a maximum period of 7 years including the moratorium period of up to 2 years.

### Guidelines section 5, interest-subvention term (PDF p.6)

> All loans under this financing facility will have interest subvention of 3% per annum up to a limit of ₹ 2 crore. This subvention will be available for a maximum period of 7 years. In case of loans beyond ₹ 2 crore, then interest subvention will be limited up to ₹ 2 crore.

### Guidelines section 5, credit-guarantee term (PDF p.6)

> Credit guarantee coverage will be available for eligible borrowers from this financing facility under Credit Guarantee Fund Trust for Micro and Small Enterprises (CGTMSE) scheme for a loan up to ₹ 2 crore. The fee for this coverage will be paid by the Government. In case of FPOs the credit guarantee may be availed from the facility created under FPO promotion scheme of DA&FW and NABSanrakshan Trustee Company Pvt. Ltd. However, FPOs are also eligible for reimbursement of credit guarantee fee under AIF.

### Guidelines section 6, integrated-processing entry (PDF p.7)

> Integrated primary and secondary processing activities**(See table1)

### Guidelines section 6, standalone-processing exclusion (PDF p.8)

> **Note 3: Standalone secondary processing infrastructures are not eligible. #

### Guidelines section 8, project-count/location rules (PDF p.11)

> 8 Number of Projects per entity eligible under the scheme Interest subvention for a loan upto ₹2 crore in one location is eligible under the scheme. Multiple projects in one location are also eligible with an overall cap of ₹2 crore. ln case, one eligible entity puts up projects in different locations then all such projects will be eligible under the scheme for loan upto ₹2 crore. However, for a private sector entity, such as farmer, agri entrepreneur, start-up there will be a limit of maximum of 25 such projects. This limitation of 25 projects will not be applicable to state agencies, cooperatives, national and state federations of cooperatives, FPOs, federations of FPOs, SHGs and federation of SHGs. Location will mean physical boundary of a village or town having a distinct LGD (Local Government Directory) code. Each of such projects should be in a location having a separate LGD (Local Government Directory) Code. For APMCs, multiple projects of different infrastructure types can be sanctioned in its designated market area. ln such cases, interest subvention for a loan upto₹ 2 Crore will be provided for each project of different infrastructure types e.g. cold storage, sorting, grading and assaying units, silos, etc. within the designated market area of the APMC.

### Guidelines section 9, participating institutions (PDF p.11)

> 9 Participating institutions All scheduled commercial banks scheduled cooperative banks, Regional Rural Banks (RRBs), Small Finance Banks, Non-Banking Financial Companies (NBFCs) and National Cooperative Development Corporation (NCDC) may participate to provide this financing facility, after signing of Memorandum of Understanding (MoU) with National Bank for Agriculture & Rural Development (NABARD)/DA&FW.

### Guidelines section 12, project reports (PDF p.12)

> Project reports with indicative unit costs will be prepared by Central and State PMUs for guidance of beneficiaries and lending entities. Such project reports shall be available on online platform.

### Guidelines section 13, convergence (PDF pp.12-13)

> 13 Convergence Any grant or subsidy available under any present or future scheme of Central/State government can be availed for projects under this financing facility, e.g. MIDH, PMFME, 13 SMAM, Gobar-Dhan, PMKSY, AMI, PACS as MSC, RKVY, PM-KUSUM (A, B and C), PMEGP etc. In cases of capital subsidy such amount shall be considered as promoter’s contribution. However, a minimum of 10% of the project cost shall be mandatory as promoter’s contribution.

### Guidelines section 14, monitoring and geo-tagging (PDF p.13)

> 14 Monitoring framework The National, State and District Level Monitoring Committees to ensure real-time monitoring and effective feed-back about the implementation of the proposed scheme. The Committees will be set up as per Annexure-A. All assets created under this financing facility shall be geo tagged. The District Monitoring Committee and respective lending entity shall ensure that updated information on such geo tagged assets is available on the online portal.

### Guidelines section 16, beneficiary disbursal (PDF p.13)

> 16 Linkage with PFMS Interest subvention and credit guarantee support will be released to Banks and lendinginstitutions through PFMS. Disbursal of funds by lending entities to beneficiaries under this scheme shall be in Aadhaar linked bank account.

### Guidelines section 17, borrower selection (PDF p.13)

> 17 Criteria for selection of Eligible Borrower Lending institutions will decide criteria for selection of eligible borrower in consultation with NABARD and monitoring committees, PMUs and keeping in mind the viability of the projects and to avoid NPA.

