# Phase 1 ? Data gaps and readiness

## What the collection can support now

- **State/UT comparisons:** RHS state-level SC/PHC/CHC/DH/FRU availability and selected infrastructure conditions; staffing presence/vacancies; rural population/area/village coverage proxies, largely from 2018 tables.
- **Historical state bed comparisons:** government rural/urban hospitals and beds with a stated 1 January 2013 reference period and provisional/projected population.
- **Historical district utilization:** descriptive HMIS comparisons across the 32-district Tamil Nadu schema for FY 2018?19 and provisional FY 2019?20 April?September; the broad HMIS extract offers many indicators, with some explicitly under compilation.
- **Vellore subdistrict exploration:** conditional on resolving the Vellore geography/indicator definitions and comparing status dates.

## What is not supported yet

- Current district-wise government facility counts, beds, staffing, vacancies, and specialists.
- Defensible district per-capita infrastructure or workforce metrics, because a district population series aligned to period and boundaries is absent.
- Current accessibility by travel distance/time, catchment, rural population or geospatial routing. The directory has coordinate fields but the quality/coverage and government status are not validated. RHS radial-distance and coverage fields are state-level summaries rather than district facility locations.
- Facility-quality or outcomes claims. Structure/capacity and reported utilization are not care quality or causal impact measures.
- Reliable ML prediction or district clustering from aligned district infrastructure features: only 32 district aggregate HMIS rows per vintage, and no matched district facility/workforce feature table.
- A valid district-level Healthcare Infrastructure Gap Index. Inputs lack aligned district-level workforce, facility, bed and population denominators; any score now would imply unsupported values.
- Dashboard-level ?current? figures. Most available data is 2013, 2017?18 or 2019?20 provisional, and there is no recent freshness baseline.

## Additional datasets to acquire before Phase 2/analysis

1. **Tamil Nadu facility master/register** for public facilities with facility type (SC/HWC/PHC/CHC/SDH/DH), unique ID, operational status, district/block, coordinates, beds and reference date; preferably official state or MoHFW/NHM source.
2. **District-level workforce and sanctioned strength** by facility/role, filled/vacant counts, reference date, definitions, and stable facility/district identifiers.
3. **Population denominator** by district and ideally rural/urban, with projection vintage and matching historical boundaries for each analytic reporting year. If only census counts are available, label the resulting ratios with that vintage and avoid current framing.
4. **Recent HMIS district time series** with definitions, periods, completeness flags, stable district codes, and revised/provisional status. Include metadata and source URLs.
5. **Geospatial layers** for district/block boundaries and, for genuine accessibility, facility points plus road/travel-time network or validated catchment data.
6. **For the two PDFs:** install/use a PDF parser/renderer (pypdf/pdfplumber + Poppler or equivalent) or provide extracted source tables with page numbers and captions. Document publisher, reporting period and geography before use.
7. **Directory provenance and data dictionary:** source URL, extraction date, meanings of category codes, definition of literal zero, and facility-level update/version history.

## Readiness decision

**The collection is sufficient for a limited historical, state-level RHS infrastructure/workforce profile and exploratory district-level HMIS utilization summaries. It is not sufficient for the full proposed district-level accessibility, per-capita gap index, workforce shortage mapping, or defensible ML/dashboard metrics.** A larger recent, aligned district/facility/population data collection is required. PDF content remains unassessed pending local extraction capability.

Phase 1 reports are complete. Phase 2 has not started; the project brief requests approval before proceeding.
