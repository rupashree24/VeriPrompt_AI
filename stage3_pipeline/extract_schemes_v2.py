
import re
from .common import load, save, normalize

FIELDS = {
    "eligibility",
    "benefits",
    "exclusions",
    "application_procedure",
    "required_documents",
    "age",
    "income",
    "geography",
    "effective_date",
}

# Candidate patterns for identifying potentially relevant sentences.
# These patterns only generate candidates; they do not verify facts.
PATTERNS = {
    "eligibility": r"\beligib(?:le|ility)\b|qualif(?:y|ies|ication)",
    "benefits": r"\bbenefit\b|\bsubsidy\b|\bassistance\b|\bincentive\b",
    "exclusions": r"\bnot eligible\b|\bineligible\b|\bexcluded\b",
    "application_procedure": r"\bapply\b|\bapplication\b|\bregistration\b|\benrolment\b",
    "required_documents": r"\bdocument(?:s)? required\b|\bproof of\b|\baadhaar\b",
    "age": r"\bminimum age\b|\byears of age\b|\bat least \d+ years\b",
    "income": r"\bincome\b|\bannual income\b",
    "geography": r"\brural\b|\burban\b|\bdistrict\b|\bstate\b",
    "effective_date": r"\beffective from\b|\bwith effect from\b|\bdated \d",
}

# Sentences that are likely headings, questions, or navigation text.
QUESTION_OR_HEADING = re.compile(
    r"^(?:what|who|when|where|why|how|which|"
    r"contents|table of contents|chapter|annexure|"
    r"section|frequently asked questions)\b",
    re.IGNORECASE,
)


def split_sentences(text):
    """Split extracted page text into candidate sentences."""
    text = normalize(text)
    return re.split(r"(?<=[.!?])\s+", text)


def classify_sentence(sentence):
    """Return candidate fields, avoiding unrelated multiple classifications."""
    matches = [
        field
        for field, pattern in PATTERNS.items()
        if re.search(pattern, sentence, re.IGNORECASE)
    ]

    # A sentence may match multiple patterns.
    # Keep it only when one field is clearly indicated.
    if len(matches) == 1:
        return matches

    return []


def run():
    pages = load("eligible_pages.json")
    facts = []

    for page in pages:
        for sentence in split_sentences(page["text"]):

            if len(sentence) < 35 or len(sentence) > 900:
                continue

            if QUESTION_OR_HEADING.search(sentence):
                continue

            fields = classify_sentence(sentence)

            for field in fields:
                evidence = normalize(sentence)

                if evidence not in page["text"]:
                    continue

                facts.append({
                    "scheme_id": page["scheme_id"],
                    "scheme_name": page["scheme_name"],
                    "source": page["source"],
                    "source_url": page["source_url"],
                    "sha256": page["sha256"],
                    "page": page["page"],
                    "policy_status": page["policy_status"],
                    "effective_date": page["effective_date"],
                    "field": field,
                    "value": evidence,
                    "evidence": evidence,
                    "status": "needs_human_review",
                })

    # Remove duplicate candidate facts.
    unique = {
        (
            fact["scheme_id"],
            fact["sha256"],
            fact["page"],
            fact["field"],
            fact["evidence"],
        ): fact
        for fact in facts
    }

    result = list(unique.values())

    # Save to a separate experimental output file.
    save("facts_v2_experimental.json", result)

    print("Experimental extraction completed.")
    print("Candidate facts:", len(result))
    print("Output: facts_v2_experimental.json")

    return result
