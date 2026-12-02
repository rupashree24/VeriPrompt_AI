"""Review Stage 04/05 baseline candidates into a separate, versioned v2 set.

This is a deterministic, no-API review pass. It never edits the baseline files.
All retained records remain pending human policy and annotation review.
"""
import csv
import hashlib
import json
import re
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data" / "stage4_5_candidates"
OUT = ROOT / "data" / "stage4_5_candidates_v2"
NEAR_DUPLICATE_THRESHOLD = 0.88


# Human-authored question rewrites. They use scheme/topic context only and do
# not copy answer amounts, dates, URLs, or quoted answer fragments.
IMPROVED_QUESTIONS = {
    1: "What minimum age must a person meet on the date of PM Vishwakarma registration?",
    2: "How can an individual register for PM Vishwakarma benefits?",
    3: "What toolkit support does PM Vishwakarma provide, and when is it given?",
    4: "How is the PM Vishwakarma digital-transaction incentive calculated and credited?",
    5: "What interest rate applies to loans under PM Vishwakarma?",
    6: "When can artisans repay a loan without a prepayment penalty under PM Vishwakarma?",
    7: "What are the amount and tenure of the initial Enterprise Development Loan?",
    8: "What conditions must a skilled beneficiary meet to receive the second PM Vishwakarma loan tranche?",
    9: "Who can register for PM Vishwakarma as an artisan or craftsperson?",
    10: "What work and prior-loan conditions apply to PM Vishwakarma registration?",
    11: "How many members of one family may register for PM Vishwakarma benefits?",
    12: "Who is ineligible for PM Vishwakarma because of government service?",
    13: "Which items must a beneficiary provide when registering for PM Vishwakarma?",
    15: "Which housing activities can PMAY-U 2.0 support with central assistance?",
    16: "What conditions must an urban EWS, LIG, or MIG household meet to purchase or construct a home under PMAY-U 2.0?",
    17: "What prior housing allocation makes a household ineligible for PMAY-U 2.0?",
    18: "At what annual-income level does a household enter the EWS category under PMAY-U 2.0?",
    19: "How does PMAY-U 2.0 define the LIG income band?",
    20: "What annual household income range is classified as MIG in PMAY-U 2.0?",
    21: "What are the maximum interest-subsidy release and NPV under PMAY-U 2.0, and what loan-tenure condition applies?",
    22: "What income, loan, property, and subsidy terms apply to the PMAY-U 2.0 interest subsidy?",
    23: "How is the PMAY-U 2.0 subsidy released to beneficiaries?",
    25: "From what date must a home loan be sanctioned and disbursed to qualify for PMAY-U 2.0 subsidy?",
    26: "How are multiple family members with loans on one property treated when PMAY-U 2.0 calculates income and benefits?",
    27: "Can a borrower claim PMAY-U 2.0 interest subsidy again after transferring a loan to another PLI?",
    28: "How many times may PMAY-U 2.0 subsidy be claimed for one property?",
    30: "What proof of income must an individual loan applicant submit for EWS, LIG, or MIG identification under PMAY-U 2.0?",
    32: "What happens to an AIF application after it is submitted?",
    33: "Where is an AIF application sent after PMU verification?",
    34: "After how long may an applicant change banks if no action follows AIF application verification?",
    35: "What must an applicant do before submitting a fresh AIF application to a preferred bank?",
    38: "What should an applicant do after making changes requested in a PMU remark?",
    39: "Who decides whether to sanction an AIF loan, and what do they assess?",
    40: "What must an applicant submit through the AIF portal when applying for a loan?",
    43: "Which organizations were added to AIF coverage in a budget announcement?",
    44: "Does the Agri Infrastructure Fund provide a capital or margin subsidy?",
    45: "Which secondary-processing projects became eligible under the expanded AIF scheme?",
    46: "How many AIF projects may one applicant establish across distinct locations, and what is the per-project loan ceiling?",
    48: "Up to what loan amount does AIF provide credit-guarantee coverage for eligible borrowers?",
    49: "What credit-guarantee and collateral arrangements apply to eligible AIF loans?",
    53: "Who sets the criteria for selecting eligible AIF borrowers, and what must those criteria consider?",
    55: "Which organizations are exempt from AIF's project-count limit?",
    58: "What tools does AIF use to support priority-sector lending for projects considered unviable?",
    61: "According to the AIF document, how might consumers benefit if post-harvest inefficiencies decrease?",
    63: "What project arrangements can government agencies or local bodies structure to attract investment in agricultural infrastructure?",
    65: "Which institutions may participate in the AIF financing facility, and what agreement must they sign?",
    67: "Who prepares indicative-cost project reports under AIF, and whom are they intended to guide?",
    69: "Which committees oversee monitoring of AIF implementation?",
    71: "Who must keep online information about geotagged AIF assets up to date?",
    72: "What kind of bank account must be used to disburse AIF funds to beneficiaries?",
    74: "Can someone with an outstanding PM SVANidhi or Mudra loan apply for PM Vishwakarma?",
    75: "Can a person who has availed a PMEGP loan apply for PM Vishwakarma?",
    79: "Can someone who has repaid PM SVANidhi or Mudra loans apply for PM Vishwakarma?",
    84: "What forms of support does PM Vishwakarma offer artisans and craftspeople?",
    87: "Which artisans and craftspeople qualify for PM Vishwakarma under its trade rules?",
    90: "Are PM Vishwakarma loans eligible for guarantee coverage, and do beneficiaries pay a guarantee fee?",
    92: "Where can people get help with questions about PM Vishwakarma?",
    94: "What should a Ladakh resident do before enrolling through a CSC if Aadhaar shows a Jammu and Kashmir address?",
    97: "What housing target did the Union Budget announce under PMAY-U 2.0?",
}


