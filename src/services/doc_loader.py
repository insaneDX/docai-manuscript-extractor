import re
import sys
from pathlib import Path
from src.utils.segment_text import dedup_sections

# Fix import path for workspace runner
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from utils.doc_reader import DocxReader

class ExtractTextFromDocx:
    """Loads a DOCX file and returns header/body text slices used by the extractor."""
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.full_text = None

    def read_text(self):
        """Return the full text and a smaller header block for LLM extraction."""
        try:
            elements = DocxReader(self.file_path).load()
        except Exception as e:
            print(f"Failed to load document: {e}")
            return {"full_text": "", "header_text": ""}

        # Extract clean lines
        lines = [
            el.text.strip()
            for el in elements
            if hasattr(el, "text") and el.text and el.text.strip()
        ]

        # Combine into full text
        self.full_text = "\n".join(lines)

        # Extract header
        header_text = self._extract_header(lines)

        # Dedupe text
        self.full_text = dedup_sections(self.full_text)

        # Truncate references
        self.full_text = self._truncate_at_references(self.full_text)

        return {
            "full_text": self.full_text,
            "header_text": header_text,
        }

    def _extract_header(self, lines):
        """Keep the manuscript front matter up to the first major section heading."""
        header_end = len(lines)

        for i, line in enumerate(lines):
            if re.search(
                r'^(abstract[s]?|introduction|background)\b',
                line.strip(),
                re.IGNORECASE,
            ):
                header_end = i
                break

        # Take either first 20 lines OR 20% of doc (whichever larger)
        cutoff = min(header_end, max(20, len(lines) // 5))
        return "\n".join(lines[:cutoff])

    def _truncate_at_references(self, text):
        """Remove everything from the references section onward."""
        match = re.search(r'\n(?=references\b)', text, re.IGNORECASE)

        if match:
            return text[:match.start()]

        return text

# # if __name__ == "__main__":
# import sys
# from pathlib import Path
# docx_path = r"C:\Users\chaud\OneDrive\Desktop\DOCAI\src\services\QAEF-2025-1490.docx"


# # # Add project root (parent of current file) to sys.path
# # ROOT_DIR = Path(__file__).resolve().parent.parent
# # sys.path.append(str(ROOT_DIR))

# # print(ROOT_DIR)

# extractor = ExtractTextFromDocx(docx_path)
# print("namaste")
# result = extractor.read_text()

# print(result["header_text"])
