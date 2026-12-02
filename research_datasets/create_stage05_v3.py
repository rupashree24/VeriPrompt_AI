from __future__ import annotations

import copy
import difflib
import hashlib
import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
V2_DIR = ROOT / "data" / "stage4_5_candidates_v2"
V2_PATH = V2_DIR / "stage05_claim_candidates_v2.json"
V3_DIR = ROOT / "data" / "stage4_5_candidates_v3"
V3_PATH = V3_DIR / "stage05_claim_candidates_v3.json"
REPORT_PATH = V3_DIR / "stage05_v2_vs_v3_comparison.md"
PAGES_PATH = ROOT / "data" / "stage3_generated" / "eligible_pages.json"

# V2 positions are one-based and refer to the preserved baseline.
REWRITES = {
    4: "Each eligible digital transaction earns a Re. 1 incentive, up to 100 eligible transactions per month.",
    5: "Under PM Vishwakarma, the digital-transaction incentive is credited monthly to the beneficiary's bank account through DBT using Aadhaar Enabled Payment System.",
    13: "Working with hands and tools is one condition for registration under PM Vishwakarma as an artisan or craftsperson.",
    29: "For eligible beneficiaries with a loan tenure of more than five years, the PMAY-U 2.0 interest-subsidy provision sets a maximum release of INR 1.80 lakh.",
    30: "For eligible beneficiaries with a loan tenure of more than five years, the PMAY-U 2.0 interest-subsidy provision sets a maximum NPV of INR 1.50 lakh at an 8.5 percent discount rate.",
    32: "Under the combined PMAY-U 2.0 subsidy eligibility provision, the household-income threshold is up to INR 9 lakh; it applies alongside the stated loan, property, and subsidy terms and does not alone establish eligibility.",
    33: "Under the same combined PMAY-U 2.0 subsidy eligibility provision, the loan-value threshold is up to INR 25 lakh for property valued up to INR 35 lakh; these limits apply alongside the stated income and subsidy terms.",
    34: "Under the same combined PMAY-U 2.0 subsidy eligibility provision, the benefit is a 4 percent subsidy on the first INR 8 lakh for a tenure up to 12 years, subject to the stated income, loan, and property thresholds.",
    80: "All loans sanctioned and disbursed to PM Vishwakarma beneficiaries under the Scheme are eligible for guarantee coverage.",
    85: "The Union Budget announcement set the next five years as the period for addressing the housing needs of the one crore urban poor and middle-class families under PMAY-U 2.0.",
}
MERGES = {
    11: ((11, 12), "A skilled beneficiary who maintains a standard loan account may receive the second loan tranche if they have adopted digital transactions in their business OR have undergone Advanced Skill Training."),
    48: ((48, 49), "To apply for an AIF loan, complete the application form available on the portal AND upload a copy of the Detailed Project Report (DPR)."),
    62: ((62, 63), "The AIF source states that reduced post-harvest inefficiencies lead to a larger share of produce reaching the market and hence to better quality and prices for consumers."),
    67: ((67, 68), "The National, State, and District Level Monitoring Committees are to ensure real-time monitoring AND effective feedback about implementation of the proposed scheme."),
}

def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def v2_manifest() -> dict[str, str]:
    return {p.name: sha256(p) for p in sorted(V2_DIR.iterdir()) if p.is_file()}

def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip().casefold()

def duplicate_pairs(rows: list[dict[str, Any]], threshold: float = 0.86) -> tuple[list[tuple[str, str]], list[tuple[str, str, float]]]:
    exact: list[tuple[str, str]] = []
    near: list[tuple[str, str, float]] = []
    normalized = [normalize(r["claim"]) for r in rows]
    for i, left in enumerate(normalized):
        for j in range(i + 1, len(normalized)):
            right = normalized[j]
            if left == right:
                exact.append((rows[i]["claim_id"], rows[j]["claim_id"]))
            else:
                score = difflib.SequenceMatcher(None, left, right).ratio()
                if score >= threshold:
                    near.append((rows[i]["claim_id"], rows[j]["claim_id"], round(score, 3)))
    return exact, near

