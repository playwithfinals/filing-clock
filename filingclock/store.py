"""Our own small database: two CSV files that live in the repo."""

from __future__ import annotations

import csv
import os
from datetime import datetime, timedelta
from pathlib import Path

from .times import stamp

FILING_COLUMNS = ("accession", "ticker", "form", "accepted_utc", "description", "items", "url")
COMPANY_COLUMNS = ("ticker", "cik", "name")


def _read(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _write(path: Path, columns: tuple[str, ...], rows: list[dict]) -> None:
    """Write to a temp file first, so a crash can never leave a half-written file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    with open(temp, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    os.replace(temp, path)


def load_filings(path: Path) -> list[dict]:
    return _read(path)


def save_filings(path: Path, rows: list[dict]) -> None:
    _write(path, FILING_COLUMNS, rows)


def load_companies(path: Path) -> dict[str, tuple[int, str]]:
    return {r["ticker"]: (int(r["cik"]), r["name"]) for r in _read(path)}


def save_companies(path: Path, companies: dict[str, tuple[int, str]]) -> None:
    rows = [{"ticker": t, "cik": c, "name": n} for t, (c, n) in sorted(companies.items())]
    _write(path, COMPANY_COLUMNS, rows)


def merge(old: list[dict], new: list[dict], now: datetime, keep_days: int) -> tuple[list[dict], int]:
    """Add new filings (never twice: the accession number is unique), drop the very old ones.
    Returns the rows, newest first, and how many were really new."""
    cutoff = stamp(now - timedelta(days=keep_days))
    rows = {r["accession"]: r for r in old if r["accepted_utc"] >= cutoff}
    added = 0
    for row in new:
        if row["accepted_utc"] >= cutoff and row["accession"] not in rows:
            rows[row["accession"]] = row
            added += 1
    ordered = sorted(rows.values(), key=lambda r: (r["accepted_utc"], r["accession"]), reverse=True)
    return ordered, added
