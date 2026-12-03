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
    page_icon="\u2764\ufe0f",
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


px.defaults.template = "plotly_dark"
px.defaults.color_discrete_sequence = ["#23d6c5", "#39a8ff", "#b28cff", "#ffc46b", "#ff7893"]

st.markdown(
    """
    <style>
    :root { color-scheme: dark; }
    .stApp { background: radial-gradient(ellipse at 75% -15%, #123954 0%, #091b2b 38%, #06121e 78%); color: #e8f2fa; }
    [data-testid="stHeader"] { background: rgba(5,17,29,.9); }
    .block-container { padding-top: .8rem; padding-bottom: 2.5rem; max-width: 1600px; }
    [data-testid="stSidebar"] { background: linear-gradient(180deg,#0c1d2d 0%,#081523 100%); border-right: 1px solid #17354a; }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: #a9bfd0; }
    [data-testid="stSidebar"] [role="radiogroup"] label { border-radius: 10px; padding: .36rem .55rem; transition: background .2s ease, color .2s ease; }
    [data-testid="stSidebar"] [role="radiogroup"] label:hover { background: #123347; color: #fff; }
    [data-testid="stMetric"] { background: linear-gradient(145deg,rgba(17,53,73,.92),rgba(10,31,47,.96)); border: 1px solid #1b6171; padding: 1rem; border-radius: 14px; box-shadow: 0 8px 26px rgba(0,0,0,.16); }
    [data-testid="stMetricLabel"] { color: #afc7d8; }
    [data-testid="stMetricValue"] { color: #f4fbff; }
    [data-testid="stPlotlyChart"] { background: rgba(10,29,45,.74); border: 1px solid #1c435a; border-radius: 14px; padding: .25rem; }
    [data-testid="stDataFrame"] { border: 1px solid #1c435a; border-radius: 12px; overflow: hidden; }
    h1, h2, h3 { color: #edf7ff !important; letter-spacing: -.025em; }
    [data-testid="stCaptionContainer"] { color: #9db4c6; }
    .brandbar { display:flex; align-items:center; justify-content:space-between; gap:1rem; padding:.8rem 1.15rem; margin:0 0 1.15rem; border:1px solid #1c5668; border-radius:16px; background:linear-gradient(105deg,rgba(8,30,48,.97),rgba(11,54,72,.92)); box-shadow:0 10px 32px rgba(0,0,0,.22); }
    .brand-lockup { display:flex; align-items:center; gap:.8rem; min-width:0; }
    .brand-heart { position:relative; display:inline-flex; width:2.65rem; height:2.65rem; flex:0 0 2.65rem; align-items:center; justify-content:center; font-size:2.3rem; line-height:1; filter:drop-shadow(0 0 8px rgba(255,64,91,.35)); }
    .brand-heart b { position:absolute; left:50%; top:48%; transform:translate(-50%,-50%); color:white; font:bold 1rem/1 Arial,sans-serif; text-shadow:0 1px 2px #ad1831; }
    .brand-title { display:flex; align-items:baseline; gap:.48rem; flex-wrap:wrap; font-size:clamp(1.3rem,2.6vw,2rem); font-weight:800; letter-spacing:-.04em; color:#f6fbff; }
    .brand-access { display:inline-flex; color:#23d6c5; }
    .brand-access span { display:inline-block; opacity:0; transform:translateY(8px); animation:accessReveal 3.9s ease-in-out infinite; animation-delay:calc(var(--i) * .13s); }
    @keyframes accessReveal { 0% { opacity:0; transform:translateY(8px); } 8%,20%,100% { opacity:1; transform:translateY(0); } }
    .brand-analytics { color:#32d2a3; }
    .brand-subtitle { margin-top:.1rem; color:#a9c1d1; font-size:.83rem; }
    .brand-location { flex:0 0 auto; color:#d9f8f1; background:#123d4b; border:1px solid #236476; border-radius:999px; padding:.48rem .78rem; font-size:.82rem; }
    .hero { background:linear-gradient(115deg,rgba(11,47,67,.96),rgba(12,74,79,.82)); color:white; padding:1.35rem 1.55rem; border:1px solid #247a7c; border-radius:16px; margin-bottom:1rem; box-shadow:0 12px 30px rgba(0,0,0,.18); }
    .hero h1 { margin:0; font-size:2rem; color:white; }
    .hero p { margin:.45rem 0 0 0; color:#d0e8ed; }
    .note { background:#302b1c; color:#fff0c8; border:1px solid #8b7134; border-left:4px solid #e3b64f; padding:.8rem 1rem; border-radius:10px; }
    .developer-credit { position:fixed; bottom:1.1rem; left:1rem; width:calc(var(--sidebar-width, 21rem) - 2rem); padding:.85rem 1rem; border:1px solid #1d4d60; border-radius:12px; background:rgba(8,26,40,.96); color:#98afbf; font-size:.8rem; z-index:999; box-shadow:0 8px 22px rgba(0,0,0,.24); }
    .developer-credit strong { color:#30e1b0; letter-spacing:.12em; text-shadow:0 0 12px rgba(48,225,176,.34); }
    /* GitHub Dark inspired surfaces and navigation */
    .stApp { background:#0d1117; color:#e6edf3; }
    [data-testid="stHeader"] { background:rgba(13,17,23,.96); }
    [data-testid="stSidebar"] { background:#010409; border-right:1px solid #30363d; }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color:#8b949e; }
    [data-testid="stSidebar"] [role="radiogroup"] { gap:.3rem; }
    [data-testid="stSidebar"] [role="radiogroup"] label { min-height:2.45rem; border:1px solid transparent; border-radius:7px; padding:.42rem .7rem; margin:.12rem 0; color:#c9d1d9; }
    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) { background:rgba(31,111,235,.14); border-color:#1f6feb; color:#f0f6fc; box-shadow:inset 3px 0 #2f81f7; }
    [data-testid="stSidebar"] [role="radiogroup"] label:hover { background:#161b22; border-color:#30363d; color:#f0f6fc; }
    [data-testid="stMetric"] { background:#161b22; border:1px solid #30363d; box-shadow:none; }
    [data-testid="stMetricLabel"], [data-testid="stCaptionContainer"] { color:#8b949e; }
    [data-testid="stMetricValue"] { color:#e6edf3; }
    [data-testid="stPlotlyChart"], [data-testid="stDataFrame"] { background:#0d1117; border-color:#30363d; }
    .brandbar { background:#010409; border-color:#30363d; box-shadow:0 8px 24px rgba(1,4,9,.45); }
    .brand-title { color:#e6edf3; }
    .brand-access { color:#3fb950; }
    .brand-analytics { color:#79c0ff; }
    .brand-subtitle { color:#8b949e; }
    .brand-location { background:#161b22; border-color:#30363d; color:#c9d1d9; }
    .hero { background:linear-gradient(120deg,#161b22,#111820); border:1px solid #30363d; box-shadow:none; }
    .hero p { color:#8b949e; }
    .note { background:#161b22; color:#c9d1d9; border:1px solid #30363d; border-left:4px solid #d29922; }
    .sidebar-brand { display:flex; align-items:center; gap:.7rem; padding:.8rem .75rem; margin:.4rem 0 1rem; border:1px solid #30363d; border-radius:10px; background:#0d1117; }
    .sidebar-brand .mark { font-size:1.8rem; line-height:1; }
    .sidebar-brand strong { color:#e6edf3; font-size:1rem; }
    .sidebar-brand small { display:block; color:#8b949e; margin-top:.12rem; }
    .nav-eyebrow { color:#6e7681; font-size:.68rem; font-weight:700; letter-spacing:.11em; padding:.55rem .75rem .25rem; }
    .developer-credit { left:1rem; width:calc(var(--sidebar-width, 21rem) - 2rem); border-color:#30363d; background:#0d1117; color:#8b949e; box-shadow:none; }
    .developer-credit strong { color:#3fb950; text-shadow:none; }
    .visual-card { border:1px solid #30363d; border-radius:12px; background:#0d1117; padding:.7rem .7rem .2rem; }
    .visual-card-title { color:#e6edf3; font-weight:650; font-size:1rem; padding:.3rem .35rem .1rem; }
    .visual-card-caption { color:#8b949e; font-size:.78rem; padding:.1rem .35rem .4rem; }
    @media (max-width:700px) { .brandbar { align-items:flex-start; padding:.7rem; } .brand-location { display:none; } .brand-heart { width:2.1rem;height:2.1rem;flex-basis:2.1rem;font-size:1.9rem; } }
    @media (prefers-reduced-motion:reduce) { .brand-access span { animation:none; opacity:1; transform:none; } * { scroll-behavior:auto !important; } }
    </style>
    """,
    unsafe_allow_html=True,
)


