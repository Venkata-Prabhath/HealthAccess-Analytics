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

# \u2500\u2500 Global theme (single light "porcelain & spruce" palette) \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500
px.defaults.template = "plotly_white"
px.defaults.color_discrete_sequence = ["#0f7b5e", "#d48806", "#1a6db5", "#7a3faa", "#c0392b"]

st.markdown(
    """
    <style>
    /* === Root tokens === */
    :root {
      --bg:#fbfdfc; --bg-soft:#f4f8f6; --panel:#ffffff; --panel-soft:#edf3f0;
      --border:#d5e1dc; --border-strong:#b8c9c2; --text:#1b2a25; --muted:#5a766d; --subtle:#8fa99e;
      --accent:#d48806; --accent-soft:#fff4e1; --green:#0f7b5e; --green-soft:#e6f4ed;
      --blue:#1a6db5; --blue-soft:#e8f1fa; --red:#c0392b; --red-soft:#fdeaea;
      --shadow:0 2px 8px rgba(27,42,37,.06), 0 8px 24px rgba(27,42,37,.05);
      --shadow-strong:0 4px 16px rgba(27,42,37,.08), 0 16px 40px rgba(27,42,37,.07);
      --radius:14px; --radius-sm:10px;
    }
    /* === Base === */
    .stApp { background:var(--bg) !important; color:var(--text) !important; }
    [data-testid="stHeader"] { background:rgba(251,253,252,.92) !important; backdrop-filter:saturate(1.5) blur(8px); }
    .block-container { padding-top:1.1rem; padding-bottom:2.8rem; max-width:1480px; }
    [data-testid="stSidebar"] { background:linear-gradient(180deg,var(--panel) 0%,var(--bg-soft) 100%) !important; border-right:1px solid var(--border) !important; }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color:var(--muted) !important; }
    [data-testid="stSidebar"] [role="radiogroup"] { gap:.25rem; }
    [data-testid="stSidebar"] [role="radiogroup"] label { min-height:2.5rem; border:1px solid transparent; border-radius:11px; padding:.45rem .85rem; margin:.08rem 0; color:var(--muted) !important; font-weight:500; transition:background .16s ease, color .16s ease, border-color .16s ease, box-shadow .16s ease; }
    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) { background:var(--green-soft) !important; border-color:var(--green) !important; color:var(--text) !important; box-shadow:inset 3px 0 var(--green) !important; }
    [data-testid="stSidebar"] [role="radiogroup"] label:hover { background:var(--panel-soft) !important; border-color:var(--border-strong) !important; color:var(--text) !important; }
    [data-testid="stMetric"] { background:var(--panel) !important; border:1px solid var(--border) !important; border-radius:var(--radius) !important; box-shadow:var(--shadow) !important; padding:1.05rem 1.15rem !important; }
    [data-testid="stMetricLabel"] { color:var(--muted) !important; font-weight:500; font-size:.85rem !important; }
    [data-testid="stMetricValue"] { color:var(--text) !important; font-weight:700; font-size:2rem !important; line-height:1.15; }
    [data-testid="stMetricDelta"] { color:var(--green) !important; font-weight:600; }
    [data-testid="stPlotlyChart"], [data-testid="stDataFrame"] { background:var(--panel) !important; border:1px solid var(--border) !important; border-radius:var(--radius) !important; box-shadow:var(--shadow) !important; }
    [data-testid="stCaptionContainer"], [data-testid="stWidgetLabel"] { color:var(--subtle) !important; }
    [data-baseweb="select"] > div, [data-baseweb="input"] > div, [data-baseweb="textarea"] > div { background:var(--panel) !important; border:1px solid var(--border) !important; border-radius:var(--radius-sm) !important; color:var(--text) !important; }
    [data-baseweb="popover"] [role="listbox"] { background:var(--panel) !important; border:1px solid var(--border) !important; }
    [data-baseweb="popover"] [role="option"]:hover { background:var(--green-soft) !important; }
    h1, h2, h3, h4 { color:var(--text) !important; font-weight:700; letter-spacing:-.02em; }
    h1 { font-size:clamp(1.8rem,3.2vw,2.4rem); }
    h2 { font-size:clamp(1.4rem,2.4vw,1.75rem); }
    h3 { font-size:clamp(1.15rem,2vw,1.35rem); }
    .stMarkdown p, .stMarkdown li { color:var(--muted); line-height:1.65; }
    .stMarkdown strong { color:var(--text); }
    .stExpander { border:1px solid var(--border) !important; border-radius:var(--radius) !important; background:var(--panel) !important; box-shadow:var(--shadow) !important; }
    .stExpander summary { color:var(--text) !important; font-weight:600; }
    .stButton > button { background:var(--green) !important; color:white !important; border:none !important; border-radius:var(--radius-sm) !important; padding:.55rem 1.2rem !important; font-weight:600; transition:background .15s ease, box-shadow .15s ease; }
    .stButton > button:hover { background:#0c634c !important; box-shadow:var(--shadow-strong) !important; }
    .stDownloadButton > button { background:var(--panel) !important; color:var(--text) !important; border:1px solid var(--border) !important; }
    .stDownloadButton > button:hover { border-color:var(--green) !important; color:var(--green) !important; }
    /* === Brand bar === */
    .brandbar { display:flex; align-items:center; justify-content:space-between; gap:1rem; padding:1.05rem 1.4rem; margin:0 0 1.25rem; border:1px solid var(--border); border-radius:var(--radius); background:linear-gradient(120deg,var(--panel) 0%,var(--bg-soft) 100%); box-shadow:var(--shadow); position:relative; overflow:hidden; }
    .brandbar::before { content:""; position:absolute; left:0; top:0; bottom:0; width:4px; background:linear-gradient(180deg,var(--green),var(--accent)); }
    .brand-lockup { display:flex; align-items:center; gap:.9rem; min-width:0; }
    .brand-heart { position:relative; display:inline-flex; width:2.9rem; height:2.9rem; flex:0 0 2.9rem; align-items:center; justify-content:center; font-size:2.4rem; line-height:1; filter:drop-shadow(0 2px 6px rgba(192,57,43,.25)); }
    .brand-heart b { position:absolute; left:50%; top:48%; transform:translate(-50%,-50%); color:white; font:bold 1rem/1 Arial,sans-serif; text-shadow:0 1px 2px #a02b1f; }
    .brand-title { display:flex; align-items:baseline; gap:.55rem; flex-wrap:wrap; font-size:clamp(1.4rem,2.8vw,2.15rem); font-weight:800; letter-spacing:-.03em; color:var(--text); }
    .brand-access { display:inline-flex; color:var(--green); position:relative; }
    .brand-access span { display:inline-block; opacity:0; transform:translateY(10px); animation:accessReveal 5.2s cubic-bezier(.16,.82,.3,1) infinite; animation-delay:calc(var(--i) * .15s); }
    @keyframes accessReveal { 0% { opacity:0; transform:translateY(10px); } 8%,45%,100% { opacity:1; transform:translateY(0); } }
    .brand-access::after { content:""; position:absolute; left:0; bottom:-6px; height:2.5px; width:100%; border-radius:2px; background:linear-gradient(90deg,transparent,var(--green),transparent); background-size:220% 100%; animation:accessSweep 5.2s ease-in-out infinite; }
    @keyframes accessSweep { 0%,5% { background-position:120% 0; } 30%,55% { background-position:-20% 0; } 100% { background-position:-20% 0; } }
    @media (prefers-reduced-motion:reduce) { .brand-access span, .brand-access::after { animation:none; opacity:1; transform:none; background-position:50% 0; } }
    .brand-analytics { color:var(--accent); }
    .brand-subtitle { margin-top:.1rem; color:var(--muted); font-size:.85rem; font-weight:400; }
    .brand-location { flex:0 0 auto; color:var(--text); background:var(--accent-soft); border:1px solid var(--border-strong); border-radius:999px; padding:.5rem .9rem; font-size:.8rem; font-weight:500; }
    /* === Section dossiers === */
    .dossier { display:flex; align-items:baseline; gap:.8rem; margin:1.6rem 0 .3rem; padding-bottom:.6rem; border-bottom:2px solid var(--border); }
    .dossier-no { color:var(--accent); font-weight:800; font-size:.9rem; letter-spacing:.08em; text-transform:uppercase; }
    .dossier-title { color:var(--text); font-weight:750; font-size:1.4rem; letter-spacing:-.015em; }
    /* === Visual cards === */
    .visual-card { border:1px solid var(--border); border-radius:var(--radius); background:var(--panel); padding:.9rem 1rem .35rem; box-shadow:var(--shadow); }
    .visual-card-title { color:var(--text); font-weight:700; font-size:1.02rem; padding:.2rem .25rem .1rem; }
    .visual-card-caption { color:var(--subtle); font-size:.8rem; padding:.05rem .25rem .45rem; line-height:1.4; }
    /* === Hero === */
    .hero { background:linear-gradient(125deg,var(--green-soft) 0%,var(--blue-soft) 100%); color:var(--text); padding:1.5rem 1.8rem; border:1px solid var(--border-strong); border-radius:var(--radius); margin-bottom:1.1rem; box-shadow:var(--shadow-strong); position:relative; overflow:hidden; }
    .hero::before { content:""; position:absolute; right:-60px; top:-60px; width:180px; height:180px; border-radius:50%; background:radial-gradient(circle,rgba(15,123,94,.12),transparent 70%); pointer-events:none; }
    .hero h1 { margin:0; font-size:2.1rem; color:var(--text) !important; }
    .hero p { margin:.55rem 0 0 0; color:var(--muted); font-size:1.02rem; max-width:72ch; }
    /* === Notes === */
    .note { background:var(--accent-soft); color:var(--text); border:1px solid var(--border-strong); border-left:4px solid var(--accent); padding:.9rem 1.1rem; border-radius:var(--radius-sm); }
    .note strong { color:var(--text); }
    /* === Sidebar brand + credit === */
    .sidebar-brand { display:flex; align-items:center; gap:.8rem; padding:.9rem .9rem; margin:.5rem 0 1.1rem; border:1px solid var(--border); border-radius:var(--radius-sm); background:var(--panel); box-shadow:var(--shadow); }
    .sidebar-brand .mark { font-size:2rem; line-height:1; }
    .sidebar-brand strong { color:var(--text); font-size:1.05rem; }
    .sidebar-brand small { display:block; color:var(--subtle); margin-top:.1rem; font-size:.75rem; }
    .nav-eyebrow { color:var(--subtle); font-size:.65rem; font-weight:700; letter-spacing:.14em; text-transform:uppercase; padding:.6rem .9rem .25rem; }
    .developer-credit { position:fixed; bottom:1.2rem; left:1.2rem; width:calc(var(--sidebar-width, 21rem) - 2.4rem); padding:.95rem 1.1rem; border:1px solid var(--border); border-radius:var(--radius-sm); background:var(--panel); color:var(--muted); font-size:.8rem; font-weight:500; z-index:999; box-shadow:var(--shadow-strong); }
    .developer-credit strong { color:var(--green); letter-spacing:.1em; }
    /* === Metric grid polish === */
    [data-testid="stHorizontalBlock"] > div[data-testid="stMetric"] { transition:transform .15s ease, box-shadow .15s ease; }
    [data-testid="stHorizontalBlock"] > div[data-testid="stMetric"]:hover { transform:translateY(-2px); box-shadow:var(--shadow-strong) !important; }
    /* === Scrollbar === */
    ::-webkit-scrollbar { width:8px; height:8px; }
    ::-webkit-scrollbar-track { background:transparent; }
    ::-webkit-scrollbar-thumb { background:var(--border-strong); border-radius:4px; }
    ::-webkit-scrollbar-thumb:hover { background:var(--muted); }
    @media (max-width:768px) { .brandbar { flex-wrap:wrap; padding:.9rem; } .brand-location { order:3; width:100%; margin-top:.6rem; } .dossier-title { font-size:1.2rem; } .hero { padding:1.2rem 1.3rem; } .hero h1 { font-size:1.65rem; } .developer-credit { left:.8rem; right:.8rem; width:auto; bottom:.8rem; } }
    @media (max-width:700px) { .brand-heart { width:2.3rem;height:2.3rem;flex-basis:2.3rem;font-size:1.95rem; } }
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


def section_title(title: str, subtitle: str = "", number: str = "") -> None:
    if number:
        st.markdown(
            f'<div class="dossier"><span class="dossier-no">{number}</span>'
            f'<span class="dossier-title">{title}</span></div>',
            unsafe_allow_html=True,
        )
    else:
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
    # Single light theme
    land = "#e8f3ef"
    ocean = "#fbfdfc"
    border = "#b8c9c2"
    fig = px.scatter_geo(
        points,
        lat="latitude",
        lon="longitude",
        size="reported_count",
        color="reported_count",
        size_max=22,
        color_continuous_scale=["#e8f1fa", "#7ecdb8", "#0f7b5e"],
        hover_name="geography_standardized",
        hover_data={"reported_count": ":,.0f", "latitude": False, "longitude": False, "district_reference_name": False},
        labels={"reported_count": "Reported count"},
        title=f"{indicator} — FY 2019–20",
    )
    fig.update_traces(marker_line_color="rgba(27,42,37,.18)", marker_line_width=0.8, opacity=0.92)
    fig.update_geos(
        scope="asia", fitbounds="locations", visible=False,
        showland=True, landcolor=land, showocean=True, oceancolor=ocean,
        showcountries=True, countrycolor=border, showcoastlines=True, coastlinecolor=border,
        bgcolor=ocean, projection_type="mercator",
    )
    fig.update_layout(
        template="plotly_white",  # Hardcoded light theme - no dark mode
        height=500,
        margin=dict(l=0, r=0, t=52, b=0),
        paper_bgcolor=ocean,
        plot_bgcolor=ocean,
        coloraxis_colorbar=dict(title="Reported<br>count", tickformat=",.0f", bgcolor=land, outlinecolor=border),
        font=dict(color="#1f2328"),
    )
    return fig


INDIA_HOVER_STATE_ALIASES = {
    "Jammu & Kashmir": "Jammu and Kashmir",
    "A& N Islands": "Andaman and Nicobar Islands",
    "D & N Haveli": "Dadra and Nagar Haveli",
    "Daman & Diu": "Daman and Diu",
}


@st.cache_data(show_spinner=False)
def india_state_analysis_data() -> pd.DataFrame:
    """One row per state/UT with every measure used on the India map hover card."""
    points_path = ROOT / "data" / "processed" / "geography" / "india_state_reference_points.csv"
    if not points_path.exists():
        return pd.DataFrame()
    base = pd.read_csv(points_path).rename(columns={"state_reference_name": "map_name"})

    staff = load_csv("Comparative_Statement_14_clean.csv")
    if not staff.empty:
        staff = staff.loc[~staff["state_standardized"].str.strip().str.casefold().str.startswith("all india", na=False)].copy()
        staff["map_name"] = staff["state_standardized"].replace(INDIA_HOVER_STATE_ALIASES)
        keep = staff[[
            "map_name", "state_standardized",
            "ANM at Sub Center & PHC - March, 2018",
            "Doctors at PHC - March, 2018",
            "Total Specialists at CHC - March, 2018",
        ]]
        base = base.merge(keep, on="map_name", how="left", validate="one_to_one")

    shortages_path = REPORTS / "gap_analysis" / "state_workforce_shortage_measures.csv"
    if shortages_path.exists():
        shortage = pd.read_csv(shortages_path)
        doctors = shortage.loc[shortage["role_and_scope"].eq("Doctors at PHCs"),
                               ["state", "in_position", "vacancy_rate_pct_of_sanctioned"]]
        doctors = doctors.rename(columns={
            "state": "state_standardized",
            "in_position": "doctors_in_position_reported",
            "vacancy_rate_pct_of_sanctioned": "doctor_vacancy_pct",
        })
        base = base.merge(doctors, on="state_standardized", how="left", validate="one_to_one")

    facility_path = REPORTS / "gap_analysis" / "state_facility_gap_measures.csv"
    if facility_path.exists():
        facility = pd.read_csv(facility_path)
        phc24 = facility.loc[facility["indicator"].eq("24x7 PHCs"),
                             ["geography", "calculated_availability_pct"]]
        phc24 = phc24.rename(columns={
            "geography": "state_standardized",
            "calculated_availability_pct": "phc_24x7_availability_pct",
        })
        base = base.merge(phc24, on="state_standardized", how="left", validate="one_to_one")

    coverage = load_csv("Health_Familiar_Statistics_2018_Table_43_clean.csv")
    if not coverage.empty:
        coverage = coverage.rename(columns={
            "state_standardized": "state_standardized",
            "Average Rural Population (Census 2011) covered by a - PHC": "rural_population_per_phc",
        })
        base = base.merge(coverage[["state_standardized", "rural_population_per_phc"]],
                          on="state_standardized", how="left", validate="one_to_one")

    radial = load_csv("Health_Familiar_Statistics_2018_Table_44_clean.csv")
    if not radial.empty:
        radial = radial.rename(columns={
            "state_standardized": "state_standardized",
            "Average Radial Distance (Kms) covered by a - PHC": "radial_distance_km_phc",
        })
        base = base.merge(radial[["state_standardized", "radial_distance_km_phc"]],
                          on="state_standardized", how="left", validate="one_to_one")
    return base


def india_map_color_value(data: pd.DataFrame, metric: str) -> pd.Series:
    return numeric(data[metric])


def india_state_map_figure(data: pd.DataFrame, metric: str):
    # Single light theme
    land = "#e8f3ef"
    ocean = "#fbfdfc"
    border = "#b8c9c2"
    missing_color = "#9db4b0"
    seq = ["#fff4e1", "#f9d78a", "#d48806"]
    colored = data.copy()
    colored["color_value"] = india_map_color_value(colored, metric)

    has_value = colored["color_value"].notna()
    reported = colored.loc[has_value]
    missing = colored.loc[~has_value]

    fig = px.scatter_geo(
        reported, lat="latitude", lon="longitude",
        color="color_value", size="color_value",
        size_max=26,
        color_continuous_scale=seq,
        hover_name="state_standardized",
        custom_data=["state_standardized", "ANM at Sub Center & PHC - March, 2018",
                     "Doctors at PHC - March, 2018", "Total Specialists at CHC - March, 2018",
                     "doctor_vacancy_pct", "phc_24x7_availability_pct",
                     "rural_population_per_phc", "radial_distance_km_phc", "color_value"],
        labels={"color_value": metric},
    )
    fig.update_traces(
        marker=dict(line=dict(width=1, color=land), opacity=0.92,
                    sizemode="area", sizeref=0),
        selector={"type": "scattergeo"},
        hovertemplate=(
            "<b>%{customdata[0]}</b><br>"
            "<span style='color:#d48806'>──────── analysts snapshot ────────</span><br>"
            "ANMs (SC &amp; PHC), Mar 2018: %{customdata[1]:,.0f}<br>"
            "Doctors at PHC, Mar 2018: %{customdata[2]:,.0f}<br>"
            "Specialists at CHC, Mar 2018: %{customdata[3]:,.0f}<br>"
            "Doctor vacancy rate: %{customdata[4]:.1f}%<br>"
            "24x7 PHCs available: %{customdata[5]:.1f}%<br>"
            "Rural population per PHC: %{customdata[6]:,.0f}<br>"
            "Avg radial distance (PHC): %{customdata[7]:.1f} km<extra></extra>"
        ),
    )
    if not missing.empty:
        import plotly.graph_objects as go
        fig.add_trace(go.Scattergeo(
            lat=missing["latitude"], lon=missing["longitude"], mode="markers",
            name="No value reported",
            customdata=missing[["state_standardized"]].to_numpy(),
            marker=dict(size=9, color=missing_color, line=dict(width=1, color=land)),
            hovertemplate="%{customdata[0]}<br>This measure is not reported in the source<extra></extra>",
        ))
    fig.update_geos(
        scope="asia", fitbounds="locations", visible=False,
        showland=True, landcolor=land, showocean=True, oceancolor=ocean,
        showcountries=True, countrycolor=border,
        showcoastlines=True, coastlinecolor=border,
        bgcolor=ocean, projection_type="mercator",
    )
    fig.update_layout(
        template="plotly_white",  # Hardcoded light theme - no dark mode
        clickmode="event+select",
        height=540,
        margin=dict(l=0, r=0, t=18, b=0),
        paper_bgcolor=ocean,
        plot_bgcolor=ocean,
        coloraxis_colorbar=dict(title=metric, tickformat=",.0f", bgcolor=land,
                                outlinecolor=border, thickness=12),
        font=dict(color="#1f2328"),
        legend=dict(orientation="h", yanchor="bottom", y=0.01, x=0.02),
    )
    return fig


def analysis_read(state_row: pd.Series, metric: str) -> str:
    """One-line plain-language read of where the selected state stands."""
    if state_row.empty:
        return "No data available for this state."
    doc_vac = pd.to_numeric(state_row.get("doctor_vacancy_pct"), errors="coerce")
    phc24 = pd.to_numeric(state_row.get("phc_24x7_availability_pct"), errors="coerce")
    parts = []
    if pd.notna(phc24):
        if phc24 >= 85:
            parts.append(f"{phc24:.0f}% of PHCs run 24x7 — strong round-the-clock coverage")
        elif phc24 >= 60:
            parts.append(f"{phc24:.0f}% of PHCs run 24x7 — moderate coverage, room to improve")
        else:
            parts.append(f"only {phc24:.0f}% of PHCs run 24x7 — a visible service gap")
    if pd.notna(doc_vac):
        if doc_vac <= 10:
            parts.append(f"doctor vacancy is contained at {doc_vac:.0f}%")
        elif doc_vac <= 30:
            parts.append(f"doctor vacancy sits at {doc_vac:.0f}% of sanctioned posts")
        else:
            parts.append(f"doctor vacancy is high at {doc_vac:.0f}% of sanctioned posts")
    if not parts:
        return "Source tables do not report enough measures for this state to generate a read."
    return ". ".join(parts).rstrip(".") + "."


INDIA_MAP_METRICS = [
    ("Doctors at PHC - March, 2018", "Doctors at PHC (Mar 2018)"),
    ("ANM at Sub Center & PHC - March, 2018", "ANMs at SC & PHC (Mar 2018)"),
    ("Total Specialists at CHC - March, 2018", "Specialists at CHC (Mar 2018)"),
    ("doctor_vacancy_pct", "Doctor vacancy rate (%)"),
    ("phc_24x7_availability_pct", "24x7 PHC availability (%)"),
    ("rural_population_per_phc", "Rural population per PHC"),
]


def india_map() -> None:
    section_title(
        "India healthcare access map",
        "Hover any state for its analyst snapshot; the map colors and sizes each state by the chosen measure.",
        number="02",
    )
    data = india_state_analysis_data()
    if data.empty:
        st.warning("India state reference data is unavailable.")
        return
    labels = [label for _col, label in INDIA_MAP_METRICS]
    default_label = "Doctors at PHC (Mar 2018)"
    chosen_label = st.selectbox(
        "Color the map by", labels,
        index=labels.index(default_label) if default_label in labels else 0,
        key="india_map_metric",
    )
    metric = next(col for col, label in INDIA_MAP_METRICS if label == chosen_label)

    # Map and analysis in a single column for better readability
    with st.container():
        st.markdown(
            '<div class="visual-card"><div class="visual-card-title">State snapshot map</div>'
            '<div class="visual-card-caption">Hover a state for staff in position, vacancies, facility availability and rural coverage — gray means the source does not report that measure</div></div>',
            unsafe_allow_html=True,
        )
        st.plotly_chart(india_state_map_figure(data, metric), width="stretch", theme=None,
                        config={"displayModeBar": False})

        st.markdown(
            '<div class="visual-card"><div class="visual-card-title">Leading states on this measure</div>'
            '<div class="visual-card-caption">Top 10 states by the selected reported value</div></div>',
            unsafe_allow_html=True,
        )
        ranked = data.copy()
        ranked["value"] = india_map_color_value(ranked, metric)
        top = ranked.dropna(subset=["value"]).nlargest(10, "value").sort_values("value")
        if not top.empty:
            fig = px.bar(top, x="value", y="state_standardized", orientation="h", text_auto=".2s",
                         labels={"value": chosen_label, "state_standardized": ""})
            fig.update_traces(marker_color="#d48806",
                              textposition="outside", cliponaxis=False)
            fig.update_layout(height=470, margin=dict(l=100, r=30, t=18, b=8), showlegend=False)
            st.plotly_chart(fig, width="stretch", theme=None, config={"displayModeBar": False})
        else:
            st.info("No numeric values reported for this measure.")

    states = sorted(data["state_standardized"].dropna().unique().tolist())
    current = "Tamil Nadu" if "Tamil Nadu" in states else states[0]
    state = st.selectbox("State / UT detail", states,
                         index=states.index(current), key="india_map_state_detail")
    row = data.loc[data["state_standardized"].eq(state)]
    if not row.empty:
        row = row.iloc[0]
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Doctors at PHC", intfmt(row.get("Doctors at PHC - March, 2018")),
                  help="March 2018 reported staff in position (absolute count).")
        m2.metric("ANMs at SC & PHC", intfmt(row.get("ANM at Sub Center & PHC - March, 2018")),
                  help="March 2018 reported staff in position (absolute count).")
        m3.metric("Doctor vacancy", fmt_pct(row.get("doctor_vacancy_pct")),
                  help="Vacant posts as % of sanctioned posts, Doctors at PHCs.")
        m4.metric("24x7 PHCs", fmt_pct(row.get("phc_24x7_availability_pct")),
                  help="PHCs reported functioning 24x7, as % of the source denominator.")
        st.markdown(f"**Analyst read — {state}:** {analysis_read(row, metric)}")

    # Add a clear section break and caption
    st.markdown("---")
    st.caption(
        "All values are historical reported counts from the March 2018 RHS family, not population-adjusted rates. "
        "Map points are state reference locations (Open Admin Data, CC BY 4.0), not facility sites or boundaries. "
        "Gray markers mean the source table does not report that measure for the state."
    )


def fmt_pct(value: object) -> str:
    number = pd.to_numeric(value, errors="coerce")
    return "Unavailable" if pd.isna(number) else f"{number:.1f}%"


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
                st.plotly_chart(district_map_figure(points, indicator), width="stretch", theme=None, config={"displayModeBar": False})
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
                st.plotly_chart(fig, width="stretch", theme=None, config={"displayModeBar": False})
    st.caption("Map uses district reference coordinates from Open Admin Data (CC BY 4.0). Points are approximate district reference locations, not district boundaries, healthcare facilities, coverage areas or travel routes. HMIS period: provisional FY 2019?20, April?September per source header.")

    section_title("Infrastructure snapshot", "State totals from separate source vintages; no cross-period totals are combined.")
    left, right = st.columns(2, gap="large")
    with left:
        if not facility.empty:
            fig = px.bar(facility, x="facility", y="count", color="year", barmode="group", text_auto=",.0f",
                         title="Tamil Nadu rural facilities ? March 2017 and 2018",
                         labels={"facility": "Facility type", "count": "Reported facilities", "year": "Reference year"})
            fig.update_layout(height=370, margin=dict(l=8, r=8, t=56, b=8), legend_title_text="")
            st.plotly_chart(fig, width="stretch", theme=None, config={"displayModeBar": False})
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
                st.plotly_chart(fig, width="stretch", theme=None, config={"displayModeBar": False})

    with st.expander("Data periods and interpretation", expanded=False):
        st.markdown("""
        - Infrastructure and workforce measures are mostly state-level RHS tables from 2017?2018.
        - Government hospital beds are a separate January 2013 snapshot.
        - District service activity is provisional FY 2019?20 HMIS, April?September per the report header.
        - The district map places source counts at approximate district reference locations. It does not show district boundaries or healthcare sites.
        - HMIS counts are not population-adjusted. The dashboard does not rank healthcare need or service quality.
        """)


def district_analysis(hmis: pd.DataFrame) -> None:
    section_title("District analysis", "Historical HMIS activity by the district labels used in the report. Values are counts, not rates.", number="03")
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
        plot_df = selected.dropna(subset=["reported_count"]).copy()
        # Shorten long indicator labels into "Indicator A", "Indicator B" with full names in hover/legend
        plot_df["code"] = [f"Item {i+1}" for i in range(len(plot_df))]
        plot_df["full_name"] = plot_df["indicator"]

        fig = px.bar(plot_df, x="code", y="reported_count",
                     hover_data={"full_name": True, "code": False},
                     title=f"Reported HMIS counts for {district}",
                     labels={"code": "Indicator", "reported_count": "Reported count", "full_name": "Full indicator name"})
        fig.update_traces(marker_color="#0f7b5e")
        fig.update_layout(xaxis_title="Indicator Code (see key below)")
        st.plotly_chart(fig, width="stretch", theme=None)

        # Print readable key below chart
        st.markdown("**Indicator Key:**")
        key_items = [f"- **{row['code']}**: {row['full_name']}" for _, row in plot_df.iterrows()]
        st.markdown("\n".join(key_items))
    with st.expander("Source values and reporting status"):
        st.dataframe(selected[["indicator", "reporting_period_raw", "value_raw", "value_parse_status", "source_file"]], width="stretch", hide_index=True)
    st.caption("The state aggregate and district sum may not reconcile. Do not infer district service adequacy from absolute counts.")


def infrastructure() -> None:
    section_title("Healthcare infrastructure", "State-level facility and capability measures. District infrastructure fields are unavailable.", number="04")
    facilities = get_tn_facility_metrics()
    if not facilities.empty:
        fig = px.bar(facilities, x="facility", y="count", color="year", barmode="group",
                     title="SC / PHC / CHC counts, Tamil Nadu",
                     labels={"facility": "Facility type", "count": "Reported count", "year": "Reference year"})
        st.plotly_chart(fig, width="stretch", theme=None)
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
        st.plotly_chart(fig, width="stretch", theme=None)
        st.dataframe(tn[["indicator", "denominator", "available_count", "calculated_availability_pct", "calculated_gap_count", "source_file"]], width="stretch", hide_index=True)
    st.info("SC/PHC/CHC counts are 2017–2018 state totals. Calculated capability complements describe the source denominator; they are not district-level gaps or normative targets.")


def workforce_role_specs():
    return [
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


STATE_NAME_ALIASES = {
    "Jammu & Kashmir": "Jammu and Kashmir",
    "A& N Islands": "Andaman and Nicobar Islands",
    "D & N Haveli": "Dadra and Nagar Haveli",
    "Daman & Diu": "Daman and Diu",
}
STATE_LABELS = {
    "Andaman and Nicobar Islands":"AN", "Andhra Pradesh":"AP", "Arunachal Pradesh":"AR", "Assam":"AS",
    "Bihar":"BR", "Chandigarh":"CH", "Chhattisgarh":"CG", "Dadra and Nagar Haveli":"DN",
    "Daman and Diu":"DD", "Delhi":"DL", "Goa":"GA", "Gujarat":"GJ", "Haryana":"HR",
    "Himachal Pradesh":"HP", "Jammu & Kashmir":"JK", "Jharkhand":"JH", "Karnataka":"KA",
    "Kerala":"KL", "Lakshadweep":"LD", "Madhya Pradesh":"MP", "Maharashtra":"MH",
    "Manipur":"MN", "Meghalaya":"ML", "Mizoram":"MZ", "Nagaland":"NL", "Odisha":"OD",
    "Puducherry":"PY", "Punjab":"PB", "Rajasthan":"RJ", "Sikkim":"SK", "Tamil Nadu":"TN",
    "Telangana":"TS", "Tripura":"TR", "Uttar Pradesh":"UP", "Uttarakhand":"UK", "West Bengal":"WB",
}


def workforce_state_map_data(measure: str) -> pd.DataFrame:
    records = []
    all_states = set()
    selected_column = None
    for file_name, specs in workforce_role_specs():
        frame = load_csv(file_name)
        if frame.empty:
            continue
        states = frame["state_standardized"].astype("string")
        frame = frame.loc[~states.str.strip().str.casefold().str.startswith("all india", na=False)].copy()
        all_states.update(frame["state_standardized"].dropna().tolist())
        for label, _col17, col18 in specs:
            if label == measure:
                selected_column = col18
                subset = frame[["state_standardized", col18]].copy()
                subset["reported_count"] = numeric(subset[col18])
                records.append(subset[["state_standardized", "reported_count"]])
    if not all_states:
        return pd.DataFrame()
    points = pd.read_csv(ROOT / "data" / "processed" / "geography" / "india_state_reference_points.csv")
    states = pd.DataFrame({"state_standardized": sorted(all_states)})
    states["map_name"] = states["state_standardized"].replace(STATE_NAME_ALIASES)
    merged = states.merge(points, left_on="map_name", right_on="state_reference_name", how="left", validate="one_to_one")
    metric_rows = pd.concat(records, ignore_index=True) if records else pd.DataFrame(columns=["state_standardized", "reported_count"])
    metric_rows = metric_rows.drop_duplicates("state_standardized", keep="first")
    merged = merged.merge(metric_rows, on="state_standardized", how="left", validate="one_to_one")
    merged["map_label"] = merged["state_standardized"].map(STATE_LABELS).fillna(merged["state_standardized"].str[:2].str.upper())
    merged["has_reported_value"] = merged["reported_count"].notna()
    merged["marker_size"] = merged["reported_count"].clip(lower=0).pow(.25).fillna(7).clip(lower=7, upper=22)
    merged["measure"] = measure
    return merged


def state_workforce_map_figure(data: pd.DataFrame):
    # Single light theme
    land = "#e8f3ef"
    ocean = "#fbfdfc"
    border = "#b8c9c2"
    missing_color = "#9db4b0"
    missing_text = "#8fa99e"
    reported = data.loc[data["has_reported_value"]]
    missing = data.loc[~data["has_reported_value"]]
    fig = px.scatter_geo(
        reported, lat="latitude", lon="longitude", color="reported_count", size="marker_size", size_max=23,
        color_continuous_scale=["#e8f1fa", "#7ecdb8", "#0f7b5e"],
        hover_name="state_standardized", custom_data=["state_standardized"],
        hover_data={"reported_count": ":,.0f", "latitude": False, "longitude": False, "marker_size": False, "map_label": False, "has_reported_value": False, "state_reference_name": False},
        labels={"reported_count": "In-position staff"},
    )
    fig.update_traces(mode="markers+text", text=reported["map_label"], textposition="top center", textfont=dict(size=9, color="#1b2a25"), marker_line_color=land, marker_line_width=1, selector={"type":"scattergeo"})
    if not missing.empty:
        import plotly.graph_objects as go
        fig.add_trace(go.Scattergeo(
            lat=missing["latitude"], lon=missing["longitude"], mode="markers+text", text=missing["map_label"],
            textposition="top center", textfont=dict(size=9, color=missing_text),
            customdata=missing[["state_standardized"]].to_numpy(), name="No value reported",
            marker=dict(size=9, color=missing_color, line=dict(width=1, color=land)),
            hovertemplate="%{customdata[0]}<br>No value reported for this measure<extra></extra>",
        ))
    fig.update_geos(
        scope="asia", fitbounds="locations", visible=False, showland=True, landcolor=land,
        showocean=True, oceancolor=ocean, showcountries=True, countrycolor=border,
        showcoastlines=True, coastlinecolor=border, bgcolor=ocean, projection_type="mercator",
    )
    fig.update_layout(
        template="plotly_white", clickmode="event+select", height=510,
        margin=dict(l=0, r=0, t=16, b=0), paper_bgcolor=ocean, plot_bgcolor=ocean,
        coloraxis_colorbar=dict(title="Staff in<br>position", tickformat=",.0f", bgcolor=land, outlinecolor=border),
        font=dict(color="#1b2a25"), legend=dict(orientation="h", yanchor="bottom", y=0.01, x=0.02),
    )
    return fig


def state_from_map_selection(event) -> str | None:
    selection = getattr(event, "selection", None)
    if selection is None and hasattr(event, "get"):
        selection = event.get("selection", {})
    if not selection:
        return None
    points = selection.get("points", []) if hasattr(selection, "get") else []
    if not points:
        return None
    custom = points[-1].get("customdata")
    if isinstance(custom, (list, tuple)) and custom:
        return str(custom[0])
    return str(custom) if custom else None


def workforce() -> None:
    section_title("State workforce analysis", "Click a state marker on the map to select it. The table and charts use the source-reported March 2017 and 2018 workforce counts.", number="05")
    metric_labels = [label for _file, specs in workforce_role_specs() for label, _c17, _c18 in specs]
    metric = st.selectbox("Color and size map by", metric_labels, index=metric_labels.index("Doctors at PHC"), key="workforce_map_measure")
    map_data = workforce_state_map_data(metric)
    if map_data.empty:
        st.warning("State workforce reference data is unavailable.")
        return
    map_col, result_col = st.columns([1.25, .9], gap="large")
    with map_col:
        st.markdown('<div class="visual-card"><div class="visual-card-title">India ? state workforce map</div><div class="visual-card-caption">Click a labeled point to load that state?s analysis ? marker color and size show reported headcount</div></div>', unsafe_allow_html=True)
        map_event = st.plotly_chart(
            state_workforce_map_figure(map_data), width="stretch", theme=None, key="workforce_state_map",
            on_select="rerun", selection_mode="points", config={"displayModeBar": False},
            alt="Interactive India map with selectable state and union territory reference points colored by reported workforce headcount.",
        )
        clicked_state = state_from_map_selection(map_event)
        if clicked_state and clicked_state != st.session_state.get("_last_workforce_map_state"):
            st.session_state["_last_workforce_map_state"] = clicked_state
            st.session_state["workforce_state_select"] = clicked_state
    state_options = sorted(map_data["state_standardized"].dropna().unique().tolist())
    current_state = st.session_state.get("workforce_state_select", "Tamil Nadu")
    selected_index = state_options.index(current_state) if current_state in state_options else (state_options.index("Tamil Nadu") if "Tamil Nadu" in state_options else 0)
    with result_col:
        state = st.selectbox("Selected state/UT", state_options, index=selected_index, key="workforce_state_select")
        st.markdown(f"### {state}")
        st.caption("Historical state total ? not adjusted for population or facility workload")
        selected_metric = map_data.loc[map_data["state_standardized"].eq(state), "reported_count"]
        if not selected_metric.empty and pd.notna(selected_metric.iloc[0]):
            st.metric(metric, intfmt(selected_metric.iloc[0]), help="March 2018 staff in position from the source table; absolute count, not a population-adjusted rate.")
        else:
            st.info(f"{metric} is not reported for {state} in the available source table.")
        st.markdown("**What the map shows**")
        st.caption("Map points are state reference locations, not health facilities. Gray markers mean this selected measure is unavailable in the source.")

    records = []
    for file_name, specs in workforce_role_specs():
        frame = load_csv(file_name)
        row = frame.loc[frame["state_standardized"].eq(state)]
        if row.empty:
            continue
        row = row.iloc[0]
        for label, col17, col18 in specs:
            for year, col in ((2017, col17), (2018, col18)):
                records.append({"role": label, "year": year, "value": pd.to_numeric(row[col], errors="coerce")})
    data = pd.DataFrame(records)
    if not data.empty:
        section_title(f"{state} ? reported staff in position", "Role groups cover different facility scopes; compare each role across years, not against other roles as a combined total.")
        fig = px.bar(data, x="role", y="value", color="year", barmode="group",
                     title=f"Workforce in position ? {state} ? March 2017 and 2018",
                     labels={"role": "Role and facility scope", "value": "Reported staff in position", "year": "Reference year"})
        fig.update_layout(xaxis_tickangle=-25, height=420, margin=dict(l=8, r=8, t=56, b=8), legend_title_text="")
        st.plotly_chart(fig, width="stretch", theme=None, config={"displayModeBar": False})
        pivot = data.pivot(index="role", columns="year", values="value").reset_index()
        pivot.columns = [str(column) for column in pivot.columns]
        st.dataframe(pivot, width="stretch", hide_index=True)
    else:
        st.info(f"No workforce rows are available for {state}.")
    shortages_path = REPORTS / "gap_analysis" / "state_workforce_shortage_measures.csv"
    if shortages_path.exists():
        shortage = pd.read_csv(shortages_path, dtype="string", keep_default_na=False)
        shortage = shortage.loc[shortage["state"].eq(state)].copy()
        if not shortage.empty:
            st.markdown("**Reported vacancies and shortfalls ? March 2018**")
            shortage["vacancy_rate_pct_of_sanctioned"] = numeric(shortage["vacancy_rate_pct_of_sanctioned"])
            st.dataframe(shortage[["role_and_scope", "required", "sanctioned", "in_position", "vacant_reported", "vacancy_rate_pct_of_sanctioned", "shortfall_reported", "shortfall_rate_pct_of_required"]], width="stretch", hide_index=True)
    st.caption("Vacancy rate = reported vacant posts ? sanctioned posts. Source asterisks and missing shortfall values remain unavailable. Map reference coordinates: Open Admin Data, CC BY 4.0.")


def accessibility() -> None:
    section_title("Healthcare accessibility", "Available access indicators are state-level rural estimates, not district maps or travel-time measures.", number="06")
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
    st.plotly_chart(fig, width="stretch", theme=None)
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
    section_title("Healthcare service utilization", "Compare district-level HMIS counts by indicator and reporting-period label; incomplete reports are not imputed.", number="07")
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
    st.plotly_chart(fig, width="stretch", theme=None)
    present = int(source["value"].notna().sum())
    st.caption(f"{present} district values present. Source file(s): {', '.join(sorted(source['source_file'].unique()))}. Counts are not population-adjusted.")
    with st.expander("Indicator data"):
        st.dataframe(source[["geography_raw", "indicator", "reporting_period_raw", "value_raw", "value_parse_status", "source_file"]], width="stretch", hide_index=True)


def ml_insights() -> None:
    section_title("Machine learning insights", "Exploratory state/UT clustering only. It does not predict future conditions or classify Tamil Nadu districts.", number="08")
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
    st.plotly_chart(fig, width="stretch", theme=None)
    if profiles_path.exists():
        profiles = pd.read_csv(profiles_path)
        st.dataframe(profiles, width="stretch", hide_index=True)
    st.caption("Silhouette is a separation metric, not accuracy. Small clusters, data vintage, and absent district features limit interpretation.")


def sources_methodology() -> None:
    section_title("Data sources and methodology", "Source periods and analytical restrictions used by this dashboard.", number="09")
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
        "Overview", "India map", "District analysis", "Infrastructure", "Workforce",
        "Accessibility", "Service utilization", "Machine learning", "Sources & methodology",
    ]
    icons = {
        "Overview": "⌂", "India map": "⌖", "District analysis": "▦", "Infrastructure": "✚",
        "Workforce": "♧", "Accessibility": "⌕", "Service utilization": "⌁",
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
        elif page == "India map":
            india_map()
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
