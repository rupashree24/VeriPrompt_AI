"""Consolidate Stage 05 V4 claim recommendations without setting human decisions."""
import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data/stage4_5_candidates_v4"
REVIEW = BASE / "source_review"

PV_INSUFFICIENT = {
    "S05-V2-004-02", "S05-V2-011-01", "S05-V2-075-01",
    "S05-V2-092-01", "S05-V2-094-01",
}
PV_SOURCE_REASONS = {
    "FAQ": "Hold for verification: local FAQ has unresolved cross-source differences in payment-rail wording, PMEGP exclusion scope, family/child-age definition and operational contact procedures; no update date is present.",
    "Guidelines": "Approve with limitations as a human recommendation only: this exact v3.0 PDF is hash-consistent and provides the stronger eligibility, tranche, guarantee and process detail, but current-version status is unverified.",
}


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def build():
    claims = json.loads((BASE / "stage05_claim_candidates_v4.json").read_text(encoding="utf-8"))
    if len(claims) != 81 or len({x["claim_id"] for x in claims}) != 81:
        raise ValueError("V4 must contain 81 unique claim IDs")
    aif = {r["claim_id"]: r for r in read_csv(REVIEW / "aif_final_claim_decisions.csv")}
    pmay = {r["claim_id"]: r for r in read_csv(REVIEW / "pmay_final_claim_decisions.csv")}
    pmaudit = {r["claim_id"]: r for r in read_csv(REVIEW / "pm_vishwakarma_claim_audit.csv")} if (REVIEW / "pm_vishwakarma_claim_audit.csv").exists() else {}
    # The prior V3 source audit stores this table under data/stage4_5_candidates_v3.
    if not pmaudit:
        pmaudit = {r["claim_id"]: r for r in read_csv(ROOT / "data/stage4_5_candidates_v3/pm_vishwakarma_claim_audit.csv")}
    pv = {r["claim_id"]: r for r in claims if r["scheme_id"] == "SCH067"}
    if len(aif) != 27 or len(pmay) != 22 or len(pmaudit) != 32 or len(pv) != 32:
        raise ValueError("Expected all AIF, PMAY and PM Vishwakarma review rows")

    consolidated = []
    for claim in claims:
        cid = claim["claim_id"]
        if claim["scheme_id"] == "SCH039":
            source_review = aif[cid]
            label = source_review["recommended_human_label"]
            observation = source_review["explanation"]
            fix = source_review["required_correction_or_limitation"]
            source_rec = source_review["source_document"]
            source_reason = "Document-level source approval remains Pending; see the AIF source-specific recommendation in the final review."
            confidence = source_review["confidence"]
        elif claim["scheme_id"] == "SCH072":
            source_review = pmay[cid]
            label = source_review["recommended_human_label"]
            observation = source_review["assessment"]
            fix = source_review["required_correction_or_limitation"]
            source_rec = "PMAY-U 2.0 Guidelines"
            source_reason = source_review["source_approval_reason"]
            confidence = source_review["confidence"]
        else:
            source_review = pmaudit[cid]
            action = source_review["suggested_action"]
            label = "Insufficient Evidence" if cid in PV_INSUFFICIENT else "Supported"
            observation = source_review["evidence_agreement"]
            fix = source_review["suggested_action"]
            if claim.get("v4_change_type") == "rewritten" and cid not in PV_INSUFFICIENT:
                observation = "The prior V3 source audit recommended a rewrite. The V4 wording now includes that correction and the V4 validation report traces its supplemental evidence; the recommendation applies to V4 wording, not the older V3 text."
                fix = "Retain the V4 qualifier, then confirm the current source version and passage during human review."
            if cid in PV_INSUFFICIENT:
                fix += " Preserve the exact unresolved condition noted in the source audit; do not resolve FAQ/Guidelines differences by assumption."
            source_rec = "PM Vishwakarma " + ("FAQ" if "FAQ" in claim["source_url"] else "Guidelines")
            source_reason = PV_SOURCE_REASONS["FAQ" if "FAQ" in claim["source_url"] else "Guidelines"]
            confidence = "Medium" if cid in PV_INSUFFICIENT or action != "Retain." else "High"
        consolidated.append({
            "claim_id": cid, "baseline_claim_id": claim["baseline_claim_id"], "scheme_id": claim["scheme_id"],
            "claim_text": claim["claim"], "candidate_label_unchanged": claim["candidate_label"],
            "evidence_exact": claim["evidence"], "source_url": claim["source_url"],
            "document_hash": claim["document_hash"], "page_number": claim["page_number"],
            "supplemental_evidence_json": json.dumps(claim.get("supplemental_evidence", []), ensure_ascii=False),
            "v4_change_type": claim.get("v4_change_type", "not_recorded"),
            "policy_date": claim["policy_date"], "recommended_human_label": label,
            "recommended_source_approval_status": "Pending", "source_document_recommendation": source_rec,
            "source_approval_reason": source_reason, "review_assessment": observation,
            "required_correction_or_limitation": fix, "confidence": confidence,
            "human_label": "", "source_approved": "", "reviewer": "", "review_date": "", "review_notes": "",
        })

    REVIEW.mkdir(parents=True, exist_ok=True)
    fields = list(consolidated[0])
    with (REVIEW / "stage05_consolidated_claim_decisions_v4.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader(); writer.writerows(consolidated)
    template_fields = ["claim_id", "baseline_claim_id", "scheme_id", "claim_text", "evidence", "source_url", "document_hash", "page_number", "policy_date", "human_label", "source_approved", "reviewer", "review_date", "review_notes"]
    with (REVIEW / "stage05_final_human_review_template_v4.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=template_fields); writer.writeheader()
        for c in claims:
            writer.writerow({"claim_id": c["claim_id"], "baseline_claim_id": c["baseline_claim_id"], "scheme_id": c["scheme_id"], "claim_text": c["claim"], "evidence": c["evidence"], "source_url": c["source_url"], "document_hash": c["document_hash"], "page_number": c["page_number"], "policy_date": c["policy_date"], "human_label": "", "source_approved": "", "reviewer": "", "review_date": "", "review_notes": ""})

    counts = Counter(row["recommended_human_label"] for row in consolidated)
    source_rows = [
        ("AIF Scheme Overview", 2, "Approve with limitations", "High-level source; historical APMC extension and broad guarantee ceiling supported; current policy status unverified."),
        ("AIF FAQs", 15, "Hold", "Project limits, operational routes and eligibility qualifiers require reconciliation with Guidelines."),
        ("AIF Scheme Guidelines (September 2024)", 10, "Hold", "Project/location scope and post-FY2025-26 disbursement status unresolved."),
        ("PM Vishwakarma FAQ", 32, "Hold", "Source audit identifies unresolved policy wording conflicts and undated operational guidance."),
        ("PM Vishwakarma Guidelines v3.0", 32, "Approve with limitations", "Local file integrity and detailed terms are stronger; current edition is unverified."),
        ("PMAY-U 2.0 Scheme Guidelines (September 2024)", 22, "Pending", "Hash-consistent local source; later amendments and current status were not established."),
    ]
    md = ["# Stage 05 V4 Consolidated Claim Review", "", "## Status and method", "",
          "This report consolidates the AIF and PMAY claim reviews and the existing PM Vishwakarma claim-by-claim source audit for all 81 V4 claims. The candidate dataset, V4 human-review CSV and prior V2/V3 files are inputs only. Recommendations are not human labels or approvals. Each row in the companion CSV retains the original claim/evidence/source metadata, carries a recommended label and correction note, and leaves the human decision/reviewer fields blank.", "",
          "AIF recommendations come from `aif_final_claim_review.md` and `aif_final_claim_decisions.csv`; PMAY recommendations come from the analogous PMAY final review; PM Vishwakarma claim scope/evidence comes from `pm_vishwakarma_existing_audit.md` and `pm_vishwakarma_claim_audit.csv`, checked against the actual V4 wording and its supplemental evidence for the eight V4 rewrites. The PM Vishwakarma labels below are recommendations, not source-owner determinations. All source approval statuses remain Pending.", "",
          "## Consolidated recommendation counts", "", f"- Total V4 candidates: **{len(consolidated)}**.",
          "- Scheme counts: AIF 27; PM Vishwakarma 32; PMAY-U 2.0 22.",
          "- Recommended labels: **" + "; ".join(f"{k}: {v}" for k, v in sorted(counts.items())) + ".**",
          "- Unsupported: **0**; Contradicted: **0**. No negative label was invented to balance the classes. No candidate has a verified human label.",
          "- Source approval recommendation status in each claim row: **Pending**.", "",
          "Current data has no human-verified examples for any class. Because no Unsupported or Contradicted claim is established by the local reviews, Stage 05 is not a balanced labeled evaluation set. To build those classes, reviewers must inspect the complete approved current source corpus and document either a material absence of support or an explicit conflicting passage. Additional human work is necessary before ground-truth evaluation.", "",
          "## Source-level recommendations", "", "| Source | Dependent V4 claims | Human recommendation | Reason |", "|---|---:|---|---|"]
    for title, count, rec, reason in source_rows:
        md.append(f"| {title} | {count} | {rec} (recommendation only; approval remains Pending) | {reason} |")
    md += ["", "## Material issues preserved", "",
           "- **AIF:** same-location aggregate cap versus different-location project cap; private-sector project-count scope and exception list; bank-change routes and 75-day trigger; secondary-processing sanction cutoff; guarantee route/fee terms; scheduled participating-bank qualifiers; and the FY2025–26 disbursement schedule remain matters for official/human confirmation.",
           "- **PM Vishwakarma:** FAQ/Guidelines differ on payment-rail naming, PMEGP exclusion duration, family/child age definition and selected operational procedures. The V4 rewrites add Guidelines-supported first-tranche repayment and six-month requirements for second tranche, the informal-sector alternative, the fully repaid-loan exception, and necessary-condition scope for trade eligibility. The five existing human-verification holds remain unresolved; v3.0 currentness is unverified.",
           "- **PMAY-U 2.0:** income-band boundaries at ₹3 lakh and ₹6 lakh; full ISS combined limits (including carpet area); balance-transfer condition; 01.09.2024 sanction AND disbursal rule; and September 2024 currentness remain unresolved.",
           "- **Provenance:** source hashes establish local byte integrity only. A separate Stage 1–3 audit identifies a stale/mismatched SCH023 document-audit hash; this does not affect the three V4 schemes but must be resolved before relying on that source elsewhere.", "",
           "## Review procedure", "",
           "Use `stage05_final_human_review_template_v4.csv` for actual reviewer decisions. For each claim, confirm current source version and complete context, decide the human label using the chosen evidence corpus, record source approval independently, and fill reviewer/date/notes only when a real person completes review. Do not copy recommendation fields into human decision fields without review.", "",
           "The consolidated decisions CSV is a recommendation ledger, not the human-review form. The original V4 CSV remains the baseline template and was not changed.", ""]
    (REVIEW / "stage05_consolidated_claim_review_v4.md").write_text("\n".join(md), encoding="utf-8")
    return {"claims": len(consolidated), "label_counts": dict(counts), "source_count": len(source_rows)}


if __name__ == "__main__":
    print(json.dumps(build(), indent=2, ensure_ascii=False))
