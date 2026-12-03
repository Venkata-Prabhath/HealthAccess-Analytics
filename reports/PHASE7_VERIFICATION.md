# Phase 7 — Testing, documentation and deployment verification

## Automated tests

Command run from the repository root:

    $env:LOKY_MAX_CPU_COUNT = '4'
    python -m pytest -q

**Result:** 17 passed in 8.46 seconds; no failures in the final run.

Coverage includes:

- Source inventory, CSV token preservation, and actual SAS HTML table parsing with colspan expansion.
- State/district and reporting-period standardization.
- Missing-value and numeric conversion behavior; zero and footnote marker preservation.
- Duplicate profiling, unique-key checks, and guarded integration.
- Gap-index normalization, missing-input behavior, and mixed-period rejection.
- Actual source-based state and HMIS metric calculations.
- State-level ML feature preparation, cluster evaluation, and score bounds.
- Dashboard data loading, district map coverage, state-map selection, rendering of all eight sections, light/dark switching, and no-exception state changes.

Synthetic values are limited to isolated unit-test fixtures for index math and clustering behavior. No synthetic data appears in analysis outputs or dashboard values.

## Dashboard startup

The application was launched with:

    python -m streamlit run dashboard/app.py --server.headless true --server.port 8501

The Streamlit health endpoint returned HTTP 200 with body ok. Streamlit AppTest rendered each navigation section and both appearance modes without a UI error. Workforce state selection was checked against all 36 source state/UT profiles. No separate browser screenshot was captured; Plotly figures from EDA, gap analysis and clustering are available under reports/figures/.

## Reproducible analysis runs

- Ingestion pipeline: 42 sources discovered; 35 CSVs and 5 HMIS HTML tables processed into 40 outputs. Two PDFs remain logged as pending because PDFPlumber is unavailable and package downloads are blocked.
- EDA: 34 Tamil Nadu state metric rows, 26 state-reference distribution rows, 145 focused district HMIS indicator summaries, 792 broad-HMIS indicator-period summaries, and 215 numeric column summaries. Thirteen Plotly figures generated. State/UT reference medians exclude the All India aggregate.
- Gap/accessibility analysis: 481 state facility capability rows across 37 source labels (36 state/UTs plus the All India aggregate where present) and 74 workforce rows. The aggregate is excluded from state/UT comparison charts. No district index scores generated because aligned district inputs are missing.
- ML: 31 complete state/UT profiles, nine features, best tested K-Means configuration k=5 with silhouette 0.269. No supervised model or saved model artifact.

## Deployment readiness

- Start locally with python -m streamlit run dashboard/app.py.
- Install dependencies from requirements.txt.
- No database, credentials, secrets, or external service is required.
- The dashboard is suitable for a local portfolio demonstration. Public deployment should retain the historical-data notices and source limitations.

## Remaining limitations

- PDF tables and page references remain unextracted.
- District infrastructure, workforce and time-aligned population data remain unavailable; district per-capita gaps and rankings are withheld.
- The state clustering is exploratory and does not support quality labels, district conclusions or forecasts.
- A dashboard screenshot was not captured in this environment; live sections and the health endpoint were verified programmatically.
