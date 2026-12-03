# Phase 1 ? Data quality report

## Scope and method

Audited 42 recognized files at workspace root because `data/raw/` is absent. CSVs were read as delimited text; `.xls`-named files were parsed as HTML using their actual contents. Missing percentage counts only blank, `NA`, `N/A`, and `NULL` tokens (HTML tables additionally count `.`). Literal `0` is retained as a value in those percentages, but flagged as a possible missing-value sentinel in the hospital directory. PDFs were signature/metadata inspected only.

## Findings

### Format and schema

- 35 CSV files parse as tabular data; their row counts range from 36 to 30,273. Numeric values are represented as strings at source; counts/rates need typed conversion and footnote-aware missing-value handling. No exact full-row duplicates were detected in these CSVs.
- Five `.xls` files are HTML/SAS output tables, not native Excel workbooks: 198 indicators in each all-indicator report, plus separate 56-indicator maternal, 53-indicator child-health, and 36-indicator other-service tables.
- `ALL.xls` and the named Tamil Nadu HMIS files share reporting geography and period; they overlap thematically and should be reconciled at indicator/year/district level before combining. The district aggregate is `_Tamil Nadu`; individual rows reflect 32 districts in the historical reporting schema.
- `ALL (1).xls` is titled as Vellore, has a Vellore aggregate plus 29 block/urban local-body rows, and represents a finer granularity than the statewide extracts. Its indicators and status date overlap the wider HMIS collection; retain as a separate snapshot until reconciliation.
- Two PDFs have no extracted pages, schemas, or tables in this environment. The RHS filename implies 2019?20. The other filename implies April?June 2020 and its PDF metadata says Microsoft Excel 2010/author ?lenovo?; publisher and geography are unverified. Do not use either PDF analytically until extracted and page/table references recorded.

### Missingness and special values

- Across RHS and comparative tables, missing-token percentages range from 0.19% to 46.53%; Table 34 is highest (46.53%), followed by Table 23B (27.93%), Comparative Statement 8 (26.13%), Comparative Statement 6 (25.05%), Table 32 (23.72%), Table 19 (23.12%), Table 11 (20.54%), and Table 28 (17.57%).
- `NA` and `*` are frequent in staffing and vacancy tables. Asterisk appears to mark explanatory footnotes in some tables, so distinguish notes from missing observations and read footnotes before numeric conversion.
- The directory has 30,273 rows and 48 columns. 79.04% of all cells are blank or literal `0`; these `0`s are likely default/unknown in many fields and cannot be assumed to mean measured zero. Hospital category is `0` for 28,233/30,273 (93.3%) rows; care type is `0` for 28,328/30,273 (93.6%). In Tamil Nadu, 2,280/2,399 rows have category `0`, only 20 are explicitly coded `Public/ Government`, and only six have nonzero beds; doctor counts are all blank/zero. This is not a validated government-hospital or staffing inventory.
- Directory contains 191 repeated hospital-name/district/address keys, requiring entity review. There are no exact duplicate full rows. Coordinates, IDs, zeros, category codes, and repeated facilities need validation before mapping or deduplication.

### Geography, keys, and comparability

- RHS-family and comparative CSVs are primarily India-wide state/UT aggregates (typically 37 records). Population coverage tables are arranged by coverage band and state, so they are not row-compatible with standard state tables.
- HMIS reports contain state totals and district aggregates but are from 2019?20 provisional April?September, with prior-year comparison columns and update dates in Oct/Nov 2020. District boundaries/names correspond to a historical 32-district schema, not current Tamil Nadu district geography.
- There is no district-level population denominator table. Census 2011 rural population coverage / area / village averages are available only as state-level RHS estimates; the 2013 bed file includes provisional/projected population at state/India level. Neither supports current district-level per-capita metrics.
- Workforce and infrastructure RHS tables are state-level. District-level workforce/facility counts are not available from the readable RHS CSVs. The facility directory contains district labels but cannot safely fill that gap due to weak classification and unknown freshness.
- Joining statewide infrastructure to HMIS district utilization would be invalid without district disaggregation. Joining current district populations to 2019?20 HMIS requires vintage/boundary harmonization.

