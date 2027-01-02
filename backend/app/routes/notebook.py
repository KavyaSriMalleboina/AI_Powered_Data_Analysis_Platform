from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Response, status

from sqlalchemy import func
from sqlalchemy.orm import Session

from core.dependencies import get_current_user
from db.database import get_db

from models.notebook import CellResult, NotebookCell
from models.dataset import Dataset
from models.user import User
from models.workspace import Workspace

from schemas.notebook import (
    CellCreate,
    CellReorderRequest,
    CellResponse,
    CellResultResponse,
    CellRunRequest,
    CellUpdate,
)
from services import execution_service, storage_service

router = APIRouter(tags=["Notebook"])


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


def _get_owned_cell(db: Session, cell_id: int, current_user: User) -> NotebookCell:
    cell = (
        db.query(NotebookCell)
        .join(Workspace, NotebookCell.workspace_id == Workspace.id)
        .filter(
            NotebookCell.id == cell_id,
            Workspace.user_id == current_user.id,
        )
        .first()
    )
    if not cell:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cell not found",
        )
    return cell


@router.post(
    "/workspaces/{workspace_id}/cells",
    response_model=CellResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_cell(
    workspace_id: int,
    payload: CellCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _get_owned_workspace(db, workspace_id, current_user)

    max_pos = (
        db.query(func.max(NotebookCell.position))
        .filter(NotebookCell.workspace_id == workspace_id)
        .scalar()
    )
    next_position = (max_pos or 0) + 1

    cell = NotebookCell(
        workspace_id=workspace_id,
        cell_type=payload.cell_type,
        content=payload.content,
        position=next_position,
    )
    db.add(cell)
    db.commit()
    db.refresh(cell)
    return cell


@router.get(
    "/workspaces/{workspace_id}/cells",
    response_model=list[CellResponse],
)
def get_cells(
    workspace_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _get_owned_workspace(db, workspace_id, current_user)
    cells = (
        db.query(NotebookCell)
        .filter(NotebookCell.workspace_id == workspace_id)
        .order_by(NotebookCell.position.asc())
        .all()
    )

    responses: list[CellResponse] = []
    for cell in cells:
        latest = (
            db.query(CellResult)
            .filter(CellResult.cell_id == cell.id)
            .order_by(CellResult.created_at.desc(), CellResult.id.desc())
            .first()
        )
        responses.append(
            CellResponse(
                id=cell.id,
                workspace_id=cell.workspace_id,
                cell_type=cell.cell_type,
                content=cell.content,
                position=cell.position,
                created_at=cell.created_at,
                updated_at=cell.updated_at,
                latest_result=CellResultResponse.model_validate(latest) if latest else None,
            )
        )
    return responses

@router.patch(
    "/cells/{cell_id}",
    response_model=CellResponse,
)
def update_cell(
    cell_id: int,
    payload: CellUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    cell = _get_owned_cell(db, cell_id, current_user)
    cell.content = payload.content
    cell.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(cell)
    return cell


@router.delete(
    "/cells/{cell_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_cell(
    cell_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    cell = _get_owned_cell(db, cell_id, current_user)
    workspace_id = cell.workspace_id

    db.delete(cell)
    db.flush()

    remaining = (
        db.query(NotebookCell)
        .filter(NotebookCell.workspace_id == workspace_id)
        .order_by(NotebookCell.position.asc())
        .all()
    )
    for idx, item in enumerate(remaining, start=1):
        item.position = idx

    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.patch(
    "/workspaces/{workspace_id}/cells/order",
    response_model=list[CellResponse],
)
def reorder_cells(
    workspace_id: int,
    payload: CellReorderRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _get_owned_workspace(db, workspace_id, current_user)

    cells = (
        db.query(NotebookCell)
        .filter(NotebookCell.workspace_id == workspace_id)
        .all()
    )
    existing_ids = {c.id for c in cells}
    submitted_ids = payload.cell_ids

    if len(submitted_ids) != len(set(submitted_ids)):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Duplicate cell IDs are not allowed.",
        )

    if set(submitted_ids) != existing_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="cell_ids must include every cell in this workspace exactly once.",
        )

    cell_map = {c.id: c for c in cells}
    now = datetime.now(timezone.utc)

    # First assign temporary negative positions to avoid unique-constraint conflicts if added later
    for idx, cid in enumerate(submitted_ids, start=1):
        cell_map[cid].position = -idx
    db.flush()

    for idx, cid in enumerate(submitted_ids, start=1):
        cell_map[cid].position = idx
        cell_map[cid].updated_at = now

    db.commit()

    return (
        db.query(NotebookCell)
        .filter(NotebookCell.workspace_id == workspace_id)
        .order_by(NotebookCell.position.asc())
        .all()
    )

@router.post(
    "/cells/{cell_id}/run",
    response_model=CellResultResponse,
)
def run_cell(
    cell_id: int,
    payload: CellRunRequest | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    cell = _get_owned_cell(db, cell_id, current_user)
    if cell.cell_type != "code":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only code cells can be executed.",
        )

    workspace = _get_owned_workspace(db, cell.workspace_id, current_user)
    dataset = (
        db.query(Dataset)
        .filter(Dataset.workspace_id == workspace.id)
        .first()
    )
    if not dataset:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Upload a CSV dataset before running code cells.",
        )

    code_to_run = payload.code if (payload and payload.code is not None) else cell.content
    if payload and payload.code is not None and payload.code != cell.content:
        cell.content = payload.code
        cell.updated_at = datetime.now(timezone.utc)

    df = storage_service.load_csv_dataframe(dataset.file_path)
    outcome = execution_service.execute_pandas_command(code_to_run, df)

    result = CellResult(
        cell_id=cell.id,
        version_id=workspace.active_version_id,
        status=outcome["status"],
        output_type=outcome["output_type"],
        output_data=outcome["output_data"],
    )
    db.add(result)
    db.commit()
    db.refresh(result)
    return result