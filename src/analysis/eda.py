"""Reproducible descriptive EDA for the audited HealthAccess datasets."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
import plotly.express as px

ROOT = Path(__file__).resolve().parents[2]
PROCESSED = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"
EDA_DIR = REPORTS / "eda"
FIGURES = REPORTS / "figures"

DISTRICT_METRICS = {
    "Other_long_clean.csv": ["OPD (Allopathic)", "IPD (Number)", "OPD(Ayush+Allopathic)"],
    "Maternal Health_long_clean.csv": [
        "Total number of pregnant women Registered for ANC",
        "Deliveries Conducted at Public Institutions",
        "Total reported deliveries",
    ],
    "Child Health_long_clean.csv": ["Total Number of reported live births"],
}


def read_clean(name: str) -> pd.DataFrame:
    return pd.read_csv(PROCESSED / name, dtype="string", keep_default_na=False)


def number(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series.astype("string").str.replace(",", "", regex=False), errors="coerce")


def value_stats(values: pd.Series) -> dict[str, float | int | None]:
    x = pd.to_numeric(values, errors="coerce").dropna()
    if x.empty:
        return {"n": 0, "mean": None, "median": None, "std": None, "min": None, "max": None, "sum": None, "cv_pct": None}
    mean = float(x.mean())
    std = float(x.std(ddof=1)) if len(x) > 1 else None
    return {
        "n": int(x.count()), "mean": mean, "median": float(x.median()), "std": std,
        "min": float(x.min()), "max": float(x.max()), "sum": float(x.sum()),
        "cv_pct": 100 * std / mean if std is not None and mean else None,
    }


def state_level_summary() -> tuple[pd.DataFrame, pd.DataFrame]:
    tn_rows: list[dict[str, Any]] = []
    dist_rows: list[dict[str, Any]] = []
    facilities = read_clean("Comparative_Statement_12_clean.csv")
    facilities_states = facilities.loc[~facilities["state_standardized"].astype("string").str.strip().str.casefold().str.startswith("all india", na=False)]
    tn = facilities.loc[facilities["state_standardized"].eq("Tamil Nadu")].iloc[0]
    facility_specs = [
        ("Sub Centres", "As on March 2017 - Sub Centre", "As on March 2018 - Sub Centre"),
        ("PHCs", "As on March 2017 - PHCs", "As on March 2018 - PHCs"),
        ("CHCs", "As on March 2017 - CHCs", "As on March 2018 - CHCs"),
    ]
    for label, c17, c18 in facility_specs:
        for year, col in ((2017, c17), (2018, c18)):
            tn_rows.append({"domain": "Facilities", "indicator": label, "year": year, "value": pd.to_numeric(tn[col], errors="coerce"), "source_file": "Comparative_Statement_12.csv", "geography": "Tamil Nadu", "period_note": f"As on March {year}"})
            stats = value_stats(number(facilities_states[col]))
            dist_rows.append({"domain": "Facilities", "indicator": label, "year": year, "state_count": stats["n"], "state_median": stats["median"], "state_min": stats["min"], "state_max": stats["max"], "source_file": "Comparative_Statement_12.csv"})

    work14 = read_clean("Comparative_Statement_14_clean.csv")
    work15 = read_clean("Comparative_Statement_15_clean.csv")
    workforce_specs = [
        ("ANM at Sub Centre & PHC", "ANM at Sub Center & PHC - March, 2017", "ANM at Sub Center & PHC - March, 2018", work14, "Comparative_Statement_14.csv"),
        ("Doctors at PHC", "Doctors at PHC - March, 2017", "Doctors at PHC - March, 2018", work14, "Comparative_Statement_14.csv"),
        ("Specialists at CHC", "Total Specialists at CHC - March, 2017", "Total Specialists at CHC - March, 2018", work14, "Comparative_Statement_14.csv"),
        ("Radiographers at CHC", "Radiographers at CHC - March, 2017", "Radiographers at CHC - March, 2018", work15, "Comparative_Statement_15.csv"),
        ("Pharmacists at PHC & CHC", "Pharmacists at PHC & CHC - March, 2017", "Pharmacists at PHC & CHC - March, 2018", work15, "Comparative_Statement_15.csv"),
        ("Lab Technicians at PHC & CHC", "Lab Technicians at PHC & CHC - March, 2017", "Lab Technicians at PHC & CHC - March, 2018", work15, "Comparative_Statement_15.csv"),
        ("Nursing Staff at PHCs & CHCs", "Nursing Staff at PHCs & CHCs - March, 2017", "Nursing Staff at PHCs & CHCs - March, 2018", work15, "Comparative_Statement_15.csv"),
    ]
    for label, c17, c18, frame, source in workforce_specs:
        row = frame.loc[frame["state_standardized"].eq("Tamil Nadu")].iloc[0]
        for year, col in ((2017, c17), (2018, c18)):
            tn_rows.append({"domain": "Workforce in position", "indicator": label, "year": year, "value": pd.to_numeric(row[col], errors="coerce"), "source_file": source, "geography": "Tamil Nadu", "period_note": f"In position; March {year}"})
            state_rows = frame.loc[~frame["state_standardized"].astype("string").str.strip().str.casefold().str.startswith("all india", na=False)]
            stats = value_stats(number(state_rows[col]))
            dist_rows.append({"domain": "Workforce in position", "indicator": label, "year": year, "state_count": stats["n"], "state_median": stats["median"], "state_min": stats["min"], "state_max": stats["max"], "source_file": source})

    beds = read_clean("govthospitalbeds2013jan_clean.csv")
    row = beds.loc[beds["state_or_division_standardized"].eq("Tamil Nadu")].iloc[0]
    bed_cols = [
        "Number of Rural Hospitals (Govt.)", "Number of beds in Rural Hospitals (Govt.)",
        "Number of Urban Hospitals (Govt.)", "Number of beds in Urban Hospitals (Govt.)",
        "Number of Total Hospitals (Govt.)", "Number of beds in Total Hospitals (Govt.)",
        "Average Population Served Per Govt. Hospital", "Average Population Served Per Govt. Hospital Bed",
    ]
    for col in bed_cols:
        tn_rows.append({"domain": "Government hospitals and beds", "indicator": col, "year": 2013, "value": pd.to_numeric(row[col], errors="coerce"), "source_file": "govthospitalbeds2013jan.csv", "geography": "Tamil Nadu", "period_note": "Reference period 2013-01-01; population provisional/projected"})

    coverage = read_clean("Health_Familiar_Statistics_2018_Table_43_clean.csv")
    access = read_clean("Health_Familiar_Statistics_2018_Table_44_clean.csv")
    coverage_states = coverage.loc[~coverage["state_standardized"].astype("string").str.strip().str.casefold().str.startswith("all india", na=False)]
    access_states = access.loc[~access["state_standardized"].astype("string").str.strip().str.casefold().str.startswith("all india", na=False)]
    tn_cov = coverage.loc[coverage["state_standardized"].eq("Tamil Nadu")].iloc[0]
    tn_acc = access.loc[access["state_standardized"].eq("Tamil Nadu")].iloc[0]
    coverage_cols = [c for c in coverage.columns if "Average Rural Population (Census 2011) covered by a -" in c]
    for col in coverage_cols:
        stats = value_stats(number(coverage_states[col]))
        tn_rows.append({"domain": "Rural population coverage proxy", "indicator": col, "year": 2011, "value": pd.to_numeric(tn_cov[col], errors="coerce"), "source_file": "Health_Familiar_Statistics_2018_Table_43.csv", "geography": "Tamil Nadu", "period_note": "Rural population coverage based on Census 2011; state-level estimate"})
        dist_rows.append({"domain": "Rural population coverage proxy", "indicator": col, "year": 2011, "state_count": stats["n"], "state_median": stats["median"], "state_min": stats["min"], "state_max": stats["max"], "source_file": "Health_Familiar_Statistics_2018_Table_43.csv"})
    for col in [c for c in access.columns if "Average Radial Distance" in c]:
        stats = value_stats(number(access_states[col]))
        tn_rows.append({"domain": "Rural radial distance proxy", "indicator": col, "year": 2018, "value": pd.to_numeric(tn_acc[col], errors="coerce"), "source_file": "Health_Familiar_Statistics_2018_Table_44.csv", "geography": "Tamil Nadu", "period_note": "State-level RHS estimate; not GIS travel distance"})
        dist_rows.append({"domain": "Rural radial distance proxy", "indicator": col, "year": 2018, "state_count": stats["n"], "state_median": stats["median"], "state_min": stats["min"], "state_max": stats["max"], "source_file": "Health_Familiar_Statistics_2018_Table_44.csv"})
    return pd.DataFrame(tn_rows), pd.DataFrame(dist_rows)


def hmis_distribution() -> tuple[pd.DataFrame, pd.DataFrame]:
    summary: list[dict[str, Any]] = []
    reconciliation: list[dict[str, Any]] = []
    for file_name in DISTRICT_METRICS:
        frame = read_clean(file_name)
        frame = frame.loc[frame["reporting_period_raw"].eq("2019-20")]
        for indicator_id, grp in frame.groupby("indicator_id", sort=False):
            indicator = str(grp["indicator"].iloc[0])
            district = grp.loc[grp["geography_level"].eq("district")]
            values = number(district["value_numeric"])
            stats = value_stats(values)
            present = int(values.notna().sum())
            summary.append({
                "source_file": file_name, "indicator_id": indicator_id, "indicator": indicator,
                "reporting_period": "2019-20 provisional April-September per report header",
                "district_rows_expected": int(district["geography_standardized"].nunique()),
                "district_values_present": present, "district_values_missing": int(values.isna().sum()),
                "coverage_pct": round(100 * present / max(1, len(district)), 2), **stats,
            })
            aggregate = grp.loc[grp["geography_level"].eq("state_aggregate")]
            district_sum = float(values.sum()) if present else None
            state_values = pd.to_numeric(aggregate["value_numeric"], errors="coerce").dropna()
            state_value = float(state_values.iloc[0]) if not state_values.empty else None
            difference = district_sum - state_value if district_sum is not None and state_value is not None else None
            reconciliation.append({
                "source_file": file_name, "indicator_id": indicator_id, "indicator": indicator,
                "period": "2019-20", "district_values_present": present, "district_sum": district_sum,
                "state_aggregate": state_value, "sum_minus_aggregate": difference,
                "difference_pct_of_aggregate": 100 * difference / state_value if difference is not None and state_value else None,
                "note": "QA comparison only; differences may reflect reporting completeness/aggregation. Source values retained.",
            })
    return pd.DataFrame(summary), pd.DataFrame(reconciliation)


def broad_hmis_distribution() -> pd.DataFrame:
    """Summarize broad and Vellore extracts separately from themed reports."""
    output: list[dict[str, Any]] = []
    for file_name, level in (("ALL_long_clean.csv", "district"), ("ALL (1)_long_clean.csv", "block_or_urban_local_body")):
        frame = read_clean(file_name)
        for period in ("2019-20", "2018-19"):
            subset = frame.loc[frame["reporting_period_raw"].eq(period) & frame["geography_level"].eq(level)]
            for indicator_id, group in subset.groupby("indicator_id", sort=False):
                values = number(group["value_numeric"])
                stats = value_stats(values)
                output.append({
                    "source_file": file_name,
                    "indicator_id": indicator_id,
                    "indicator": str(group["indicator"].iloc[0]),
                    "period_label": period,
                    "geography_level": level,
                    "geography_count": int(group["geography_standardized"].nunique()),
                    "values_present": stats["n"],
                    "values_missing": int(len(group) - stats["n"]),
                    "coverage_pct": round(100 * stats["n"] / max(1, len(group)), 2),
                    **stats,
                    "note": "Aggregate row excluded; comparison-period window is unverified.",
                })
    return pd.DataFrame(output)


def csv_numeric_descriptives() -> pd.DataFrame:
    """Profile numeric-like columns without joining distinct RHS tables."""
    records: list[dict[str, Any]] = []
    for path in sorted(PROCESSED.glob("*_clean.csv")):
        if path.name == "hospital_directory_clean.csv" or path.name.endswith("_long_clean.csv"):
            continue
        frame = pd.read_csv(path, dtype="string", keep_default_na=False)
        for col in frame.columns:
            if col == "S.No." or col.lower().endswith("_standardized") or col in {
                "State", "State/UT", "States/UT", "District", "State/UT/Division",
            } or "note" in col.lower() or "name" in col.lower():
                continue
            values = number(frame[col])
            stats = value_stats(values)
            if stats["n"] < 3:
                continue
            records.append({
                "source_file": path.name.removesuffix("_clean.csv") + ".csv",
                "variable": col,
                "n_numeric": stats["n"],
                "n_rows": len(frame),
                "missing_or_non_numeric": len(frame) - stats["n"],
                "mean": stats["mean"], "median": stats["median"],
                "min": stats["min"], "max": stats["max"], "sum": stats["sum"],
                "note": "Within-source column profile; period and definition remain in source column label.",
            })
    return pd.DataFrame(records)


def indicator_slug(text: str) -> str:
    return "_".join("".join(c.lower() if c.isalnum() else " " for c in text).split())[:72]


def save_charts(tn_state: pd.DataFrame, state_dist: pd.DataFrame) -> None:
    facility = tn_state.loc[tn_state["domain"].eq("Facilities")].copy()
    fig = px.bar(facility, x="indicator", y="value", color="year", barmode="group", text_auto=True,
                 title="Tamil Nadu rural facility counts, March 2017 and March 2018",
                 labels={"indicator": "Facility type", "value": "Reported facilities", "year": "Reference date"})
    fig.update_layout(template="plotly_white", yaxis_rangemode="tozero")
    fig.write_html(FIGURES / "tn_facility_counts_2017_2018.html", include_plotlyjs="cdn")

    workforce = tn_state.loc[tn_state["domain"].eq("Workforce in position")].copy()
    fig = px.bar(workforce, x="indicator", y="value", color="year", barmode="group",
                 title="Tamil Nadu staff reported in position by role and year",
                 labels={"indicator": "Role / facility level", "value": "Reported staff in position", "year": "Reference date"})
    fig.update_layout(template="plotly_white", yaxis_rangemode="tozero", xaxis_tickangle=-25)
    fig.write_html(FIGURES / "tn_workforce_in_position_2017_2018.html", include_plotlyjs="cdn")

    coverage = tn_state.loc[tn_state["domain"].eq("Rural population coverage proxy")].copy()
    medians = state_dist.loc[state_dist["domain"].eq("Rural population coverage proxy")].drop_duplicates("indicator").set_index("indicator")["state_median"]
    coverage["state_median"] = coverage["indicator"].map(medians)
    long = coverage.melt(id_vars=["indicator"], value_vars=["value", "state_median"], var_name="series", value_name="people")
    long["series"] = long["series"].replace({"value": "Tamil Nadu", "state_median": "State/UT median"})
    long["facility_type"] = long["indicator"].str.extract(r"- (Sub Centre|PHC|CHC)$", expand=False)
    fig = px.bar(long, x="facility_type", y="people", color="series", barmode="group",
                 title="Rural population reported per facility (Census 2011 basis)",
                 labels={"facility_type": "Facility type", "people": "Rural population covered", "series": "Geography"})
    fig.update_layout(template="plotly_white", yaxis_rangemode="tozero")
    fig.write_html(FIGURES / "tn_rural_population_coverage_proxy.html", include_plotlyjs="cdn")

    beds = tn_state.loc[tn_state["domain"].eq("Government hospitals and beds")]
    beds = beds.loc[beds["indicator"].isin(["Number of Total Hospitals (Govt.)", "Number of beds in Total Hospitals (Govt.)"])]
    fig = px.bar(beds, x="indicator", y="value", text_auto=True,
                 title="Tamil Nadu government hospitals and beds (reference period 1 January 2013)",
                 labels={"indicator": "Reported measure", "value": "Reported count"})
    fig.update_layout(template="plotly_white", yaxis_rangemode="tozero")
    fig.write_html(FIGURES / "tn_government_hospitals_beds_2013.html", include_plotlyjs="cdn")

    metric_specs = [
        ("Other_long_clean.csv", "OPD (Allopathic)", "Allopathic OPD visits reported by district, FY 2019-20 provisional"),
        ("Other_long_clean.csv", "IPD (Number)", "IPD admissions reported by district, FY 2019-20 provisional"),
        ("Maternal Health_long_clean.csv", "Total number of pregnant women Registered for ANC", "Pregnant women registered for ANC by district, FY 2019-20 provisional"),
        ("Maternal Health_long_clean.csv", "Deliveries Conducted at Public Institutions", "Public-institution deliveries by district, FY 2019-20 provisional"),
        ("Child Health_long_clean.csv", "Total Number of reported live births", "Reported live births by district, FY 2019-20 provisional"),
    ]
    for file_name, indicator, title in metric_specs:
        frame = read_clean(file_name)
        frame = frame.loc[(frame["reporting_period_raw"].eq("2019-20")) & frame["geography_level"].eq("district") & frame["indicator"].eq(indicator)].copy()
        frame["value"] = number(frame["value_numeric"])
        frame = frame.dropna(subset=["value"]).sort_values("value", ascending=True)
        fig = px.bar(frame, x="value", y="geography_standardized", orientation="h",
                     hover_data={"geography_raw": True, "value": ":,", "indicator_id": True},
                     title=title, labels={"value": "Reported count (not population-adjusted)", "geography_standardized": "Historical district label"})
        fig.update_layout(template="plotly_white", height=max(700, 24 * len(frame)))
        fig.write_html(FIGURES / f"district_{indicator_slug(indicator)}_2019_20.html", include_plotlyjs="cdn")


def write_summary(tn_state: pd.DataFrame, state_dist: pd.DataFrame, hmis: pd.DataFrame, recon: pd.DataFrame) -> None:
    facility = tn_state.loc[tn_state["domain"].eq("Facilities")]
    facility_lines = []
    for _, row in facility.loc[facility["year"].eq(2018)].iterrows():
        prior = facility.loc[facility["indicator"].eq(row["indicator"]) & facility["year"].eq(2017), "value"]
        delta = float(row["value"] - prior.iloc[0]) if not prior.empty and pd.notna(row["value"]) and pd.notna(prior.iloc[0]) else None
        facility_lines.append(f"- {row['indicator']}: {int(row['value']):,} reported in March 2018; change from March 2017: {delta:+,.0f}." if delta is not None else f"- {row['indicator']}: {row['value']} reported in March 2018; comparable prior value unavailable.")
    selected_names = [
        "OPD (Allopathic)", "IPD (Number)", "Total number of pregnant women Registered for ANC",
        "Deliveries Conducted at Public Institutions", "Total Number of reported live births",
    ]
    selected = hmis.loc[hmis["indicator"].isin(selected_names)]
    hmis_lines = [
        f"- {row.indicator} ({row.source_file}): {int(row.district_values_present)} of {int(row.district_rows_expected)} district values present; median {row.median:,.0f}, range {row.min:,.0f}–{row.max:,.0f}. These are raw reported counts, not population-adjusted."
        for row in selected.itertuples(index=False) if pd.notna(row.median) and pd.notna(row.min) and pd.notna(row.max)
    ]
    coverage_lines = []
    coverage = tn_state.loc[tn_state["domain"].eq("Rural population coverage proxy")]
    for _, row in coverage.iterrows():
        median = state_dist.loc[state_dist["indicator"].eq(row["indicator"]), "state_median"].iloc[0]
        coverage_lines.append(f"- {row['indicator']}: Tamil Nadu reports {row['value']:,.0f}; state/UT median {median:,.0f} (Census 2011 rural basis). This is a state estimate, not district coverage or travel time.")
    workforce = tn_state.loc[(tn_state["domain"].eq("Workforce in position")) & tn_state["year"].eq(2018)]
    workforce_lines = [f"- {row.indicator}: {row.value:,.0f} reported in position in March 2018 ({row.source_file})." for row in workforce.itertuples(index=False) if pd.notna(row.value)]
    beds = tn_state.loc[(tn_state["domain"].eq("Government hospitals and beds")) & tn_state["indicator"].isin([
        "Number of Total Hospitals (Govt.)", "Number of beds in Total Hospitals (Govt.)", "Average Population Served Per Govt. Hospital Bed",
    ])]
    bed_lines = [f"- {row.indicator}: {row.value:,.0f} (reference period 1 January 2013)." for row in beds.itertuples(index=False) if pd.notna(row.value)]
    mismatch_count = int((recon["difference_pct_of_aggregate"].abs() > 1).sum()) if not recon.empty else 0
    lines = [
        "# Phase 3 — Exploratory data analysis", "",
        "## Scope", "",
        "This report summarizes historical source values. It does not rank districts as underserved, calculate per-capita measures, estimate healthcare quality, or infer causality. Tamil Nadu HMIS values are FY 2019–20 provisional April–September reports. RHS infrastructure and workforce tables are state-level and mostly reference March 2017–2018. The hospital-bed snapshot refers to 1 January 2013. The two PDFs remain unextracted.", "",
        "## Tamil Nadu state-level facility counts", "", *facility_lines, "",
        "## Rural coverage proxies", "", *coverage_lines, "",
        "## Historical district HMIS distributions", "", *hmis_lines, "",
        f"District-sum versus state-total reconciliation: {mismatch_count} metric-period pairs differ by more than 1% among pairs with a nonzero state aggregate. This is a QA signal only; source values are retained.", "",
        "## Workforce availability", "", *workforce_lines, "",
        "These are state totals, not district distributions or vacancy rates. Role groups have different facility scopes and should not be summed into one workforce total.", "",
        "## Hospital beds snapshot", "", *bed_lines, "",
        "## Interpretation limits", "",
        "- Facility and workforce totals are absolute counts, not measures of relative access.",
        "- RHS rural coverage and radial-distance figures are state summaries; radial distance is not a road-network or travel-time measure.",
        "- HMIS district values have varying completeness. Consult district_hmis_distribution.csv before comparing a measure.",
        "- Do not describe FY 2019–20 provisional values as current. Prior-year fields are retained but no trend claim is made until observation windows are verified.",
        "- No aligned district infrastructure/population panel exists, so per-capita gap analysis, district accessibility scoring and district infrastructure clustering remain unsupported.",
        "",
        "The broad statewide and Vellore HMIS extracts have separate distributions in hmis_broad_indicator_distribution.csv; the themed reports are used for focused metrics and are not added to broad-report totals. Numeric-like columns from readable RHS/comparative CSVs are profiled in rhs_numeric_column_descriptives.csv without cross-table joins. The hospital directory is excluded from substantive EDA because its government/type/count coding is unreliable. Interactive Plotly figures are in reports/figures/; numeric summaries are in reports/eda/.",
    ]
    (REPORTS / "EDA_SUMMARY.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    EDA_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    tn_state, state_dist = state_level_summary()
    hmis, recon = hmis_distribution()
    broad_hmis = broad_hmis_distribution()
    csv_stats = csv_numeric_descriptives()
    tn_state.to_csv(EDA_DIR / "tamil_nadu_state_metrics.csv", index=False, encoding="utf-8-sig")
    state_dist.to_csv(EDA_DIR / "state_reference_distribution.csv", index=False, encoding="utf-8-sig")
    hmis.to_csv(EDA_DIR / "district_hmis_distribution.csv", index=False, encoding="utf-8-sig")
    recon.to_csv(EDA_DIR / "hmis_district_sum_reconciliation.csv", index=False, encoding="utf-8-sig")
    broad_hmis.to_csv(EDA_DIR / "hmis_broad_indicator_distribution.csv", index=False, encoding="utf-8-sig")
    csv_stats.to_csv(EDA_DIR / "rhs_numeric_column_descriptives.csv", index=False, encoding="utf-8-sig")
    save_charts(tn_state, state_dist)
    write_summary(tn_state, state_dist, hmis, recon)
    print(f"State-level metric rows: {len(tn_state)}; reference distribution rows: {len(state_dist)}")
    print(f"District HMIS indicators summarized: {len(hmis)}; reconciliation rows: {len(recon)}")
    print(f"Broad HMIS indicator profiles: {len(broad_hmis)}; RHS/comparative numeric columns: {len(csv_stats)}")
    print(f"Interactive figures: {len(list(FIGURES.glob('*.html')))}")
    print(f"District observations per HMIS indicator: {sorted(hmis['district_rows_expected'].unique().tolist())}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
