import json
import csv
from typing import Dict, Optional
from pathlib import Path

from src.config.settings import settings
from src.models.schema import ManuscriptMetadata
from src.utils.logger_service import get_logger

logger = get_logger("save_data_to_file.py")


def export_json(results: Dict[str, ManuscriptMetadata], export_dir: Optional[Path] = None):
    """Write the combined extraction response to a JSON file."""
    target_dir = Path(export_dir) if export_dir else settings.EXPORT_DIR
    path = target_dir / settings.JSON_FILENAME

    # Ensure directory exists
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding="utf-8") as f:
        json.dump(
            {mid: (m.to_dict() if m else None) for mid, m in results.items()},
            f,
            indent=2,
            ensure_ascii=False
        )

    print(f"JSON → {path}")
    logger.info("JSON exported path=%s manuscript_count=%s", path, len(results))
    return path


def export_csv(results: Dict[str, ManuscriptMetadata], export_dir: Optional[Path] = None):
    """Write the combined extraction response to a CSV file."""
    target_dir = Path(export_dir) if export_dir else settings.EXPORT_DIR
    path = target_dir / settings.CSV_FILENAME

    # Ensure directory exists
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)

        w.writerow([
            "Manuscript ID", "Authors", "Corresponding Authors", "Countries",
            "Affiliations", "Institutions", "Table Citations Count",
            "Table Citations", "Conflict of Interest"
        ])

        for mid, m in results.items():
            if m:
                w.writerow([
                    mid,
                    "; ".join(m.authors),
                    "; ".join(
                        f"{c.get('name','')} <{c.get('email','')}>"
                        for c in m.corresponding_authors
                    ),
                    ", ".join(m.countries),
                    "; ".join(m.affiliations),
                    ", ".join(m.institutions),
                    m.table_citations_count,
                    ", ".join(m.table_citations_list),
                    m.conflict_of_interest or "",
                ])

    print(f"CSV → {path}")
    logger.info("CSV exported path=%s manuscript_count=%s", path, len(results))
    return path
