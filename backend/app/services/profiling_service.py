import math
from typing import Any

import numpy as np
import pandas as pd


def _safe_float(val: Any) -> float | None:
    if val is None or pd.isna(val):
        return None
    f = float(val)
    if math.isnan(f) or math.isinf(f):
        return None
    return round(f, 4)


def profile_dataframe(df: pd.DataFrame) -> dict[str, Any]:
    row_count = int(df.shape[0])
    column_count = int(df.shape[1])
    memory_usage_bytes = int(df.memory_usage(deep=True).sum())

    duplicate_rows = int(df.duplicated().sum())
    duplicate_percentage = (
        round((duplicate_rows / row_count) * 100, 2) if row_count > 0 else 0.0
    )

    columns_profile: list[dict[str, Any]] = []
    total_missing = 0

    for col in df.columns:
        series = df[col]
        missing_count = int(series.isna().sum())
        total_missing += missing_count
        missing_percentage = (
            round((missing_count / row_count) * 100, 2) if row_count > 0 else 0.0
        )
        unique_count = int(series.nunique(dropna=True))

        is_numeric = pd.api.types.is_numeric_dtype(series) and not pd.api.types.is_bool_dtype(series)

        col_entry: dict[str, Any] = {
            "name": str(col),
            "dtype": str(series.dtype),
            "is_numeric": bool(is_numeric),
            "missing_count": missing_count,
            "missing_percentage": missing_percentage,
            "unique_count": unique_count,
            "statistics": None,
            "categorical": None,
        }

        if is_numeric:
            clean = series.dropna()
            if not clean.empty:
                col_entry["statistics"] = {
                    "mean": _safe_float(clean.mean()),
                    "median": _safe_float(clean.median()),
                    "std": _safe_float(clean.std()),
                    "min": _safe_float(clean.min()),
                    "max": _safe_float(clean.max()),
                    "p25": _safe_float(clean.quantile(0.25)),
                    "p50": _safe_float(clean.quantile(0.50)),
                    "p75": _safe_float(clean.quantile(0.75)),
                }
        else:
            value_counts = series.dropna().value_counts()
            top_value = None
            top_frequency = 0
            if not value_counts.empty:
                top_value = str(value_counts.index[0])
                top_frequency = int(value_counts.iloc[0])
            col_entry["categorical"] = {
                "unique_count": unique_count,
                "most_frequent": top_value,
                "most_frequent_count": top_frequency,
            }

        columns_profile.append(col_entry)

    return {
        "row_count": row_count,
        "column_count": column_count,
        "memory_usage_bytes": memory_usage_bytes,
        "total_missing_values": total_missing,
        "duplicate_rows": duplicate_rows,
        "duplicate_percentage": duplicate_percentage,
        "columns": columns_profile,
    }