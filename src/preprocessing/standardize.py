"""Conservative geography, header, missing-token, and period standardization."""
from __future__ import annotations

import re
from datetime import date, datetime

import pandas as pd


STATE_ALIASES = {
    "orissa": "Odisha",
    "uttaranchal": "Uttarakhand",
    "tamilnadu": "Tamil Nadu",
    "pondicherry": "Puducherry",
    "nct of delhi": "Delhi",
    "delhi (nct)": "Delhi",
    "jammu and kashmir": "Jammu & Kashmir",
    "andaman & nicobar islands": "Andaman and Nicobar Islands",
}

DISTRICT_ALIASES = {
    "tuticorin": "Thoothukudi",
    "toothukudi": "Thoothukudi",
    "toothukudi district": "Thoothukudi",
    "thoothukudi district": "Thoothukudi",
    "nilgiris": "The Nilgiris",
    "the nilgiris district": "The Nilgiris",
    "tiruchirapalli": "Tiruchirappalli",
    "kancheepuram": "Kanchipuram",
    "thiruvallur": "Tiruvallur",
    "thiruvarur": "Tiruvarur",
    "tiruvanamalai": "Tiruvannamalai",
}

MISSING_TOKENS = {"", "NA", "N/A", "NULL"}


def clean_header(value: object) -> str:
    return re.sub(r"\s+", " ", str(value).replace("\ufeff", "")).strip()


def make_unique_headers(values: list[object]) -> list[str]:
    seen: dict[str, int] = {}
    result: list[str] = []
    for value in values:
        base = clean_header(value) or "unnamed"
        count = seen.get(base, 0) + 1
        seen[base] = count
        result.append(base if count == 1 else f"{base}__{count}")
    return result


def normalize_state(value: object) -> str:
    if value is None or pd.isna(value):
        return ""
    raw = re.sub(r"\s+", " ", str(value)).strip()
    if raw.upper() in MISSING_TOKENS:
        return ""
    return STATE_ALIASES.get(raw.casefold(), raw.title())


def normalize_district(value: object) -> str:
    if value is None or pd.isna(value):
        return ""
    raw = re.sub(r"\s+", " ", str(value)).strip().lstrip("_").strip()
    if raw.upper() in MISSING_TOKENS or raw == "0":
        return ""
    return DISTRICT_ALIASES.get(raw.casefold(), raw.title())


def normalize_place(value: object) -> str:
    """Normalize casing/spacing only; do not convert historical boundaries."""
    if value is None or pd.isna(value):
        return ""
    raw = re.sub(r"\s+", " ", str(value)).strip().lstrip("_").strip()
    if raw.upper() in MISSING_TOKENS or raw == "0":
        return ""
    return raw.title()


def standardize_period(value: object) -> dict[str, str]:
    """Normalize an explicit date or retain an FY label without inventing coverage dates."""
    if value is None or pd.isna(value):
        return {"raw": "", "label": "", "start": "", "end": "", "precision": "unknown"}
    raw = re.sub(r"\s+", " ", str(value)).strip()
    if not raw:
        return {"raw": "", "label": "", "start": "", "end": "", "precision": "unknown"}
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%m/%d/%Y", "%d-%b-%Y"):
        try:
            dt = datetime.strptime(raw, fmt).date()
            iso = dt.isoformat()
            return {"raw": raw, "label": iso, "start": iso, "end": iso, "precision": "day"}
        except ValueError:
            pass
    fy = re.search(r"(?:FY\s*)?(20\d{2})\s*[-/–]\s*(\d{2}|20\d{2})", raw, re.I)
    if fy:
        year = int(fy.group(1))
        endyear = int(fy.group(2))
        if endyear < 100:
            endyear += (year // 100) * 100
        return {"raw": raw, "label": f"FY {year}-{str(endyear)[-2:]}", "start": "", "end": "", "precision": "fiscal-year label; observation coverage retained from source"}
    return {"raw": raw, "label": raw, "start": "", "end": "", "precision": "source label"}


def clean_missing_values(frame: pd.DataFrame) -> pd.DataFrame:
    """Convert recognized missing tokens to pandas NA; preserve '*' and literal zero."""
    result = frame.copy()
    for col in result.columns:
        result[col] = result[col].map(lambda x: pd.NA if str(x).strip().upper() in MISSING_TOKENS else x)
    return result


def coerce_strict_numeric_columns(frame: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Convert only columns whose non-missing values all parse as numbers.

    Footnote markers and coded text stay intact; literal zeros are never reinterpreted.
    """
    result = frame.copy()
    converted: list[str] = []
    for col in result.columns:
        s = result[col]
        nonmissing = s.dropna().astype("string").str.strip()
        if nonmissing.empty:
            continue
        candidate = nonmissing.str.replace(",", "", regex=False).str.replace("%", "", regex=False)
        parsed = pd.to_numeric(candidate, errors="coerce")
        if parsed.notna().all():
            all_candidate = s.astype("string").str.strip().str.replace(",", "", regex=False).str.replace("%", "", regex=False)
            result[col] = pd.to_numeric(all_candidate, errors="coerce")
            converted.append(col)
    return result, converted
