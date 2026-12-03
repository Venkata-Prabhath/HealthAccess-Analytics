# Phase 4 — Healthcare gap and accessibility analysis

## Method and scope

The available facility condition, capability, and workforce measures are state-level. This phase reports observed capacity complements and explicitly defined staffing ratios; it does not assign districts a fabricated score. Percent availability is reported as supplied where available. Calculated availability is count divided by the source-reported functioning denominator. Calculated gap count is denominator minus available count; gap percentage is 100 minus calculated availability. These describe measured conditions and do not imply a service standard unless the source explicitly names one (for example, IPHS).

The district Healthcare Infrastructure Gap Index is **not calculated**. The source collection lacks district-aligned facility counts, beds, workforce, and population denominators for a common period. State-level indicators cannot be disaggregated to districts. No district ranking is produced.

## Tamil Nadu state-level facility conditions (RHS 2018 family)

- 24x7 PHCs: 1,283 of 1,421; 90.3% available; calculated complement 138 (9.7%).
- PHCs with labour room: 1,349 of 1,421; 94.9% available; calculated complement 72 (5.1%).
- PHCs with OT: 131 of 1,421; 9.2% available; calculated complement 1,290 (90.8%).
- PHCs with at least 4 beds: 1,310 of 1,421; 92.2% available; calculated complement 111 (7.8%).
- CHCs with all four specialists: 32 of 385; 8.3% available; calculated complement 353 (91.7%).
- CHCs with functional OT: 342 of 385; 88.8% available; calculated complement 43 (11.2%).
- CHCs with functional laboratory: 385 of 385; 100.0% available; calculated complement 0 (0.0%).
- CHCs with at least 30 beds: 372 of 385; 96.6% available; calculated complement 13 (3.4%).
- CHCs with functional X-ray: 200 of 385; 51.9% available; calculated complement 185 (48.1%).
- CHCs functioning as per IPHS norms: 349 of 385; 90.6% available; calculated complement 36 (9.4%).

## Tamil Nadu staffing examples (March 2018)

- Doctors at PHCs: 2,780 in position; 356 vacant / 3,136 sanctioned (11.4%); source-reported shortfall unavailable/marked *.
- Radiographers at CHCs: 92 in position; 154 vacant / 246 sanctioned (62.6%); source-reported shortfall 293 (76.1% of required).

## Accessibility evidence

RHS Tables 43–45 and 44 provide state-level rural population-per-facility, villages-per-facility, rural area, and radial-distance estimates. Table 43 uses Census 2011 rural population. These indicators can support state comparisons only. They are not district access measures, mapped catchments, road distances, or travel times. See EDA summary and state metric tables for observed values.

## Missing inputs and index readiness

- District-level facility type/count/operational status with stable identifiers and reporting date.
- District-level beds and workforce (required, sanctioned, in position, vacancies) with aligned definitions and period.
- District population denominator aligned to each period and historical district boundaries.
- Valid district geometry and facility coordinates/network travel data for geographic accessibility.

If these become available, the provided index method normalizes each selected indicator by min-max within one verified period and geography set, reverses direction for higher-is-better indicators, uses equal weights by default, and leaves any row with a missing essential input unscored. Weights can be supplied explicitly. The result is a relative infrastructure availability gap only, not care quality.

Interactive Plotly facility-capability and state workforce-vacancy charts are in reports/figures/.

The RHS source tables include an All India aggregate row in addition to 36 state/UT rows. The aggregate is retained in exported source-measure tables, excluded from state/UT comparisons and charts, and excluded from the ML state/UT profiles.
