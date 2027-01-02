import os
import re
import uuid
from pathlib import Path

import pandas as pd
from fastapi import HTTPException, status

STORAGE_DIR = Path(__file__).resolve().parents[2] / "storage" / "datasets"
MAX_FILE_SIZE_BYTES = 20 * 1024 * 1024  # 20 MB limit


def ensure_storage_dir() -> Path:
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)
    return STORAGE_DIR


def _sanitize_filename(filename: str) -> str:
    base = Path(filename).name
    cleaned = re.sub(r"[^a-zA-Z0-9._-]", "_", base)
    return cleaned or "dataset.csv"


def save_csv_bytes(content: bytes, original_filename: str) -> str:
    ensure_storage_dir()
    unique_name = f"{uuid.uuid4().hex[:8]}_{_sanitize_filename(original_filename)}"
    file_path = STORAGE_DIR / unique_name
    file_path.write_bytes(content)
    return str(file_path)


def load_csv_dataframe(file_path: str) -> pd.DataFrame:
    path = Path(file_path)
    if not path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Stored dataset file not found.",
        )
    try:
        return pd.read_csv(path)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to read stored CSV file: {exc}",
        )


def delete_file(file_path: str) -> None:
    try:
        if file_path and os.path.exists(file_path):
            os.remove(file_path)
    except OSError:
        # Don't block DB cleanup if the file was already removed externally
        pass