import json
from pathlib import Path
from typing import Dict

from src.models.schema import ManuscriptMetadata
from src.services.extractor import ManuscriptExtractor
from src.utils.logger_service import get_logger
from src.utils.save_data_to_file import export_json, export_csv

logger = get_logger("pipeline.py")


def process_manuscripts(manuscript_files: Dict[str, str]) -> Dict[str, ManuscriptMetadata]:
    """Run extraction for a batch of manuscript IDs mapped to DOCX file paths."""
    extractor = ManuscriptExtractor()
    results = {}
    logger.info("Starting batch process manuscript_count=%s", len(manuscript_files))

    for MID, path in manuscript_files.items(): # Menuscript_ID and file path
        try:
            results[MID] = extractor.extract_metadata(MID, path)
            print(f"{MID} done")
            logger.info("Manuscript completed manuscript_id=%s", MID)

        except Exception as e:
            import traceback
            print(f"{MID} failed: {e}")
            traceback.print_exc()
            logger.exception("Manuscript failed manuscript_id=%s", MID)
            results[MID] = None

    return results


def discover_manuscripts(input_dir: str) -> Dict[str, str]:
    """Map each DOCX filename stem in the input folder tree to its file path."""
    folder = Path(input_dir)
    return {path.stem: str(path) for path in sorted(folder.rglob("*.docx"))}


def run_batch(input_dir: str, output_dir: str) -> Dict[str, ManuscriptMetadata]:
    """Process a folder of DOCX manuscripts and write JSON and CSV outputs."""
    manuscript_files = discover_manuscripts(input_dir)
    if not manuscript_files:
        logger.error("No DOCX files found input_dir=%s", input_dir)
        raise ValueError(
            f"No .docx files found in: {input_dir}. "
            "Check that the Windows input folder is mounted correctly and contains .docx files."
        )

    print("Starting...\n")
    logger.info("Run batch input_dir=%s output_dir=%s", input_dir, output_dir)
    results = process_manuscripts(manuscript_files)

    print("\nRESULTS\n")
    for mid, manuscript in results.items():
        if manuscript:
            print(f"\n{mid}:\n{json.dumps(manuscript.to_dict(), indent=2)}")

    export_json(results, Path(output_dir))
    export_csv(results, Path(output_dir))
    print("Done!")
    logger.info("Batch completed output_dir=%s", output_dir)
    return results


if __name__ == "__main__":
    run_batch("src/services", "outputs")
