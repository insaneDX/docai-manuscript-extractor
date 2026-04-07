from unstructured.partition.docx import partition_docx
from src.utils.logger_service import get_logger

class DocxReader:
    """Loads raw document elements from a DOCX file."""
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.logger = get_logger("doc_reader.py", self.__class__.__name__)

    def load(self):
        """Read document elements from the provided file path."""
        try:
            self.logger.info("Loading DOCX file_path=%s", self.file_path)
            return partition_docx(filename=self.file_path)
        except Exception as e:
            print(f"[ERROR] Failed to load file -> {self.file_path}: {e}")
            self.logger.exception("Failed to load DOCX file_path=%s", self.file_path)
            return []


