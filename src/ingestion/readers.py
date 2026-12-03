"""Input readers for CSV, spreadsheet-like files, and PDF tables.

Source files are never modified. Excel and PDF dependencies are optional so the
pipeline can report a clear status when a backend is unavailable.
"""
from __future__ import annotations

import csv
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

import pandas as pd


class _TableParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.tables: list[list[list[str]]] = []
        self.current_row: list[str] | None = None
        self.current_cell: list[str] | None = None
        self.current_colspan = 1
        self.headings: list[str] = []
        self._heading_tag: str | None = None
        self._heading_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in ("title", "h1", "h2", "h3"):
            self._heading_tag = tag
            self._heading_parts = []
        if tag == "table":
            self.tables.append([])
        elif tag == "tr":
            self.current_row = []
        elif tag in ("td", "th"):
            self.current_cell = []
            attrs_map = dict(attrs)
            try:
                self.current_colspan = max(1, int(attrs_map.get("colspan") or 1))
            except (TypeError, ValueError):
                self.current_colspan = 1

    def handle_data(self, data: str) -> None:
        if self.current_cell is not None:
            self.current_cell.append(data)
        if self._heading_tag is not None:
            self._heading_parts.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag in ("td", "th") and self.current_cell is not None:
            self.current_row = self.current_row or []
            value = " ".join("".join(self.current_cell).split())
            self.current_row.extend([value] * self.current_colspan)
            self.current_cell = None
            self.current_colspan = 1
        elif tag == "tr" and self.current_row is not None:
            if self.tables and self.current_row:
                self.tables[-1].append(self.current_row)
            self.current_row = None
        if tag == self._heading_tag and self._heading_tag is not None:
            self.headings.append(" ".join("".join(self._heading_parts).split()))
            self._heading_tag = None


def read_csv(path: Path) -> pd.DataFrame:
    """Read a source CSV without treating literal zero or note markers as NA."""
    return pd.read_csv(path, dtype="string", keep_default_na=False, encoding="utf-8-sig", on_bad_lines="error")


def read_html_table(path: Path) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Read the SAS HTML exports that were distributed with a misleading .xls suffix."""
    raw = path.read_bytes()
    parser = _TableParser()
    parser.feed(raw.decode("cp1252", errors="replace"))
    if not parser.tables or not parser.tables[0]:
        raise ValueError("HTML spreadsheet signature found but no non-empty table was parsed")
    table = parser.tables[0]
    width = max(len(row) for row in table)
    table = [row + [""] * (width - len(row)) for row in table]
    return pd.DataFrame(table, dtype="string"), {"headings": parser.headings, "table_count": len(parser.tables), "table_width": width}


def read_excel(path: Path) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Read one Excel sheet; HTML-with-.xls files are detected by content first."""
    prefix = path.read_bytes()[:4096].lstrip().lower()
    if prefix.startswith((b"<html", b"<!doctype html")):
        return read_html_table(path)
    try:
        sheets = pd.read_excel(path, sheet_name=None, dtype="string")
    except ImportError as exc:
        raise RuntimeError(f"Native Excel reader unavailable for {path.suffix}: {exc}") from exc
    if not sheets:
        raise ValueError("Workbook has no sheets")
    # Keep all sheets in separate outputs; never concatenate unlike sheet schemas.
    return sheets, {"sheet_names": list(sheets)}  # type: ignore[return-value]


def read_pdf_tables(path: Path) -> list[dict[str, Any]]:
    """Extract PDF tables with page/table references when pdfplumber is installed."""
    try:
        import pdfplumber  # type: ignore[import-not-found]
    except ImportError as exc:
        raise RuntimeError("PDF table extraction requires pdfplumber; source retained and logged") from exc
    tables: list[dict[str, Any]] = []
    with pdfplumber.open(path) as pdf:
        for page_number, page in enumerate(pdf.pages, start=1):
            for table_number, table in enumerate(page.extract_tables() or [], start=1):
                tables.append({"page": page_number, "table": table_number, "rows": table})
    return tables


def list_input_files(input_dir: Path) -> list[Path]:
    """Return recognized top-level source files in deterministic order."""
    suffixes = {".csv", ".xls", ".xlsx", ".pdf"}
    return sorted((p for p in input_dir.iterdir() if p.is_file() and p.suffix.lower() in suffixes), key=lambda p: p.name.casefold())
