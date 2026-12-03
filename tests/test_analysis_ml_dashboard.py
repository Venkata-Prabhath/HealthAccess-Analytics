from pathlib import Path

import numpy as np
import pandas as pd

from dashboard.app import (
    district_indicator_points,
    district_map_figure,
    get_tn_facility_metrics,
    load_csv,
    read_hmis_sources,
    state_from_map_selection,
    state_workforce_map_figure,
    workforce_state_map_data,
)
from streamlit.testing.v1 import AppTest
from src.analysis.eda import hmis_distribution, state_level_summary
from src.machine_learning.experiments import build_state_feature_matrix, cluster_and_evaluate

ROOT = Path(__file__).resolve().parents[1]


def test_actual_metric_calculations_use_processed_sources():
    tn_metrics, state_distribution = state_level_summary()
    row = tn_metrics.loc[(tn_metrics["indicator"] == "PHCs") & (tn_metrics["year"] == 2018)].iloc[0]
    assert row["value"] == 1421
    assert not state_distribution.empty
    hmis_summary, reconciliation = hmis_distribution()
    opd = hmis_summary.loc[hmis_summary["indicator"].eq("OPD (Allopathic)")].iloc[0]
    assert opd["district_rows_expected"] == 32
    assert opd["district_values_present"] == 32
    assert not reconciliation.empty


def test_ml_feature_preprocessing_is_state_level_and_bounded():
    matrix, columns = build_state_feature_matrix()
    assert len(matrix) == 36  # state/UT rows; All India aggregate removed
    assert matrix["state"].is_unique
    assert len(columns) == 9
    values = matrix[columns].apply(pd.to_numeric, errors="coerce")
    finite = values.to_numpy(dtype=float, na_value=np.nan)
    assert np.nanmin(finite) >= 0
    assert np.nanmax(finite) <= 100


def test_ml_model_evaluation_returns_separation_scores_not_predictions():
    # Isolated synthetic fixture for software behavior only; never analytical output.
    rng = np.random.default_rng(42)
    first = rng.normal(0, 0.15, size=(8, 3))
    second = rng.normal(3, 0.15, size=(8, 3))
    frame = pd.DataFrame(np.vstack([first, second]), columns=["a", "b", "c"])
    frame.insert(0, "state", [f"Fixture {i}" for i in range(len(frame))])
    assignments, evaluation, profiles, info = cluster_and_evaluate(frame, ["a", "b", "c"])
    assert len(assignments) == 16
    assert set(evaluation["method"]) == {"KMeans", "Agglomerative Ward"}
    assert evaluation["silhouette"].between(-1, 1).all()
    assert info["best_silhouette"] > 0
    assert {"cluster", "feature", "mean_pct"} <= set(profiles.columns)


def test_dashboard_loads_real_processed_datasets():
    beds = load_csv("govthospitalbeds2013jan_clean.csv")
    assert not beds.empty
    assert (beds["state_or_division_standardized"] == "Tamil Nadu").any()
    facilities = get_tn_facility_metrics()
    assert set(facilities["facility"]) == {"Sub Centres", "PHCs", "CHCs"}
    hmis = read_hmis_sources()
    assert not hmis.empty
    assert (hmis["geography_level"] == "district").any()


def test_overview_map_matches_all_historical_districts_for_selected_indicator():
    hmis = read_hmis_sources()
    points = district_indicator_points(hmis, "OPD (Allopathic)")
    assert points["geography_standardized"].nunique() == 32
    assert points["geography_standardized"].is_unique
    assert points["reported_count"].notna().all()
    assert points["latitude"].between(8, 14).all()
    assert points["longitude"].between(76, 81).all()
    figure = district_map_figure(points, "OPD (Allopathic)")
    assert len(figure.data) == 1
    assert len(figure.data[0].lat) == 32


def test_workforce_india_map_covers_source_states_and_reads_click_selection():
    data = workforce_state_map_data("Doctors at PHC")
    assert data["state_standardized"].nunique() == 36
    assert data["latitude"].notna().all() and data["longitude"].notna().all()
    figure = state_workforce_map_figure(data)
    assert sum(len(trace.lat) for trace in figure.data) == 36
    event = {"selection": {"points": [{"customdata": ["Kerala"]}]}}
    assert state_from_map_selection(event) == "Kerala"


def test_every_dashboard_section_renders_without_exception():
    app = AppTest.from_file(str(ROOT / "dashboard" / "app.py"), default_timeout=30).run()
    assert not app.exception
    for page in [
        "Overview", "District analysis", "Infrastructure", "Workforce",
        "Accessibility", "Service utilization", "Machine learning", "Sources & methodology",
    ]:
        app.sidebar.radio[0].set_value(page)
        app.run()
        assert not app.exception, f"Dashboard section failed: {page}"
        assert not app.error, f"Dashboard displayed an error on: {page}"
    app.sidebar.radio[0].set_value("Workforce")
    app.run()
    app.selectbox[1].set_value("Kerala")
    app.run()
    assert not app.error and not app.exception
    assert any("Kerala" in item.value for item in app.markdown)
    app.sidebar.toggle[0].set_value(False)
    app.run()
    assert not app.error and not app.exception
