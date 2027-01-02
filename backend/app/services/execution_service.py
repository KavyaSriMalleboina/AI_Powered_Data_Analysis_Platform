import ast
import io
import math
from typing import Any

import numpy as np
import pandas as pd

MAX_ROWS_LIMIT = 50
MAX_RESULT_ROWS = 100

ALLOWED_DF_OR_SERIES_AGGS = {"mean", "median", "sum", "min", "max", "std", "var", "count"}
ALLOWED_GROUPBY_AGGS = {"sum", "mean", "median", "min", "max", "std", "var", "count"}
ALLOWED_AGG_LIST_NAMES = {"sum", "mean", "median", "min", "max", "std", "var", "count"}


def _json_safe(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, (float, np.floating)):
        if math.isnan(value) or math.isinf(value):
            return None
        return round(float(value), 4)
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, np.bool_):
        return bool(value)
    if isinstance(value, np.ndarray):
        return [_json_safe(v) for v in value.tolist()]
    if pd.isna(value):
        return None
    return value


def _df_to_table(df: pd.DataFrame, include_index: bool = False) -> dict[str, Any]:
    limited = df.head(MAX_RESULT_ROWS)
    if include_index:
        limited = limited.reset_index()
    columns = [str(c) for c in limited.columns]
    rows = [
        [_json_safe(val) for val in row]
        for row in limited.itertuples(index=False, name=None)
    ]
    return {"columns": columns, "rows": rows}


def _series_to_table(series: pd.Series, index_name: str, value_name: str) -> dict[str, Any]:
    limited = series.head(MAX_RESULT_ROWS)
    rows = [[str(idx), _json_safe(val)] for idx, val in limited.items()]
    return {"columns": [index_name, value_name], "rows": rows}


def _ensure_column_exists(df: pd.DataFrame, col: str) -> None:
    if col not in df.columns:
        raise ValueError(f"Column '{col}' does not exist in the dataset.")


def _extract_literal(node: ast.AST) -> Any:
    try:
        return ast.literal_eval(node)
    except Exception:
        raise ValueError("Only literal arguments (strings, numbers, booleans, lists) are allowed.")


def _extract_keywords(call: ast.Call, allowed: set[str]) -> dict[str, Any]:
    kwargs: dict[str, Any] = {}
    for kw in call.keywords:
        if kw.arg is None or kw.arg not in allowed:
            raise ValueError(f"Keyword argument '{kw.arg}' is not supported.")
        kwargs[kw.arg] = _extract_literal(kw.value)
    return kwargs


def _error_result(message: str) -> dict[str, Any]:
    return {
        "status": "error",
        "output_type": "error",
        "output_data": message,
    }


def _success_result(output_type: str, output_data: Any) -> dict[str, Any]:
    return {
        "status": "success",
        "output_type": output_type,
        "output_data": output_data,
    }


def _format_output(value: Any) -> dict[str, Any]:
    if isinstance(value, pd.DataFrame):
        return _success_result("table", _df_to_table(value, include_index=isinstance(value.index, pd.Index) and value.index.name is not None or not isinstance(value.index, pd.RangeIndex)))
    if isinstance(value, pd.Series):
        index_name = str(value.index.name) if value.index.name is not None else "index"
        value_name = str(value.name) if value.name is not None else "value"
        return _success_result("table", _series_to_table(value, index_name, value_name))
    if isinstance(value, (int, float, np.integer, np.floating)):
        return _success_result("number", _json_safe(value))
    if isinstance(value, np.ndarray):
        items = [_json_safe(v) for v in value.tolist()[:MAX_RESULT_ROWS]]
        return _success_result("text", str(items))
    if isinstance(value, (list, tuple)):
        return _success_result("text", str([_json_safe(v) for v in value[:MAX_RESULT_ROWS]]))
    if isinstance(value, str):
        return _success_result("text", value)
    if value is None:
        return _success_result("text", "None")
    return _success_result("text", str(_json_safe(value)))


def execute_pandas_command(code: str, df: pd.DataFrame) -> dict[str, Any]:
    source = (code or "").strip()
    if not source:
        return _error_result("Code cell is empty.")

    try:
        tree = ast.parse(source, mode="exec")
    except SyntaxError:
        return _error_result("Invalid syntax. Enter a single supported Pandas expression.")

    if len(tree.body) != 1 or not isinstance(tree.body[0], ast.Expr):
        return _error_result(
            "Only a single supported Pandas expression is allowed (no imports, loops, assignments, or print statements)."
        )

    try:
        result = _eval_node(tree.body[0].value, df)
        return _format_output(result)
    except ValueError as exc:
        return _error_result(str(exc))
    except ZeroDivisionError:
        return _error_result("Division by zero.")
    except Exception:
        return _error_result("Could not execute this command on the active dataset.")


