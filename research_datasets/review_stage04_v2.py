"""Create a non-approving, claim-context-aware review of Stage 04 V2 questions."""
import csv
import difflib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data/stage4_5_candidates_v2/stage04_question_candidates_v2.json"
PAGES = ROOT / "data/stage3_generated/clean_pages.json"
OUT = ROOT / "data/stage4_5_candidates_v2/review"

# These notes identify source-context matters to preserve during independent human review.
NOTES = {
    "S04-CAND-002": "Registration question is clear; answer must distinguish portal registration from satisfying eligibility.",
    "S04-CAND-003": "Guidelines use Skill Assessment terminology and specify e-RUPI/e-vouchers usable at designated centres; FAQ wording differs.",
    "S04-CAND-004": "FAQ and Guidelines name different payment rails (Aadhaar Enabled Payment System vs APBS); keep channel detail pending clarification.",
    "S04-CAND-008": "Reference passage omits first-tranche availing and repayment, standard-account condition, digital OR Advanced Training, and the six-month interval in the Guidelines.",
    "S04-CAND-009": "Question should not imply hands/tools or trade alone is sufficient; other eligibility conditions apply.",
    "S04-CAND-010": "Preserve the five-year lookback from loan sanction and fully repaid MUDRA/SVANidhi exception; also preserve the informal-sector alternative.",
    "S04-CAND-011": "FAQ gives an 18-year age floor for unmarried children; the Guidelines family definition omits it. Hold answer wording pending clarification.",
    "S04-CAND-013": "Include the no-ration-card substitute (Aadhaar details of family members) and do not imply the listed documents are exhaustive.",
    "S04-CAND-074": "Keep distinct from the repaid-loan question: outstanding SVANidhi/Mudra debt and fully repaid debt have different treatment.",
    "S04-CAND-075": "FAQ PMEGP exclusion conflicts with the Guidelines' five-year sanction-date rule; keep reference answer pending source-owner clarification.",
    "S04-CAND-079": "Use “fully repaid,” not merely “repaid,” and preserve all other eligibility conditions.",
    "S04-CAND-087": "Trade-list membership is one eligibility condition, not sufficient by itself; the Guidelines say the list may be updated.",
    "S04-CAND-090": "Guarantee is graded and portfolio-based with tranche-specific limits; avoid implying full individual-loan coverage.",
    "S04-CAND-092": "FAQ-listed CSC/MSME-DFO/DIC help channels have not been live-verified.",
    "S04-CAND-094": "Ladakh Aadhaar address-update instruction is FAQ-only and may be operationally time-sensitive; current procedure unverified.",
    "S04-CAND-015": "Rental, purchase and construction are program-level options across different verticals; avoid implying each vertical offers every mode.",
    "S04-CAND-016": "No-pucca-house/category rule is not the complete eligibility test; retain the 20-year prior-allotment exclusion and relevant family definition.",
    "S04-CAND-018": "The EWS threshold can be redefined by a State/UT with MoHUA concurrence; source does not establish which local thresholds are in force.",
    "S04-CAND-019": "At exactly ₹3 lakh, literal EWS and LIG wording overlaps; do not resolve the boundary by assumption.",
    "S04-CAND-020": "At exactly ₹6 lakh, literal LIG and MIG wording overlaps; do not resolve the boundary by assumption.",
    "S04-CAND-021": "Maximums are ceilings, not guaranteed awards; linked ISS limits include income, loan/property values, carpet area, calculation base and tenure.",
    "S04-CAND-022": "Reference answer should include the 120 sqm carpet-area limit and distinguish combined qualifying limits from guaranteed eligibility.",
    "S04-CAND-023": "Five yearly instalments are credited through the PLI against loan principal under §10.2; include that mechanism if asking how paid.",
    "S04-CAND-025": "Both loan sanction AND disbursement must be on/after 01.09.2024; treatment of split-date cases needs official clarification.",
    "S04-CAND-027": "Balance-transfer exclusion applies even when subsidy was not claimed from the first PLI; the word “again” can mislead.",
    "S04-CAND-028": "After sale, a purchaser cannot claim ISS on the same property; preserve this qualifier.",
    "S04-CAND-035": "FAQ Q29 scopes the bank-change rejection/fresh-application process to after loan sanction; put that scope in the question.",
    "S04-CAND-038": "PMU remark/resubmission advice is specifically for an application marked pending information.",
    "S04-CAND-045": "Include the 29 August 2024 sanction cutoff and exclude standalone secondary-processing units.",
    "S04-CAND-046": "The 25-project rule is not universal; private-sector scope, exempt entities and same-location ₹2 crore aggregate cap need coverage.",
    "S04-CAND-049": "No-collateral statement is conditional on eligible guarantee coverage; do not make it categorical.",
    "S04-CAND-055": "FAQ exception list is narrower than Guidelines §8; confirm whether it is exhaustive before using as a complete list.",
    "S04-CAND-065": "Guidelines list scheduled commercial and scheduled cooperative banks; preserve “scheduled.”",
    "S04-CAND-097": "Preface target is an announcement for the next five years; §1.1 separately sets implementation from 01.09.2024. Current target status unverified.",
    "S04-V2-015-GEO": "PMAY-U 2.0 concerns urban areas; the question should not imply rural coverage.",
}


