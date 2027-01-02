import io
import math
from typing import Any

import numpy as np
import pandas as pd
from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from models.dataset import Dataset
from models.user import User
from models.workspace import Workspace
from services import storage_service


def _get_owned_workspace(db: Session, workspace_id: int, current_user: User) -> Workspace:
    workspace = (
        db.query(Workspace)
        .filter(
            Workspace.id == workspace_id,
            Workspace.user_id == current_user.id,
        )
        .first()
    )
    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found",
        )
    return workspace


def _get_owned_dataset(db: Session, dataset_id: int, current_user: User) -> Dataset:
    dataset = (
        db.query(Dataset)
        .join(Workspace, Dataset.workspace_id == Workspace.id)
        .filter(
            Dataset.id == dataset_id,
            Workspace.user_id == current_user.id,
        )
        .first()
    )
    if not dataset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dataset not found",
        )
    return dataset


def _json_safe(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, (float, np.floating)):
        if math.isnan(value) or math.isinf(value):
            return None
        return float(value)
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.bool_,)):
        return bool(value)
    if pd.isna(value):
        return None
    return value


async def upload_dataset(
    db: Session,
    workspace_id: int,
    file: UploadFile,
    current_user: User,
) -> Dataset:
    _get_owned_workspace(db, workspace_id, current_user)

    existing = db.query(Dataset).filter(Dataset.workspace_id == workspace_id).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This workspace already has a dataset. Delete it before uploading a new one.",
        )

    filename = file.filename or "dataset.csv"
    if not filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only CSV files are supported.",
        )

    content = await file.read()
    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded file is empty.",
        )

    if len(content) > storage_service.MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File exceeds the 20 MB upload limit.",
        )

    try:
        df = pd.read_csv(io.BytesIO(content))
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded file could not be parsed as a valid CSV.",
        )

    if df.empty or len(df.columns) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded CSV contains no rows or columns.",
        )

    file_path = storage_service.save_csv_bytes(content, filename)

    dataset = Dataset(
        workspace_id=workspace_id,
        filename=filename[:255],
        file_path=file_path,
        file_type="CSV",
        row_count=int(df.shape[0]),
        column_count=int(df.shape[1]),
    )
    db.add(dataset)
    db.commit()
    db.refresh(dataset)
    return dataset


def get_workspace_dataset(
    db: Session, workspace_id: int, current_user: User
) -> Dataset | None:
    _get_owned_workspace(db, workspace_id, current_user)
    return db.query(Dataset).filter(Dataset.workspace_id == workspace_id).first()


def get_dataset_preview(
    db: Session, dataset_id: int, current_user: User, limit: int = 10
) -> dict[str, Any]:
    dataset = _get_owned_dataset(db, dataset_id, current_user)
    df = storage_service.load_csv_dataframe(dataset.file_path)

    preview_df = df.head(limit)
    rows = [
        [_json_safe(val) for val in row]
        for row in preview_df.itertuples(index=False, name=None)
    ]

    return {
        "dataset_id": dataset.id,
        "filename": dataset.filename,
        "columns": [str(col) for col in df.columns],
        "rows": rows,
        "total_rows": int(df.shape[0]),
        "total_columns": int(df.shape[1]),
    }


def get_dataset_dataframe(
    db: Session, dataset_id: int, current_user: User
) -> tuple[Dataset, pd.DataFrame]:
    dataset = _get_owned_dataset(db, dataset_id, current_user)
    df = storage_service.load_csv_dataframe(dataset.file_path)
    return dataset, df


def delete_dataset(db: Session, dataset_id: int, current_user: User) -> None:
    dataset = _get_owned_dataset(db, dataset_id, current_user)
    file_path = dataset.file_path
    db.delete(dataset)
    db.commit()
    storage_service.delete_file(file_path)