### Duplicate and overlap handling

- No datasets were discarded. All source files remain in place.
- The HMIS aggregate and thematic HTML tables overlap substantially in subject and period; use the aggregate report as a source candidate and validate exact indicator/year value equivalence before choosing one representation.
- RHS 2018 tables and Comparative Statements 12?15 overlap on SC/PHC/CHC counts, facility building conditions, staffing, and 2017/2018 comparisons. Tables are not presumed duplicates; compare identical definitions and dates before selecting a canonical measure.
- The 2013 hospital beds file and RHS 2018 facility tables are different vintages/definitions and should not be concatenated as a time series without confirming scope and comparability.
- Hospital directory repeats 191 likely entity keys (name + district + first-line address) but exact duplicate rows = 0; no rows were removed.

## Missing-data percentages by file

| File | Rows ? columns | Missing % | Notes |
|---|---:|---:|---|
| `ALL (1).xls` | 30 ? 398 | 20.87% | HTML/SAS table saved with .xls extension; not a native Excel workbook; one table and no workbook sheets; 198 indicator rows represented across 396 value/year columns; 20.9% value cells blank/NA/dot by simple token count; report labels indicators under compilation |
| `ALL.xls` | 33 ? 398 | 4.93% | HTML/SAS table saved with .xls extension; not a native Excel workbook; one table and no workbook sheets; 198 indicator rows represented across 396 value/year columns; 4.9% value cells blank/NA/dot by simple token count; report labels indicators under compilation |
| `Child Health.xls` | 33 ? 108 | 0.36% | HTML/SAS table saved with .xls extension; not a native Excel workbook; one table and no workbook sheets; 53 indicator rows represented across 106 value/year columns; 0.4% value cells blank/NA/dot by simple token count |
| `Comparative_Statement_11.csv` | 37 ? 15 | 20.54% | asterisk footnote markers appear in cells; NA/N/A tokens present |
| `Comparative_Statement_12.csv` | 37 ? 8 | 0.34% | NA/N/A tokens present |
| `Comparative_Statement_13.csv` | 37 ? 14 | 0.19% | NA/N/A tokens present |
| `Comparative_Statement_14.csv` | 37 ? 8 | 0.34% | NA/N/A tokens present |
| `Comparative_Statement_15.csv` | 37 ? 10 | 0.27% | NA/N/A tokens present |
| `Comparative_Statement_2.csv` | 37 ? 11 | 5.65% | NA/N/A tokens present |
| `Comparative_Statement_4.csv` | 37 ? 11 | 4.91% | NA/N/A tokens present |
| `Comparative_Statement_6.csv` | 37 ? 15 | 25.05% | asterisk footnote markers appear in cells; NA/N/A tokens present |
| `Comparative_Statement_8.csv` | 37 ? 15 | 26.13% | asterisk footnote markers appear in cells; NA/N/A tokens present |
| `govthospitalbeds2013jan.csv` | 36 ? 11 | 0.51% | NA/N/A tokens present |
| `Health_Familiar_Statistics_2018_Table_13.csv` | 37 ? 9 | 11.41% | asterisk footnote markers appear in cells; NA/N/A tokens present |
| `Health_Familiar_Statistics_2018_Table_17.csv` | 37 ? 8 | 15.20% | asterisk footnote markers appear in cells; NA/N/A tokens present |
| `Health_Familiar_Statistics_2018_Table_19.csv` | 37 ? 9 | 23.12% | asterisk footnote markers appear in cells; NA/N/A tokens present |
| `Health_Familiar_Statistics_2018_Table_23.csv` | 37 ? 3 | 0.90% | NA/N/A tokens present |
| `Health_Familiar_Statistics_2018_Table_23B.csv` | 37 ? 9 | 27.93% | asterisk footnote markers appear in cells; NA/N/A tokens present |
| `Health_Familiar_Statistics_2018_Table_28.csv` | 37 ? 8 | 17.57% | asterisk footnote markers appear in cells; NA/N/A tokens present |
| `Health_Familiar_Statistics_2018_Table_32.csv` | 37 ? 9 | 23.72% | asterisk footnote markers appear in cells; NA/N/A tokens present |
| `Health_Familiar_Statistics_2018_Table_34.csv` | 37 ? 14 | 46.53% | asterisk footnote markers appear in cells; NA/N/A tokens present |
| `Health_Familiar_Statistics_2018_Table_35A.csv` | 37 ? 8 | 1.01% | NA/N/A tokens present |
| `Health_Familiar_Statistics_2018_Table_35B.csv` | 37 ? 9 | 0.90% | NA/N/A tokens present |
| `Health_Familiar_Statistics_2018_Table_36A.csv` | 37 ? 11 | 0.25% | NA/N/A tokens present |
| `Health_Familiar_Statistics_2018_Table_36C.csv` | 37 ? 6 | 1.35% | NA/N/A tokens present |
| `Health_Familiar_Statistics_2018_Table_37A.csv` | 37 ? 11 | 0.25% | NA/N/A tokens present |
| `Health_Familiar_Statistics_2018_Table_37B.csv` | 37 ? 11 | 1.23% | NA/N/A tokens present |
| `Health_Familiar_Statistics_2018_Table_40.csv` | 37 ? 4 | 0.68% | NA/N/A tokens present |
| `Health_Familiar_Statistics_2018_Table_41.csv` | 36 ? 4 | 0.69% | NA/N/A tokens present |
| `Health_Familiar_Statistics_2018_Table_42.csv` | 36 ? 4 | 2.08% | NA/N/A tokens present |
| `Health_Familiar_Statistics_2018_Table_43.csv` | 37 ? 5 | 2.16% | NA/N/A tokens present |
| `Health_Familiar_Statistics_2018_Table_44.csv` | 37 ? 8 | 4.39% | NA/N/A tokens present |
| `Health_Familiar_Statistics_2018_Table_45.csv` | 37 ? 7 | 2.70% | NA/N/A tokens present |
| `Health_Familiar_Statistics_2018_Table_47.csv` | 37 ? 7 | 14.67% | asterisk footnote markers appear in cells; NA/N/A tokens present |
| `Health_Familiar_Statistics_2018_Table_49.csv` | 37 ? 7 | 0.39% | NA/N/A tokens present |
| `Health_Familiar_Statistics_2018_Table_52.csv` | 37 ? 10 | 2.43% | NA/N/A tokens present |
| `Health_Familiar_Statistics_2018_Table_53.csv` | 37 ? 11 | 2.46% | NA/N/A tokens present |
| `hospital_directory.csv` | 30273 ? 48 | 2.38% | asterisk footnote markers appear in cells; NA/N/A tokens present; 79.0% cells blank or literal 0 (0 may be a placeholder); 191 repeated hospital-name/district/address keys; requires entity review; Tamil Nadu: 2399 rows across 31 district labels; only 20 explicitly coded Public/Government |
| `Maternal Health.xls` | 33 ? 114 | 5.37% | HTML/SAS table saved with .xls extension; not a native Excel workbook; one table and no workbook sheets; 56 indicator rows represented across 112 value/year columns; 5.4% value cells blank/NA/dot by simple token count |
| `Other.xls` | 33 ? 74 | 5.49% | HTML/SAS table saved with .xls extension; not a native Excel workbook; one table and no workbook sheets; 36 indicator rows represented across 72 value/year columns; 5.5% value cells blank/NA/dot by simple token count |
| `National cumulative number and percentage daily data items_four time points_April- June 2020.pdf` | Not extracted | Not measurable | PDF opens with %PDF signature and is non-empty. No PDF text/table extraction or renderer is installed; installable packages were inaccessible because network access is blocked. Content, tables, pages, geography, missingness, and duplicates remain unverified. |
| `RHS 2019-20.pdf` | Not extracted | Not measurable | PDF opens with %PDF signature and is non-empty. No PDF text/table extraction or renderer is installed; installable packages were inaccessible because network access is blocked. Content, tables, pages, geography, missingness, and duplicates remain unverified. |
