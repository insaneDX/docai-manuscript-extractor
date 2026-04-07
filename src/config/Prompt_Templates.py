from typing import List


class PromptTemplates:


    AUTHOR_BLOCK_PROMPT = """You are extracting structured metadata from a research manuscript header.

Return ONLY a single valid JSON object — no markdown fences, no arrays at top level, no extra text.

The response MUST start with {{ and end with }}.

Schema:
{{
  "authors": ["Full Name 1", "Full Name 2"],
  "corresponding_authors": [{{"name": "Full Name", "email": "email@domain.com"}}],
  "affiliations": [
    "Faculty for Business and Technology, UBT, Prishtina, Kosovo",
    "Faculty for Business, University Haxhi Zeka, Peja, Kosovo"
  ],
  "institutions": ["UBT", "University Haxhi Zeka"],
  "countries": ["Kosovo"]
}}

Rules:
- authors: all author names in listed order
- corresponding_authors: identified by *, †, "Corresponding author:", or "Correspondence:" markers; include email
- affiliations: full affiliation string per unique affiliation; strip leading digits/symbols (1, 2, *, †)
- institutions: only the institution name/acronym (no dept, city, country); include short acronyms like "UBT"
- countries: unique countries from affiliations only; use standard names (e.g. "Kosovo" not "Kosova")
- return empty arrays if a field is not found
- DO NOT wrap the JSON in an array

FULL HEADER (for author names + corresponding markers):
{header}

AFFILIATION LINES (pre-filtered — use for affiliations / institutions / countries):
{affiliations_text}
"""

    # FORMATTERS


    @staticmethod
    def author_block_extraction_prompt(header: str, affiliations_text: str) -> str:
        return PromptTemplates.AUTHOR_BLOCK_PROMPT.format(
            header=header,
            affiliations_text=affiliations_text
        )