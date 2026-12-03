"""Phase 2 reproducible ingestion and cleaning pipeline.

Run from the project root with: python -m src.preprocessing.pipeline
"""
from __future__ import annotations

import hashlib
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from src.ingestion.readers import list_input_files, read_csv, read_excel, read_pdf_tables
from src.preprocessing.standardize import (
    clean_header,
    clean_missing_values,
    coerce_strict_numeric_columns,
    make_unique_headers,
    normalize_district,
    normalize_place,
    normalize_state,
    standardize_period,
)
from src.preprocessing.validate import profile_frame
from src.utils.quality_log import write_rows


ROOT = Path(__file__).resolve().parents[2]
SUPPORTED = {".csv", ".xls", ".xlsx", ".pdf"}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def choose_input_dir(root: Path) -> Path:
    raw_dir = root / "data" / "raw"
    if raw_dir.exists() and list_input_files(raw_dir):
        return raw_dir
    # Phase 1 found the original files at the workspace root. Keep them in place.
    return root


def slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", value.casefold()).strip("_")


def convert_numeric_columns(frame: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    return coerce_strict_numeric_columns(frame)


def standardize_geography(frame: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    result = frame.copy()
    added: list[str] = []
    for source, target in (("State/UT", "state_standardized"), ("States/UT", "state_standardized"), ("State/UT/Division", "state_or_division_standardized"), ("State", "state_standardized"), ("District", "district_standardized")):
        if source in result.columns and target not in result.columns:
            fn = normalize_district if source == "District" else normalize_state
            result[target] = result[source].map(fn)
            added.append(target)
    # State/UT columns in coverage-band tables are categorical descriptors, not a unique state key.
    return result, added


def standardize_date_columns(frame: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    result = frame.copy()
    added: list[str] = []
    for column in list(result.columns):
        if re.search(r"reference\s*period|date|period", str(column), re.I):
            values = result[column].astype("string")
            parsed = values.map(standardize_period)
            result[f"{column}_standardized"] = parsed.map(lambda item: item["label"])
            added.append(f"{column}_standardized")
    return result, added


def clean_csv_source(path: Path, interim: Path, processed: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    frame = read_csv(path)
    original_headers = list(frame.columns)
    frame.columns = make_unique_headers(original_headers)
    frame = clean_missing_values(frame)
    frame, geo_cols = standardize_geography(frame)
    frame, date_cols = standardize_date_columns(frame)
    frame, numeric_cols = convert_numeric_columns(frame)
    exact_duplicates = int(frame.duplicated().sum()) if len(frame) else 0
    profile = profile_frame(frame, path.name)
    profile.update({
        "source_sha256": sha256(path),
        "source_bytes": path.stat().st_size,
        "numeric_columns_converted": ";".join(numeric_cols),
        "standardized_geography_columns": ";".join(geo_cols),
        "standardized_period_columns": ";".join(date_cols),
        "duplicate_rows_removed": 0,
        "notes": "Source rows retained; NA/N/A/NULL/blank normalized to missing; literal zero and * preserved.",
    })
    # Write an interim copy before derived normalization, preserving the source schema.
    raw_copy = read_csv(path)
    raw_copy.to_csv(interim / f"{path.stem}_ingested.csv", index=False, encoding="utf-8-sig")
    out = processed / f"{path.stem}_clean.csv"
    frame.to_csv(out, index=False, encoding="utf-8-sig")
    manifest = {"source_file": path.name, "source_sha256": profile["source_sha256"], "output_file": str(out.relative_to(ROOT)), "rows": len(frame), "columns": len(frame.columns), "status": "processed", "reporting_period": "retained in source columns; see audit inventory", "join_performed": False}
    return profile, manifest


def parse_value(value: object) -> tuple[str, str, str]:
    raw = "" if value is None or pd.isna(value) else str(value).strip()
    if not raw or raw.upper() in {"NA", "N/A", "NULL", "."}:
        return raw, "", "missing_or_suppressed"
    numeric = raw.replace(",", "").replace("%", "").strip()
    try:
        number = float(numeric)
        if number.is_integer():
            return raw, str(int(number)), "numeric"
        return raw, str(number), "numeric"
    except ValueError:
        return raw, "", "non_numeric_or_note"


def parse_hmis_html(path: Path, info: dict[str, Any], interim: Path, processed: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    table, _ = read_excel(path)
    if not isinstance(table, pd.DataFrame) or len(table) < 4 or table.shape[1] < 4:
        raise ValueError("HMIS HTML table does not match the expected three-header-row layout")
    width = table.shape[1]
    indicator_labels = list(table.iloc[1, 0:width - 2].astype("string"))
    period_labels = list(table.iloc[2, 0:width - 2].astype("string"))
    metric_width = width - 2
    if metric_width % 2:
        # Preserve unusual layouts, but record a validation warning.
        warning = f"odd metric column count ({metric_width}); values retained by observed headers"
    else:
        warning = ""
    headings = info.get("headings", [])
    status_dates = [h for h in headings if h.lower().startswith("status as on:")]
    out_rows: list[dict[str, Any]] = []
    for _, row in table.iloc[3:].iterrows():
        serial = str(row.iloc[0]).strip()
        place_raw = str(row.iloc[1]).strip()
        if not place_raw:
            continue
        # SAS uses a leading underscore for its summary row. A plain "Vellore"
        # is a district label in the statewide HMIS extract and must stay a district.
        is_aggregate = place_raw.startswith("_")
        if path.name == "ALL (1).xls":
            level = "district_aggregate" if is_aggregate else "block_or_urban_local_body"
            place_std = normalize_district(place_raw) if is_aggregate else normalize_place(place_raw)
        else:
            level = "state_aggregate" if is_aggregate else "district"
            place_std = normalize_state(place_raw.lstrip("_")) if is_aggregate else normalize_district(place_raw)
        for metric_idx in range(metric_width):
            value_idx = metric_idx + 2
            if value_idx >= width:
                break
            indicator = str(indicator_labels[metric_idx]).strip()
            period = str(period_labels[metric_idx]).strip()
            value_raw, value_numeric, status = parse_value(row.iloc[value_idx])
            out_rows.append({
                "source_file": path.name,
                "source_status_date": "; ".join(status_dates),
                "source_serial": serial,
                "geography_raw": place_raw,
                "geography_standardized": place_std,
                "geography_level": level,
                "indicator_id": f"{metric_idx // 2 + 1:03d}",
                "indicator": indicator,
                "reporting_period_raw": period,
                "reporting_period_standardized": standardize_period(period)["label"],
                "period_start_date": "",
                "period_end_date": "",
                "value_raw": value_raw,
                "value_numeric": value_numeric,
                "value_parse_status": status,
                "report_scope_note": "FY 2019-20 report states provisional April-September; comparison-period coverage not independently verified",
            })
    long_frame = pd.DataFrame(out_rows)
    if not long_frame.empty:
        long_frame["indicator"] = long_frame["indicator"].astype("string").str.strip()
    out = processed / f"{path.stem}_long_clean.csv"
    long_frame.to_csv(out, index=False, encoding="utf-8-sig")
    # Keep an extracted source table in interim for traceability, not as a changed source.
    table.to_csv(interim / f"{path.stem}_table_ingested.csv", index=False, header=False, encoding="utf-8-sig")
    quality = {
        "source_file": path.name,
        "rows": len(out_rows),
        "columns": len(long_frame.columns),
        "missing_cells": int(long_frame.isna().sum().sum()) if not long_frame.empty else 0,
        "missing_pct": round(100 * long_frame["value_parse_status"].isin(["missing_or_suppressed"]).mean(), 4) if not long_frame.empty else 0,
        "exact_duplicate_rows": int(long_frame.duplicated().sum()) if len(long_frame) else 0,
        "duplicate_key_counts": "",
        "column_types": str(dict(long_frame.dtypes.astype(str).value_counts())) if not long_frame.empty else "{}",
        "source_sha256": sha256(path),
        "source_bytes": path.stat().st_size,
        "numeric_columns_converted": "value_numeric",
        "standardized_geography_columns": "geography_standardized",
        "standardized_period_columns": "reporting_period_standardized",
        "duplicate_rows_removed": 0,
        "notes": "; ".join(x for x in [warning, "all indicator-period values retained", "report status date stored"] if x),
    }
    manifest = {"source_file": path.name, "source_sha256": quality["source_sha256"], "output_file": str(out.relative_to(ROOT)), "rows": len(out_rows), "columns": len(long_frame.columns), "status": "processed_as_long_HMIS", "reporting_period": "source labels preserved; period coverage warning included", "join_performed": False, "unique_indicators": int(long_frame.loc[long_frame["indicator"].astype("string").str.strip().ne(""), "indicator"].nunique()) if not long_frame.empty else 0}
    return quality, manifest


def main() -> int:
    input_dir = choose_input_dir(ROOT)
    interim = ROOT / "data" / "interim"
    processed = ROOT / "data" / "processed"
    interim.mkdir(parents=True, exist_ok=True)
    processed.mkdir(parents=True, exist_ok=True)
    quality_rows: list[dict[str, Any]] = []
    manifest_rows: list[dict[str, Any]] = []
    ingestion_rows: list[dict[str, Any]] = []
    for path in list_input_files(input_dir):
        try:
            if path.suffix.lower() == ".csv":
                quality, manifest = clean_csv_source(path, interim, processed)
                quality_rows.append(quality)
                manifest_rows.append(manifest)
                ingestion_rows.append({"source_file": path.name, "status": "processed", "details": "CSV parsed and validated"})
            elif path.suffix.lower() in (".xls", ".xlsx"):
                prefix = path.read_bytes()[:4096].lstrip().lower()
                if prefix.startswith((b"<html", b"<!doctype html")):
                    table, info = read_excel(path)
                    quality, manifest = parse_hmis_html(path, info, interim, processed)
                    quality_rows.append(quality)
                    manifest_rows.append(manifest)
                    ingestion_rows.append({"source_file": path.name, "status": "processed_as_html_HMIS", "details": f"{info.get('table_count',0)} table(s); headings={'; '.join(info.get('headings', []))}"})
                else:
                    loaded, info = read_excel(path)
                    for sheet_name, frame in loaded.items():
                        safe = slug(sheet_name)
                        frame.columns = make_unique_headers(list(frame.columns))
                        frame = clean_missing_values(frame)
                        frame, geo = standardize_geography(frame)
                        frame, periods = standardize_date_columns(frame)
                        frame, nums = convert_numeric_columns(frame)
                        out = processed / f"{path.stem}_{safe}_clean.csv"
                        frame.to_csv(out, index=False, encoding="utf-8-sig")
                        quality = profile_frame(frame, f"{path.name}::{sheet_name}")
                        quality.update({"source_sha256": sha256(path), "source_bytes": path.stat().st_size, "numeric_columns_converted": ";".join(nums), "standardized_geography_columns": ";".join(geo), "standardized_period_columns": ";".join(periods), "duplicate_rows_removed": 0, "notes": f"Workbook sheet retained separately: {sheet_name}"})
                        quality_rows.append(quality)
                        manifest_rows.append({"source_file": f"{path.name}::{sheet_name}", "source_sha256": sha256(path), "output_file": str(out.relative_to(ROOT)), "rows": len(frame), "columns": len(frame.columns), "status": "processed", "reporting_period": "retained in source columns", "join_performed": False})
                    ingestion_rows.append({"source_file": path.name, "status": "processed", "details": f"Native Excel workbook; sheets={', '.join(info['sheet_names'])}"})
            elif path.suffix.lower() == ".pdf":
                tables = read_pdf_tables(path)
                if not tables:
                    ingestion_rows.append({"source_file": path.name, "status": "no_tables_extracted", "details": "PDF opened but no tables detected; original retained"})
                    continue
                for item in tables:
                    rows = item["rows"] or []
                    safe = slug(path.stem)
                    out = interim / f"{safe}_page_{item['page']}_table_{item['table']}.csv"
                    pd.DataFrame(rows).to_csv(out, index=False, header=False, encoding="utf-8-sig")
                ingestion_rows.append({"source_file": path.name, "status": "tables_extracted", "details": f"{len(tables)} tables with page/table references"})
        except Exception as exc:
            ingestion_rows.append({"source_file": path.name, "status": "pending_or_error", "details": f"{type(exc).__name__}: {exc}"})
    quality_fields = ["source_file", "source_sha256", "source_bytes", "rows", "columns", "missing_cells", "missing_pct", "exact_duplicate_rows", "duplicate_key_counts", "column_types", "numeric_columns_converted", "standardized_geography_columns", "standardized_period_columns", "duplicate_rows_removed", "notes"]
    write_rows(interim / "data_quality_log.csv", quality_rows, quality_fields)
    write_rows(interim / "dataset_manifest.csv", manifest_rows, ["source_file", "source_sha256", "output_file", "rows", "columns", "status", "reporting_period", "join_performed", "unique_indicators"])
    write_rows(interim / "ingestion_log.csv", ingestion_rows, ["source_file", "status", "details"])
    processed_count = sum(row["status"].startswith("processed") for row in ingestion_rows)
    pending_count = sum(row["status"] == "pending_or_error" for row in ingestion_rows)
    print(f"Input directory: {input_dir}")
    print(f"Sources discovered: {len(ingestion_rows)}; processed sources: {processed_count}; pending/errors: {pending_count}")
    print(f"Cleaned outputs: {len(manifest_rows)}; PDF tables extracted: {sum(r['status']=='tables_extracted' for r in ingestion_rows)}")
    return 0 if pending_count == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