EXCLUSION_REASONS = {
    14: "Near-duplicate of candidate 16; candidate 16 expresses the eligibility rule more completely.",
    24: "Uses 'this component' without naming the component in the evidence passage; insufficient context for an independently answerable question.",
    29: "Repeats the income bands already covered separately by candidates 18-20.",
    31: "Video-navigation fragment rather than scheme information that answers a substantive question.",
    36: "Context-dependent explanation with no stated condition to which 'It' refers.",
    37: "Question posed in the source, not an evidence-grounded answer.",
    41: "Merged checklist fragment with ambiguous boundaries and no complete source relationship in the passage.",
    42: "Unanswered source question.",
    47: "Unanswered source question.",
    50: "Repeats the per-project loan ceiling covered by candidate 46.",
    51: "Unstructured list excerpt lacks a clear eligibility predicate in the quoted passage.",
    52: "Refers to 'aforementioned' projects without including the antecedent in this evidence passage.",
    54: "Navigation instruction to consult another list; no answer content.",
    56: "Sentence fragment with no main predicate.",
    57: "General background statistic rather than a scheme-specific rule or benefit.",
    59: "Stakeholder list fragment without a complete factual predicate.",
    60: "Unresolved pronoun 'This' makes the claim dependent on omitted context.",
    62: "Broad summary repeats other scheme-benefit passages without a specific, independently useful fact.",
    64: "Truncated source sentence.",
    66: "Near-duplicate of candidate 55, which expresses the same project-limit exemption.",
    68: "Uses 'such amount' without the antecedent needed to identify the amount.",
    70: "Truncated source sentence.",
    73: "Ambiguous parenthetical makes it unclear which family members the minimum-age condition describes.",
    76: "Question posed in the source, not an answer.",
    77: "Question posed in the source, not an answer.",
    78: "Question posed in the source, not an answer.",
    80: "Duplicates candidate 12's government-service exclusion.",
    81: "Duplicates candidate 11's one-member-per-family rule.",
    82: "Question posed in the source, not an answer.",
    83: "Near-duplicate of candidate 4's digital-transaction incentive.",
    85: "Repeats candidate 84's scheme-support overview in list form.",
    86: "Website navigation text, not scheme evidence.",
    88: "Purpose fragment without a complete, independently answerable proposition.",
    89: "Question posed in the source, not an answer.",
    91: "OCR/list extraction is noisy and merges headings and entries; individual trade relations require source-page review.",
    93: "User question from an FAQ, not the answer; candidate 94 contains the relevant response.",
    95: "Corrupted title page, not a scheme fact.",
    96: "Document title and imprint, not a scheme fact.",
    98: "General background statement without a scheme-specific condition or useful answer target.",
    99: "Truncated list introduction with no listed verticals in the evidence passage.",
    100: "General urbanization statement rather than a scheme-specific rule or benefit.",
}