def _eval_node(node: ast.AST, root_df: pd.DataFrame) -> Any:
    # Base identifier: df
    if isinstance(node, ast.Name):
        if node.id == "df":
            return root_df
        raise ValueError(f"Unknown identifier '{node.id}'. Start expressions with 'df'.")

    # Literals (for comparisons, arguments, lists)
    if isinstance(node, (ast.Constant, ast.List, ast.Tuple)):
        return _extract_literal(node)

    # Boolean comparisons: df["age"] > 25, df["region"] == "South", etc.
    if isinstance(node, ast.Compare):
        if len(node.ops) != 1 or len(node.comparators) != 1:
            raise ValueError("Only single comparisons are supported (e.g. df['age'] > 25).")
        left = _eval_node(node.left, root_df)
        right = _eval_node(node.comparators[0], root_df)
        op = node.ops[0]
        if isinstance(op, ast.Gt):
            return left > right
        if isinstance(op, ast.GtE):
            return left >= right
        if isinstance(op, ast.Lt):
            return left < right
        if isinstance(op, ast.LtE):
            return left <= right
        if isinstance(op, ast.Eq):
            return left == right
        if isinstance(op, ast.NotEq):
            return left != right
        raise ValueError("Unsupported comparison operator.")

    # Attribute access: df.shape, df.columns, df.dtypes
    if isinstance(node, ast.Attribute):
        obj = _eval_node(node.value, root_df)
        if isinstance(obj, pd.DataFrame):
            if node.attr == "shape":
                return f"({obj.shape[0]}, {obj.shape[1]})"
            if node.attr == "columns":
                return list(obj.columns)
            if node.attr == "dtypes":
                return obj.dtypes.astype(str).rename("dtype")
        raise ValueError(f"Unsupported attribute '.{node.attr}'.")

    # Subscript: df["col"], df[condition], df.groupby(...)["col"]
    if isinstance(node, ast.Subscript):
        obj = _eval_node(node.value, root_df)
        key = _eval_node(node.slice, root_df)

        if isinstance(obj, pd.DataFrame):
            if isinstance(key, str):
                _ensure_column_exists(obj, key)
                return obj[key]
            if isinstance(key, list) and all(isinstance(k, str) for k in key):
                for k in key:
                    _ensure_column_exists(obj, k)
                return obj[key]
            if isinstance(key, pd.Series) and key.dtype == bool:
                return obj[key]
            raise ValueError("Subscript must be a column name, list of column names, or boolean filter.")

        # GroupBy column selection: df.groupby("region")["revenue"]
        if hasattr(obj, "__getitem__") and type(obj).__name__.endswith("GroupBy"):
            if isinstance(key, str):
                _ensure_column_exists(root_df, key)
                return obj[key]
            raise ValueError("GroupBy selection must be a single column name string.")

        raise ValueError("Unsupported indexing operation.")

    # Method calls
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
        obj = _eval_node(node.func.value, root_df)
        method = node.func.attr

        # Explicitly guard Phase 9 mutating operations
        if method in {"drop", "fillna", "dropna", "rename", "drop_duplicates", "replace"}:
            raise ValueError(
                f"Data-modifying method '{method}()' is reserved for Phase 9 (Transformations with approval)."
            )

        # ---- DataFrame methods ----
        if isinstance(obj, pd.DataFrame):
            if method in {"head", "tail", "sample"}:
                if node.keywords:
                    raise ValueError(f"{method}() does not accept keyword arguments.")
                n = 5
                if len(node.args) == 1:
                    arg = _extract_literal(node.args[0])
                    if not isinstance(arg, int):
                        raise ValueError(f"{method}() argument must be an integer.")
                    n = max(1, min(arg, MAX_ROWS_LIMIT))
                elif len(node.args) > 1:
                    raise ValueError(f"{method}() accepts at most one integer argument.")
                if method == "sample":
                    n = min(n, len(obj))
                return getattr(obj, method)(n)

            if method == "info":
                buf = io.StringIO()
                obj.info(buf=buf)
                return buf.getvalue()

            if method == "describe":
                if node.args or node.keywords:
                    raise ValueError("df.describe() does not accept arguments.")
                return obj.describe()

            if method == "nunique":
                if node.args or node.keywords:
                    raise ValueError("df.nunique() does not accept arguments.")
                return obj.nunique().rename("nunique")

            if method in {"isnull", "isna", "notnull", "notna"}:
                if node.args or node.keywords:
                    raise ValueError(f"{method}() does not accept arguments.")
                return getattr(obj, method)()

            if method in {"sum", "mean"}:
                if node.args or node.keywords:
                    raise ValueError(f"{method}() does not accept arguments here.")
                return getattr(obj, method)(numeric_only=True)

            if method == "groupby":
                if len(node.args) != 1 or node.keywords:
                    raise ValueError("groupby() requires exactly one column name or list of column names.")
                by = _extract_literal(node.args[0])
                if isinstance(by, str):
                    _ensure_column_exists(obj, by)
                elif isinstance(by, list) and all(isinstance(c, str) for c in by) and len(by) > 0:
                    for c in by:
                        _ensure_column_exists(obj, c)
                else:
                    raise ValueError("groupby() argument must be a column name or non-empty list of column names.")
                return obj.groupby(by)

            if method == "sort_values":
                if len(node.args) != 1:
                    raise ValueError("sort_values() requires exactly one column name.")
                col = _extract_literal(node.args[0])
                if not isinstance(col, str):
                    raise ValueError("sort_values() column name must be a string.")
                _ensure_column_exists(obj, col)
                kwargs = _extract_keywords(node, {"ascending"})
                return obj.sort_values(by=col, ascending=bool(kwargs.get("ascending", True)))

            if method in {"corr", "cov"}:
                kwargs = _extract_keywords(node, {"numeric_only"})
                return getattr(obj, method)(numeric_only=bool(kwargs.get("numeric_only", True)))

            raise ValueError(f"Unsupported DataFrame method '{method}()'.")

        # ---- Series methods ----
        if isinstance(obj, pd.Series):
            if method in ALLOWED_DF_OR_SERIES_AGGS:
                if node.args or node.keywords:
                    raise ValueError(f"{method}() does not accept arguments.")
                if method != "count" and not pd.api.types.is_numeric_dtype(obj) and not pd.api.types.is_bool_dtype(obj):
                    raise ValueError(f"Column must be numeric for {method}().")
                return getattr(obj, method)()

            if method == "mode":
                if node.args or node.keywords:
                    raise ValueError("mode() does not accept arguments.")
                return obj.mode().rename("mode")

            if method == "quantile":
                if len(node.args) != 1 or node.keywords:
                    raise ValueError("quantile() requires one float argument between 0 and 1.")
                q = _extract_literal(node.args[0])
                if not isinstance(q, (int, float)) or not (0 <= float(q) <= 1):
                    raise ValueError("quantile() argument must be a number between 0 and 1.")
                if not pd.api.types.is_numeric_dtype(obj):
                    raise ValueError("Column must be numeric for quantile().")
                return obj.quantile(float(q))

            if method in {"isnull", "isna", "notnull", "notna"}:
                if node.args or node.keywords:
                    raise ValueError(f"{method}() does not accept arguments.")
                return getattr(obj, method)()

            if method == "value_counts":
                kwargs = _extract_keywords(node, {"normalize"})
                return obj.value_counts(normalize=bool(kwargs.get("normalize", False))).rename("count")

            if method == "unique":
                if node.args or node.keywords:
                    raise ValueError("unique() does not accept arguments.")
                return obj.unique()

            if method == "nunique":
                if node.args or node.keywords:
                    raise ValueError("nunique() does not accept arguments.")
                return int(obj.nunique())

            if method == "between":
                if len(node.args) != 2 or node.keywords:
                    raise ValueError("between() requires two arguments: left and right.")
                left = _extract_literal(node.args[0])
                right = _extract_literal(node.args[1])
                return obj.between(left, right)

            if method == "isin":
                if len(node.args) != 1 or node.keywords:
                    raise ValueError("isin() requires one list argument.")
                values = _extract_literal(node.args[0])
                if not isinstance(values, list):
                    raise ValueError("isin() argument must be a list.")
                return obj.isin(values)

            if method == "corr":
                if len(node.args) != 1 or node.keywords:
                    raise ValueError("corr() requires one Series argument, e.g. df['revenue'].corr(df['profit']).")
                other = _eval_node(node.args[0], root_df)
                if not isinstance(other, pd.Series):
                    raise ValueError("corr() argument must be a column Series.")
                if not pd.api.types.is_numeric_dtype(obj) or not pd.api.types.is_numeric_dtype(other):
                    raise ValueError("Both columns must be numeric for corr().")
                return obj.corr(other)

            raise ValueError(f"Unsupported Series method '{method}()'.")

        # ---- GroupBy / SeriesGroupBy methods ----
        if type(obj).__name__.endswith("GroupBy"):
            if method in ALLOWED_GROUPBY_AGGS:
                if node.args or node.keywords:
                    raise ValueError(f"GroupBy {method}() does not accept arguments.")
                return getattr(obj, method)()

            if method == "agg":
                if len(node.args) != 1 or node.keywords:
                    raise ValueError("agg() requires a list of aggregation names, e.g. ['sum', 'mean'].")
                aggs = _extract_literal(node.args[0])
                if not isinstance(aggs, list) or not aggs or not all(isinstance(a, str) for a in aggs):
                    raise ValueError("agg() argument must be a non-empty list of strings.")
                for a in aggs:
                    if a not in ALLOWED_AGG_LIST_NAMES:
                        raise ValueError(f"Unsupported aggregation '{a}' in agg().")
                return obj.agg(aggs)

            raise ValueError(f"Unsupported GroupBy method '{method}()'.")

    raise ValueError(
        "Unsupported command. Examples: df.head(10), df.info(), df.isnull().sum(), "
        "df['region'].value_counts(normalize=True), df[df['age'] > 25]['salary'].mean(), "
        "df.groupby(['region', 'category'])['revenue'].sum(), df.corr(numeric_only=True)."
    )