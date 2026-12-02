from __future__ import annotations

import copy
import csv
import difflib
import hashlib
import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
V2_DIR = ROOT / "data" / "stage4_5_candidates_v2"
V3_DIR = ROOT / "data" / "stage4_5_candidates_v3"
V4_DIR = ROOT / "data" / "stage4_5_candidates_v4"
V3_JSON = V3_DIR / "stage05_claim_candidates_v3.json"
V3_REVIEW_CSV = V3_DIR / "stage05_human_review_v3.csv"
AUDIT_CSV = V3_DIR / "pm_vishwakarma_claim_audit.csv"
V4_JSON = V4_DIR / "stage05_claim_candidates_v4.json"
V4_CSV = V4_DIR / "stage05_human_review_v4.csv"
COMPARISON_MD = V4_DIR / "stage05_v3_vs_v4_comparison.md"
VALIDATION_JSON = V4_DIR / "stage05_v4_validation_report.json"
README = V4_DIR / "README.md"
CLEAN_PAGES = ROOT / "data" / "stage3_generated" / "clean_pages.json"
ELIGIBLE_PAGES = ROOT / "data" / "stage3_generated" / "eligible_pages.json"

FAQ_URL = "https://pmvishwakarma.gov.in/Home/FAQ"
FAQ_HASH = "354709b1bcbd13c42cba986721097120afab75743ab0ac6a6bebe7a3306009c5"
GUIDE_URL = "https://pmvishwakarma.gov.in/cdn/MiscFiles/eng_v30.0_PM_Vishwakarma_Guidelines_final.pdf"
GUIDE_HASH = "bea3f55ade5f124ec2eb3be6ec710539aa76b8355d61e8d5e3a773273cd46ebe"

REWRITES = {
    "S05-V2-002-01": "An eligible person may register for PM Vishwakarma through the portal.",
    "S05-V2-003-01": "A toolkit incentive of up to Rs. 15,000 is provided after Skill Assessment at the start of Basic Training through e-RUPI/e-vouchers for use at designated centres to procure improved toolkits.",
    "S05-V2-008-02": "A skilled beneficiary is eligible for the second loan tranche only after availing and fully repaying the first tranche, maintaining a standard loan account, and either adopting digital transactions in their business or undergoing Advanced Training; the second tranche cannot be granted before six months after first-tranche disbursement.",
    "S05-V2-009-03": "A registrant must work in the unorganized or informal sector on a self-employment basis.",
    "S05-V2-010-02": "A beneficiary must not have availed a similar Central or State credit-based loan for self-employment or business development in the past five years, calculated from the loan sanction date; fully repaid PM SVANidhi or MUDRA loans are an exception.",
    "S05-V2-013-01": "Registration requires Aadhaar, a mobile number, bank details and a ration card; if the beneficiary has no ration card, they must provide Aadhaar numbers for all family members, and additional information may be required.",
    "S05-V2-087-01": "Engagement in one of the 18 trades listed in the PM Vishwakarma Guidelines is one eligibility condition, subject to the Scheme's other criteria.",
    "S05-V2-079-01": "A person who has fully repaid a PM SVANidhi or MUDRA loan may apply for PM Vishwakarma, subject to the Scheme's other eligibility criteria.",
}

HUMAN_HOLDS = {
    "S05-V2-004-02": "FAQ says Aadhaar Enabled Payment System; Guidelines v3.0 says Aadhaar Payment Bridge System (APBS). Source owner must reconcile terminology.",
    "S05-V2-011-01": "FAQ Q22 sets an age floor for unmarried children; Guidelines v3.0 family definition does not. Human interpretation required.",
    "S05-V2-075-01": "FAQ Q24 sounds like a permanent PMEGP exclusion; FAQ eligibility text and Guidelines v3.0 describe a five-year lookback from sanction. Source owner must clarify.",
    "S05-V2-092-01": "Verify that the listed MSME-DFO/DIC/CSC help channels remain current.",
    "S05-V2-094-01": "Verify the Ladakh Aadhaar address-update instruction against the current portal/CSC procedure.",
}

