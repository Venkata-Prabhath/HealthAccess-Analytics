"""Transparent gap-index calculation contract for future aligned district data."""
from __future__ import annotations

from collections.abc import Mapping

import numpy as np
import pandas as pd


def build_healthcare_gap_index(
    frame: pd.DataFrame,
    *,
    geography_col: str,
    period_col: str,
    indicators: list[str],
    directions: Mapping[str, str],
    weights: Mapping[str, float] | None = None,
) -> pd.DataFrame:
    """Calculate a relative 0–100 infrastructure gap index for one aligned period.

    Each row must represent one geography and the same reporting period. A higher
    score means lower relative availability among the geographies in this input.
    This is not a healthcare quality or absolute unmet-need score.

    Rows missing any essential indicator receive no score. No imputation occurs.
    All metrics use min-max normalization; equal weights are the default.
    """
    required = [geography_col, period_col, *indicators]
    absent = [col for col in required if col not in frame.columns]
    if absent:
        raise ValueError(f"Required gap-index columns are missing: {absent}")
    if len(indicators) < 2 or len(frame) < 3:
        raise ValueError("At least two indicators and three geographies are required for a relative index")
    if frame[geography_col].duplicated().any():
        raise ValueError("Each geography must occur once in the comparison period")
    periods = frame[period_col].dropna().astype(str).unique()
    if len(periods) != 1:
        raise ValueError("All rows must use the same verified reporting period")
    if set(indicators) - set(directions):
        raise ValueError("A direction is required for every indicator")
    if any(directions[name] not in {"higher_is_better", "lower_is_better"} for name in indicators):
        raise ValueError("Directions must be higher_is_better or lower_is_better")
    if weights is None:
        w = {name: 1 / len(indicators) for name in indicators}
    else:
        if set(indicators) - set(weights) or any(float(weights[name]) < 0 for name in indicators):
            raise ValueError("Weights must be non-negative and provided for every indicator")
        total = sum(float(weights[name]) for name in indicators)
        if total <= 0:
            raise ValueError("Weights must sum to more than zero")
        w = {name: float(weights[name]) / total for name in indicators}

    out = frame[required].copy()
    gap_columns: list[str] = []
    for name in indicators:
        values = pd.to_numeric(out[name], errors="coerce")
        if values.isna().any():
            # Missing rows stay unscored; min/max use only observed values.
            low, high = values.min(), values.max()
        else:
            low, high = values.min(), values.max()
        gap_col = f"{name}_normalized_gap"
        if pd.isna(low) or pd.isna(high):
            out[gap_col] = np.nan
        elif high == low:
            out[gap_col] = 0.5
        else:
            scaled = (values - low) / (high - low)
            out[gap_col] = 1 - scaled if directions[name] == "higher_is_better" else scaled
        gap_columns.append(gap_col)
    complete = out[indicators].apply(pd.to_numeric, errors="coerce").notna().all(axis=1)
    out["healthcare_infrastructure_gap_index"] = np.nan
    out.loc[complete, "healthcare_infrastructure_gap_index"] = sum(
        out.loc[complete, col] * w[name] for name, col in zip(indicators, gap_columns)
    ) * 100
    out["index_method"] = "min-max relative availability gap; higher means lower relative availability; equal weights unless specified"
    out["missing_treatment"] = "no imputation; any missing essential input leaves score blank"
    return out