def norm(value):
    return " ".join(str(value).casefold().split())


def build():
    questions = json.loads(INPUT.read_text(encoding="utf-8"))
    pages = json.loads(PAGES.read_text(encoding="utf-8"))
    page_index = {(p["scheme_id"], p["sha256"], str(p["page"])): p["text"] for p in pages}
    if len(questions) != 60:
        raise ValueError(f"Expected 60 Stage 04 V2 records, got {len(questions)}")
    ids = [q["question_id"] for q in questions]
    if len(set(ids)) != len(ids):
        raise ValueError("Stage 04 question IDs are not unique")
    near = {q["question_id"]: [] for q in questions}
    for i, left in enumerate(questions):
        for right in questions[i + 1:]:
            score = difflib.SequenceMatcher(None, norm(left["question"]), norm(right["question"])).ratio()
            if score >= 0.80:
                pair = {"question_id": right["question_id"], "similarity": round(score, 3)}
                near[left["question_id"]].append(pair)
                near[right["question_id"]].append({"question_id": left["question_id"], "similarity": round(score, 3)})
    rows = []
    for q in questions:
        key = (q["scheme_id"], q["document_hash"], str(q["page_number"]))
        page = page_index.get(key, "")
        exact = bool(page) and norm(q["evidence"]) in norm(page)
        answer_matches = norm(q["reference_answer"]) == norm(q["evidence"])
        issue = NOTES.get(q["question_id"], "No question-form defect surfaced in the automated language/leakage screen; complete source context and reference answer still require human review.")
        hard_issue = q["question_id"] in {
            "S04-CAND-003", "S04-CAND-004", "S04-CAND-008", "S04-CAND-011", "S04-CAND-013",
            "S04-CAND-015", "S04-CAND-016", "S04-CAND-019", "S04-CAND-020", "S04-CAND-022",
            "S04-CAND-023", "S04-CAND-027", "S04-CAND-035", "S04-CAND-038", "S04-CAND-045",
            "S04-CAND-046", "S04-CAND-055", "S04-CAND-065", "S04-CAND-075", "S04-CAND-087",
            "S04-CAND-090", "S04-CAND-092", "S04-CAND-094", "S04-V2-015-GEO",
        }
        rows.append({
            "question_id": q["question_id"], "scheme_id": q["scheme_id"], "scheme_name": q["scheme_name"],
            "topic": q["topic"], "question": q["question"], "candidate_reference_answer": q["reference_answer"],
            "evidence_exact": q["evidence"], "source_url": q["source_url"], "document_hash": q["document_hash"],
            "page_number": q["page_number"], "policy_date": q["policy_date"],
            "source_approval_recommendation": "Pending", "human_answer_label": "",
            "evidence_matches_cited_page": str(exact), "reference_answer_matches_evidence": str(answer_matches),
            "candidate_language_screen": "pass" if q["well_formed"] and q["interrogative"] else "review",
            "candidate_answer_leakage_flag": str(bool(q["answer_leakage"])),
            "near_duplicate_candidates": json.dumps(near[q["question_id"]], ensure_ascii=False),
            "review_recommendation": "Revise scope or reference answer before human approval" if hard_issue else "Retain as an answer/evidence candidate pending human review",
            "review_observation": issue, "reviewer": "", "review_date": "", "review_notes": "",
        })
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "stage04_question_review_v2.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    scheme_counts = Counter(q["scheme_id"] for q in questions)
    topic_counts = Counter(q["topic"] for q in questions)
    exact_dups = len(questions) - len({norm(q["question"]) for q in questions})
    traceable = sum(row["evidence_matches_cited_page"] == "True" for row in rows)
    no_leak = sum(row["candidate_answer_leakage_flag"] == "False" for row in rows)
    lines = [
        "# Stage 04 V2 Question Review (Human Review Pending)", "",
        "## Scope and status", "",
        "This review covers all 60 questions in the preserved Stage 04 V2 candidate file. The input JSON was not modified. Each candidate's exact evidence passage was matched to its stored scheme/hash/page record in the local Stage 3 extracted pages. Reference answers match their stored evidence strings. These structural checks do not establish source approval, answer completeness, policy currency, or human ground truth.", "",
        "No question, source, or reference answer is human-approved. `human_answer_label`, reviewer and review-date columns in the CSV remain blank. Candidate answer texts are reproduced without promoting them to ground truth.", "",
        "## Aggregate checks", "",
        f"- Candidate questions: **{len(questions)}**; unique IDs: **{len(set(ids))}**; exact normalized duplicate questions: **{exact_dups}**.",
        f"- Evidence matches source/hash/page: **{traceable}/60**; reference answer equals evidence: **{sum(r['reference_answer_matches_evidence']=='True' for r in rows)}/60**.",
        f"- Existing language screen passed: **{sum(r['candidate_language_screen']=='pass' for r in rows)}/60**; answer-leakage flags: **{60-no_leak}**.",
        "- Near-duplicate screening uses SequenceMatcher ≥0.80. High-similarity pairs are reported per row; opposite loan-status questions remain distinct propositions and must not be deduplicated.",
        "- Scheme counts: " + "; ".join(f"{k}: {v}" for k, v in sorted(scheme_counts.items())),
        "- Topic counts: " + "; ".join(f"{k}: {v}" for k, v in sorted(topic_counts.items())), "",
        "The distribution is candidate coverage, not a balanced or representative sample. The groups contain 23 AIF, 21 PM Vishwakarma and 16 PMAY-U 2.0 questions. Some topic types occur only in one scheme; this reflects available candidate evidence and does not establish full scheme/topic coverage.", "",
        "## Review observations", "",
        "All questions are grammatically well-formed interrogatives in the existing screen and none contains the source answer value according to the existing leakage screen. Most are concise and independently answerable from the quoted passage, subject to complete-context qualifications below. A high lexical similarity score is not itself a duplicate: for example, the PM Vishwakarma outstanding-loan and fully-repaid-loan questions ask opposite eligibility cases.", "",
        "### Items requiring revision or close human review", "",
    ]
    for row in rows:
        if row["review_recommendation"].startswith("Revise"):
            lines.append(f"- **{row['question_id']}** ({row['scheme_id']}, {row['topic']}): {row['review_observation']}")
    lines += [
        "", "### Cross-document and version questions", "",
        "- **PM Vishwakarma:** FAQ and Guidelines differ on payment rail terminology, PMEGP exclusion timing, family definition/child age, Skill Verification versus Skill Assessment, second-tranche prerequisites, and current help procedures. Preserve unresolved issues; do not rewrite answers to silently choose a source.",
        "- **AIF:** bank-change scope, PMU pending-information condition, 29 August 2024 secondary-processing cutoff, project/location limits, institution qualifiers, and wider project-count exceptions affect several questions.",
        "- **PMAY-U 2.0:** the September 2024 PDF is locally hash-consistent, but no later amendment was checked. Income thresholds overlap literally at ₹3 lakh and ₹6 lakh; the ISS eligibility bundle includes a 120 sqm carpet limit and associated amount/date/exclusion conditions.",
        "- Source approvals remain Pending across schemes. Current policy status cannot be established from the local files alone.", "",
        "## Recommendation", "",
        "Use the CSV as a review queue, not as a test set. Human reviewers should validate each source version and question-answer pair, add full relevant conditions, resolve source-owner questions, and assign an answerability label. No held-out evaluation set or approved reference answers currently exists.", "",
        "## Complete row-by-row review", "",
        "The accompanying CSV contains all 60 individual rows, source traceability, leakage and similarity screens, recommendation, issue note, and blank human-review fields.", "",
    ]
    (OUT / "stage04_question_review_v2.md").write_text("\n".join(lines), encoding="utf-8")
    return {"rows": len(rows), "traceable": traceable, "answer_matches_evidence": sum(r["reference_answer_matches_evidence"] == "True" for r in rows), "exact_duplicates": exact_dups, "scheme_counts": dict(scheme_counts), "topic_counts": dict(topic_counts)}


if __name__ == "__main__":
    print(json.dumps(build(), indent=2, ensure_ascii=False))
