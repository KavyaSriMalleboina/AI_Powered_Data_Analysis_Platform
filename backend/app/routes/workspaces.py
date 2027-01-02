from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from core.dependencies import get_current_user
from db.database import get_db
from models.user import User
from schemas.workspace import WorkspaceCreate, WorkspaceResponse, WorkspaceUpdate
from services import workspace_service

router = APIRouter(prefix="/workspaces", tags=["Workspaces"])


@router.post(
    "", response_model=WorkspaceResponse, status_code=status.HTTP_201_CREATED
)
def create_workspace(
    payload: WorkspaceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return workspace_service.create_workspace(db, payload, current_user)


@router.get("", response_model=list[WorkspaceResponse])
def list_workspaces(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return workspace_service.get_user_workspaces(db, current_user)


@router.get("/{workspace_id}", response_model=WorkspaceResponse)
def open_workspace(
    workspace_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return workspace_service.get_workspace(db, workspace_id, current_user)


@router.patch("/{workspace_id}", response_model=WorkspaceResponse)
def rename_workspace(
    workspace_id: int,
    payload: WorkspaceUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return workspace_service.update_workspace(
        db, workspace_id, payload, current_user
    )


@router.delete("/{workspace_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_workspace(
    workspace_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    workspace_service.delete_workspace(db, workspace_id, current_user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)