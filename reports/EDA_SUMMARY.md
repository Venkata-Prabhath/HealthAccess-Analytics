# Phase 3 — Exploratory data analysis

## Scope

This report summarizes historical source values. It does not rank districts as underserved, calculate per-capita measures, estimate healthcare quality, or infer causality. Tamil Nadu HMIS values are FY 2019–20 provisional April–September reports. RHS infrastructure and workforce tables are state-level and mostly reference March 2017–2018. The hospital-bed snapshot refers to 1 January 2013. The two PDFs remain unextracted.

## Tamil Nadu state-level facility counts

- Sub Centres: 8,712 reported in March 2018; change from March 2017: +0.
- PHCs: 1,421 reported in March 2018; change from March 2017: +59.
- CHCs: 385 reported in March 2018; change from March 2017: +0.

## Rural coverage proxies

- Average Rural Population (Census 2011) covered by a - Sub Centre: Tamil Nadu reports 4,273; state/UT median 3,968 (Census 2011 rural basis). This is a state estimate, not district coverage or travel time.
- Average Rural Population (Census 2011) covered by a - PHC: Tamil Nadu reports 26,200; state/UT median 24,755 (Census 2011 rural basis). This is a state estimate, not district coverage or travel time.
- Average Rural Population (Census 2011) covered by a - CHC: Tamil Nadu reports 96,700; state/UT median 114,862 (Census 2011 rural basis). This is a state estimate, not district coverage or travel time.

## Historical district HMIS distributions

- IPD (Number) (Other_long_clean.csv): 32 of 32 district values present; median 99,092, range 28,098–738,307. These are raw reported counts, not population-adjusted.
- OPD (Allopathic) (Other_long_clean.csv): 32 of 32 district values present; median 3,291,450, range 821,735–7,944,562. These are raw reported counts, not population-adjusted.
- Total number of pregnant women Registered for ANC (Maternal Health_long_clean.csv): 32 of 32 district values present; median 13,548, range 3,959–45,680. These are raw reported counts, not population-adjusted.
- Deliveries Conducted at Public Institutions (Maternal Health_long_clean.csv): 32 of 32 district values present; median 7,670, range 1,729–28,264. These are raw reported counts, not population-adjusted.
- Total Number of reported live births (Child Health_long_clean.csv): 32 of 32 district values present; median 12,833, range 2,561–50,913. These are raw reported counts, not population-adjusted.

District-sum versus state-total reconciliation: 62 metric-period pairs differ by more than 1% among pairs with a nonzero state aggregate. This is a QA signal only; source values are retained.

## Workforce availability

- ANM at Sub Centre & PHC: 7,854 reported in position in March 2018 (Comparative_Statement_14.csv).
- Doctors at PHC: 2,780 reported in position in March 2018 (Comparative_Statement_14.csv).
- Specialists at CHC: 210 reported in position in March 2018 (Comparative_Statement_14.csv).
- Radiographers at CHC: 92 reported in position in March 2018 (Comparative_Statement_15.csv).
- Pharmacists at PHC & CHC: 2,097 reported in position in March 2018 (Comparative_Statement_15.csv).
- Lab Technicians at PHC & CHC: 967 reported in position in March 2018 (Comparative_Statement_15.csv).
- Nursing Staff at PHCs & CHCs: 6,360 reported in position in March 2018 (Comparative_Statement_15.csv).

These are state totals, not district distributions or vacancy rates. Role groups have different facility scopes and should not be summed into one workforce total.

## Hospital beds snapshot

- Number of Total Hospitals (Govt.): 1,995 (reference period 1 January 2013).
- Number of beds in Total Hospitals (Govt.): 62,229 (reference period 1 January 2013).
- Average Population Served Per Govt. Hospital Bed: 1,203 (reference period 1 January 2013).

## Interpretation limits

- Facility and workforce totals are absolute counts, not measures of relative access.
- RHS rural coverage and radial-distance figures are state summaries; radial distance is not a road-network or travel-time measure.
- HMIS district values have varying completeness. Consult district_hmis_distribution.csv before comparing a measure.
- Do not describe FY 2019–20 provisional values as current. Prior-year fields are retained but no trend claim is made until observation windows are verified.
- No aligned district infrastructure/population panel exists, so per-capita gap analysis, district accessibility scoring and district infrastructure clustering remain unsupported.

The broad statewide and Vellore HMIS extracts have separate distributions in hmis_broad_indicator_distribution.csv; the themed reports are used for focused metrics and are not added to broad-report totals. Numeric-like columns from readable RHS/comparative CSVs are profiled in rhs_numeric_column_descriptives.csv without cross-table joins. The hospital directory is excluded from substantive EDA because its government/type/count coding is unreliable. Interactive Plotly figures are in reports/figures/; numeric summaries are in reports/eda/.
