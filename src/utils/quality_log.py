"""Append-only CSV quality logs for reproducible ingestion runs."""
from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable, Mapping


def write_rows(path: Path, rows: Iterable[Mapping[str, object]], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