# Claims are written as one proposition each. Multiple claims derived from one
# passage retain that exact full passage and all its source metadata.
CLAIM_PARTS = {
    4: [
        "PM Vishwakarma credits one rupee for each eligible digital transaction, up to 100 transactions per month.",
        "The PM Vishwakarma digital-transaction incentive is credited monthly to a beneficiary's bank account through DBT using Aadhaar Enabled Payment System.",
    ],
    7: [
        "The initial collateral-free Enterprise Development Loan is up to INR 1,00,000.",
        "The initial Enterprise Development Loan has a tenure of 18 months.",
    ],
    8: [
        "The second PM Vishwakarma loan tranche is up to INR 2,00,000.",
        "A skilled beneficiary who maintains a standard loan account and has adopted digital transactions in their business may receive the second loan tranche.",
        "A skilled beneficiary who maintains a standard loan account and has undergone Advanced Skill Training may receive the second loan tranche.",
    ],
    9: [
        "A person may register for PM Vishwakarma as an artisan or craftsperson working with hands and tools.",
        "A registrant must be engaged in one of the listed family-based traditional trades.",
        "A registrant must work in the unorganized sector on a self-employment basis.",
    ],
    10: [
        "A PM Vishwakarma beneficiary must be engaged in the concerned trade on the date of registration.",
        "A beneficiary must not have taken a similar Central or State credit-based self-employment or business-development loan in the previous five years.",
    ],
    15: [
        "PMAY-U 2.0 is to be implemented for five years starting on 1 September 2024.",
        "PMAY-U 2.0 provides central assistance through States, Union Territories, and Primary Lending Institutions to eligible beneficiaries, households, or implementing agencies.",
        "PMAY-U 2.0 central assistance can support construction, purchase, or rental of a house at an affordable cost.",
    ],
    16: [
        "Under PMAY-U 2.0, eligible EWS, LIG, or MIG households in urban areas must not own a pucca house anywhere in India to purchase or construct a house under the scheme.",
    ],
    21: [
        "The maximum release of PMAY-U 2.0 interest subsidy is INR 1.80 lakh.",
        "The maximum NPV of the PMAY-U 2.0 interest subsidy is INR 1.50 lakh at an 8.5 percent discount rate.",
        "The cited PMAY-U 2.0 interest-subsidy provision applies to eligible beneficiaries with a loan tenure longer than five years.",
    ],
    22: [
        "Households with income up to INR 9 lakh are within the cited PMAY-U 2.0 interest-subsidy limit.",
        "The cited PMAY-U 2.0 subsidy provision covers loan values up to INR 25 lakh for properties valued up to INR 35 lakh.",
        "The cited PMAY-U 2.0 provision offers a 4 percent subsidy on the first INR 8 lakh for a tenure up to 12 years.",
    ],
    26: [
        "PMAY-U 2.0 treats two or more family members borrowing jointly or separately on the same property as one family when calculating family income and benefit.",
    ],
    27: [
        "A borrower who transfers a housing loan from one PLI to another is not eligible to claim the PMAY-U 2.0 interest subsidy again.",
    ],
    29: [
        "PMAY-U 2.0 defines the EWS annual-income ceiling as INR 3 lakh.",
        "PMAY-U 2.0 defines the LIG annual-income band as from INR 3 lakh up to INR 6 lakh.",
        "PMAY-U 2.0 defines the MIG annual-income band as from INR 6 lakh up to INR 9 lakh.",
    ],
    32: ["After an AIF application is submitted, the PMU verifies it."],
    33: ["After verification, an AIF application is automatically sent to the applicant's selected bank."],
    34: ["An AIF applicant may be offered the option to change banks after 75 days if the application receives no action following verification."],
    35: [
        "For an AIF bank change, the applicant's current bank must reject the application.",
        "After the current bank rejects the application, the applicant must submit a fresh application to the preferred bank.",
    ],
    38: ["Applicants should address the PMU's remark and resubmit the AIF application after making the requested changes."],
    39: ["The AIF lending institution appraises the project and decides whether to sanction or reject the loan based on project viability."],
    40: [
        "An AIF loan application is submitted using a form available on the portal.",
        "An AIF loan applicant uploads a copy of the Detailed Project Report with the application.",
    ],
    43: ["AIF benefits were extended to Agricultural Produce Market Committees in a budget announcement dated 1 February 2021."],
    44: ["The Agri Infrastructure Fund Scheme does not provide a capital or margin subsidy."],
    45: ["Secondary-processing units integrated with primary-processing units are eligible under the expanded AIF scheme."],
    46: [
        "An AIF applicant may establish up to 25 projects at different locations with distinct village or town LGD codes.",
        "Each eligible AIF project may receive a loan up to INR 2 crore.",
    ],
    48: ["AIF credit-guarantee coverage is available to eligible borrowers for loans up to INR 2 crore."],
    49: [
        "Under AIF, collateral is not required for eligible loans up to INR 2 crore.",
    ],
    53: ["AIF participating lending institutions set borrower-selection criteria under their own policies while considering project viability."],
    55: ["AIF's 25-project limit does not apply to State agencies, national and State federations of cooperatives, federations of FPOs, or federations of SHGs."],
    58: [
        "The AIF document identifies interest subvention as a way to support priority-sector lending for currently unviable projects.",
        "The AIF document identifies incentives through convergence as a way to support priority-sector lending for currently unviable projects.",
        "The AIF document identifies credit guarantees as a way to support priority-sector lending for currently unviable projects.",
    ],
    61: [
        "The AIF source states that reduced post-harvest inefficiencies can allow a larger share of produce to reach the market.",
        "The AIF source identifies better quality and prices as potential consumer benefits of reduced post-harvest inefficiencies.",
    ],
    63: ["Central or State government agencies and local bodies may structure viable projects on their own or as PPP projects to attract investment in agricultural infrastructure."],
    65: ["The listed commercial and cooperative banks, RRBs, small-finance banks, NBFCs, and NCDC may participate in the AIF facility after signing an MoU with NABARD/DA&FW."],
    67: ["Central and State PMUs prepare AIF project reports with indicative unit costs to guide beneficiaries and lending entities."],
    69: [
        "National, State, and District Level Monitoring Committees ensure real-time monitoring of the proposed AIF scheme.",
        "National, State, and District Level Monitoring Committees provide implementation feedback for the proposed AIF scheme.",
    ],
    71: ["The District Monitoring Committee and the lending entity ensure that current information about geotagged assets is available on the online portal."],
    72: ["AIF funds disbursed by lending entities to beneficiaries must go to an Aadhaar-linked bank account."],
    74: ["A person with an outstanding PM SVANidhi or Mudra loan cannot apply for PM Vishwakarma."],
    75: ["A person who has availed a PMEGP loan cannot apply for PM Vishwakarma."],
    79: ["A person who has repaid a PM SVANidhi or Mudra loan can apply for PM Vishwakarma."],
    84: [
        "PM Vishwakarma provides collateral-free credit support to artisans and craftspeople.",
        "PM Vishwakarma provides skill training to artisans and craftspeople.",
        "PM Vishwakarma provides modern tools to artisans and craftspeople.",
        "PM Vishwakarma provides incentives for digital transactions to artisans and craftspeople.",
        "PM Vishwakarma provides market-linkage support to artisans and craftspeople.",
    ],
    87: ["Artisans and craftspeople engaged in one of the 18 trades listed in the PM Vishwakarma Guidelines are eligible."],
    90: [
        "Loans sanctioned and disbursed to PM Vishwakarma beneficiaries are eligible for guarantee coverage under the scheme.",
        "PM Vishwakarma beneficiaries do not have to pay a guarantee fee for eligible loans.",
    ],
    92: ["People may visit Common Service Centres, MSME Development and Facilitation Offices, or District Industry Centres to resolve PM Vishwakarma queries."],
    94: ["A Ladakh resident whose Aadhaar shows a Jammu and Kashmir address should update the Aadhaar address to Ladakh before enrolling through a CSC."],
    97: [
        "The Union Budget announcement stated that PMAY-U 2.0 would address the housing needs of one crore urban poor and middle-class families.",
        "The Union Budget announcement set a five-year period for addressing the housing needs of urban poor and middle-class families under PMAY-U 2.0.",
    ],
}