def evidence_trace(rows: list[dict[str, Any]], pages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    page_index = {(p.get("sha256"), str(p.get("page"))): p for p in pages}
    failures = []
    for row in rows:
        page = page_index.get((row.get("document_hash"), str(row.get("page_number"))))
        matched = bool(
            page
            and page.get("scheme_id") == row.get("scheme_id")
            and page.get("source_url") == row.get("source_url")
            and normalize(row.get("evidence", "")) in normalize(page.get("text", ""))
        )
        if not matched:
            failures.append({"claim_id": row.get("claim_id"), "document_hash": row.get("document_hash"), "page_number": row.get("page_number")})
    return failures

def build() -> dict[str, Any]:
    before_manifest = v2_manifest()
    baseline = json.loads(V2_PATH.read_text(encoding="utf-8"))
    pages = json.loads(PAGES_PATH.read_text(encoding="utf-8"))
    if len(baseline) != 85:
        raise ValueError(f"Expected 85 V2 claims, found {len(baseline)}")

    out: list[dict[str, Any]] = []
    consumed: set[int] = set()
    for position, original in enumerate(baseline, start=1):
        if position in consumed:
            continue
        if position in MERGES:
            positions, merged_text = MERGES[position]
            if positions[0] != position:
                raise AssertionError("Merge must be anchored at its first V2 position")
            source_rows = [baseline[p - 1] for p in positions]
            row = copy.deepcopy(source_rows[0])
            # Merge only candidates with identical evidence and provenance metadata.
            for source in source_rows[1:]:
                for key in ("evidence", "source_url", "scheme_id", "document_hash", "page_number", "policy_date", "source_approval_status", "label_status", "candidate_label"):
                    if source.get(key) != row.get(key):
                        raise ValueError(f"Cannot merge {positions}: differing {key}")
            row["claim"] = merged_text
            row["merged_from_claim_ids"] = [source["claim_id"] for source in source_rows]
            row["merged_from_baseline_claim_ids"] = list(dict.fromkeys(source["baseline_claim_id"] for source in source_rows))
            consumed.update(positions)
            out.append(row)
        else:
            row = copy.deepcopy(original)
            if position in REWRITES:
                row["claim"] = REWRITES[position]
            out.append(row)
            consumed.add(position)

    exact, near = duplicate_pairs(out)
    trace_failures = evidence_trace(out, pages)
    baseline_after = v2_manifest()
    if before_manifest != baseline_after:
        raise RuntimeError("A V2 baseline file changed during V3 generation")
    if trace_failures:
        raise ValueError(f"Evidence trace failures: {trace_failures}")
    if any(r.get("label_status") != "candidate_needs_human_review" for r in out):
        raise ValueError("A V3 candidate is not pending human review")
    if any(r.get("candidate_label") in {"Unsupported", "Contradicted"} for r in out):
        raise ValueError("Unsupported/Contradicted labels are prohibited in this generation")

    V3_DIR.mkdir(parents=True, exist_ok=True)
    V3_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    changed = []
    merged_positions = {p for group, _ in MERGES.values() for p in group}
    for i, row in enumerate(baseline, start=1):
        if i in merged_positions:
            continue
        match = next((r for r in out if r["claim_id"] == row["claim_id"]), None)
        if match and match["claim"] != row["claim"]:
            changed.append({"v2_position": i, "claim_id": row["claim_id"], "before": row["claim"], "after": match["claim"]})
    merge_items = [{"v2_positions": list(pos), "claim_ids": [baseline[p-1]["claim_id"] for p in pos], "v3_claim_id": next(r["claim_id"] for r in out if r.get("merged_from_claim_ids") == [baseline[p-1]["claim_id"] for p in pos]), "v3_claim": text} for pos, text in MERGES.values()]
    report = {
        "baseline_v2_claim_count": len(baseline),
        "v3_claim_count": len(out),
        "merge_count": len(MERGES),
        "rewrite_count": len(changed),
        "evidence_traceable_claims": len(out) - len(trace_failures),
        "evidence_trace_failures": trace_failures,
        "v2_exact_duplicate_pairs": duplicate_pairs(baseline)[0],
        "v3_exact_duplicate_pairs": exact,
        "v2_near_duplicate_pairs_threshold_0_86": duplicate_pairs(baseline)[1],
        "v3_near_duplicate_pairs_threshold_0_86": near,
        "near_duplicate_dispositions": [
            {"left": "S05-V2-019-01", "right": "S05-V2-020-01", "disposition": "retain as distinct categories", "reason": "LIG and MIG have different income bands; overlapping wording does not make the categories duplicates."},
            {"left": "S05-V2-058-01", "right": "S05-V2-058-02", "disposition": "retain as distinct mechanisms", "reason": "Interest subvention and incentives through convergence are separate mechanisms named in the evidence."},
            {"left": "S05-V2-058-01", "right": "S05-V2-058-03", "disposition": "retain as distinct mechanisms", "reason": "Interest subvention and credit guarantees are separate mechanisms named in the evidence."},
            {"left": "S05-V2-021-01", "right": "S05-V2-021-02", "disposition": "retain as distinct subsidy metrics", "reason": "The release cap and NPV cap (including its discount rate) are different measures in the same provision; shared eligibility and tenure qualifiers are required."},
        ],
        "v2_file_sha256": before_manifest,
        "v2_baseline_unchanged": before_manifest == baseline_after,
        "all_pending_human_review": all(r["label_status"] == "candidate_needs_human_review" for r in out),
        "no_unsupported_or_contradicted": not any(r["candidate_label"] in {"Unsupported", "Contradicted"} for r in out),
        "rewrites": changed,
        "merges": merge_items,
    }
    REPORT_PATH.write_text(render_report(report), encoding="utf-8")
    return report

def render_report(report: dict[str, Any]) -> str:
    lines = [
        "# Stage 05 V2 versus V3 comparison", "",
        "V2 is preserved as the read-only baseline. V3 is written to `data/stage4_5_candidates_v3/`. No Gemini calls were made. All V3 candidates remain pending human review; no source approval or candidate label was promoted.", "",
        "## Summary", "",
        f"- V2 claims: {report['baseline_v2_claim_count']}",
        f"- V3 claims: {report['v3_claim_count']}",
        f"- Merges: {report['merge_count']} (four pairs reduced the row count by four)",
        f"- Rewrites: {report['rewrite_count']} claim rows rewritten; their original evidence and provenance remain attached.",
        f"- Evidence traceability: {report['evidence_traceable_claims']}/{report['v3_claim_count']} claims matched exact stored source text by document hash, page, scheme ID, and URL after whitespace normalization.",
        f"- Human review status preserved for all V3 rows: {report['all_pending_human_review']}",
        f"- Unsupported/Contradicted labels generated: {not report['no_unsupported_or_contradicted']}",
        "",
        "## Approved merges", "",
        "| V2 positions | V2 claim IDs | V3 claim ID | Merged V3 wording |", "|---|---|---|---|",
    ]
    for item in report["merges"]:
        lines.append(f"| {', '.join(map(str,item['v2_positions']))} | {', '.join(item['claim_ids'])} | {item['v3_claim_id']} | {item['v3_claim']} |")
    lines += ["", "Each merge combines records with identical evidence and source metadata. Both source claim IDs and baseline claim IDs are retained in the merged V3 record.", "", "## Rewrites", "", "| V2 position | Claim ID | V2 wording | V3 wording |", "|---:|---|---|---|"]
    for item in report["rewrites"]:
        lines.append(f"| {item['v2_position']} | {item['claim_id']} | {item['before']} | {item['after']} |")
    lines += ["", "## Duplicate and near-duplicate scan", "", "Exact duplicates require identical normalized claim text. Near duplicates use `difflib.SequenceMatcher` similarity >= 0.86; this is a screening heuristic and not a semantic adjudication.", "", f"- V2 exact duplicate pairs: {len(report['v2_exact_duplicate_pairs'])}", f"- V3 exact duplicate pairs: {len(report['v3_exact_duplicate_pairs'])}", f"- V2 near-duplicate pairs (>= 0.86): {len(report['v2_near_duplicate_pairs_threshold_0_86'])}", f"- V3 near-duplicate pairs (>= 0.86): {len(report['v3_near_duplicate_pairs_threshold_0_86'])}", ""]
    for label in ("v2_exact_duplicate_pairs", "v3_exact_duplicate_pairs", "v2_near_duplicate_pairs_threshold_0_86", "v3_near_duplicate_pairs_threshold_0_86"):
        pairs = report[label]
        if pairs:
            lines.append(f"### {label.replace('_',' ')}")
            lines.append("")
            for pair in pairs:
                lines.append("- " + " / ".join(map(str, pair)))
            lines.append("")
    lines += ["### Near-duplicate dispositions", "", "| Claims | Decision | Reason |", "|---|---|---|"]
    for item in report["near_duplicate_dispositions"]:
        lines.append(f"| {item['left']} / {item['right']} | {item['disposition']} | {item['reason']} |")
    lines.append("")
    lines += ["## Baseline V2 file hashes", "", "The following manifest was recorded before generation and matched again immediately after generation. The V2 files were not written by this process.", "", "| File | SHA-256 |", "|---|---|"]
    for name, digest in report["v2_file_sha256"].items():
        lines.append(f"| `{name}` | `{digest}` |")
    lines += ["", f"**V2 baseline unchanged:** {report['v2_baseline_unchanged']}", ""]
    return "\n".join(lines)

if __name__ == "__main__":
    result = build()
    print(json.dumps({k: result[k] for k in ("baseline_v2_claim_count", "v3_claim_count", "merge_count", "rewrite_count", "evidence_traceable_claims", "v2_baseline_unchanged")}, indent=2))