SUPPLEMENTAL = {
    "S05-V2-002-01": [(GUIDE_HASH, 29, "Any eligible person, not covered under e-Shram database shall also be eligible to enrol in the Scheme by making an online application through CSCs or online self-application on the PM Vishwakarma Portal.")],
    "S05-V2-003-01": [(GUIDE_HASH, 21, "A toolkit incentive of upto Rs. 15,000 will be provided to the beneficiary after Skill Assessment at the start of Basic Training. The incentive will be disbursed to the beneficiaries through e-RUPI/ e-vouchers which can be utilized at designated centres to procure improved toolkits.")],
    "S05-V2-008-02": [(GUIDE_HASH, 22, "The second loan tranche will be available to beneficiaries who have availed the 1st tranche and maintained a standard loan account and have adopted digital transactions in their business or have undergone Advanced Training. They should have repaid the first loan tranche before availing the second tranche."), (GUIDE_HASH, 37, "The beneficiary will be eligible for the second tranche loan when the first tranche loan is fully repaid. Further, the second loan will not be granted before six months of the disbursement of first tranche loan.")],
    "S05-V2-009-03": [(GUIDE_HASH, 27, "An artisan or craftsperson working with hands and tools and engaged in one of the family-based traditional trades specified in Para 2.3, in the unorganized or informal sector, on self-employment basis, shall be eligible for registration under PM Vishwakarma.")],
    "S05-V2-010-02": [(GUIDE_HASH, 27, "The beneficiary should be engaged in the trades concerned on the date of registration and should not have availed loans under similar credit-based schemes of Central Government or State Government for self-employment/ business development, e.g. PMEGP, PM SVANidhi, MUDRA, in the past 5 years. However, the beneficiaries of MUDRA and SVANidhi who have fully repaid their loan, will be eligible under PM Vishwakarma. This period of 5 years will be calculated from the date of sanction of the loan.")],
    "S05-V2-013-01": [(FAQ_HASH, 1, "In case of a beneficiary not having a ration card, they would be required to produce Aadhaar cards of all family members"), (GUIDE_HASH, 29, "The beneficiary needs to produce documents like Aadhaar, mobile number, bank details, ration card for the registration."), (GUIDE_HASH, 30, "In case of a beneficiary not having a ration card, he/she is required to produce Aadhaar numbers of all family members."), (GUIDE_HASH, 30, "The beneficiary may be required to provide additional documents or information as may be prescribed.")],
    "S05-V2-087-01": [(GUIDE_HASH, 11, "The following traditional trades will be initially covered under PM Vishwakarma for providing benefits to the artisans and craftspeople engaged in these trades (Table 1)."), (GUIDE_HASH, 16, "The list of trades may be updated and modified by the National Steering Committee with the approval of Minister for MSME, Government of India."), (GUIDE_HASH, 27, "An artisan or craftsperson working with hands and tools and engaged in one of the family-based traditional trades specified in Para 2.3, in the unorganized or informal sector, on self-employment basis, shall be eligible for registration under PM Vishwakarma.")],
    "S05-V2-079-01": [(GUIDE_HASH, 27, "However, the beneficiaries of MUDRA and SVANidhi who have fully repaid their loan, will be eligible under PM Vishwakarma.")],
}

