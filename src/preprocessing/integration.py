"""Guarded joins: require verified geographic, period, definition, and key compatibility."""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class JoinEvidence:
    geography: str
    reporting_period: str
    facility_definition: str
    aggregation_level: str
    left_key_unique: bool
    right_key_unique: bool


def validated_join(left: pd.DataFrame, right: pd.DataFrame, *, keys: list[str], evidence: JoinEvidence) -> pd.DataFrame:
    """Merge only with complete compatibility evidence and unique keys on both sides."""
    missing = [name for name in (evidence.geography, evidence.reporting_period, evidence.facility_definition, evidence.aggregation_level) if not name.strip()]
    if missing:
        raise ValueError("Join blocked: compatibility evidence is incomplete")
    if not evidence.left_key_unique or not evidence.right_key_unique:
        raise ValueError("Join blocked: join keys are not verified unique on both inputs")
    for frame in (left, right):
        absent = set(keys) - set(frame.columns)
        if absent:
            raise ValueError(f"Join blocked: missing key columns {sorted(absent)}")
    return left.merge(right, on=keys, how="inner", validate="one_to_one", suffixes=("_left", "_right"))
