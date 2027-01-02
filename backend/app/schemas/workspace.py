from datetime import datetime
from pydantic import BaseModel, ConfigDict, field_validator


class WorkspaceCreate(BaseModel):
    title: str

    @field_validator("title")
    @classmethod
    def validate_title(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("Workspace title cannot be empty.")
        if len(cleaned) > 150:
            raise ValueError("Workspace title must be 150 characters or fewer.")
        return cleaned


class WorkspaceUpdate(BaseModel):
    title: str

    @field_validator("title")
    @classmethod
    def validate_title(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("Workspace title cannot be empty.")
        if len(cleaned) > 150:
            raise ValueError("Workspace title must be 150 characters or fewer.")
        return cleaned


class WorkspaceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    active_version_id: int | None
    created_at: datetime
    updated_at: datetime