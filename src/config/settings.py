from pathlib import Path


class Settings:
    GROQ_MODEL = "meta-llama/llama-4-scout-17b-16e-instruct"

    BASE_DIR = Path(__file__).resolve().parent.parent.parent

    EXPORT_DIR = BASE_DIR / "outputs"
    LOG_DIR = BASE_DIR / "logs"

    JSON_FILENAME = "manuscripts.json"
    CSV_FILENAME = "manuscripts.csv"
    LOG_FILENAME = "docai.log"


settings = Settings()
