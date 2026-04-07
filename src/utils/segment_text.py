import re
from typing import Optional


def split_sections(text: str):
    return re.split(
        r'\n(?=Abstract|Chapter|Introduction|References|Literature Review|Results)',
        text,
        flags=re.IGNORECASE
    )


def dedup_sections(text: str):
    """check duplication in file and only process unique content"""
    
    seen = set()
    unique = []

    for section in split_sections(text):
        key = section.strip()[:200]  

        if key and key not in seen: 
            seen.add(key)
            unique.append(section)

    return "\n".join(unique)


_AFF_KEYWORDS = re.compile(
    r'university|college|institute|institution|faculty|school|department|dept|'
    r'lab|laboratory|research|center|centre|academy|hospital|clinic|'
    r'organization|organisation|corp|inc|ltd|llc|@',
    re.IGNORECASE
)


def extract_affiliation_lines(text: str) -> str:
    """Keep lines that contain affiliation keywords, stripping leading markers."""
    result = []

    for raw_line in text.split("\n"):
        cleaned = re.sub(r'^[\d\s*†‡#]+', '', raw_line.strip())

        if _AFF_KEYWORDS.search(cleaned):
            result.append(cleaned)  # ✅ better than raw_line

    return "\n".join(result)


# =========================
# COI EXTRACTION
# =========================

_COI_HEADING = re.compile(
    r'(?:conflict[s]?\s+of\s+interest[s]?'
    r'|competing\s+interest[s]?'
    r'|competing\s+financial\s+interest[s]?'
    r'|disclosure[s]?'
    r'|declaration[s]?\s+of\s+(?:competing\s+)?interest[s]?'
    r'|financial\s+disclosure[s]?)',
    re.IGNORECASE
)

_NEXT_SECTION = re.compile(
    r'^(?:author\s+contribution[s]?'
    r'|funding'
    r'|acknowledgement[s]?|acknowledgment[s]?'
    r'|data\s+availability'
    r'|ethics'
    r'|references'
    r'|appendix'
    r'|supplementary)',
    re.IGNORECASE
)

_COI_NONE = re.compile(
    r'no\s+conflict[s]?\s+of\s+interest'
    r'|none\s+(?:declared|to\s+declare|reported)'
    r'|authors?\s+declare[sd]?\s+no'
    r'|not\s+applicable'
    r'|nothing\s+to\s+disclose',
    re.IGNORECASE
)


def extract_coi(text: str) -> Optional[str]:
    lines = text.split("\n")

    coi_start = None
    for i, line in enumerate(lines):
        stripped = line.strip()

        if _COI_HEADING.search(stripped):
            coi_start = i
            break

    if coi_start is None:
        return None

    body_lines = []
    heading_line = lines[coi_start].strip()

    inline_match = re.split(r':\s*', heading_line, maxsplit=1)

    if len(inline_match) == 2 and inline_match[1].strip():
        body_lines.append(inline_match[1].strip())
        start_from = coi_start + 1
    else:
        start_from = coi_start + 1

    consecutive_blanks = 0

    for line in lines[start_from:]:
        stripped = line.strip()

        if _NEXT_SECTION.match(stripped):
            break

        if not stripped:
            consecutive_blanks += 1
            if consecutive_blanks >= 2:
                break
            continue
        else:
            consecutive_blanks = 0

        body_lines.append(stripped)

    statement = " ".join(body_lines).strip()

    if not statement:
        return None

    if _COI_NONE.search(statement):
        return "The authors declare no conflict of interest."

    return statement