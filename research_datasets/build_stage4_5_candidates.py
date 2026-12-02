"""Build explicitly unapproved Stage 04/05 review candidates from Stage 3 facts.

No model calls are made. Candidate records are never promoted to ground truth.
"""
import csv
import json
import re
from difflib import SequenceMatcher
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STAGE3 = ROOT / "data" / "stage3_generated"
OUT = ROOT / "data" / "stage4_5_candidates"
TARGET = 100

TOPICS = {
    "eligibility": "eligibility conditions",
    "benefits": "benefits or assistance",
    "exclusions": "exclusions",
    "age": "age requirements",
    "income": "income requirements",
    "required_documents": "required documents",
    "application_procedure": "application procedure",
    "geography": "geographical scope",
    "effective_date": "policy dates",
}


def norm(value):
    return re.sub(r"\s+", " ", value).strip().casefold()


def question_for(scheme, topic, quote, page):
    prompts = {
        "eligibility": "What eligibility condition does the source specify",
        "benefits": "What benefit or assistance does the source describe",
        "exclusions": "Which exclusion does the source state",
        "age": "What age requirement does the source state",
        "income": "What income requirement does the source state",
        "required_documents": "Which documents does the source identify",
        "application_procedure": "What application step or channel does the source specify",
        "geography": "What geographic scope does the source specify",
        "effective_date": "What policy date does the source state",
    }
    number = re.search(r"(?:Rs\.?\s*[\d,]+|\b\d[\d,.%/-]*(?:\s*(?:years?|months?|per cent|percent))?)", quote, re.I)
    words = quote.split()
    anchor = " ".join(words[max(0, len(words)//2-3):len(words)//2+3]) if words else "the cited passage"
    if number:
        anchor = " ".join(quote[max(0, number.start()-28):number.end()+28].split())
    anchor = anchor.rstrip(" ,;:")[:90]
    return f"{prompts[topic]} for {scheme}, in the passage referring to ‘{anchor}’ (page {page})?"


def load_json(name):
    return json.loads((STAGE3 / name).read_text(encoding="utf-8"))


def candidates():
    pages = load_json("eligible_pages.json")
    page_lookup = {(p["sha256"], p["page"]): p for p in pages}
    fact_files = [
        ("facts_v3_test.json", 0),
        ("facts_v2_experimental.json", 1),
        ("facts.json", 2),
    ]
    items = []
    for filename, rank in fact_files:
        for row in load_json(filename):
            page = page_lookup.get((row.get("sha256"), row.get("page")))
            quote = row.get("evidence", "")
            if not page or row.get("field") not in TOPICS:
                continue
            if row.get("status") != "needs_human_review":
                continue
            if row.get("policy_status") not in {"candidate_accept", "approved", "historical_approved"}:
                continue
            if len(quote) < 45 or len(quote) > 700 or "�" in quote:
                continue
            if norm(quote) not in norm(page.get("text", "")):
                continue
            if re.search(r"twitter|facebook|linkedin|instagram|table of contents|cookie policy", quote, re.I):
                continue
            items.append((rank, row, quote))
    items.sort(key=lambda x: (x[0], x[1]["scheme_id"], x[1]["page"], x[1]["field"], norm(x[2])))

    selected = []
    seen = set()
    per_scheme_topic = Counter()
    for rank, row, quote in items:
        key = (row["scheme_id"], norm(quote))
        if key in seen:
            continue
        # First pass spreads candidates over topics and schemes. The later
        # relaxation only fills the requested review queue when distinct items exist.
        if per_scheme_topic[(row["scheme_id"], row["field"])] >= 10:
            continue
        seen.add(key)
        per_scheme_topic[(row["scheme_id"], row["field"])] += 1
        selected.append((rank, row, quote))
    if len(selected) < TARGET:
        for rank, row, quote in items:
            key = (row["scheme_id"], norm(quote))
            if key not in seen:
                seen.add(key)
                selected.append((rank, row, quote))
                if len(selected) >= TARGET:
                    break

    rows = []
    for i, (rank, row, quote) in enumerate(selected[:TARGET], 1):
        topic = row["field"]
        rows.append({
            "question_id": f"S04-CAND-{i:03d}",
            "scheme_id": row["scheme_id"],
            "scheme_name": row["scheme_name"],
            "question": question_for(row["scheme_name"], topic, quote, row["page"]),
            "reference_answer": quote,
            "evidence": quote,
            "source_url": row["source_url"],
            "document_hash": row["sha256"],
            "page_number": row["page"],
            "policy_date": row.get("effective_date") or "",
            "topic": topic,
            "difficulty": "single_passage_candidate",
            "answerability": "candidate_answerable_pending_review",
            "verification_status": "needs_human_review",
            "source_approval_status": row.get("policy_status", "unreviewed"),
            "extraction_version": ["Gemini pilot V3", "regex V2", "keyword V1"][rank],
        })
    return rows, len(items)


def write_csv(path, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else [])
        writer.writeheader()
        writer.writerows(rows)


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    rows, traceable_count = candidates()
    (OUT / "stage04_question_candidates.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    review = [{**r, "reviewer_decision": "", "reviewer": "", "review_notes": ""} for r in rows]
    write_csv(OUT / "stage04_human_review.csv", review)

    # These are supported-class candidates only. They remain unverified until a
    # qualified reviewer approves the source and confirms atomic entailment.
    claim_rows = [{
        "claim_id": f"S05-S-CAND-{i:03d}",
        "claim": row["reference_answer"],
        "candidate_label": "Supported",
        "label_status": "candidate_needs_human_review",
        "evidence": row["evidence"],
        "source_url": row["source_url"],
        "scheme_id": row["scheme_id"],
        "document_hash": row["document_hash"],
        "page_number": row["page_number"],
        "policy_date": row["policy_date"],
        "reason_for_candidate": "Exact extracted passage; source approval and semantic support remain unreviewed.",
        "reviewer_label": "",
        "reviewer": "",
        "review_notes": "",
    } for i, row in enumerate(rows, 1)]
    (OUT / "stage05_claim_candidates.json").write_text(json.dumps(claim_rows, ensure_ascii=False, indent=2), encoding="utf-8")
    write_csv(OUT / "stage05_human_review.csv", claim_rows)
    normalized_claims = [norm(r["claim"]) for r in claim_rows]
    near_pairs = []
    for i, left in enumerate(normalized_claims):
        for j in range(i + 1, len(normalized_claims)):
            right = normalized_claims[j]
            if min(len(left), len(right)) >= 40:
                score = SequenceMatcher(None, left, right).ratio()
                if score >= 0.90:
                    near_pairs.append({"claim_id_1": claim_rows[i]["claim_id"], "claim_id_2": claim_rows[j]["claim_id"], "similarity": round(score, 4)})
    (OUT / "stage05_duplicate_report.json").write_text(json.dumps({
        "candidate_rows": len(claim_rows),
        "exact_duplicate_groups": sum(v > 1 for v in Counter(normalized_claims).values()),
        "near_duplicate_threshold": 0.90,
        "near_duplicate_pairs": near_pairs,
        "status": "candidate-level automated screen; human review required",
    }, indent=2), encoding="utf-8")

    stage4_source_lookup = {(p["sha256"], p["page"]): p["text"] for p in load_json("eligible_pages.json")}
    evidence_matches = [
        norm(row["evidence"]) in norm(stage4_source_lookup.get((row["document_hash"], row["page_number"]), "!"))
        for row in claim_rows
    ]
    (OUT / "stage05_evidence_validation.json").write_text(json.dumps({
        "candidate_rows": len(claim_rows),
        "source_page_quote_matches": sum(evidence_matches),
        "source_page_quote_match_rate": sum(evidence_matches) / len(evidence_matches) if evidence_matches else None,
        "human_approved_source_rows": 0,
        "verified_ground_truth_rows": 0,
        "interpretation": "Verbatim source-page presence is a provenance check only; it does not establish policy currency, correct scheme attribution, or human entailment labels.",
    }, indent=2), encoding="utf-8")

    comparisons = {}
    source_pages = load_json("eligible_pages.json")
    source_lookup = {(p["sha256"], p["page"]): p["text"] for p in source_pages}
    for name in ("facts.json", "facts_v2_experimental.json", "facts_v3_test.json"):
        facts = load_json(name)
        matched = [
            norm(r.get("evidence", "")) in norm(source_lookup.get((r.get("sha256"), r.get("page")), "!"))
            for r in facts
        ]
        keys = [(r.get("scheme_id"), r.get("sha256"), r.get("page"), norm(r.get("evidence", ""))) for r in facts]
        comparisons[name] = {
            "candidate_count": len(facts),
            "all_need_human_review": all(r.get("status") == "needs_human_review" for r in facts),
            "field_counts": dict(Counter(r.get("field") for r in facts)),
            "source_page_quote_matches": sum(matched),
            "source_page_quote_match_rate": sum(matched) / len(matched) if matched else None,
            "duplicate_evidence_rows": len(keys) - len(set(keys)),
        }
    comparisons["interpretation"] = {
        "V1": "Largest candidate yield (1035); 241 duplicate evidence rows and heavy geography classification suggest high review burden.",
        "V2": "514 candidates, no exact duplicate evidence rows; stricter sentence rules reduce volume, but lexical classification still does not establish semantic correctness.",
        "V3": "31 candidates from a six-page Gemini pilot with no recorded extraction errors; too small and selectively sampled for a quality or accuracy comparison.",
        "shared_limitations": "All outputs are unreviewed candidates. Exact source quote presence checks provenance only, not correct scheme attribution, field classification, completeness, currentness, or entailment.",
        "selection": "Candidate generation prioritizes V3, then V2, then V1 for review diversity; this is not an accuracy-based winner selection.",
    }
    (OUT / "stage3_extraction_comparison.json").write_text(json.dumps(comparisons, indent=2), encoding="utf-8")

    report = {
        "generated_at": "reproducible local build; no external API calls",
        "source_documents_human_approved": 0,
        "input_traceable_candidate_rows": traceable_count,
        "stage04_candidate_rows": len(rows),
        "stage04_validated_final_rows": 0,
        "stage05_supported_candidate_rows": len(claim_rows),
        "stage05_verified_ground_truth_rows": 0,
        "stage05_class_counts_verified": {"Supported": 0, "Unsupported": 0, "Contradicted": 0},
        "reason": "All existing Stage 3 review records are AI preliminary or candidate_accept and lack named human approval, effective dates, and approval notes. No supported/unsupported/contradicted ground truth is asserted.",
        "additional_evidence_needed": "Human source approval with currentness/version confirmation; independent claim labels; corpus-completeness review for unsupported cases; direct conflicting authoritative passages for contradicted cases.",
    }
    (OUT / "validation_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