V3_FIELDS = [
    "claim_id", "baseline_claim_id", "claim", "candidate_label", "label_status",
    "atomicity_status", "atomicity_flags", "evidence", "source_url", "scheme_id",
    "document_hash", "page_number", "policy_date", "evidence_traceable",
    "source_approval_status", "split_status", "reason_for_candidate", "reviewer_label",
    "reviewer", "review_notes", "duplicate_screen",
]
OPTIONAL_V3_FIELDS = ["merged_from_claim_ids", "merged_from_baseline_claim_ids"]
V4_FIELDS = ["previous_claim_id", "previous_claim_text", "v4_change_type", "v4_change_reason", "audit_reference", "human_verification_required", "supplemental_evidence"]
HUMAN_FIELDS = ["human_label", "source_approved", "review_date"]
CSV_FIELDS = V3_FIELDS + OPTIONAL_V3_FIELDS + V4_FIELDS + HUMAN_FIELDS


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _dir_hashes(path: Path) -> dict[str, str]:
    return {p.name: _sha(p) for p in sorted(path.iterdir()) if p.is_file()}


def _norm(value: str) -> str:
    return re.sub(r"\s+", " ", value or "").strip().casefold()


def _claim_pairs(rows: list[dict[str, Any]], threshold: float = 0.86):
    exact, near = [], []
    for i, left in enumerate(rows):
        a = _norm(left["claim"])
        for right in rows[i + 1:]:
            b = _norm(right["claim"])
            pair = tuple(sorted((left["claim_id"], right["claim_id"])))
            if a == b:
                exact.append(pair)
            else:
                score = difflib.SequenceMatcher(None, a, b).ratio()
                if score >= threshold:
                    near.append({"claim_ids": pair, "similarity": round(score, 3)})
    return exact, near


def _page_index() -> dict[tuple[str, str, str, str], dict[str, Any]]:
    pages = json.loads(CLEAN_PAGES.read_text(encoding="utf-8"))
    return {(str(p.get("sha256")), str(p.get("page")), str(p.get("source_url")), str(p.get("scheme_id"))): p for p in pages}


def _audit_categories() -> dict[str, str]:
    with AUDIT_CSV.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    return {r["claim_id"]: r["semantic_assessment"].split(":", 1)[0].strip().upper() for r in rows}


def _make_supplemental(claim_id: str, page_index: dict) -> list[dict[str, Any]]:
    out = []
    for index, (digest, page, snippet) in enumerate(SUPPLEMENTAL.get(claim_id, []), start=1):
        url = FAQ_URL if digest == FAQ_HASH else GUIDE_URL
        source = page_index.get((digest, str(page), url, "SCH067"))
        if not source or _norm(snippet) not in _norm(source.get("text", "")):
            raise ValueError(f"Supplemental evidence does not match stored source page: {claim_id}, {digest}, p.{page}")
        out.append({
            "evidence_id": f"{claim_id}-SUP-{index:02d}",
            "evidence": snippet,
            "source_url": url,
            "source_document_id": source.get("source", ""),
            "document_hash": digest,
            "scheme_id": "SCH067",
            "page_number": page,
        })
    return out