def brand_header() -> None:
    access = "".join(f'<span style="--i:{i}">{letter}</span>' for i, letter in enumerate("ACCESS"))
    st.markdown(
        f'<div class="brandbar"><div class="brand-lockup"><span class="brand-heart" aria-label="red heart with a plus sign">❤️<b>+</b></span>'
        f'<div><div class="brand-title"><span>HEALTH</span><span class="brand-access">{access}</span><span class="brand-analytics">ANALYTICS</span></div>'
        '<div class="brand-subtitle">Government Healthcare Infrastructure &amp; Service Gap Analysis</div></div></div>'
        '<div class="brand-location">⌖ &nbsp;Tamil Nadu, India</div></div>',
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


@st.cache_data(show_spinner=False)
def load_district_reference_points() -> pd.DataFrame:
    path = ROOT / "data" / "processed" / "geography" / "tamil_nadu_district_reference_points.csv"
    return pd.read_csv(path) if path.exists() else pd.DataFrame()


def district_indicator_points(hmis: pd.DataFrame, indicator: str) -> pd.DataFrame:
    if hmis.empty:
        return pd.DataFrame()
    source = hmis.loc[
        hmis["geography_level"].eq("district")
        & hmis["reporting_period_raw"].eq("2019-20")
        & hmis["source_file"].eq("Other_long_clean.csv")
        & hmis["indicator"].eq(indicator)
    ].copy()
    if source.empty:
        return pd.DataFrame()
    aliases = {
        "Kanchipuram": "Kancheepuram", "Kanniyakumari": "Kanniyakumari",
        "Nagapattinam": "Nagappattinam", "Tiruvallur": "Thiruvallur",
        "Tirupur": "Tiruppur", "Tiruvarur": "Thiruvarur",
        "Thoothukudi": "Thoothukkudi", "Virudhunagar": "Virudunagar",
    }
    source["map_name"] = source["geography_standardized"].replace(aliases)
    source["reported_count"] = numeric(source["value_numeric"])
    points = load_district_reference_points()
    if points.empty:
        return pd.DataFrame()
    merged = source.merge(points, left_on="map_name", right_on="district_reference_name", how="inner", validate="one_to_one")
    return merged.dropna(subset=["reported_count"])


def district_map_figure(points: pd.DataFrame, indicator: str):
    fig = px.scatter_geo(
        points,
        lat="latitude",
        lon="longitude",
        size="reported_count",
        color="reported_count",
        size_max=22,
        color_continuous_scale=["#1f6feb", "#3fb950", "#a5d6ff"],
        hover_name="geography_standardized",
        hover_data={"reported_count": ":,.0f", "latitude": False, "longitude": False, "district_reference_name": False},
        labels={"reported_count": "Reported count"},
        title=f"{indicator} ? FY 2019?20",
    )
    fig.update_traces(marker_line_color="#e6edf3", marker_line_width=0.8, opacity=0.9)
    fig.update_geos(
        scope="asia", fitbounds="locations", visible=False,
        showland=True, landcolor="#161b22", showocean=True, oceancolor="#0d1117",
        showcountries=True, countrycolor="#30363d", showcoastlines=True, coastlinecolor="#484f58",
        bgcolor="#0d1117", projection_type="mercator",
    )
    fig.update_layout(
        template="plotly_dark", height=500, margin=dict(l=0, r=0, t=52, b=0),
        paper_bgcolor="#0d1117", plot_bgcolor="#0d1117",
        coloraxis_colorbar=dict(title="Reported<br>count", tickformat=",.0f", bgcolor="#161b22", outlinecolor="#30363d"),
        font=dict(color="#e6edf3"),
    )
    return fig


def overview(hmis: pd.DataFrame) -> None:
    st.markdown(
        '<div class="hero"><h1>Healthcare access, at a glance</h1><p>Tamil Nadu public health infrastructure and reported service activity, with every chart labeled by its source period.</p></div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="note"><b>Historical snapshots:</b> this dashboard is not a live service monitor. District HMIS values are reported counts, not population-adjusted rates.</div>', unsafe_allow_html=True)
    facility = get_tn_facility_metrics()
    beds = load_csv("govthospitalbeds2013jan_clean.csv")
    row = beds.loc[beds["state_or_division_standardized"].eq("Tamil Nadu")] if not beds.empty else pd.DataFrame()
    bed_count = row.iloc[0]["Number of beds in Total Hospitals (Govt.)"] if not row.empty else None
    hosp_count = row.iloc[0]["Number of Total Hospitals (Govt.)"] if not row.empty else None
    selected = facility.loc[facility["year"].eq(2018)].set_index("facility")["count"] if not facility.empty else pd.Series(dtype=float)
    prior = facility.loc[facility["year"].eq(2017)].set_index("facility")["count"] if not facility.empty else pd.Series(dtype=float)
    metrics = st.columns(4)
    for col, label, key in zip(metrics[:3], ["Sub Centres", "Primary Health Centres", "Community Health Centres"], ["Sub Centres", "PHCs", "CHCs"]):
        current = pd.to_numeric(selected.get(key), errors="coerce")
        previous = pd.to_numeric(prior.get(key), errors="coerce")
        change = f"{int(current - previous):+,} vs Mar 2017" if pd.notna(current) and pd.notna(previous) else None
        col.metric(label, intfmt(current), delta=change, help="Tamil Nadu state total reported in March 2018; change compares the same source table's March 2017 value.")
    metrics[3].metric("Government hospital beds", intfmt(bed_count), delta="Jan 2013 snapshot", delta_color="off", help=f"Separate historical source; lists {intfmt(hosp_count)} government hospitals. Not combined with 2018 SC/PHC/CHC counts.")

    section_title("District service activity", "Choose an indicator to explore the 32 historical district labels reported in the HMIS extract.")
    map_source = hmis.loc[
        hmis["geography_level"].eq("district")
        & hmis["reporting_period_raw"].eq("2019-20")
        & hmis["source_file"].eq("Other_long_clean.csv")
    ] if not hmis.empty else pd.DataFrame()
    indicators = sorted(map_source["indicator"].dropna().unique().tolist()) if not map_source.empty else []
    default_indicator = "OPD (Allopathic)"
    indicator = st.selectbox(
        "Map indicator", indicators,
        index=indicators.index(default_indicator) if default_indicator in indicators else 0,
        key="overview_map_indicator",
        help="Counts are from the source report and are not adjusted for population or reporting completeness.",
    ) if indicators else None
    if indicator:
        points = district_indicator_points(hmis, indicator)
        map_col, rank_col = st.columns([1.2, .8], gap="large")
        with map_col:
            st.markdown('<div class="visual-card"><div class="visual-card-title">District reference-point map</div><div class="visual-card-caption">Marker size and color show the selected reported count ? not facility locations</div></div>', unsafe_allow_html=True)
            if not points.empty:
                st.plotly_chart(district_map_figure(points, indicator), width="stretch", config={"displayModeBar": False})
            else:
                st.info("No matching district counts and map reference points are available for this indicator.")
        with rank_col:
            st.markdown('<div class="visual-card"><div class="visual-card-title">Largest reported counts</div><div class="visual-card-caption">Top 10 of the historical district values</div></div>', unsafe_allow_html=True)
            if not points.empty:
                top = points.nlargest(10, "reported_count").sort_values("reported_count")
                fig = px.bar(top, x="reported_count", y="geography_standardized", orientation="h", text_auto=".2s",
                             labels={"reported_count": "Reported count", "geography_standardized": "District"})
                fig.update_traces(marker_color="#3fb950", textposition="outside", cliponaxis=False)
                fig.update_layout(height=500, margin=dict(l=4, r=28, t=24, b=8), showlegend=False, yaxis_title=None, xaxis_title="Reported count")
                st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    st.caption("Map uses district reference coordinates from Open Admin Data (CC BY 4.0). Points are approximate district reference locations, not district boundaries, healthcare facilities, coverage areas or travel routes. HMIS period: provisional FY 2019?20, April?September per source header.")

    section_title("Infrastructure snapshot", "State totals from separate source vintages; no cross-period totals are combined.")
    left, right = st.columns(2, gap="large")
    with left:
        if not facility.empty:
            fig = px.bar(facility, x="facility", y="count", color="year", barmode="group", text_auto=",.0f",
                         title="Tamil Nadu rural facilities ? March 2017 and 2018",
                         labels={"facility": "Facility type", "count": "Reported facilities", "year": "Reference year"})
            fig.update_layout(height=370, margin=dict(l=8, r=8, t=56, b=8), legend_title_text="")
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    with right:
        feature_path = REPORTS / "gap_analysis" / "state_facility_gap_measures.csv"
        if feature_path.exists():
            capability = pd.read_csv(feature_path)
            capability = capability.loc[capability["geography"].eq("Tamil Nadu") & capability["indicator"].str.startswith(("PHC", "CHC"))].copy()
            capability["availability"] = pd.to_numeric(capability["calculated_availability_pct"], errors="coerce")
            capability = capability.dropna(subset=["availability"]).sort_values("availability")
            if not capability.empty:
                fig = px.bar(capability, x="availability", y="indicator", orientation="h", text_auto=".1f",
                             title="Reported PHC and CHC capabilities ? RHS 2018 family",
                             labels={"availability": "Available facilities (%)", "indicator": "Reported capability"})
                fig.update_traces(marker_color="#79c0ff", textposition="outside", cliponaxis=False)
                fig.update_layout(height=370, margin=dict(l=8, r=36, t=56, b=8), xaxis_range=[0, 112])
                st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

    with st.expander("Data periods and interpretation", expanded=False):
        st.markdown("""
        - Infrastructure and workforce measures are mostly state-level RHS tables from 2017?2018.
        - Government hospital beds are a separate January 2013 snapshot.
        - District service activity is provisional FY 2019?20 HMIS, April?September per the report header.
        - The district map places source counts at approximate district reference locations. It does not show district boundaries or healthcare sites.
        - HMIS counts are not population-adjusted. The dashboard does not rank healthcare need or service quality.
        """)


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
        st.plotly_chart(fig, width="stretch")
    with st.expander("Source values and reporting status"):
        st.dataframe(selected[["indicator", "reporting_period_raw", "value_raw", "value_parse_status", "source_file"]], width="stretch", hide_index=True)
    st.caption("The state aggregate and district sum may not reconcile. Do not infer district service adequacy from absolute counts.")


def infrastructure() -> None:
    section_title("Healthcare infrastructure", "State-level facility and capability measures. District infrastructure fields are unavailable.")
    facilities = get_tn_facility_metrics()
    if not facilities.empty:
        fig = px.bar(facilities, x="facility", y="count", color="year", barmode="group",
                     title="SC / PHC / CHC counts, Tamil Nadu",
                     labels={"facility": "Facility type", "count": "Reported count", "year": "Reference year"})
        st.plotly_chart(fig, width="stretch")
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
        st.plotly_chart(fig, width="stretch")
        st.dataframe(tn[["indicator", "denominator", "available_count", "calculated_availability_pct", "calculated_gap_count", "source_file"]], width="stretch", hide_index=True)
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
        st.plotly_chart(fig, width="stretch")
        pivot = data.pivot(index="role", columns="year", values="value").reset_index()
        pivot.columns = [str(column) for column in pivot.columns]
        st.dataframe(pivot, width="stretch", hide_index=True)
    shortages_path = REPORTS / "gap_analysis" / "state_workforce_shortage_measures.csv"
    if shortages_path.exists():
        shortage = pd.read_csv(shortages_path, dtype="string", keep_default_na=False)
        shortage = shortage.loc[shortage["state"].eq(state)].copy()
        if not shortage.empty:
            st.markdown("**March 2018 vacancy measures where all required inputs are present**")
            shortage["vacancy_rate_pct_of_sanctioned"] = numeric(shortage["vacancy_rate_pct_of_sanctioned"])
            st.dataframe(shortage[["role_and_scope", "required", "sanctioned", "in_position", "vacant_reported", "vacancy_rate_pct_of_sanctioned", "shortfall_reported", "shortfall_rate_pct_of_required"]], width="stretch", hide_index=True)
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
    st.plotly_chart(fig, width="stretch")
    if not area.empty:
        arow = area.loc[area["state_standardized"].eq(state)]
        if not arow.empty:
            arow = arow.iloc[0]
            radial = []
            for label, suffix in [("Sub Centre", "Sub Centre"), ("PHC", "PHC"), ("CHC", "CHC")]:
                col = f"Average Radial Distance (Kms) covered by a - {suffix}"
                radial.append({"facility": label, "radial_distance_km": pd.to_numeric(arow[col], errors="coerce")})
            st.dataframe(pd.DataFrame(radial), width="stretch", hide_index=True)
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
    st.plotly_chart(fig, width="stretch")
    present = int(source["value"].notna().sum())
    st.caption(f"{present} district values present. Source file(s): {', '.join(sorted(source['source_file'].unique()))}. Counts are not population-adjusted.")
    with st.expander("Indicator data"):
        st.dataframe(source[["geography_raw", "indicator", "reporting_period_raw", "value_raw", "value_parse_status", "source_file"]], width="stretch", hide_index=True)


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
    st.plotly_chart(fig, width="stretch")
    if profiles_path.exists():
        profiles = pd.read_csv(profiles_path)
        st.dataframe(profiles, width="stretch", hide_index=True)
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
        st.dataframe(view[columns], width="stretch", hide_index=True)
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
    brand_header()
    st.sidebar.markdown('<div class="sidebar-brand"><span class="mark">❤️</span><div><strong>HealthAccess</strong><small>Analytics · Tamil Nadu</small></div></div>', unsafe_allow_html=True)
    st.sidebar.markdown('<div class="nav-eyebrow">PROJECT NAVIGATION</div>', unsafe_allow_html=True)
    pages = [
        "Overview", "District analysis", "Infrastructure", "Workforce",
        "Accessibility", "Service utilization", "Machine learning", "Sources & methodology",
    ]
    icons = {
        "Overview": "⌂", "District analysis": "▦", "Infrastructure": "✚",
        "Workforce": "♧", "Accessibility": "⌖", "Service utilization": "⌁",
        "Machine learning": "◇", "Sources & methodology": "≡",
    }
    page = st.sidebar.radio("Sections", pages, format_func=lambda value: f"{icons[value]}   {value}", label_visibility="collapsed")
    st.sidebar.divider()
    st.sidebar.markdown('<div class="developer-credit">DEVELOPED BY<br><strong>PRABHATH</strong></div>', unsafe_allow_html=True)
    st.sidebar.caption("Historical snapshots • no current-condition claims")
    hmis = read_hmis_sources()
    try:
        if page == "Overview":
            overview(hmis)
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
