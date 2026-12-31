from datetime import UTC, datetime

from filingclock import store

NOW = datetime(2026, 3, 18, 20, 0, tzinfo=UTC)


def filing(accession, accepted, ticker="A"):
    return {
        "accession": accession,
        "ticker": ticker,
        "form": "8-K",
        "accepted_utc": accepted,
        "description": "d",
        "items": "",
        "url": "u",
    }


def test_merge_never_stores_a_filing_twice_and_sorts_newest_first():
    old = [filing("1", "2026-03-10T15:00:00Z")]
    new = [
        filing("1", "2026-03-10T15:00:00Z"),
        filing("2", "2026-03-12T15:00:00Z"),
        filing("3", "2026-03-11T15:00:00Z"),
    ]
    rows, added = store.merge(old, new, NOW, 180)
    assert [r["accession"] for r in rows] == ["2", "3", "1"] and added == 2


def test_merge_drops_old_filings_and_does_not_count_them_as_new():
    old = [filing("old", "2025-01-01T15:00:00Z")]
    rows, added = store.merge(old, [filing("older", "2024-01-01T15:00:00Z")], NOW, 180)
    assert rows == [] and added == 0


def test_a_failed_company_keeps_its_old_rows():
    old = [filing("1", "2026-03-10T15:00:00Z", "A"), filing("2", "2026-03-10T16:00:00Z", "B")]
    rows, _ = store.merge(old, [filing("3", "2026-03-11T15:00:00Z", "A")], NOW, 180)
    assert {r["ticker"] for r in rows} == {"A", "B"}


def test_files_round_trip_awkward_text_and_leave_no_temp_file(tmp_path):
    path = tmp_path / "data" / "filings.csv"
    rows = [{**filing("1", "2026-03-10T15:00:00Z"), "description": 'has, a comma, "quotes" and\na newline'}]
    store.save_filings(path, rows)
    assert store.load_filings(path) == rows
    assert [p.name for p in path.parent.iterdir()] == ["filings.csv"]
    assert store.load_filings(tmp_path / "missing.csv") == []


def test_companies_round_trip(tmp_path):
    path = tmp_path / "companies.csv"
    store.save_companies(path, {"NVDA": (1045810, "NVIDIA CORP"), "AAPL": (320193, "Apple Inc.")})
    assert store.load_companies(path) == {"AAPL": (320193, "Apple Inc."), "NVDA": (1045810, "NVIDIA CORP")}
