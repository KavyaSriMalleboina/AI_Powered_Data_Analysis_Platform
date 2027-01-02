from fastapi import APIRouter, Depends, File, Query, Response, UploadFile, status
from sqlalchemy.orm import Session

from core.dependencies import get_current_user
from db.database import get_db
from models.user import User
from schemas.dataset import (
    DatasetPreviewResponse,
    DatasetProfileResponse,
    DatasetResponse,
)
from services import dataset_service, profiling_service

router = APIRouter(tags=["Datasets"])


@router.post(
    "/workspaces/{workspace_id}/datasets",
    response_model=DatasetResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_dataset(
    workspace_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await dataset_service.upload_dataset(db, workspace_id, file, current_user)


@router.get(
    "/workspaces/{workspace_id}/datasets",
    response_model=DatasetResponse | None,
)
def get_workspace_dataset(
    workspace_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return dataset_service.get_workspace_dataset(db, workspace_id, current_user)


@router.get(
    "/datasets/{dataset_id}/preview",
    response_model=DatasetPreviewResponse,
)
def preview_dataset(
    dataset_id: int,
    limit: int = Query(default=10, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return dataset_service.get_dataset_preview(db, dataset_id, current_user, limit=limit)


@router.get(
    "/datasets/{dataset_id}/profile",
    response_model=DatasetProfileResponse,
)
def profile_dataset(
    dataset_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _, df = dataset_service.get_dataset_dataframe(db, dataset_id, current_user)
    return profiling_service.profile_dataframe(df)


@router.delete(
    "/datasets/{dataset_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_dataset(
    dataset_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    dataset_service.delete_dataset(db, dataset_id, current_user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)