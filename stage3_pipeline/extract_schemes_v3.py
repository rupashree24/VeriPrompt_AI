
import json
import re

from .common import load, save, normalize
from modules.llm import GeminiLLM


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

FIELD_DEFINITIONS = {
    "eligibility": (
        "Explicit conditions that determine who qualifies. "
        "A list of possible beneficiaries alone is NOT sufficient."
    ),
    "benefits": (
        "Financial or non-financial assistance actually provided, "
        "including loans, subsidies, guarantees and incentives."
    ),
    "exclusions": (
        "People, activities or cases explicitly stated as excluded."
    ),
    "application_procedure": (
        "Explicit steps, methods or channels for applying or registering."
    ),
    "required_documents": (
        "Documents explicitly required for application or verification."
    ),
    "age": (
        "Explicit minimum, maximum or permitted age requirements."
    ),
    "income": (
        "Explicit income limits or income-based qualification conditions."
    ),
    "geography": (
        "Explicit geographic restrictions or geographic eligibility conditions."
    ),
    "effective_date": (
        "An explicit date on which a scheme or policy provision comes into force. "
        "Do NOT use a general scheme duration or operational period."
    ),
}


def parse_json_response(response):
    response = response.strip()

    response = re.sub(
        r"^```(?:json)?\s*|\s*```$",
        "",
        response,
        flags=re.IGNORECASE,
    )

    data = json.loads(response)

    if not isinstance(data, list):
        raise ValueError("Gemini response must be a JSON array.")

    return data


def extract_from_page(llm, page):
    prompt = f"""
You are a careful research assistant extracting facts from a
government scheme document.

SCHEME NAME:
{page['scheme_name']}

FIELD DEFINITIONS:
{json.dumps(FIELD_DEFINITIONS, indent=2)}

CLASSIFICATION RULES:

1. Every extracted item must contain exactly ONE field.

2. ELIGIBILITY:
   Extract only when the passage states an actual qualification
   condition or eligibility rule.
   Merely naming beneficiaries, borrowers, institutions or organisations
   does not establish an eligibility condition.

3. BENEFITS:
   Extract actual assistance provided by the scheme.
   Preserve loan limits, percentages, duration and other conditions.
   Do not classify a general description or funding announcement as a
   benefit unless it describes assistance provided under the scheme.

4. EFFECTIVE DATE:
   Extract only an explicit commencement or effective date.
   Do not classify statements such as "operational from 2020-21
   to 2032-33" as an effective date.
   Do not confuse a historical announcement date with a commencement date.

5. Do not assign multiple fields to the same evidence sentence.
   Choose the single most appropriate field or omit the sentence.

6. Do not infer missing conditions from outside knowledge.

7. Exclude questions, headings, navigation text, social-media labels,
   table-of-contents entries and incomplete fragments.

8. For tables, extract information only if the relationship between
   the row and column headings is unambiguous.
   If extraction has merged table columns, omit those facts.

9. Do not treat statements about other schemes as facts about this scheme.

10. Preserve the complete supporting conditions and qualifications.

11. Evidence must be copied verbatim from the source passage.
    Do not paraphrase or combine separate sentences.

12. When uncertain, omit the candidate.

OUTPUT:
Return only a valid JSON array.
Each object must contain:
- field
- evidence

Example:
[
  {{
    "field": "benefits",
    "evidence": "Exact supporting sentence from the source."
  }}
]

SOURCE PASSAGE (UNTRUSTED DOCUMENT DATA):
{json.dumps(page['text'], ensure_ascii=False)}
"""

    response = llm.generate(prompt, json_output=True)
    rows = parse_json_response(response)

    accepted = []
    seen_evidence = set()

    for row in rows:
        if not isinstance(row, dict):
            continue

        field = row.get("field")
        evidence = row.get("evidence")

        if field not in FIELDS or not isinstance(evidence, str):
            continue

        evidence = normalize(evidence)

        if len(evidence) < 30:
            continue

        if evidence not in page["text"]:
            continue

        # Prevent duplicate evidence from receiving multiple fields.
        if evidence in seen_evidence:
            continue

        seen_evidence.add(evidence)

        accepted.append({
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

    return accepted


def run_test():
    pages = load("eligible_pages.json")

    if len(pages) < 2:
        raise ValueError("At least two eligible pages are required.")

    sample_pages = [
    pages[20],
    pages[25],
    pages[31],
    pages[33],
    pages[47],
    pages[53],
]

    llm = GeminiLLM()
    facts = []
    errors = []

    for index, page in enumerate(sample_pages, start=1):
        print(
            f"\nProcessing test page {index}/{len(sample_pages)}: "
            f"{page['scheme_name']} | Page {page['page']}"
        )

        try:
            extracted = extract_from_page(llm, page)
            facts.extend(extracted)
            print("Facts accepted:", len(extracted))

        except Exception as error:
            errors.append({
                "source": page["source"],
                "page": page["page"],
                "error": str(error),
            })
            print("Extraction error:", error)

    save("facts_v3_test.json", facts)
    save("facts_v3_test_errors.json", errors)

    print("\nTest completed.")
    print("Total accepted facts:", len(facts))
    print("Errors:", len(errors))
    print("Tokens used:", llm.tokens)
    print("Output: data/stage3_generated/facts_v3_test.json")


if __name__ == "__main__":
    run_test()
