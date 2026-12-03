# HealthAccess Analytics

Government healthcare infrastructure, workforce, rural coverage and service-utilization analysis, with an initial focus on Tamil Nadu.

> **Vintage warning:** this repository contains historical snapshots, not a live or current view of healthcare access. The newest readable district HMIS extract is provisional FY 2019–20 April–September. State infrastructure/workforce tables are mostly from the 2017–2018 RHS family; the government hospital-bed snapshot is from January 2013.

## Problem statement

The project audits public-health datasets before analysis, preserves their source periods and geographic granularity, then provides reproducible descriptive summaries and an interactive dashboard. It avoids district rankings, per-capita gaps, quality claims or forecasts when the inputs do not support them.

## Objectives

- Describe government facility counts and capabilities at the geography supported by each source.
- Summarize workforce availability and vacancies where the source definitions are clear.
- Explore historical HMIS utilization measures across Tamil Nadu's reported district geography.
- Assess whether valid district accessibility indices or machine-learning models can be built.
- Publish a lightweight Streamlit dashboard driven by processed source data.

## Dataset audit and source coverage

Phase 1 inspected 42 source files: 35 CSV files, 5 SAS HTML tables with an .xls extension, and 2 PDFs. The audit produced:

- reports/DATA_INVENTORY.md
- reports/DATA_QUALITY_REPORT.md
- reports/DATASET_COVERAGE_MATRIX.csv
- reports/DATA_GAPS.md

The supplied files were initially located at the project root. The originals remain there, and identical copies are in data/raw/, which is the pipeline's canonical source directory. Source hashes are written to data/interim/dataset_manifest.csv.

**Identified source families and periods**

- Rural Health Statistics (RHS) state/UT tables, mostly 2018 tables with March 2017–2018 facility and workforce observations; some rural population coverage uses Census 2011.
- Comparative state tables with 2005 and March 2017–2018 figures.
- Government hospital and bed counts with a 1 January 2013 reference period and provisional/projected population.
- HMIS SAS reports for Tamil Nadu: broad, maternal-health, child-health and other-service indicators for FY 2019–20 provisional April–September, with FY 2018–19 comparison labels. The statewide extract uses 32 historical district labels plus a state aggregate; a separate Vellore report has block/urban-local-body rows.
- A national hospital directory with extensive unknown/default coding. Its facility categories and bed/staff fields are not reliable enough to serve as the government's facility inventory.
- Two PDFs whose contents were not extracted in the current environment. They are not used in calculations.

Publisher and download URLs are absent from many source files. Where this README or the reports refer to RHS or HMIS, that attribution is based on the filenames and contents and should be verified against the original source URL before external publication.

## Technologies

Python, Pandas, NumPy, scikit-learn, Plotly, Streamlit, PDFPlumber, openpyxl, xlrd, pytest.

Matplotlib and Seaborn are included in the dependency set for future static analysis figures; the current report figures use interactive Plotly HTML.

## Architecture

    data/raw/             Original-source copies; root originals are preserved
    data/interim/         Ingestion snapshots, quality logs, manifests
    data/processed/       Cleaned CSVs and normalized long-form HMIS
    src/ingestion/        CSV, Excel/HTML and PDF readers
    src/preprocessing/    Cleaning, type/geography/period normalization, validation, guarded joins
    src/analysis/         Descriptive EDA
    src/accessibility/    State-level gap summaries and a guarded gap-index function
    src/machine_learning/ State-level exploratory clustering only
    dashboard/            Streamlit application
    reports/              Audit, EDA, gap, ML outputs and interactive charts
    tests/                Unit and data-backed integration checks

## Installation

Use Python 3.10 or newer (the project was run with Python 3.14 in this workspace):

    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt

PDF table extraction requires PDFPlumber. If the dependency cannot be installed, the pipeline logs the PDFs as pending and does not discard or alter them.

## Reproduce the pipeline

Run these commands from the project root:

    # Ingest, clean and validate source files
    python -m src.preprocessing.pipeline

    # Descriptive EDA and charts
    python -m src.analysis.eda

    # Facility/workforce gap summaries and index-readiness decision
    python -m src.accessibility.run_gap_analysis

    # Limited state/UT unsupervised experiment
    python -m src.machine_learning.experiments

    # Run the dashboard
    python -m streamlit run dashboard/app.py

The ingestion pipeline returns a pending status when PDFPlumber is unavailable. The remaining structured inputs are still processed and logged. Outputs are generated from the files in data/raw/; original files are never edited.

## Data engineering methodology

- Source schemas and cells are retained in data/interim/ snapshots.
- Blank, NA, N/A, and NULL tokens are treated as missing in cleaned outputs. Literal zero and * are preserved; directory zeros are not presumed to mean measured zero.
- Numeric columns are converted only when every populated value parses cleanly. HMIS values retain raw text alongside numeric values and parse status.
- Geography normalization changes spelling/case conservatively and does not remap historical district boundaries.
- Reporting-year labels are retained. FY labels are not expanded into invented observation windows.
- Duplicate rows are measured but never dropped silently.
- The integration helper requires unique keys and explicit compatibility evidence for geography, period, facility definition and aggregation level. No analytical cross-source joins were made where the audit did not establish compatibility.

