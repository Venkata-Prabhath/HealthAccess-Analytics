"""Run the supported state-level infrastructure/workforce gap summaries."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
import plotly.express as px

ROOT = Path(__file__).resolve().parents[2]
PROC = ROOT / "data" / "processed"
EDA_DIR = ROOT / "reports" / "gap_analysis"
FIGURES = ROOT / "reports" / "figures"


def read(name: str) -> pd.DataFrame:
    return pd.read_csv(PROC / name, dtype="string", keep_default_na=False)


def num(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series.astype("string").str.replace(",", "", regex=False), errors="coerce")


def feature_rows() -> pd.DataFrame:
    sources = [
        ("Health_Familiar_Statistics_2018_Table_35B_clean.csv", "Sub Centres Functioning",
         "Number of Sub Centres Functioning", {
             "Without regular water supply": ("Number of Sub Centres - Without Regular Water Supply - Number", "Number of Sub Centres - Without Regular Water Supply - %"),
             "Without electric supply": ("Number of Sub Centres - Without Electric Supply - Number", "Number of Sub Centres - Without Electric Supply - %"),
             "Without all-weather motorable approach road": ("Number of Sub Centres - Without All Weather Motorable Approach Road - Number", "Number of Sub Centres - Without All Weather Motorable Approach Road - %"),
         }),
        ("Health_Familiar_Statistics_2018_Table_36A_clean.csv", "Number of PHCs Functioning",
         "Number of PHCs Functioning", {
             "24x7 PHCs": ("Number of Primary Health Centres - PHCs functoning on 24X7 basis - Number", "Number of Primary Health Centres - PHCs functoning on 24X7 basis - %"),
             "PHCs with labour room": ("Number of Primary Health Centres - With Labour Room - Number", "Number of Primary Health Centres - With Labour Room - %"),
             "PHCs with OT": ("Number of Primary Health Centres - With OT - Number", "Number of Primary Health Centres - With OT - %"),
             "PHCs with at least 4 beds": ("Number of Primary Health Centres - With at least 4 beds - Number", "Number of Primary Health Centres - With at least 4 beds - %"),
         }),
        ("Health_Familiar_Statistics_2018_Table_37A_clean.csv", "Number of CHCs Functioning",
         "Number of CHCs Functioning", {
             "CHCs with all four specialists": ("Number of Community Health Centres - With all four specialists", None),
             "CHCs with functional OT": ("Number of Community Health Centres - With functional O.T.", None),
             "CHCs with functional laboratory": ("Number of Community Health Centres - With functional Laboratory", None),
             "CHCs with at least 30 beds": ("Number of Community Health Centres - With at least 30 beds", None),
         }),
        ("Health_Familiar_Statistics_2018_Table_37B_clean.csv", "Number of CHCs Functioning",
         "Number of CHCs Functioning", {
             "CHCs with functional X-ray": ("Number of Community Health Centres - With functional X-Ray machine", None),
             "CHCs functioning as per IPHS norms": ("Number of Community Health Centres - Functioning as per IPHS norms", None),
         }),
    ]
    records: list[dict[str, Any]] = []
    for source, denom_col, denom_name, metrics in sources:
        frame = read(source)
        for _, row in frame.iterrows():
            denominator = pd.to_numeric(row.get(denom_col), errors="coerce")
            for label, (count_col, pct_col) in metrics.items():
                available = pd.to_numeric(row.get(count_col), errors="coerce")
                reported_pct = pd.to_numeric(row.get(pct_col), errors="coerce") if pct_col else pd.NA
                calculated_pct = 100 * available / denominator if pd.notna(available) and pd.notna(denominator) and denominator else pd.NA
                records.append({
                    "source_file": source.removesuffix("_clean.csv") + ".csv",
                    "reference_period": "2018 RHS table family; specific table reference retained",
                    "geography": row.get("state_standardized", ""),
                    "indicator": label,
                    "denominator_definition": denom_name,
                    "denominator": denominator,
                    "available_count": available,
                    "reported_availability_pct": reported_pct,
                    "calculated_availability_pct": calculated_pct,
                    "calculated_gap_count": denominator - available if pd.notna(denominator) and pd.notna(available) else pd.NA,
                    "calculated_gap_pct": 100 - calculated_pct if pd.notna(calculated_pct) else pd.NA,
                    "calculation_note": "Calculated gap is denominator minus reported count; this is a descriptive complement, not a normative service target.",
                })
    return pd.DataFrame(records)


def workforce_rows() -> pd.DataFrame:
    specs = [
        ("Comparative_Statement_6_clean.csv", "Doctors at PHCs",
         "2018 - Doctors at PHCs - Required1 - (R)", "2018 - Doctors at PHCs - Sanctioned - (S)",
         "2018 - Doctors at PHCs - In Position - (P)", "2018 - Doctors at PHCs - Vacant - (S-P)",
         "2018 - Doctors at PHCs - Shortfall - (R-P)"),
        ("Comparative_Statement_8_clean.csv", "Radiographers at CHCs",
         "2018 - Radiographer - Required1 - (R)", "2018 - Radiographer - Sanctioned - (S)",
         "2018 - Radiographer - In Position - (P)", "2018 - Radiographer - Vacant - (S-P)",
         "2018 - Radiographer - Shortfall - (R-P)"),
    ]
    out: list[dict[str, Any]] = []
    for file_name, role, required_col, sanctioned_col, position_col, vacant_col, shortfall_col in specs:
        frame = read(file_name)
        for _, row in frame.iterrows():
            required = pd.to_numeric(row.get(required_col), errors="coerce")
            sanctioned = pd.to_numeric(row.get(sanctioned_col), errors="coerce")
            position = pd.to_numeric(row.get(position_col), errors="coerce")
            vacant = pd.to_numeric(row.get(vacant_col), errors="coerce")
            shortfall = pd.to_numeric(row.get(shortfall_col), errors="coerce")
            out.append({
                "state": row.get("state_standardized", ""),
                "role_and_scope": role,
                "reference_period": "March 2018",
                "required": required,
                "sanctioned": sanctioned,
                "in_position": position,
                "vacant_reported": vacant,
                "vacancy_rate_pct_of_sanctioned": 100 * vacant / sanctioned if pd.notna(vacant) and pd.notna(sanctioned) and sanctioned else pd.NA,
                "shortfall_reported": shortfall,
                "shortfall_rate_pct_of_required": 100 * shortfall / required if pd.notna(shortfall) and pd.notna(required) and required else pd.NA,
                "source_file": file_name.removesuffix("_clean.csv") + ".csv",
                "note": "Reported */NA shortfalls remain missing; vacancy rate is calculated only from reported vacant and sanctioned counts.",
            })
    return pd.DataFrame(out)


def write_report(features: pd.DataFrame, workforce: pd.DataFrame) -> None:
    tn = features.loc[features["geography"].eq("Tamil Nadu")]
    lines = [
        "# Phase 4 — Healthcare gap and accessibility analysis", "",
        "## Method and scope", "",
        "The available facility condition, capability, and workforce measures are state-level. This phase reports observed capacity complements and explicitly defined staffing ratios; it does not assign districts a fabricated score. Percent availability is reported as supplied where available. Calculated availability is count divided by the source-reported functioning denominator. Calculated gap count is denominator minus available count; gap percentage is 100 minus calculated availability. These describe measured conditions and do not imply a service standard unless the source explicitly names one (for example, IPHS).", "",
        "The district Healthcare Infrastructure Gap Index is **not calculated**. The source collection lacks district-aligned facility counts, beds, workforce, and population denominators for a common period. State-level indicators cannot be disaggregated to districts. No district ranking is produced.", "",
        "## Tamil Nadu state-level facility conditions (RHS 2018 family)", "",
    ]
    for row in tn.itertuples(index=False):
        if pd.isna(row.available_count) or pd.isna(row.denominator):
            continue
        pct = row.reported_availability_pct if pd.notna(row.reported_availability_pct) else row.calculated_availability_pct
        pct_note = f"; {pct:.1f}% available" if pd.notna(pct) else ""
        lines.append(f"- {row.indicator}: {row.available_count:,.0f} of {row.denominator:,.0f}{pct_note}; calculated complement {row.calculated_gap_count:,.0f} ({row.calculated_gap_pct:.1f}%).")
    lines += ["", "## Tamil Nadu staffing examples (March 2018)", ""]
    tn_work = workforce.loc[workforce["state"].eq("Tamil Nadu")]
    for row in tn_work.itertuples(index=False):
        vacancy = f"{row.vacant_reported:,.0f} vacant / {row.sanctioned:,.0f} sanctioned ({row.vacancy_rate_pct_of_sanctioned:.1f}%)" if pd.notna(row.vacancy_rate_pct_of_sanctioned) else "vacancy rate unavailable"
        shortfall = f"; source-reported shortfall {row.shortfall_reported:,.0f} ({row.shortfall_rate_pct_of_required:.1f}% of required)" if pd.notna(row.shortfall_reported) and pd.notna(row.shortfall_rate_pct_of_required) else "; source-reported shortfall unavailable/marked *"
        lines.append(f"- {row.role_and_scope}: {row.in_position:,.0f} in position; {vacancy}{shortfall}.")
    lines += [
        "", "## Accessibility evidence", "",
        "RHS Tables 43–45 and 44 provide state-level rural population-per-facility, villages-per-facility, rural area, and radial-distance estimates. Table 43 uses Census 2011 rural population. These indicators can support state comparisons only. They are not district access measures, mapped catchments, road distances, or travel times. See EDA summary and state metric tables for observed values.", "",
        "## Missing inputs and index readiness", "",
        "- District-level facility type/count/operational status with stable identifiers and reporting date.",
        "- District-level beds and workforce (required, sanctioned, in position, vacancies) with aligned definitions and period.",
        "- District population denominator aligned to each period and historical district boundaries.",
        "- Valid district geometry and facility coordinates/network travel data for geographic accessibility.",
        "",
        "If these become available, the provided index method normalizes each selected indicator by min-max within one verified period and geography set, reverses direction for higher-is-better indicators, uses equal weights by default, and leaves any row with a missing essential input unscored. Weights can be supplied explicitly. The result is a relative infrastructure availability gap only, not care quality.",
        "",
        "Interactive Plotly facility-capability and state workforce-vacancy charts are in reports/figures/.",
        "",
        "The RHS source tables include an All India aggregate row in addition to 36 state/UT rows. The aggregate is retained in exported source-measure tables, excluded from state/UT comparisons and charts, and excluded from the ML state/UT profiles.",
    ]
    (ROOT / "reports" / "GAP_ACCESSIBILITY_ANALYSIS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def save_charts(features: pd.DataFrame, workforce: pd.DataFrame) -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    tn_phc = features.loc[(features["geography"].eq("Tamil Nadu")) & features["indicator"].str.startswith("PHC")]
    fig = px.bar(tn_phc, x="indicator", y="calculated_availability_pct", text_auto=".1f",
                 title="Tamil Nadu PHC capabilities reported in the 2018 RHS table family",
                 labels={"indicator": "PHC capability", "calculated_availability_pct": "Available PHCs (%)"})
    fig.update_layout(template="plotly_white", yaxis_range=[0, 100], xaxis_tickangle=-20)
    fig.write_html(FIGURES / "tn_phc_capabilities_gap_2018.html", include_plotlyjs="cdn")

    tn_chc = features.loc[(features["geography"].eq("Tamil Nadu")) & features["indicator"].str.startswith("CHC")]
    fig = px.bar(tn_chc, x="indicator", y="calculated_availability_pct", text_auto=".1f",
                 title="Tamil Nadu CHC capabilities reported in the 2018 RHS table family",
                 labels={"indicator": "CHC capability", "calculated_availability_pct": "Available CHCs (%)"})
    fig.update_layout(template="plotly_white", yaxis_range=[0, 100], xaxis_tickangle=-20)
    fig.write_html(FIGURES / "tn_chc_capabilities_gap_2018.html", include_plotlyjs="cdn")

    valid = workforce.dropna(subset=["vacancy_rate_pct_of_sanctioned"]).copy()
    valid = valid.loc[~valid["state"].astype("string").str.strip().str.casefold().str.startswith("all india", na=False)]
    fig = px.bar(valid, x="vacancy_rate_pct_of_sanctioned", y="state", color="role_and_scope", orientation="h",
                 title="Reported staffing vacancy as a share of sanctioned posts, March 2018",
                 labels={"vacancy_rate_pct_of_sanctioned": "Vacant / sanctioned (%)", "state": "State/UT", "role_and_scope": "Role scope"})
    fig.update_layout(template="plotly_white", height=900, xaxis_rangemode="tozero")
    fig.write_html(FIGURES / "state_workforce_vacancy_2018.html", include_plotlyjs="cdn")


def main() -> int:
    EDA_DIR.mkdir(parents=True, exist_ok=True)
    features = feature_rows()
    workforce = workforce_rows()
    tn = features.loc[features["geography"].eq("Tamil Nadu")]
    features.to_csv(EDA_DIR / "state_facility_gap_measures.csv", index=False, encoding="utf-8-sig")
    workforce.to_csv(EDA_DIR / "state_workforce_shortage_measures.csv", index=False, encoding="utf-8-sig")
    save_charts(features, workforce)
    write_report(features, workforce)
    print(f"Facility condition/capability rows: {len(features)} across {features['geography'].nunique()} source labels (36 state/UTs plus aggregate where available)")
    print(f"Tamil Nadu facility measures: {len(tn)}; workforce role/state rows: {len(workforce)}")
    print(f"District index scores produced: 0 (aligned required district inputs absent)")
    print(f"Gap/accessibility figures: {len(list(FIGURES.glob('*gap_2018.html'))) + int((FIGURES / 'state_workforce_vacancy_2018.html').exists())}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
