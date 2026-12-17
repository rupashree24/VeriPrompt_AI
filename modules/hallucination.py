"""Claim-level answer verification with explicit uncertainty and traceability."""

from collections import Counter

from modules.claim_extractor import extract_claims, local_claims
from modules.claim_verifier import verify_claim


def verify_answer(answer, retriever, verifier, generation_evidence=None, llm=None, k=5, progress_callback=None, scheme_id=None):
    """Return a serializable report; retrieval/model errors remain visible."""
    report = {
        "original_answer": answer,
        "claims": [],
        "status": "Insufficient evidence",
        "summary": {},
        "extraction_error": None,
    }
    if not isinstance(answer, str) or not answer.strip():
        report["extraction_error"] = "Answer is empty or malformed."
        report["status"] = "Invalid answer"
        return report
    if progress_callback:
        progress_callback('Extracting factual claims')
    try:
        items = extract_claims(answer, llm) if llm is not None else local_claims(answer)
    except Exception as exc:
        report["extraction_error"] = f"{type(exc).__name__}: {exc}"
        report["status"] = "Claim extraction failed"
        return report

    supplied = generation_evidence or []
    for index, item in enumerate(items, start=1):
        if progress_callback:
            progress_callback(f'Verifying claim {index} of {len(items)}')
        report["claims"].append(verify_claim(item, retriever, verifier, supplied, k=k, scheme_id=scheme_id))
    counts = Counter(row["label"] for row in report["claims"])
    report["summary"] = {
        "claim_count": len(report["claims"]),
        "supported": counts["Supported"],
        "contradicted": counts["Contradicted"],
        "insufficient_evidence": counts["Insufficient evidence"],
        "conflicting_evidence": counts["Conflicting evidence"],
        "claims_with_valid_citations": sum(row["citation_valid"] for row in report["claims"]),
        "claims_with_missing_citations": sum(row["citation_status"] == "missing" for row in report["claims"]),
        "retrieval_failures": sum(bool(row["retrieval_error"]) for row in report["claims"]),
    }
    labels = {row["label"] for row in report["claims"]}
    report["status"] = (
        "Conflicting evidence" if "Conflicting evidence" in labels
        else "Contradicted" if "Contradicted" in labels
        else "Insufficient evidence" if "Insufficient evidence" in labels or not labels
        else "Supported"
    )
    return report