def build_v4(write_outputs: bool = True) -> dict[str, Any]:
    v2_before = _dir_hashes(V2_DIR)
    v3_before = _dir_hashes(V3_DIR)
    source = json.loads(V3_JSON.read_text(encoding="utf-8"))
    with V3_REVIEW_CSV.open("r", encoding="utf-8-sig", newline="") as f:
        v3_review = list(csv.DictReader(f))
    audit_categories = _audit_categories()
    if len(source) != 81 or len(v3_review) != 81:
        raise ValueError("V3 JSON and human-review CSV must both contain 81 claims")
    rewrite_ids = {cid for cid, cat in audit_categories.items() if cat == "REWRITE"}
    hold_ids = {cid for cid, cat in audit_categories.items() if cat == "HUMAN VERIFICATION"}
    sound_ids = {cid for cid, cat in audit_categories.items() if cat == "SOUND"}
    if rewrite_ids != set(REWRITES) or hold_ids != set(HUMAN_HOLDS) or len(sound_ids) != 19:
        raise ValueError("V4 rewrite/hold mapping does not match the source audit CSV categories")

    page_index = _page_index()
    out = []
    for original in source:
        cid = original["claim_id"]
        row = copy.deepcopy(original)
        row["previous_claim_id"] = cid
        row["human_verification_required"] = cid in hold_ids
        row["supplemental_evidence"] = _make_supplemental(cid, page_index)
        if cid in REWRITES:
            row["claim"] = REWRITES[cid]
            row["v4_change_type"] = "rewritten"
            row["v4_change_reason"] = "Applied claim-specific rewrite recommendation from pm_vishwakarma_claim_audit.csv; original V3 primary evidence and provenance retained; supporting source excerpts recorded separately."
            row["audit_reference"] = f"pm_vishwakarma_claim_audit.csv::{cid}"
            row["previous_claim_text"] = original["claim"]
        elif cid in HUMAN_HOLDS:
            row["v4_change_type"] = "human_verification_hold"
            row["v4_change_reason"] = HUMAN_HOLDS[cid]
            row["audit_reference"] = f"pm_vishwakarma_claim_audit.csv::{cid}"
        else:
            row["v4_change_type"] = "unchanged"
            row["v4_change_reason"] = "Original V3 wording and provenance retained."
            row["audit_reference"] = f"pm_vishwakarma_claim_audit.csv::{cid}" if cid in sound_ids else ""
        out.append(row)

    # V4's human-review CSV carries all V3/V4 provenance fields. Human decisions remain blank.
    if write_outputs:
        V4_DIR.mkdir(parents=True, exist_ok=True)
        V4_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        with V4_CSV.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
            writer.writeheader()
            for row in out:
                csv_row = {key: row.get(key, "") for key in V3_FIELDS + OPTIONAL_V3_FIELDS + V4_FIELDS}
                csv_row["supplemental_evidence"] = json.dumps(row.get("supplemental_evidence", []), ensure_ascii=False)
                csv_row.update({key: "" for key in HUMAN_FIELDS})
                writer.writerow(csv_row)

    checks = validate_v4(source, out, v2_before, v3_before)
    if write_outputs:
        VALIDATION_JSON.write_text(json.dumps(checks, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        COMPARISON_MD.write_text(render_comparison(source, out, checks), encoding="utf-8")
        README.write_text(render_readme(checks), encoding="utf-8")
    # The output artifacts are intentionally written only in V4. Re-hash both preserved versions.
    v2_after = _dir_hashes(V2_DIR)
    v3_after = _dir_hashes(V3_DIR)
    checks["v2_files_unchanged"] = v2_before == v2_after
    checks["v3_files_unchanged"] = v3_before == v3_after
    checks["v2_file_sha256"] = v2_before
    checks["v3_file_sha256"] = v3_before
    checks["checks"].append({"name": "V2 and V3 file hashes unchanged after output generation", "passed": checks["v2_files_unchanged"] and checks["v3_files_unchanged"]})
    checks["all_checks_passed"] = all(c["passed"] for c in checks["checks"])
    if write_outputs:
        VALIDATION_JSON.write_text(json.dumps(checks, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        COMPARISON_MD.write_text(render_comparison(source, out, checks), encoding="utf-8")
        README.write_text(render_readme(checks), encoding="utf-8")
    if not checks["all_checks_passed"]:
        raise AssertionError("V4 validation failed; inspect the V4 validation report")
    return checks


def validate_v4(v3: list[dict[str, Any]] | None = None, v4: list[dict[str, Any]] | None = None, v2_hashes=None, v3_hashes=None) -> dict[str, Any]:
    v3 = v3 if v3 is not None else json.loads(V3_JSON.read_text(encoding="utf-8"))
    v4 = v4 if v4 is not None else json.loads(V4_JSON.read_text(encoding="utf-8"))
    audit_categories = _audit_categories()
    pages = _page_index()
    v3_by_id = {row["claim_id"]: row for row in v3}
    v4_by_id = {row["claim_id"]: row for row in v4}
    source_trace_failures = []
    supplemental_failures = []
    missing_fields = []
    original_field_changes = []
    for row in v4:
        old = v3_by_id.get(row.get("claim_id"))
        for field in V3_FIELDS:
            if field not in row:
                missing_fields.append({"claim_id": row.get("claim_id"), "field": field})
        if old:
            for field in old:
                if field not in row:
                    missing_fields.append({"claim_id": row.get("claim_id"), "field": field})
        page = pages.get((str(row.get("document_hash")), str(row.get("page_number")), str(row.get("source_url")), str(row.get("scheme_id"))))
        if not row.get("evidence") or not page or _norm(row.get("evidence", "")) not in _norm(page.get("text", "")):
            source_trace_failures.append(row.get("claim_id"))
        for extra in row.get("supplemental_evidence", []):
            extra_page = pages.get((str(extra.get("document_hash")), str(extra.get("page_number")), str(extra.get("source_url")), str(extra.get("scheme_id"))))
            if not extra_page or not extra.get("evidence") or _norm(extra["evidence"]) not in _norm(extra_page.get("text", "")):
                supplemental_failures.append(extra.get("evidence_id"))
        if not old:
            original_field_changes.append(row.get("claim_id"))
        elif any(row.get(field) != value for field, value in old.items() if field != "claim"):
            original_field_changes.append(row.get("claim_id"))

    v4_review_rows = []
    with V4_CSV.open("r", encoding="utf-8-sig", newline="") as f:
        v4_review_rows = list(csv.DictReader(f))
    v3_review_rows = []
    with V3_REVIEW_CSV.open("r", encoding="utf-8-sig", newline="") as f:
        v3_review_rows = list(csv.DictReader(f))
    human_blank_fields = ["human_label", "source_approved", "reviewer", "review_date", "review_notes"]
    nonblank_human = [r.get("claim_id") for r in v4_review_rows if any((r.get(field) or "").strip() for field in human_blank_fields)]
    exact_v3, near_v3 = _claim_pairs(v3)
    exact_v4, near_v4 = _claim_pairs(v4)
    near_ids_v3 = {tuple(p["claim_ids"]) for p in near_v3}
    new_near = [p for p in near_v4 if tuple(p["claim_ids"]) not in near_ids_v3]
    schemes = {scheme: sum(row.get("scheme_id") == scheme for row in v4) for scheme in sorted({r.get("scheme_id") for r in v4})}
    rewrites = {cid for cid, cat in audit_categories.items() if cat == "REWRITE"}
    holds = {cid for cid, cat in audit_categories.items() if cat == "HUMAN VERIFICATION"}
    sounds = {cid for cid, cat in audit_categories.items() if cat == "SOUND"}
    rewritten_v4 = {r["claim_id"] for r in v4 if r.get("v4_change_type") == "rewritten"}
    holds_v4 = {r["claim_id"] for r in v4 if r.get("human_verification_required") is True}
    unchanged_sound = all(v4_by_id[cid]["claim"] == v3_by_id[cid]["claim"] for cid in sounds)
    untouched_other_schemes = all(
        v4_by_id[r["claim_id"]]["claim"] == r["claim"] and all(v4_by_id[r["claim_id"]].get(f) == value for f, value in r.items())
        for r in v3 if r.get("scheme_id") != "SCH067"
    )
    no_prohibited = not any(row.get("candidate_label") in {"Unsupported", "Contradicted"} for row in v4)
    all_pending = all(row.get("label_status") == "candidate_needs_human_review" for row in v4)
    unique_ids = len(v4_by_id) == len(v4) and all(r.get("claim_id") for r in v4)
    provenance_complete = all(all(r.get(k) not in (None, "") for k in ("evidence", "source_url", "document_hash", "scheme_id", "page_number")) for r in v4)
    stable_ids = set(v4_by_id) == set(v3_by_id) and all(r.get("previous_claim_id") == r["claim_id"] for r in v4)
    supplemental_expected = set(REWRITES).issubset({r["claim_id"] for r in v4 if r.get("supplemental_evidence")})
    all_sound_metadata = all(v4_by_id[cid]["claim"] == v3_by_id[cid]["claim"] for cid in sounds)
    atomicity_ok = all(r.get("atomicity_status") == "single_proposition_candidate" and not r.get("atomicity_flags") for r in v4)
    no_accidental_duplicates = not exact_v4 and not new_near
    checks = [
        {"name": "V4 contains all 81 V3 claims", "passed": len(v4) == len(v3) == 81},
        {"name": "V4 contains all three schemes", "passed": len(schemes) == 3 and set(schemes) == {"SCH039", "SCH067", "SCH072"}},
        {"name": "Every V4 claim has a unique non-empty ID", "passed": unique_ids},
        {"name": "Every V4 record retains required V3 fields and provenance", "passed": not missing_fields and provenance_complete},
        {"name": "All primary evidence matches its stored source hash/page/URL/scheme", "passed": not source_trace_failures},
        {"name": "All supplemental evidence for rewrites matches its stored source", "passed": not supplemental_failures and supplemental_expected},
        {"name": "Rewritten claims preserve stable IDs and original claim text lineage", "passed": rewritten_v4 == rewrites and all(v4_by_id[cid].get("previous_claim_text") == v3_by_id[cid]["claim"] for cid in rewrites) and stable_ids},
        {"name": "All eight rewrites map to audit recommendations", "passed": rewritten_v4 == rewrites},
        {"name": "All five unresolved claims remain flagged and pending", "passed": holds_v4 == holds and all(v4_by_id[cid]["label_status"] == "candidate_needs_human_review" for cid in holds)},
        {"name": "All 19 audit-sound claims retain original wording", "passed": len(sounds) == 19 and unchanged_sound and all_sound_metadata},
        {"name": "Human review/approval fields are blank; labels and source status remain unpromoted", "passed": not nonblank_human and all_pending and all(v4_by_id[cid]["source_approval_status"] == v3_by_id[cid]["source_approval_status"] for cid in v3_by_id)},
        {"name": "No Unsupported or Contradicted labels were generated", "passed": no_prohibited},
        {"name": "No exact duplicates or new near-duplicate pairs were introduced", "passed": no_accidental_duplicates},
        {"name": "V3 AIF and PMAY-U claims remain unchanged", "passed": untouched_other_schemes},
        {"name": "Atomicity metadata remains single-proposition and rewrite logic is scoped", "passed": atomicity_ok and _rewrite_logic_ok(v4_by_id)},
    ]
    return {
        "v3_claim_count": len(v3), "v4_claim_count": len(v4), "scheme_counts": schemes,
        "unchanged_wording_count": sum(r.get("v4_change_type") != "rewritten" for r in v4),
        "rewritten_count": len(rewritten_v4), "human_verification_required_count": len(holds_v4),
        "sound_claim_count": len(sounds), "primary_evidence_traceable_count": len(v4)-len(source_trace_failures),
        "supplemental_evidence_item_count": sum(len(r.get("supplemental_evidence", [])) for r in v4),
        "source_trace_failures": source_trace_failures, "supplemental_trace_failures": supplemental_failures,
        "missing_v3_fields": missing_fields, "original_field_changes": original_field_changes,
        "v3_exact_duplicate_pairs": exact_v3, "v4_exact_duplicate_pairs": exact_v4,
        "v3_near_duplicate_pairs_threshold_0_86": near_v3, "v4_near_duplicate_pairs_threshold_0_86": near_v4,
        "new_near_duplicate_pairs": new_near, "no_new_near_duplicate_pairs": not new_near,
        "v2_files_unchanged": None, "v3_files_unchanged": None, "v2_file_sha256": {}, "v3_file_sha256": {},
        "checks": checks, "all_checks_passed": all(c["passed"] for c in checks),
    }


def _rewrite_logic_ok(rows: dict[str, dict[str, Any]]) -> bool:
    tranche = rows["S05-V2-008-02"]["claim"].casefold()
    valid = [
        "availing and fully repaying the first tranche" in tranche,
        "maintaining a standard loan account" in tranche,
        "either adopting digital transactions" in tranche and "or undergoing advanced training" in tranche,
        "six months after first-tranche disbursement" in tranche,
        "eligible person" in rows["S05-V2-002-01"]["claim"].casefold(),
        "unorganized or informal" in rows["S05-V2-009-03"]["claim"].casefold(),
        "sanction date" in rows["S05-V2-010-02"]["claim"].casefold() and "fully repaid" in rows["S05-V2-010-02"]["claim"].casefold(),
        "if the beneficiary has no ration card" in rows["S05-V2-013-01"]["claim"].casefold(),
        "one eligibility condition" in rows["S05-V2-087-01"]["claim"].casefold(),
        "fully repaid" in rows["S05-V2-079-01"]["claim"].casefold(),
    ]
    return all(valid)


def render_comparison(v3, v4, report):
    by_id = {r["claim_id"]: r for r in v3}
    lines = [
        "# Stage 05 V3 vs V4 comparison", "",
        "V4 is a candidate dataset, not verified ground truth. V2/V3 artifacts are read-only; no source approval or human-review decision was made.", "",
        "## Summary", "",
        f"- V3 claims: {report['v3_claim_count']}", f"- V4 claims: {report['v4_claim_count']}",
        f"- Scheme counts: Agriculture Infrastructure Fund (SCH039): {report['scheme_counts'].get('SCH039', 0)}; PM Vishwakarma (SCH067): {report['scheme_counts'].get('SCH067', 0)}; PMAY Urban 2.0 (SCH072): {report['scheme_counts'].get('SCH072', 0)}",
        f"- Unchanged wording: {report['unchanged_wording_count']} (this includes the 5 unchanged claims flagged for verification)",
        f"- Rewritten: {report['rewritten_count']}",
        f"- Human/source-owner verification required: {report['human_verification_required_count']}",
        f"- Primary evidence traceable: {report['primary_evidence_traceable_count']}/{report['v4_claim_count']}",
        f"- Supplemental evidence records: {report['supplemental_evidence_item_count']}; failures: {len(report['supplemental_trace_failures'])}",
        f"- All automated checks passed: {report['all_checks_passed']}", "",
        "## Rewritten claims", "", "| Claim ID | V3 wording | V4 wording | Reason / evidence additions |", "|---|---|---|---|",
    ]
    for row in v4:
        if row["v4_change_type"] == "rewritten":
            lines.append(f"| `{row['claim_id']}` | {by_id[row['claim_id']]['claim']} | {row['claim']} | {row['v4_change_reason']} Supplemental evidence: {len(row['supplemental_evidence'])} source excerpt(s). |")
    lines += ["", "## Human/source-owner verification holds", "", "The five claims below retain their V3 wording and candidate labels. They remain pending human review, are not source-approved, and are not resolved by assumption.", "", "| Claim ID | Claim | Unresolved issue |", "|---|---|---|"]
    for row in v4:
        if row["human_verification_required"]:
            lines.append(f"| `{row['claim_id']}` | {row['claim']} | {row['v4_change_reason']} |")
    lines += ["", "## Other claims", "", "The 19 audit-sound PM Vishwakarma claims retain exact V3 wording. The 49 AIF/PMAY-U 2.0 claims are unchanged in claim text and all original V3 fields; no new corrections were introduced for those schemes.", "", "## Validation results", "", "| Check | Result |", "|---|---|"]
    for check in report["checks"]:
        lines.append(f"| {check['name']} | {'PASS' if check['passed'] else 'FAIL'} |")
    lines += ["", "### Duplicate screening", "", "Exact duplicate scan compares normalized full claim text. Near duplicates use SequenceMatcher similarity >= 0.86 as a review heuristic.", "", f"- V3 exact duplicate pairs: {len(report['v3_exact_duplicate_pairs'])}", f"- V4 exact duplicate pairs: {len(report['v4_exact_duplicate_pairs'])}", f"- V3 near duplicate pairs: {len(report['v3_near_duplicate_pairs_threshold_0_86'])}", f"- V4 near duplicate pairs: {len(report['v4_near_duplicate_pairs_threshold_0_86'])}", f"- Newly introduced near duplicate pairs: {len(report['new_near_duplicate_pairs'])}", "", "### V3 hash verification", "", "Every file hash in the V3 directory was captured before generation and compared after generation.", "", f"- V3 files unchanged: {report.get('v3_files_unchanged')}", f"- V2 files unchanged: {report.get('v2_files_unchanged')}", "", "| V3 file | SHA-256 |", "|---|---|"]
    for name, digest in report.get("v3_file_sha256", {}).items():
        lines.append(f"| `{name}` | `{digest}` |")
    lines += ["", "The full V2 manifest is also recorded in `stage05_v4_validation_report.json`.", "", "## Unresolved limits", "", "- The source audit does not establish that Guidelines v3.0 remains current. V4 records remain candidates; human review must confirm version currency before policy use.", "- The FAQ/Guidelines differences on PMEGP time scope, family child age, and AePS/APBS terminology remain held for source-owner review.", "- Supplemental excerpts support the rewritten wording but do not change source approval status or the original V3 evidence fields.", ""]
    return "\n".join(lines)


def render_readme(report):
    return "\n".join([
        "# Stage 05 V4 candidate dataset", "",
        "This directory contains a V4 revision of the complete Stage 05 candidate set. It is not a ground-truth dataset. No Gemini/API calls were made.", "",
        "## Files", "",
        "- `stage05_claim_candidates_v4.json`: 81 candidate claims with all V3 fields, stable IDs, V4 change metadata, and supplemental source excerpts for the eight audit-directed rewrites.",
        "- `stage05_human_review_v4.csv`: all claims/provenance and blank human decision columns.",
        "- `stage05_v3_vs_v4_comparison.md`: changes, counts, verification holds, and comparison results.",
        "- `stage05_v4_validation_report.json`: machine-readable checks and preserved V2/V3 hash manifests.", "",
        "## Review state", "",
        "All candidate labels and review statuses are inherited from V3. Five claims are flagged with `human_verification_required=true`; no labels or sources are promoted. CSV human fields (`human_label`, `source_approved`, `reviewer`, `review_date`, `review_notes`) are blank.", "",
        "Eight PM Vishwakarma claims were rewritten per the V3 source audit. Original primary evidence, URL, hash, scheme, and page remain present; new supporting excerpts are separately traceable. Nineteen audit-sound PM Vishwakarma claims retain their wording. AIF and PMAY-U claims remain unchanged.", "",
        f"Automated validation: {'PASS' if report['all_checks_passed'] else 'FAIL'}; {report['v4_claim_count']} claims across {len(report['scheme_counts'])} schemes.", "",
        "## Rebuild", "",
        "Run `python research_datasets/build_stage05_v4.py` from the repository root. The builder reads V2/V3 and source-page artifacts and writes only this V4 directory.", "",
    ])


if __name__ == "__main__":
    result = build_v4()
    print(json.dumps({"v4_claim_count": result["v4_claim_count"], "scheme_counts": result["scheme_counts"], "unchanged_wording_count": result["unchanged_wording_count"], "rewritten_count": result["rewritten_count"], "human_verification_required_count": result["human_verification_required_count"], "all_checks_passed": result["all_checks_passed"]}, indent=2))
