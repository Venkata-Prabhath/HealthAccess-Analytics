import pandas as pd

from src.preprocessing.standardize import (
    clean_missing_values,
    coerce_strict_numeric_columns,
    normalize_district,
    normalize_state,
    standardize_period,
)
from src.preprocessing.validate import profile_frame, validate_unique_key


def test_geography_standardization_preserves_historical_boundaries():
    assert normalize_state("tamil nadu") == "Tamil Nadu"
    assert normalize_state("Orissa") == "Odisha"
    assert normalize_district("Toothukudi") == "Thoothukudi"
    assert normalize_district("_Vellore") == "Vellore"


def test_period_standardization_keeps_fy_window_uninvented():
    day = standardize_period("01/01/2013")
    assert day["label"] == "2013-01-01"
    assert day["start"] == day["end"] == "2013-01-01"
    fy = standardize_period("2019-20")
    assert fy["label"] == "FY 2019-20"
    assert fy["start"] == fy["end"] == ""


def test_missing_and_numeric_cleaning_preserve_zero_and_note_markers():
    frame = pd.DataFrame({"count": ["0", "1,250", "NA"], "note": ["", "*", "NA"]})
    cleaned = clean_missing_values(frame)
    converted, cols = coerce_strict_numeric_columns(cleaned)
    assert "count" in cols
    assert converted.loc[0, "count"] == 0
    assert converted.loc[1, "count"] == 1250
    assert pd.isna(converted.loc[2, "count"])
    assert converted.loc[1, "note"] == "*"


def test_duplicate_profiles_and_key_validation_do_not_drop_rows():
    frame = pd.DataFrame({"State/UT": ["A", "A"], "value": [1, 1]})
    profile = profile_frame(frame, "fixture.csv")
    assert profile["exact_duplicate_rows"] == 1
    valid, message = validate_unique_key(frame, ["State/UT"])
    assert not valid
    assert "duplicate key rows" in message
    assert len(frame) == 2
