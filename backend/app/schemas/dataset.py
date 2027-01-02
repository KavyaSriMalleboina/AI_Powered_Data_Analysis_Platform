from datetime import datetime
from typing import Any
from pydantic import BaseModel, ConfigDict


class DatasetResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    workspace_id: int
    filename: str
    file_type: str
    row_count: int
    column_count: int
    created_at: datetime


class DatasetPreviewResponse(BaseModel):
    dataset_id: int
    filename: str
    columns: list[str]
    rows: list[list[Any]]
    total_rows: int
    total_columns: int


class NumericStats(BaseModel):
    mean: float | None = None
    median: float | None = None
    std: float | None = None
    min: float | None = None
    max: float | None = None
    p25: float | None = None
    p50: float | None = None
    p75: float | None = None


class CategoricalStats(BaseModel):
    unique_count: int
    most_frequent: str | None = None
    most_frequent_count: int = 0


class ColumnProfile(BaseModel):
    name: str
    dtype: str
    is_numeric: bool
    missing_count: int
    missing_percentage: float
    unique_count: int
    statistics: NumericStats | None = None
    categorical: CategoricalStats | None = None


class DatasetProfileResponse(BaseModel):
    row_count: int
    column_count: int
    memory_usage_bytes: int
    total_missing_values: int
    duplicate_rows: int
    duplicate_percentage: float
    columns: list[ColumnProfile]