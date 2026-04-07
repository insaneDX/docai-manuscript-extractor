import re
from typing import Dict, Optional

from src.services.llm_service import LLMService
from src.services.doc_loader import ExtractTextFromDocx
from src.utils.segment_text import dedup_sections, extract_affiliation_lines, extract_coi
from src.utils.logger_service import get_logger
from src.models.schema import ManuscriptMetadata

from src.config.Prompt_Templates import PromptTemplates


class ManuscriptExtractor:
    """Extracts structured metadata from a single manuscript file."""

    def __init__(self):
        self.llm = LLMService()
        self.logger = get_logger("extractor.py", self.__class__.__name__)

    def extract_metadata(self, manuscript_id: str, file_path: str) -> ManuscriptMetadata:
        """Build the final metadata response for one manuscript path."""

        print(f"\nProcessing: {manuscript_id}")
        self.logger.info("Processing manuscript_id=%s file_path=%s", manuscript_id, file_path)

        reader = ExtractTextFromDocx(file_path) 
        texts = reader.read_text()

        aff_text = extract_affiliation_lines(texts["header_text"])

        print("Aff_text",aff_text)
        print("\n\n\n")

        author_block = self._extract_authors(texts["header_text"], aff_text)
        print("author_block", author_block)
        self.logger.info(
            "Extracted author block for manuscript_id=%s authors=%s corresponding=%s affiliations=%s",
            manuscript_id,
            len(author_block.get("authors", [])),
            len(author_block.get("corresponding_authors", [])),
            len(author_block.get("affiliations", [])),
        )

        table_count, table_list = self._extract_table_citations(texts["full_text"])

        coi = self._extract_coi(texts["full_text"]) 
        self.logger.info(
            "Completed manuscript_id=%s table_citations=%s coi_found=%s",
            manuscript_id,
            table_count,
            bool(coi),
        )

        return ManuscriptMetadata(
            manuscript_id=manuscript_id,
            authors=author_block.get("authors", []),
            corresponding_authors=author_block.get("corresponding_authors", []),
            countries=author_block.get("countries", []),
            affiliations=author_block.get("affiliations", []),
            institutions=author_block.get("institutions", []),
            table_citations_count=table_count,
            table_citations_list=table_list,
            conflict_of_interest=coi,
        )

    def _extract_authors(self, header_text: str, aff_text: str) -> Dict:
        """Request author-related fields from the LLM using header and affiliation text."""
        prompt = PromptTemplates.author_block_extraction_prompt(header_text, aff_text)
        response = self.llm.chat(prompt)


        if not isinstance(response, dict):
            print("Invalid LLM response format")
            self.logger.warning("Invalid LLM response format for author extraction")
            return {}
        return response

    def _extract_table_citations(self, full_text: str):
        """Collect unique table references from the manuscript body."""
        pattern = r'\bTable\s+(\d+|[IVX]+)\b'
        matches = re.findall(pattern, full_text, re.IGNORECASE)

        unique_tables = sorted(set([f"Table {m}" for m in matches]))

        return len(unique_tables), unique_tables

    def _extract_coi(self, full_text: str) -> Optional[str]:
        """Extract the conflict-of-interest statement from the manuscript body."""
        return extract_coi(full_text)    

        
