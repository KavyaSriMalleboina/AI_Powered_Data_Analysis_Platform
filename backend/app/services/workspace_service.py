from datetime import datetime, timezone
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from models.user import User
from models.workspace import Workspace
from schemas.workspace import WorkspaceCreate, WorkspaceUpdate


def create_workspace(
    db: Session, payload: WorkspaceCreate, current_user: User
) -> Workspace:
    workspace = Workspace(
        user_id=current_user.id,
        title=payload.title,
    )
    db.add(workspace)
    db.commit()
    db.refresh(workspace)
    return workspace


def get_user_workspaces(db: Session, current_user: User) -> list[Workspace]:
    return (
        db.query(Workspace)
        .filter(Workspace.user_id == current_user.id)
        .order_by(Workspace.updated_at.desc())
        .all()
    )


def get_workspace(
    db: Session, workspace_id: int, current_user: User
) -> Workspace:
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


def update_workspace(
    db: Session,
    workspace_id: int,
    payload: WorkspaceUpdate,
    current_user: User,
) -> Workspace:
    workspace = get_workspace(db, workspace_id, current_user)
    workspace.title = payload.title
    workspace.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(workspace)
    return workspace


def delete_workspace(
    db: Session, workspace_id: int, current_user: User
) -> None:
    workspace = get_workspace(db, workspace_id, current_user)
    db.delete(workspace)
    db.commit()