## Exploratory findings

All figures below are historical source values:

- Tamil Nadu reported 8,712 Sub Centres, 1,421 PHCs and 385 CHCs in March 2018. PHC count was 59 higher than March 2017; SC and CHC totals were unchanged in the source comparison.
- The January 2013 bed file lists 1,995 government hospitals and 62,229 beds for Tamil Nadu.
- In the 2018 RHS table family, 1,283 of 1,421 PHCs were reported 24×7 (90.3%), 1,349 had a labour room (94.9%), 131 had an OT (9.2%), and 1,310 had at least four beds (92.2%).
- 32 of 385 Tamil Nadu CHCs were reported with all four specialists (8.3%) in the RHS table. These capability counts do not establish clinical quality or need.
- For March 2018, PHC doctors had 356 reported vacancies from 3,136 sanctioned posts (11.4%). CHC radiographers had 154 vacancies from 246 sanctioned posts (62.6%); reported shortfall was 293 from 385 required (76.1%). These are state-level, role-specific ratios.
- For five selected HMIS measures, all 32 historical district rows had numeric FY 2019–20 values. Median reported counts were 3,291,450 for allopathic OPD, 99,092 for IPD, 13,548 ANC registrations, 7,670 public-institution deliveries, and 12,833 reported live births. These are raw counts, not population-adjusted rates.

More complete statistics, data-coverage counts and source-level caveats are in reports/EDA_SUMMARY.md and reports/GAP_ACCESSIBILITY_ANALYSIS.md.

## Gap index and accessibility decision

No district-level Healthcare Infrastructure Gap Index or district ranking is produced. District-level facility counts, beds, workforce and time-aligned population denominators are not available together. State-level rural coverage and radial-distance summaries cannot be downscaled to districts or interpreted as road travel time.

The function in src/accessibility/gap_analysis.py provides a reproducible relative min-max index function for future aligned district data:

- Uses one verified period and one row per geography.
- Equal weights by default; explicit non-negative weights can be supplied.
- Reverses indicators marked higher-is-better.
- Does not impute missing essential indicators; those rows receive no score.
- A higher score means lower relative availability in that comparison set, not lower care quality.

## Machine-learning methodology

No supervised model or future prediction was built. There is no defensible district gap label or matched district infrastructure/population feature set.

One exploratory unsupervised experiment clusters **31 complete state/UT profiles** using nine facility-capability percentages from four RHS 2018-family tables. The All India aggregate is excluded, and five state/UT rows with incomplete or undefined features are not imputed. The best tested configuration was K-Means with five clusters and silhouette 0.269; this is a modest separation score, not accuracy. The small sample and small clusters make the grouping unstable and unsuitable as a service ranking. See reports/ML_ASSESSMENT.md, reports/ml/, and the PCA figure.

## Dashboard

The Streamlit app includes Overview, District Analysis, Healthcare Infrastructure, Workforce, Accessibility, Service Utilization, Machine Learning, and Sources & Methodology sections.

The dashboard offers a dark/light appearance toggle. Overview includes an interactive dot map for historical district HMIS indicators. Workforce includes an interactive India state/UT reference map; selecting a marker updates the state-level workforce results. Map coordinates come from the [Open Admin Data India administrative-divisions dataset](https://github.com/open-admin-data/india-administrative-divisions) under CC BY 4.0. Points show approximate administrative reference locations only; they are not healthcare sites, district polygons, coverage areas, or travel routes. HMIS counts remain unadjusted and provisional, and workforce values remain absolute state totals.

    python -m streamlit run dashboard/app.py

All displayed metrics load from processed or report outputs. Filters select historical districts, states, report periods and indicators. Historical counts and limitations are shown with their reporting periods.

## Screenshots and figures

Interactive Plotly figures generated by the reproducible analysis are in reports/figures/. They include facility counts, workforce, rural coverage proxies, facility capability gaps, HMIS district counts and the state-cluster PCA projection. To view the live dashboard, run the Streamlit command above and open the local URL it prints.

## Tests and verification

Run:

    python -m pytest -q

Tests cover source ingestion, HTML colspan handling, standardization, missing values, duplicate validation, guarded integration, gap-index math, actual source metrics, clustering evaluation, and dashboard section rendering/data loading. Small synthetic fixtures test software behavior only; no synthetic values are included in analytical outputs.

The project also verifies that the Streamlit health endpoint returns HTTP 200 during startup checks. Test results are recorded in reports/PHASE7_VERIFICATION.md.

## Limitations

- The data is historical and spans incompatible periods and geographic schemas.
- The two PDFs were not table-extracted in the current environment because PDFPlumber was unavailable and package downloads were blocked.
- Directory classification and facility fields are too incomplete for reliable government inventory or staffing metrics.
- No aligned district facility/workforce/population panel or road-network access data is present.
- HMIS counts are provisional and unadjusted; district sums may not match state aggregates.
- No claims about care quality, causal effects, current access, district service adequacy or future conditions are made.

## Future improvements

Acquire recent official facility master data, district/facility workforce and vacancies, time-aligned district population denominators and validated facility coordinates/road-network data. Re-extract the PDFs with page/table references. Reassess district gap metrics and ML only after those inputs are available.
