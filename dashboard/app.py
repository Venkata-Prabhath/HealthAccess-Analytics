"""HealthAccess Analytics Streamlit dashboard."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"

st.set_page_config(
    page_title="HealthAccess Analytics",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .stApp { background: #f4f7fb; }
    [data-testid="stHeader"] { background: rgba(244,247,251,0.9); }
    .block-container { padding-top: 1.5rem; padding-bottom: 2.5rem; max-width: 1500px; }
    [data-testid="stMetric"] { background: white; border: 1px solid #e4eaf1; padding: 1rem; border-radius: 12px; }
    .hero { background: linear-gradient(115deg,#12304a,#1e6474); color: white; padding: 1.5rem 1.8rem; border-radius: 16px; margin-bottom: 1rem; }
    .hero h1 { margin: 0; font-size: 2rem; color: white; }
    .hero p { margin: .45rem 0 0 0; color: #d8e8ec; }
    .note { background: #fff7e6; border-left: 4px solid #e3a52b; padding: .8rem 1rem; border-radius: 8px; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False)
def load_csv(name: str) -> pd.DataFrame:
    path = PROC / name
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path, dtype="string", keep_default_na=False)


@st.cache_data(show_spinner=False)
def load_matrix() -> pd.DataFrame:
    path = REPORTS / "DATASET_COVERAGE_MATRIX.csv"
    return pd.read_csv(path, dtype="string", keep_default_na=False) if path.exists() else pd.DataFrame()


def numeric(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series.astype("string").str.replace(",", "", regex=False), errors="coerce")


def intfmt(value: object) -> str:
    number = pd.to_numeric(value, errors="coerce")
    return "Unavailable" if pd.isna(number) else f"{int(number):,}"


def section_title(title: str, subtitle: str = "") -> None:
    st.subheader(title)
    if subtitle:
        st.caption(subtitle)


def get_tn_facility_metrics() -> pd.DataFrame:
    source = load_csv("Comparative_Statement_12_clean.csv")
    if source.empty:
        return pd.DataFrame()
    row = source.loc[source["state_standardized"].eq("Tamil Nadu")]
    if row.empty:
        return pd.DataFrame()
    row = row.iloc[0]
    records = []
    for facility, col17, col18 in [
        ("Sub Centres", "As on March 2017 - Sub Centre", "As on March 2018 - Sub Centre"),
        ("PHCs", "As on March 2017 - PHCs", "As on March 2018 - PHCs"),
        ("CHCs", "As on March 2017 - CHCs", "As on March 2018 - CHCs"),
    ]:
        records.extend([
            {"facility": facility, "year": 2017, "count": pd.to_numeric(row[col17], errors="coerce")},
            {"facility": facility, "year": 2018, "count": pd.to_numeric(row[col18], errors="coerce")},
        ])
    return pd.DataFrame(records)


def read_hmis_sources() -> pd.DataFrame:
    names = ["Other_long_clean.csv", "Maternal Health_long_clean.csv", "Child Health_long_clean.csv"]
    frames = [load_csv(name).assign(source_file=name) for name in names]
    frames = [frame for frame in frames if not frame.empty]
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def overview() -> None:
    st.markdown(
        '<div class="hero"><h1>HealthAccess Analytics</h1><p>Government healthcare infrastructure, staffing and service activity • Tamil Nadu focus</p></div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="note"><b>Historical data:</b> the dashboard reports source vintages, not current service conditions. District HMIS activity counts are not adjusted for population.</div>', unsafe_allow_html=True)
    facility = get_tn_facility_metrics()
    beds = load_csv("govthospitalbeds2013jan_clean.csv")
    row = beds.loc[beds["state_or_division_standardized"].eq("Tamil Nadu")] if not beds.empty else pd.DataFrame()
    bed_count = row.iloc[0]["Number of beds in Total Hospitals (Govt.)"] if not row.empty else None
    hosp_count = row.iloc[0]["Number of Total Hospitals (Govt.)"] if not row.empty else None
    selected = facility.loc[facility["year"].eq(2018)].set_index("facility")["count"] if not facility.empty else pd.Series(dtype=float)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Sub Centres", intfmt(selected.get("Sub Centres")), help="As on March 2018; RHS comparative table.")
    c2.metric("Primary Health Centres", intfmt(selected.get("PHCs")), help="As on March 2018; RHS comparative table.")
    c3.metric("Community Health Centres", intfmt(selected.get("CHCs")), help="As on March 2018; RHS comparative table.")
    c4.metric("Government hospital beds", intfmt(bed_count), help="Reference period 1 January 2013; separate source and definition.")
    st.caption(f"2013 bed dataset lists {intfmt(hosp_count)} government hospitals for Tamil Nadu. This snapshot is not combined with 2018 SC/PHC/CHC counts.")
    if not facility.empty:
        fig = px.bar(facility, x="facility", y="count", color="year", barmode="group",
                     title="Tamil Nadu rural facilities reported in March 2017 and March 2018",
                     labels={"facility": "Facility type", "count": "Reported count", "year": "Reference year"})
        st.plotly_chart(fig, use_container_width=True)
    st.markdown("**Coverage in the dashboard**")
    st.write("Infrastructure and workforce: mostly state-level RHS tables from 2017–2018. Hospital/bed count: January 2013. Service utilization: provisional FY 2019–20 April–September HMIS, with FY 2018–19 comparison labels. Facility directory classifications and the two unextracted PDFs are excluded from analytical metrics.")


def district_analysis(hmis: pd.DataFrame) -> None:
    section_title("District analysis", "Historical HMIS activity by the district labels used in the report. Values are counts, not rates.")
    data = hmis.loc[(hmis["geography_level"].eq("district")) & (hmis["reporting_period_raw"].eq("2019-20"))].copy()
    if data.empty:
        st.warning("No district-level HMIS values are available.")
        return
    districts = sorted(data["geography_standardized"].dropna().unique().tolist())
    district = st.selectbox("Select district", districts, key="district_selector")
    source_options = sorted(data["source_file"].unique().tolist())
    source = st.selectbox("HMIS report", source_options, format_func=lambda x: x.removesuffix("_long_clean.csv"), key="district_hmis_source")
    subset = data.loc[(data["geography_standardized"].eq(district)) & data["source_file"].eq(source)].copy()
    indicators = sorted(subset["indicator"].dropna().unique().tolist())
    chosen = st.multiselect("Indicators", indicators, default=indicators[: min(4, len(indicators))])
    selected = subset.loc[subset["indicator"].isin(chosen)].copy()
    selected["reported_count"] = numeric(selected["value_numeric"])
    if selected.empty:
        st.info("Select one or more indicators.")
        return
    c1, c2 = st.columns(2)
    c1.metric("District", district)
    present = int(selected["reported_count"].notna().sum())
    c2.metric("Selected values present", f"{present} / {len(selected)}")
    st.caption("Period label: FY 2019–20, provisional April–September per source report header. Figures are not population-adjusted.")
    if selected["reported_count"].notna().any():
        fig = px.bar(selected.dropna(subset=["reported_count"]), x="indicator", y="reported_count",
                     title=f"Reported HMIS counts for {district}",
                     labels={"indicator": "Indicator", "reported_count": "Reported count"})
        st.plotly_chart(fig, use_container_width=True)
    with st.expander("Source values and reporting status"):
        st.dataframe(selected[["indicator", "reporting_period_raw", "value_raw", "value_parse_status", "source_file"]], use_container_width=True, hide_index=True)
    st.caption("The state aggregate and district sum may not reconcile. Do not infer district service adequacy from absolute counts.")


def infrastructure() -> None:
    section_title("Healthcare infrastructure", "State-level facility and capability measures. District infrastructure fields are unavailable.")
    facilities = get_tn_facility_metrics()
    if not facilities.empty:
        fig = px.bar(facilities, x="facility", y="count", color="year", barmode="group",
                     title="SC / PHC / CHC counts, Tamil Nadu",
                     labels={"facility": "Facility type", "count": "Reported count", "year": "Reference year"})
        st.plotly_chart(fig, use_container_width=True)
    feature = load_csv("state_facility_gap_measures.csv")
    # The phase 4 table is a report artifact outside processed; load it from reports.
    path = REPORTS / "gap_analysis" / "state_facility_gap_measures.csv"
    if path.exists():
        feature = pd.read_csv(path, dtype="string", keep_default_na=False)
    if not feature.empty:
        tn = feature.loc[feature["geography"].eq("Tamil Nadu")].copy()
        tn = tn.loc[tn["indicator"].str.startswith(("PHC", "CHC"))]
        tn["available_pct"] = numeric(tn["calculated_availability_pct"])
        fig = px.bar(tn.dropna(subset=["available_pct"]), x="indicator", y="available_pct",
                     title="Reported PHC and CHC capabilities in Tamil Nadu (RHS 2018 table family)",
                     labels={"indicator": "Capability", "available_pct": "Available facilities (%)"})
        fig.update_layout(yaxis_range=[0, 100], xaxis_tickangle=-20)
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(tn[["indicator", "denominator", "available_count", "calculated_availability_pct", "calculated_gap_count", "source_file"]], use_container_width=True, hide_index=True)
    st.info("SC/PHC/CHC counts are 2017–2018 state totals. Calculated capability complements describe the source denominator; they are not district-level gaps or normative targets.")


def workforce() -> None:
    section_title("Workforce analysis", "Role counts are state totals; the shortage table includes only two roles with clearly identified 2018 requirement/vacancy fields.")
    state_options = ["Tamil Nadu"]
    for name in ["Comparative_Statement_14_clean.csv", "Comparative_Statement_15_clean.csv"]:
        frame = load_csv(name)
        if not frame.empty and "state_standardized" in frame:
            state_values = frame["state_standardized"].replace("", pd.NA).dropna().tolist()
            state_values = [value for value in state_values if not value.strip().casefold().startswith("all india")]
            state_options = sorted(set(state_options) | set(state_values))
    state = st.selectbox("Select state/UT", state_options, index=state_options.index("Tamil Nadu"))
    records = []
    specs = [
        ("Comparative_Statement_14_clean.csv", [
            ("ANM at Sub Centre & PHC", "ANM at Sub Center & PHC - March, 2017", "ANM at Sub Center & PHC - March, 2018"),
            ("Doctors at PHC", "Doctors at PHC - March, 2017", "Doctors at PHC - March, 2018"),
            ("Specialists at CHC", "Total Specialists at CHC - March, 2017", "Total Specialists at CHC - March, 2018"),
        ]),
        ("Comparative_Statement_15_clean.csv", [
            ("Radiographers at CHC", "Radiographers at CHC - March, 2017", "Radiographers at CHC - March, 2018"),
            ("Pharmacists at PHC & CHC", "Pharmacists at PHC & CHC - March, 2017", "Pharmacists at PHC & CHC - March, 2018"),
            ("Lab Technicians at PHC & CHC", "Lab Technicians at PHC & CHC - March, 2017", "Lab Technicians at PHC & CHC - March, 2018"),
            ("Nursing Staff at PHCs & CHCs", "Nursing Staff at PHCs & CHCs - March, 2017", "Nursing Staff at PHCs & CHCs - March, 2018"),
        ]),
    ]
    for file_name, role_specs in specs:
        frame = load_csv(file_name)
        row = frame.loc[frame["state_standardized"].eq(state)]
        if row.empty:
            continue
        row = row.iloc[0]
        for label, c17, c18 in role_specs:
            for year, col in ((2017, c17), (2018, c18)):
                records.append({"role": label, "year": year, "value": pd.to_numeric(row[col], errors="coerce")})
    data = pd.DataFrame(records)
    if not data.empty:
        fig = px.bar(data, x="role", y="value", color="year", barmode="group",
                     title=f"{state}: healthcare workforce reported in position",
                     labels={"role": "Role and facility scope", "value": "Staff in position", "year": "Reference year"})
        fig.update_layout(xaxis_tickangle=-25)
        st.plotly_chart(fig, use_container_width=True)
        pivot = data.pivot(index="role", columns="year", values="value").reset_index()
        pivot.columns = [str(column) for column in pivot.columns]
        st.dataframe(pivot, use_container_width=True, hide_index=True)
    shortages_path = REPORTS / "gap_analysis" / "state_workforce_shortage_measures.csv"
    if shortages_path.exists():
        shortage = pd.read_csv(shortages_path, dtype="string", keep_default_na=False)
        shortage = shortage.loc[shortage["state"].eq(state)].copy()
        if not shortage.empty:
            st.markdown("**March 2018 vacancy measures where all required inputs are present**")
            shortage["vacancy_rate_pct_of_sanctioned"] = numeric(shortage["vacancy_rate_pct_of_sanctioned"])
            st.dataframe(shortage[["role_and_scope", "required", "sanctioned", "in_position", "vacant_reported", "vacancy_rate_pct_of_sanctioned", "shortfall_reported", "shortfall_rate_pct_of_required"]], use_container_width=True, hide_index=True)
    st.caption("Vacancy rate = reported vacant posts ÷ sanctioned posts. Source asterisks and missing shortfall values remain unavailable.")


def accessibility() -> None:
    section_title("Healthcare accessibility", "Available access indicators are state-level rural estimates, not district maps or travel-time measures.")
    frame = load_csv("Health_Familiar_Statistics_2018_Table_43_clean.csv")
    area = load_csv("Health_Familiar_Statistics_2018_Table_44_clean.csv")
    states = sorted(frame["state_standardized"].replace("", pd.NA).dropna().unique().tolist()) if not frame.empty else []
    if not states:
        st.warning("State-level coverage data is unavailable.")
        return
    state = st.selectbox("Select state/UT", states, index=states.index("Tamil Nadu") if "Tamil Nadu" in states else 0)
    if frame.empty:
        st.warning("Rural coverage estimates are unavailable.")
        return
    row = frame.loc[frame["state_standardized"].eq(state)].iloc[0]
    facility_columns = [
        ("Sub Centre", "Average Rural Population (Census 2011) covered by a - Sub Centre"),
        ("PHC", "Average Rural Population (Census 2011) covered by a - PHC"),
        ("CHC", "Average Rural Population (Census 2011) covered by a - CHC"),
    ]
    data = pd.DataFrame([{"facility": label, "rural_population_per_facility": pd.to_numeric(row[col], errors="coerce")} for label, col in facility_columns])
    fig = px.bar(data, x="facility", y="rural_population_per_facility", text_auto=True,
                 title=f"{state}: average rural population covered per facility (Census 2011)",
                 labels={"facility": "Facility type", "rural_population_per_facility": "Rural population covered"})
    st.plotly_chart(fig, use_container_width=True)
    if not area.empty:
        arow = area.loc[area["state_standardized"].eq(state)]
        if not arow.empty:
            arow = arow.iloc[0]
            radial = []
            for label, suffix in [("Sub Centre", "Sub Centre"), ("PHC", "PHC"), ("CHC", "CHC")]:
                col = f"Average Radial Distance (Kms) covered by a - {suffix}"
                radial.append({"facility": label, "radial_distance_km": pd.to_numeric(arow[col], errors="coerce")})
            st.dataframe(pd.DataFrame(radial), use_container_width=True, hide_index=True)
    st.info("RHS radial distance is a source-reported average, not road distance or travel time. No aligned facility coordinates or district boundary layer is available for mapping.")


def utilization(hmis: pd.DataFrame) -> None:
    section_title("Healthcare service utilization", "Compare district-level HMIS counts by indicator and reporting-period label; incomplete reports are not imputed.")
    if hmis.empty:
        st.warning("HMIS files are unavailable.")
        return
    levels = hmis.loc[hmis["geography_level"].eq("district")]
    indicators = sorted(levels["indicator"].dropna().unique().tolist())
    chosen = st.selectbox("Indicator", indicators, index=indicators.index("OPD (Allopathic)") if "OPD (Allopathic)" in indicators else 0)
    periods = sorted(levels.loc[levels["indicator"].eq(chosen), "reporting_period_raw"].dropna().unique().tolist(), reverse=True)
    period = st.selectbox("Reporting-period label", periods)
    source = levels.loc[(levels["indicator"].eq(chosen)) & levels["reporting_period_raw"].eq(period)].copy()
    source["value"] = numeric(source["value_numeric"])
    source = source.dropna(subset=["value"]).sort_values("value", ascending=False)
    if source.empty:
        st.info("No numeric district values are available for this indicator and period.")
        return
    fig = px.bar(source, x="geography_standardized", y="value",
                 title=f"{chosen} by historical district label — {period}",
                 labels={"geography_standardized": "District", "value": "Reported count"})
    fig.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)
    present = int(source["value"].notna().sum())
    st.caption(f"{present} district values present. Source file(s): {', '.join(sorted(source['source_file'].unique()))}. Counts are not population-adjusted.")
    with st.expander("Indicator data"):
        st.dataframe(source[["geography_raw", "indicator", "reporting_period_raw", "value_raw", "value_parse_status", "source_file"]], use_container_width=True, hide_index=True)


def ml_insights() -> None:
    section_title("Machine learning insights", "Exploratory state/UT clustering only. It does not predict future conditions or classify Tamil Nadu districts.")
    assignments_path = REPORTS / "ml" / "state_cluster_assignments.csv"
    evaluation_path = REPORTS / "ml" / "cluster_evaluation.csv"
    profiles_path = REPORTS / "ml" / "cluster_profiles.csv"
    if not assignments_path.exists():
        st.info("No validated cluster output is available.")
        return
    assignments = pd.read_csv(assignments_path)
    evaluation = pd.read_csv(evaluation_path)
    best = evaluation.sort_values("silhouette", ascending=False).iloc[0]
    c1, c2, c3 = st.columns(3)
    c1.metric("Complete state profiles", int(assignments["state"].nunique()))
    c2.metric("Best tested silhouette", f"{best['silhouette']:.3f}")
    c3.metric("Best configuration", f"{best['method']} • k={int(best['k'])}")
    assignments["cluster_label"] = assignments["cluster"].astype(str)
    fig = px.scatter(assignments, x="PC1", y="PC2", color="cluster_label", text="state",
                     title="State capability clusters projected onto first two principal components",
                     labels={"cluster_label": "Cluster (arbitrary ID)"}, hover_data=["state", "cluster_method"])
    fig.update_traces(textposition="top center")
    st.plotly_chart(fig, use_container_width=True)
    if profiles_path.exists():
        profiles = pd.read_csv(profiles_path)
        st.dataframe(profiles, use_container_width=True, hide_index=True)
    st.caption("Silhouette is a separation metric, not accuracy. Small clusters, data vintage, and absent district features limit interpretation.")


def sources_methodology() -> None:
    section_title("Data sources and methodology", "Source periods and analytical restrictions used by this dashboard.")
    matrix = load_matrix()
    if not matrix.empty:
        search = st.text_input("Filter source inventory", placeholder="e.g. HMIS, 2018, hospital")
        view = matrix.copy()
        if search:
            matches = view.astype(str).apply(lambda col: col.str.contains(search, case=False, regex=False))
            view = view.loc[matches.any(axis=1)]
        columns = [c for c in ["Original filename", "Source", "Year/reporting period", "Geography", "Data granularity", "Potential analytical use", "Data quality issues"] if c in view.columns]
        st.dataframe(view[columns], use_container_width=True, hide_index=True)
    st.markdown(
        """
        **Definitions and limits**

        - RHS infrastructure/workforce values are mostly state-level reports from 2017–2018; hospital beds are from 1 January 2013.
        - HMIS is historical FY 2019–20 provisional April–September with FY 2018–19 comparison labels.
        - Absolute HMIS counts are not population-adjusted and state aggregates may not equal sums of reported districts.
        - Rural population coverage uses Census 2011, at state level only. Radial distance is not travel time.
        - District-level infrastructure, aligned district populations, and validated facility coordinates are unavailable.
        - No district gap index or future prediction is shown.
        - The national directory has extensive 0/default and unknown facility category coding; it is excluded from government facility totals.
        - Two PDFs could not be extracted in this environment and are not used for dashboard figures.
        """
    )


def main() -> None:
    st.sidebar.title("HealthAccess")
    st.sidebar.caption("Tamil Nadu • source-vintage aware")
    pages = [
        "Overview", "District analysis", "Infrastructure", "Workforce",
        "Accessibility", "Service utilization", "Machine learning", "Sources & methodology",
    ]
    page = st.sidebar.radio("Sections", pages, label_visibility="collapsed")
    st.sidebar.divider()
    st.sidebar.caption("Historical snapshots • no current-condition claims")
    hmis = read_hmis_sources()
    try:
        if page == "Overview":
            overview()
        elif page == "District analysis":
            district_analysis(hmis)
        elif page == "Infrastructure":
            infrastructure()
        elif page == "Workforce":
            workforce()
        elif page == "Accessibility":
            accessibility()
        elif page == "Service utilization":
            utilization(hmis)
        elif page == "Machine learning":
            ml_insights()
        else:
            sources_methodology()
    except Exception as exc:
        st.error("This section could not load the selected processed data.")
        st.exception(exc)


if __name__ == "__main__":
    main()
