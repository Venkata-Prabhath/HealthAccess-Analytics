import pandas as pd
import pytest

from src.accessibility.gap_analysis import build_healthcare_gap_index
from src.preprocessing.integration import JoinEvidence, validated_join


def test_guarded_integration_requires_complete_evidence_and_unique_keys():
    left = pd.DataFrame({"state": ["A", "B"], "beds": [10, 20]})
    right = pd.DataFrame({"state": ["A", "B"], "doctors": [2, 4]})
    incomplete = JoinEvidence("state", "", "same facility definition", "state", True, True)
    with pytest.raises(ValueError, match="compatibility evidence"):
        validated_join(left, right, keys=["state"], evidence=incomplete)
    complete = JoinEvidence("state", "March 2018", "same facility definition", "state", True, True)
    merged = validated_join(left, right, keys=["state"], evidence=complete)
    assert list(merged.columns) == ["state", "beds", "doctors"]
    bad_key = JoinEvidence("state", "March 2018", "same definition", "state", False, True)
    with pytest.raises(ValueError, match="not verified unique"):
        validated_join(left, right, keys=["state"], evidence=bad_key)


def test_gap_index_normalization_and_missing_input_treatment():
    frame = pd.DataFrame({
        "district": ["A", "B", "C"],
        "period": ["2018", "2018", "2018"],
        "beds_per_10k": [10, 5, 0],
        "staff_vacancy_pct": [1, 2, 3],
    })
    result = build_healthcare_gap_index(
        frame,
        geography_col="district",
        period_col="period",
        indicators=["beds_per_10k", "staff_vacancy_pct"],
        directions={"beds_per_10k": "higher_is_better", "staff_vacancy_pct": "lower_is_better"},
    )
    assert result["healthcare_infrastructure_gap_index"].tolist() == [0.0, 50.0, 100.0]

    frame.loc[1, "beds_per_10k"] = None
    result = build_healthcare_gap_index(
        frame,
        geography_col="district",
        period_col="period",
        indicators=["beds_per_10k", "staff_vacancy_pct"],
        directions={"beds_per_10k": "higher_is_better", "staff_vacancy_pct": "lower_is_better"},
    )
    assert pd.isna(result.loc[1, "healthcare_infrastructure_gap_index"])
    assert result.loc[1, "missing_treatment"].startswith("no imputation")


def test_gap_index_rejects_mixed_periods_and_duplicate_geographies():
    frame = pd.DataFrame({"district": ["A", "B", "C"], "period": ["2018", "2019", "2018"], "a": [1, 2, 3], "b": [2, 3, 4]})
    args = dict(geography_col="district", period_col="period", indicators=["a", "b"], directions={"a": "higher_is_better", "b": "lower_is_better"})
    with pytest.raises(ValueError, match="same verified reporting period"):
        build_healthcare_gap_index(frame, **args)
    frame["period"] = "2018"
    frame.loc[2, "district"] = "B"
    with pytest.raises(ValueError, match="once"):
        build_healthcare_gap_index(frame, **args)
