"""Reusable dataset validation and quality profiling."""
from __future__ import annotations

from collections import Counter
from typing import Any

import pandas as pd


def profile_frame(frame: pd.DataFrame, source_name: str) -> dict[str, Any]:
    cells = max(1, frame.shape[0] * frame.shape[1])
    missing = int(frame.isna().sum().sum())
    duplicates = int(frame.duplicated().sum()) if len(frame) else 0
    duplicate_keys: dict[str, int] = {}
    for candidates in (("State/UT",), ("States/UT",), ("State/UT/Division",), ("District",), ("State", "District")):
        if all(c in frame.columns for c in candidates):
            count = int(frame.duplicated(list(candidates)).sum())
            if count:
                duplicate_keys[" + ".join(candidates)] = count
    type_counts = Counter(str(dtype) for dtype in frame.dtypes)
    return {
        "source_file": source_name,
        "rows": int(frame.shape[0]),
        "columns": int(frame.shape[1]),
        "missing_cells": missing,
        "missing_pct": round(100 * missing / cells, 4),
        "exact_duplicate_rows": duplicates,
        "duplicate_key_counts": str(duplicate_keys),
        "column_types": str(dict(type_counts)),
    }


def validate_unique_key(frame: pd.DataFrame, keys: list[str]) -> tuple[bool, str]:
    """Return key validity without dropping duplicate records."""
    absent = [key for key in keys if key not in frame.columns]
    if absent:
        return False, f"missing key columns: {absent}"
    duplicate_count = int(frame.duplicated(keys).sum())
    if duplicate_count:
        return False, f"{duplicate_count} duplicate key rows for {keys}"
    return True, f"unique key verified: {keys}"