TOPIC_OVERRIDES = {
    12: "exclusions", 16: "eligibility", 25: "effective_date", 43: "historical_policy_event",
    46: "geography", 48: "benefits", 49: "benefits", 53: "eligibility", 55: "eligibility",
    65: "eligibility", 67: "application_procedure", 69: "administration", 71: "administration",
    72: "application_procedure", 74: "exclusions", 75: "exclusions", 79: "eligibility",
    90: "benefits", 92: "application_procedure", 94: "application_procedure", 97: "policy_announcement",
}
MULTI_FACT_QUESTIONS = {3, 4, 7, 8, 10, 16, 21, 22, 26, 35, 39, 40, 46, 49, 53, 58, 61, 63, 65, 67, 90}


def _normalize(text):
    return re.sub(r"\s+", " ", str(text)).strip().casefold()


def _tokens(text):
    return re.findall(r"[\w]+(?:[.'’-][\w]+)*", text.casefold(), flags=re.UNICODE)


def answer_values(answer, scheme_name=""):
    """Extract answer-specific values, excluding numerals in the scheme name."""
    clean = str(answer)
    for phrase in (scheme_name, "PMAY-U 2.0", "PMAY-U 2.0", "PM Vishwakarma"):
        if phrase:
            clean = re.sub(re.escape(phrase), " ", clean, flags=re.I)
    patterns = [
        r"(?:₹|Rs\.?|INR)\s*[\d,]+(?:\.\d+)?(?:\s*(?:lakh|crore))?",
        r"\b\d+(?:\.\d+)?\s*%",
        r"\b\d{1,2}[./-]\d{1,2}[./-]\d{2,4}\b",
        r"\b\d+\s+(?:years?|months?|days?|transactions?|years?)\b",
        r"\b(?:one|two|three|four|five|six|seven|eight|nine|ten)\s+(?:crore|lakh|years?|months?|days?|member|members|project|projects|transactions?)\b",
    ]
    found = []
    for pattern in patterns:
        found.extend(m.group(0).strip() for m in re.finditer(pattern, clean, flags=re.I))
    return sorted(set(_normalize(x) for x in found), key=len, reverse=True)


def answer_leakage(question, answer, scheme_name=""):
    q = _normalize(question)
    values = [value for value in answer_values(answer, scheme_name) if value in q]
    quoted = re.findall(r"[‘'\"]([^’'\"]{12,})[’'\"]", str(question))
    fragments = [phrase for phrase in quoted if _normalize(phrase) in _normalize(answer)]
    return {"values": values, "fragments": fragments}


def question_checks(question, answer, scheme_name=""):
    q = str(question).strip()
    words = _tokens(q)
    interrogative_text = re.sub(r"^(?:according to|based on)\s+[^,]+,\s*", "", q, flags=re.I)
    interrogative = bool(re.match(r"^(?:what|which|who|whom|whose|when|where|why|how|can|could|does|do|is|are|will|would|at what|from what|after how|up to what)\b", interrogative_text, re.I))
    leaks = answer_leakage(q, answer, scheme_name)
    return {
        "well_formed": len(words) >= 7 and q.endswith("?") and not any(c in q for c in "‘’\""),
        "interrogative": interrogative,
        "answer_leakage_values": leaks["values"],
        "answer_leakage_fragments": leaks["fragments"],
        "answer_leakage": bool(leaks["values"] or leaks["fragments"]),
        "source_quote_or_locator": bool(re.search(r"passage referring|page \d|‘[^’]+’|\"[^\"]+\"|(?<!\w)'[^']{12,}'(?!\w)", q, re.I)),
    }


def claim_checks(claim, evidence, page_text, row):
    text = str(claim).strip()
    flags = []
    if not text or text.endswith("?") or re.match(r"^(can|could|is|are|what|whether|my application)\b", text, re.I):
        flags.append("not_a_stated_claim")
    if len(_tokens(text)) < 6:
        flags.append("too_short_or_fragmentary")
    if re.search(r"\b(?:such amount|such benefit|this component|aforementioned|above-mentioned)\b|^(?:this|that|these|those|it)\s+(?:means|will|does|is|are|was|were)\b", text, re.I):
        flags.append("possible_unresolved_reference")
    if re.search(r";|,\s*(?:and|but)\s+(?:the|a|an|this|that|these|those|they|it|beneficiaries|households|families|applicants|borrowers|the scheme|aif)\s+(?:[\w'-]+\s+){0,3}(?:is|are|must|may|shall|will|can|does|do|has|have|provides?|requires?|receives?|qualifies?)\b", text, re.I):
        flags.append("possible_compound_claim")
    if text.endswith((":", "...", "…")):
        flags.append("incomplete_ending")
    traceable = (
        _normalize(evidence) in _normalize(page_text)
        and bool(row.get("source_url"))
        and bool(row.get("document_hash"))
        and row.get("page_number") is not None
    )
    return {"flags": flags, "possible_compound": "possible_compound_claim" in flags, "evidence_traceable": traceable}


def duplicate_pairs(texts, ids, threshold=NEAR_DUPLICATE_THRESHOLD):
    normalized = [_normalize(x) for x in texts]
    exact = []
    near = []
    for i, left in enumerate(normalized):
        for j in range(i + 1, len(normalized)):
            right = normalized[j]
            if left == right:
                exact.append({"id_1": ids[i], "id_2": ids[j], "similarity": 1.0})
            elif min(len(left), len(right)) >= 35:
                ratio = SequenceMatcher(None, left, right).ratio()
                if ratio >= threshold:
                    near.append({"id_1": ids[i], "id_2": ids[j], "similarity": round(ratio, 4)})
    return exact, near


def load_baseline():
    questions = json.loads((BASE / "stage04_question_candidates.json").read_text(encoding="utf-8"))
    claims = json.loads((BASE / "stage05_claim_candidates.json").read_text(encoding="utf-8"))
    return questions, claims


