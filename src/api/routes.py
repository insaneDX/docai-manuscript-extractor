from pathlib import Path
from typing import Dict

from fastapi import APIRouter, HTTPException
from fastapi.requests import Request
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from src.services.pipeline import process_manuscripts
from src.utils.save_data_to_file import export_csv, export_json

router = APIRouter()
templates = Jinja2Templates(directory="frontend/template")


class FolderRequest(BaseModel):
    """Input and output folders supplied by the UI."""
    folder_path: str
    output_path: str


def _normalize_ui_path(raw_path: str) -> Path:
    """Normalize Windows paths pasted into the UI, including doubled backslashes."""
    cleaned = raw_path.strip().replace("\\\\", "\\")
    return Path(cleaned).expanduser()


def _discover_docx_files(folder: Path) -> Dict[str, str]:
    """Map each DOCX filename stem to its absolute file path."""
    docx_files = sorted(folder.glob("*.docx"))
    return {path.stem: str(path) for path in docx_files}


@router.get("/")
async def home(request: Request):
    """Render the minimal batch-processing UI."""
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={},
    )


@router.post("/process-folder")
async def process_folder(payload: FolderRequest):
    """Process all DOCX files from the input folder and write outputs to the chosen folder."""
    folder = _normalize_ui_path(payload.folder_path)
    output_folder = _normalize_ui_path(payload.output_path)

    if not folder.exists() or not folder.is_dir():
        raise HTTPException(status_code=400, detail="Folder path does not exist or is not a directory.")

    if not output_folder.exists() or not output_folder.is_dir():
        raise HTTPException(status_code=400, detail="Output path does not exist or is not a directory.")

    manuscript_files = _discover_docx_files(folder)
    if not manuscript_files:
        raise HTTPException(status_code=400, detail="No .docx files found in the provided folder.")

    results = process_manuscripts(manuscript_files)
    json_path = export_json(results, output_folder)
    csv_path = export_csv(results, output_folder)

    return {
        "folder_path": str(folder),
        "output_path": str(output_folder),
        "processed_count": len(manuscript_files),
        "files": list(manuscript_files.values()),
        "outputs": {
            "json": str(json_path),
            "csv": str(csv_path),
        },
        "results": {mid: (item.to_dict() if item else None) for mid, item in results.items()},
    }
