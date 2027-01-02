from datetime import datetime
from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field


class CellCreate(BaseModel):
    cell_type: Literal["text", "code"]
    content: str = ""


class CellUpdate(BaseModel):
    content: str


class CellReorderRequest(BaseModel):
    cell_ids: list[int] = Field(..., min_length=1)


class CellRunRequest(BaseModel):
    code: str | None = None  # Optional override; defaults to cell's stored content


class CellResultResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    cell_id: int
    version_id: int | None
    status: Literal["success", "error"]
    output_type: Literal["table", "number", "text", "error"]
    output_data: Any
    created_at: datetime


class CellResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    workspace_id: int
    cell_type: Literal["text", "code"]
    content: str
    position: int
    created_at: datetime
    updated_at: datetime
    latest_result: CellResultResponse | None = None