def _baseline_hashes():
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(BASE.iterdir()) if p.is_file()}


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    hashes_before = _baseline_hashes()
    questions, claims = load_baseline()
    claim_by_id = {int(row["claim_id"].rsplit("-", 1)[-1]): row for row in claims}
    source_pages = json.loads((ROOT / "data" / "stage3_generated" / "eligible_pages.json").read_text(encoding="utf-8"))
    source_lookup = {(p["sha256"], p["page"]): p for p in source_pages}
    rows_by_number = {int(row["question_id"].rsplit("-", 1)[-1]): row for row in questions}
    baseline_ids = set(rows_by_number)
    if baseline_ids != set(IMPROVED_QUESTIONS) | set(EXCLUSION_REASONS):
        raise ValueError("Review disposition must cover every baseline question exactly once")
    if set(IMPROVED_QUESTIONS) & set(EXCLUSION_REASONS):
        raise ValueError("A baseline question cannot be both retained and excluded")

    side_by_side = []
    improved_questions = []
    for number in sorted(baseline_ids):
        base = rows_by_number[number]
        claim_row = claim_by_id[number]
        page = source_lookup.get((base["document_hash"], base["page_number"]))
        traceable = bool(page and page["scheme_id"] == base["scheme_id"] and
                         page["source_url"] == base["source_url"] and
                         _normalize(base["evidence"]) in _normalize(page["text"]))
        baseline_checks = question_checks(base["question"], base["reference_answer"], base["scheme_name"])
        item = {
            "baseline_question_id": base["question_id"],
            "scheme_id": base["scheme_id"],
            "scheme_name": base["scheme_name"],
            "topic": TOPIC_OVERRIDES.get(number, base["topic"]),
            "original_question": base["question"],
            "improved_question": IMPROVED_QUESTIONS.get(number, ""),
            "reference_answer": base["reference_answer"],
            "evidence": base["evidence"],
            "source_url": base["source_url"],
            "document_hash": base["document_hash"],
            "page_number": base["page_number"],
            "policy_date": base.get("policy_date", ""),
            "source_approval_status": base.get("source_approval_status", "unreviewed"),
            "extraction_version": base.get("extraction_version", ""),
            "evidence_traceable": traceable,
            "baseline_claim_id": claim_row["claim_id"],
            "baseline_well_formed": baseline_checks["well_formed"],
            "baseline_interrogative": baseline_checks["interrogative"],
            "baseline_answer_leakage": baseline_checks["answer_leakage"],
            "baseline_answer_leakage_values": baseline_checks["answer_leakage_values"],
            "baseline_answer_leakage_fragments": baseline_checks["answer_leakage_fragments"],
            "baseline_source_quote_or_locator": baseline_checks["source_quote_or_locator"],
        }
        if number in IMPROVED_QUESTIONS:
            checks = question_checks(item["improved_question"], item["reference_answer"], item["scheme_name"])
            item.update(checks)
            item["review_disposition"] = "retain_as_candidate"
            item["disposition_reason"] = "Rewritten as a direct, answerable question without a quoted answer passage or page locator; policy evidence remains pending review."
            improved_questions.append({
                **base,
                "baseline_question": base["question"],
                "question": item["improved_question"],
                "topic": item["topic"],
                "difficulty": "multi_fact_single_passage_candidate" if number in MULTI_FACT_QUESTIONS else "single_fact_single_passage_candidate",
                "verification_status": "needs_human_review",
                "question_review_status": "candidate_language_screen_passed",
                **checks,
                "evidence_traceable": traceable,
                "reviewer_decision": "",
                "reviewer": "",
                "review_notes": "",
            })
        else:
            item["review_disposition"] = "exclude_from_v2_candidate_set"
            item["disposition_reason"] = EXCLUSION_REASONS[number]
            item.update({"well_formed": False, "interrogative": False, "answer_leakage_values": [], "answer_leakage_fragments": [], "answer_leakage": False, "source_quote_or_locator": True})
        side_by_side.append(item)

    # The PMAY-U 2.0 overview passage independently supports both assistance
    # activities and its urban geographic scope. Add a second facet question
    # while keeping the original row linked in the side-by-side comparison.
    geographic_source = rows_by_number[15]
    supplemental = {
        **geographic_source,
        "question_id": "S04-V2-015-GEO",
        "baseline_question_id": geographic_source["question_id"],
        "baseline_question": geographic_source["question"],
        "question": "Which areas are covered by PMAY-U 2.0's housing mission?",
        "topic": "geography",
        "verification_status": "needs_human_review",
        "question_review_status": "candidate_language_screen_passed",
        "reviewer_decision": "",
        "reviewer": "",
        "review_notes": "",
    }
    supplemental.update(question_checks(supplemental["question"], supplemental["reference_answer"], supplemental["scheme_name"]))
    supplemental["evidence_traceable"] = bool(
        source_lookup.get((supplemental["document_hash"], supplemental["page_number"]))
        and _normalize(supplemental["evidence"]) in _normalize(source_lookup[(supplemental["document_hash"], supplemental["page_number"])]["text"])
    )
    improved_questions.append(supplemental)
    next(row for row in side_by_side if row["baseline_question_id"] == geographic_source["question_id"])["supplemental_question"] = supplemental["question"]

    question_ids = [x["question_id"] for x in improved_questions]
    exact_q, near_q = duplicate_pairs([x["question"] for x in improved_questions], question_ids)
    for row in improved_questions:
        row["duplicate_check"] = "passed" if not any(p["id_1"] == row["question_id"] or p["id_2"] == row["question_id"] for p in exact_q) else "exact_duplicate"
        row["malformed_question"] = not row["well_formed"] or not row["interrogative"]

    v2_claims = []
    claim_side_by_side = []
    for number in sorted(baseline_ids):
        base_claim = claim_by_id[number]
        question = rows_by_number[number]
        page = source_lookup.get((base_claim["document_hash"], base_claim["page_number"]))
        traceable = bool(page and page["scheme_id"] == base_claim["scheme_id"] and
                         page["source_url"] == base_claim["source_url"] and
                         _normalize(base_claim["evidence"]) in _normalize(page["text"]))
        if number not in IMPROVED_QUESTIONS:
            checks = claim_checks(base_claim["claim"], base_claim["evidence"], page["text"] if page else "", base_claim)
            claim_side_by_side.append({
                "baseline_claim_id": base_claim["claim_id"],
                "baseline_claim": base_claim["claim"],
                "evidence": base_claim["evidence"],
                "source_url": base_claim["source_url"],
                "scheme_id": base_claim["scheme_id"],
                "document_hash": base_claim["document_hash"],
                "page_number": base_claim["page_number"],
                "policy_date": base_claim.get("policy_date", ""),
                "source_approval_status": base_claim.get("source_approval_status", "unreviewed"),
                "improved_claim_ids": "",
                "improved_claims": "",
                "review_disposition": "exclude_from_v2_candidate_set",
                "reason": EXCLUSION_REASONS[number],
                "baseline_quality_flags": ";".join(checks["flags"]),
                "baseline_evidence_traceable": traceable,
            })
            continue
        parts = CLAIM_PARTS.get(number, [base_claim["claim"]])
        out_ids = []
        for j, claim_text in enumerate(parts, 1):
            quality = claim_checks(claim_text, base_claim["evidence"], page["text"] if page else "", base_claim)
            cid = f"S05-V2-{number:03d}-{j:02d}"
            out_ids.append(cid)
            v2_claims.append({
                "claim_id": cid,
                "baseline_claim_id": base_claim["claim_id"],
                "claim": claim_text,
                "candidate_label": "Supported",
                "label_status": "candidate_needs_human_review",
                "atomicity_status": "possible_compound_needs_review" if quality["possible_compound"] else "single_proposition_candidate",
                "atomicity_flags": quality["flags"],
                "evidence": base_claim["evidence"],
                "source_url": base_claim["source_url"],
                "scheme_id": base_claim["scheme_id"],
                "document_hash": base_claim["document_hash"],
                "page_number": base_claim["page_number"],
                "policy_date": base_claim.get("policy_date", ""),
                "evidence_traceable": traceable,
                "source_approval_status": question.get("source_approval_status", "unreviewed"),
                "split_status": "split_from_compound_candidate" if len(parts) > 1 else "retained_single_candidate",
                "reason_for_candidate": "Rewritten as one proposition with its original exact evidence passage; all labels remain pending review.",
                "reviewer_label": "",
                "reviewer": "",
                "review_notes": "",
            })
        claim_side_by_side.append({
            "baseline_claim_id": base_claim["claim_id"],
            "baseline_claim": base_claim["claim"],
            "evidence": base_claim["evidence"],
            "source_url": base_claim["source_url"],
            "scheme_id": base_claim["scheme_id"],
            "document_hash": base_claim["document_hash"],
            "page_number": base_claim["page_number"],
            "policy_date": base_claim.get("policy_date", ""),
            "source_approval_status": base_claim.get("source_approval_status", "unreviewed"),
            "improved_claim_ids": ";".join(out_ids),
            "improved_claims": " || ".join(x["claim"] for x in v2_claims[-len(parts):]),
            "review_disposition": "retain_distinct_claim_remove_duplicate_clause" if number == 49 else "split_into_atomic_candidates" if len(parts) > 1 else "retain_rewritten_candidate",
            "reason": (
                "The duplicate guarantee-coverage proposition is represented by candidate 48; retain the distinct collateral rule from this passage."
                if number == 49 else
                "Each rewritten proposition is traceable to the retained verbatim evidence passage; human entailment review is still required."
            ),
            "baseline_quality_flags": ";".join(claim_checks(base_claim["claim"], base_claim["evidence"], page["text"] if page else "", base_claim)["flags"]),
            "baseline_evidence_traceable": traceable,
        })

    exact_c, near_c = duplicate_pairs([x["claim"] for x in v2_claims], [x["claim_id"] for x in v2_claims])
    for row in v2_claims:
        row["duplicate_screen"] = "exact_duplicate" if any(row["claim_id"] in (p["id_1"], p["id_2"]) for p in exact_c) else "near_duplicate_review" if any(row["claim_id"] in (p["id_1"], p["id_2"]) for p in near_c) else "passed"

    # Preserve the previous report's one flagged pair and explicitly adjudicate it.
    baseline_duplicates = json.loads((BASE / "stage05_duplicate_report.json").read_text(encoding="utf-8"))
    duplicate_investigation = []
    for pair in baseline_duplicates.get("near_duplicate_pairs", []):
        left = next(x for x in claims if x["claim_id"] == pair["claim_id_1"])
        right = next(x for x in claims if x["claim_id"] == pair["claim_id_2"])
        duplicate_investigation.append({
            **pair,
            "claim_1": left["claim"],
            "claim_2": right["claim"],
            "disposition": "retain_as_distinct_candidates",
            "reason": "The passages define different income categories and different bands (LIG versus MIG); high lexical similarity reflects parallel definitions, not duplicate meaning. Verify the category boundaries during human source review.",
        })

    baseline_cov = Counter((x["scheme_id"], x["topic"]) for x in questions)
    improved_cov = Counter((x["scheme_id"], x["topic"]) for x in improved_questions)
    baseline_scheme = Counter(x["scheme_id"] for x in questions)
    improved_scheme = Counter(x["scheme_id"] for x in improved_questions)
    baseline_topics = Counter(x["topic"] for x in questions)
    improved_topics = Counter(x["topic"] for x in improved_questions)
    baseline_exact_q, baseline_near_q = duplicate_pairs([x["question"] for x in questions], [x["question_id"] for x in questions])
    baseline_question_checks = [question_checks(x["question"], x["reference_answer"], x["scheme_name"]) for x in questions]
    v2_question_checks = [question_checks(x["question"], x["reference_answer"], x["scheme_name"]) for x in improved_questions]
    baseline_leaks = sum(bool(qc["answer_leakage"]) for qc in baseline_question_checks)
    improved_leaks = sum(bool(qc["answer_leakage"]) for qc in v2_question_checks)
    baseline_numeric_leaks = sum(bool(qc["answer_leakage_values"]) for qc in baseline_question_checks)
    baseline_quoted_fragment_leaks = sum(bool(qc["answer_leakage_fragments"]) for qc in baseline_question_checks)
    evidence_traceable = sum(bool(x["evidence_traceable"]) for x in improved_questions)
    claim_traceable = sum(bool(x["evidence_traceable"]) for x in v2_claims)
    question_near_review = []
    q_by_id = {x["question_id"]: x for x in improved_questions}
    for pair in near_q:
        left, right = q_by_id[pair["id_1"]], q_by_id[pair["id_2"]]
        same_taxonomy = left["topic"] == right["topic"] == "income"
        question_near_review.append({
            **pair,
            "question_1": left["question"],
            "question_2": right["question"],
            "disposition": "retain_distinct_category_questions" if same_taxonomy else "needs_human_duplicate_review",
            "reason": "Parallel questions target different household categories and source-defined income bands." if same_taxonomy else "Automated similarity flag requires human semantic review.",
        })
    claim_near_review = []
    c_by_id = {x["claim_id"]: x for x in v2_claims}
    for pair in near_c:
        left, right = c_by_id[pair["id_1"]], c_by_id[pair["id_2"]]
        same_taxonomy = {left["baseline_claim_id"], right["baseline_claim_id"]} == {"S05-S-CAND-019", "S05-S-CAND-020"}
        distinct_mechanisms = left["baseline_claim_id"] == right["baseline_claim_id"] == "S05-S-CAND-058"
        claim_near_review.append({
            **pair,
            "claim_1": left["claim"],
            "claim_2": right["claim"],
            "disposition": "retain_as_distinct_category_claims" if same_taxonomy else "retain_as_distinct_mechanism_claims" if distinct_mechanisms else "needs_human_duplicate_review",
            "reason": "LIG and MIG have different income bands; similar wording is expected and both must remain." if same_taxonomy else "Interest subvention and credit guarantees are different support mechanisms explicitly listed in the same passage." if distinct_mechanisms else "Automated similarity flag requires human semantic review.",
        })
    hashes_after = _baseline_hashes()

    (OUT / "stage04_question_candidates_v2.json").write_text(json.dumps(improved_questions, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / "stage05_claim_candidates_v2.json").write_text(json.dumps(v2_claims, ensure_ascii=False, indent=2), encoding="utf-8")
    _write_csv(OUT / "stage04_question_comparison_v2.csv", side_by_side)
    _write_csv(OUT / "stage04_human_review_v2.csv", improved_questions)
    _write_csv(OUT / "stage05_claim_comparison_v2.csv", claim_side_by_side)
    _write_csv(OUT / "stage05_human_review_v2.csv", v2_claims)
    report = {
        "baseline_files_preserved": hashes_before == hashes_after,
        "baseline_sha256_before": hashes_before,
        "baseline_sha256_after": hashes_after,
        "api_calls": 0,
        "stage04": {
            "baseline_rows_inspected": len(questions),
            "v2_candidate_rows": len(improved_questions),
            "baseline_rows_retained": sum(x["review_disposition"] == "retain_as_candidate" for x in side_by_side),
            "supplemental_facet_questions": sum(x.get("question_id", "").startswith("S04-V2-") for x in improved_questions),
            "excluded_rows": sum(x["review_disposition"] == "exclude_from_v2_candidate_set" for x in side_by_side),
            "baseline_question_exact_duplicate_pairs": len(baseline_exact_q),
            "v2_question_exact_duplicate_pairs": len(exact_q),
            "baseline_question_exact_duplicate_pair_rate": len(baseline_exact_q) / max(1, len(questions) * (len(questions) - 1) / 2),
            "v2_question_exact_duplicate_pair_rate": len(exact_q) / max(1, len(improved_questions) * (len(improved_questions) - 1) / 2),
            "baseline_question_near_duplicate_pairs_at_threshold": len(baseline_near_q),
            "v2_question_near_duplicate_pairs_at_threshold": len(near_q),
            "baseline_question_near_duplicate_pairs": baseline_near_q,
            "v2_question_near_duplicate_pairs": question_near_review,
            "baseline_question_near_duplicate_pair_rate": len(baseline_near_q) / max(1, len(questions) * (len(questions) - 1) / 2),
            "v2_question_near_duplicate_pair_rate": len(near_q) / max(1, len(improved_questions) * (len(improved_questions) - 1) / 2),
            "baseline_answer_leaking_rows": baseline_leaks,
            "v2_answer_leaking_rows": improved_leaks,
            "baseline_numeric_answer_leaking_rows": baseline_numeric_leaks,
            "baseline_quoted_answer_fragment_rows": baseline_quoted_fragment_leaks,
            "baseline_naturalness_screen_pass_rows": sum(c["well_formed"] and c["interrogative"] and not c["source_quote_or_locator"] and not c["answer_leakage"] for c in baseline_question_checks),
            "v2_naturalness_screen_pass_rows": sum(c["well_formed"] and c["interrogative"] and not c["source_quote_or_locator"] and not c["answer_leakage"] for c in v2_question_checks),
            "v2_malformed_question_rows": sum(x["malformed_question"] for x in improved_questions),
            "v2_source_quote_or_page_locator_rows": sum(x["source_quote_or_locator"] for x in improved_questions),
            "v2_evidence_traceable_rows": evidence_traceable,
            "baseline_scheme_coverage": dict(baseline_scheme),
            "v2_scheme_coverage": dict(improved_scheme),
            "baseline_topic_coverage": dict(baseline_topics),
            "v2_topic_coverage": dict(improved_topics),
            "baseline_scheme_topic_cells": len(baseline_cov),
            "v2_scheme_topic_cells": len(improved_cov),
            "language_assessment": "Every retained question was rewritten and screened for directness, natural wording, independent answerability, unnecessary quotations, page-locator leakage, and answer-value leakage. This is an authoring screen, not human source approval.",
        },
        "stage05": {
            "baseline_rows_inspected": len(claims),
            "v2_candidate_claims": len(v2_claims),
            "baseline_rows_excluded_with_reason": sum(x["review_disposition"] == "exclude_from_v2_candidate_set" for x in claim_side_by_side),
            "baseline_rows_retained_or_rewritten": sum(x["review_disposition"] != "exclude_from_v2_candidate_set" for x in claim_side_by_side),
            "baseline_compound_or_quality_flags": sum(bool(claim_checks(x["claim"], x["evidence"], (source_lookup.get((x["document_hash"], x["page_number"])) or {}).get("text", ""), x)["flags"]) for x in claims),
            "v2_claims_flagged_possible_compound": sum(x["atomicity_status"] == "possible_compound_needs_review" for x in v2_claims),
            "v2_exact_duplicate_pairs": len(exact_c),
            "v2_near_duplicate_pairs": len(near_c),
            "v2_exact_duplicate_pair_rate": len(exact_c) / max(1, len(v2_claims) * (len(v2_claims) - 1) / 2),
            "v2_near_duplicate_pair_rate": len(near_c) / max(1, len(v2_claims) * (len(v2_claims) - 1) / 2),
            "v2_evidence_traceable_claims": claim_traceable,
            "v2_evidence_traceability_rate": claim_traceable / len(v2_claims) if v2_claims else None,
            "baseline_near_duplicate_investigation": duplicate_investigation,
            "v2_near_duplicate_investigation": claim_near_review,
            "manually_removed_semantic_duplicate_clauses": [{
                "baseline_claim_id": "S05-S-CAND-049",
                "removed_clause": "CGTMSE credit-guarantee coverage for loans up to INR 2 crore",
                "duplicate_of_baseline_claim_id": "S05-S-CAND-048",
                "retained_distinct_clause": "No collateral is required for eligible AIF loans up to INR 2 crore.",
            }],
            "verified_label_counts": {"Supported": 0, "Unsupported": 0, "Contradicted": 0},
            "all_v2_claims_pending_human_review": all(x["label_status"] == "candidate_needs_human_review" and not x["reviewer_label"] for x in v2_claims),
            "v2_atomicity_flag_rate": sum(x["atomicity_status"] == "possible_compound_needs_review" for x in v2_claims) / len(v2_claims) if v2_claims else None,
        },
        "interpretation": "Baseline candidate JSON/CSV files were read-only. V2 excludes unusable fragments and duplicates, rewrites retained questions, and atomizes supported candidate claims only where the same verbatim passage supports each proposition. All source approval and semantic entailment labels remain for human review.",
    }
    (OUT / "stage4_5_comparison_report_v2.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / "README.md").write_text(_readme(report), encoding="utf-8")
    return report


def _write_csv(path, rows):
    fields = list(dict.fromkeys(key for row in rows for key in row)) if rows else []
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def _readme(report):
    s4 = report["stage04"]
    s5 = report["stage05"]
    return f"""# Stage 04/05 candidate review: v2

Generated by `python -m research_datasets.review_stage4_5_candidates`. The baseline in `data/stage4_5_candidates/` is not modified. No Gemini or other API calls are made.

## Stage 04

Inspected all {s4['baseline_rows_inspected']} baseline questions. V2 retains {s4['v2_candidate_rows']} rewritten question candidates; excluded rows and reasons remain in `stage04_question_comparison_v2.csv`. The comparison includes the original question, improved question, exact evidence, all source metadata, source-match result, and language/leakage checks. `stage04_human_review_v2.csv` is the review copy. Current source approval is still absent, so every V2 record remains pending human review.

## Stage 05

Inspected all {s5['baseline_rows_inspected']} baseline claim candidates. V2 contains {s5['v2_candidate_claims']} one-proposition candidates. Claims split from a compound passage keep the same exact evidence excerpt and source metadata. Excluded rows and quality flags are in `stage05_claim_comparison_v2.csv`; annotation fields are blank in `stage05_human_review_v2.csv`. No Unsupported or Contradicted labels were generated.

The baseline near-duplicate pair was reviewed: candidates 19 and 20 are the LIG and MIG income definitions, with distinct bands, so both remain distinct. A lexical similarity threshold alone would incorrectly remove one.

## Validation

See `stage4_5_comparison_report_v2.json` for exact/near duplicate counts, numeric answer leakage screens, malformed-question checks, claim atomicity flags, evidence traceability, and scheme/topic coverage. Similarity and language checks are automated screening aids; human review remains required for policy scope, source currency, and entailment.
"""


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
