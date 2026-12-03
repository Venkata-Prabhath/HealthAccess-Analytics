# Phase 2 — Data engineering and cleaning

## Work completed

- Created the expected `data/raw/`, `data/interim/`, `data/processed/`, and `src/` structure. The 42 original source files remain at the workspace root; identical source copies were placed in `data/raw/` so the pipeline has a canonical source directory. Hashes are recorded in the manifest.
- Added format readers for CSV, native Excel workbooks, SAS HTML tables distributed with an `.xls` suffix, and PDF tables using `pdfplumber` when available.
- Added reusable utilities for header cleanup, conservative state/district name normalization, explicit date/FY label normalization, recognized missing-value handling, strict numeric conversion, duplicate/key profiling, and guarded integration.
- Processed 35 CSV inputs into cleaned, typed CSV outputs while preserving source columns and adding standardized geography/period columns where available. Blank/`NA`/`N/A`/`NULL` values are normalized to missing; literal zero and `*` remain unchanged.
- Converted the five wide HMIS HTML reports to tidy long-form outputs with geography, level, indicator ID/name, source reporting-period label, raw value, numeric value when parseable, parse status, and report status date. The year labels remain historical; FY labels are not expanded into fabricated observation windows.
- A follow-up QA review confirmed the statewide HMIS tables contain 32 district rows plus a separate state aggregate. Aggregate classification now follows the source's leading underscore marker, so Vellore remains a district in the statewide table.
- Wrote ingestion, dataset manifest, and data quality logs. Duplicate rows are measured and retained; no source rows were removed.

## Outputs

- `data/interim/*_ingested.csv`: source-schema ingestion snapshots for CSV and HTML table inputs.
- `data/interim/ingestion_log.csv`: one status row per source file.
- `data/interim/data_quality_log.csv`: source hash, dimensions, missingness, types, duplicates, conversions and normalization notes.
- `data/interim/dataset_manifest.csv`: input/output mapping and source hashes.
- `data/processed/*_clean.csv`: cleaned versions of the 35 CSV files.
- `data/processed/*_long_clean.csv`: five HMIS reports in long form.

## Verification results

- Pipeline command: `python -m src.preprocessing.pipeline`.
- Sources discovered: 42. Structured files processed: 40 (35 CSV and 5 HMIS HTML tables). Processed outputs: 40. Quality log and manifest each contain 40 records; ingestion log contains 42.
- HMIS long-form output rows: `ALL.xls` 13,068; `ALL (1).xls` 11,880; `Child Health.xls` 3,498; `Maternal Health.xls` 3,696; `Other.xls` 2,376.
- Each HMIS output has zero blank indicator labels and zero duplicate rows for `(geography_raw, indicator_id, reporting_period_raw)`. Indicator IDs preserve source column order and distinguish any repeated labels. The statewide reports each contain 32 district labels plus the state aggregate; the Vellore extract contains its district aggregate and 29 subdistrict/urban-local-body labels.
- Tamil Nadu hospital-directory subset remains 2,399 rows across the audited 31 district labels; the cleaning pipeline preserves the raw category and count fields and does not infer government status from zero-coded values.
- All 42 source copies in `data/raw/` were created without overwriting existing targets. Source hashes are captured during pipeline runs.
- No cross-dataset analytical joins were performed. The integration utility blocks merges unless geography, reporting period, facility definition, aggregation level and key uniqueness are explicitly verified.

## Unresolved items

- Two PDFs are logged as `pending_or_error`; `pdfplumber` is absent and package downloads are blocked by network restrictions. Their sources remain untouched in both source locations. Page/table extraction must be rerun in an environment with the PDF dependency available.
- Native Excel ingestion is implemented with optional `openpyxl` and `xlrd` readers but was not exercised because the supplied `.xls` files are HTML exports.
- The collection still lacks aligned district-level infrastructure, workforce and population denominators. Cleaning does not resolve those analytical gaps.

## Next phase

Phase 3 can perform EDA only on supported historical state-level RHS measures and the historical district HMIS service indicators. District infrastructure comparisons, index construction, or current-condition claims remain unsupported until the missing aligned datasets are supplied.
