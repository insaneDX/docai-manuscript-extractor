import logging
from pathlib import Path

from src.config.settings import settings


def get_logger(file_name: str, class_name: str | None = None) -> logging.Logger:
    """Return a shared append-only file logger for the given file/class source."""
    logger_name = f"{file_name}/{class_name}" if class_name else file_name
    logger = logging.getLogger(logger_name)

    if logger.handlers:
        return logger

    log_dir = Path(settings.LOG_DIR)
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / settings.LOG_FILENAME

    handler = logging.FileHandler(log_path, mode="a", encoding="utf-8")
    handler.setFormatter(
        logging.Formatter("%(name)s:%(asctime)s:%(levelname)s:%(message)s")
    )

    logger.setLevel(logging.INFO)
    logger.addHandler(handler)
    logger.propagate = False
    return logger
