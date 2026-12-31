"""The one command: fetch new filings, update the files, redraw the charts and the README."""

from __future__ import annotations

import argparse
import os
from datetime import UTC, datetime
from pathlib import Path

from . import charts, report, sec, stats, store

KEEP_DAYS = 180  # how long a filing stays in data/filings.csv
WINDOW_DAYS = 90  # how far back the charts and tables look


def read_watchlist(path: Path) -> list[str]:
    tickers: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        ticker = line.split("#")[0].strip().upper()
        if ticker and ticker not in tickers:
            tickers.append(ticker)
    if not tickers:
        raise sec.SecError(f"{path} has no tickers in it. Put one ticker per line, like AAPL.")
    return tickers


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_text(encoding="utf-8") != text:
        path.write_text(text, encoding="utf-8")


def warn(message: str) -> None:
    print(("::warning::" if os.environ.get("GITHUB_ACTIONS") else "warning: ") + message)


def update(root: Path, now: datetime | None = None, fetch=sec.fetch_json) -> int:
    """Returns 0 if all is well, 1 if the SEC could not be reached for any company."""
    now = now or datetime.now(UTC)
    tickers = read_watchlist(root / "watchlist.txt")
    data = root / "data"

    known = store.load_companies(data / "companies.csv")
    try:
        companies = sec.resolve(tickers, known, fetch)
    except sec.SecError as error:
        print(f"error: {error}")
        return 1
    for ticker in [t for t in tickers if t not in companies]:
        warn(f"{ticker} is not in the SEC ticker list, so it is skipped (check watchlist.txt)")
    tickers = [t for t in tickers if t in companies]

    fresh, failed = [], []
    for ticker in tickers:
        cik, _ = companies[ticker]
        try:
            rows = sec.recent_filings(fetch(sec.SUBMISSIONS_URL.format(cik=cik)), ticker, cik)
        except sec.SecError as error:
            failed.append(ticker)
            warn(f"{ticker}: {error}")
            continue
        fresh += rows
    if len(failed) == len(tickers):
        print("error: could not read any company. Nothing was changed.")
        return 1

    if any(known.get(t) != companies[t] for t in tickers):
        store.save_companies(data / "companies.csv", {**known, **companies})
    rows, added = store.merge(store.load_filings(data / "filings.csv"), fresh, now, KEEP_DAYS)
    store.save_filings(data / "filings.csv", rows)

    out = root / "charts"
    write_text(out / "clock.svg", charts.clock_svg(stats.half_hour_counts(rows, now, WINDOW_DAYS), WINDOW_DAYS))
    write_text(
        out / "who.svg",
        charts.bars_svg(
            "Who filed the most?",
            f"Filings per company, last {WINDOW_DAYS} days",
            report.who_counts(rows, tickers, now, WINDOW_DAYS),
        ),
    )
    write_text(
        out / "kinds.svg",
        charts.bars_svg(
            "What are they filing?",
            f"Filings by kind, last {WINDOW_DAYS} days",
            report.kind_counts(rows, now, WINDOW_DAYS),
            [charts.ORANGE, charts.BLUE, charts.BLUE, charts.BLUE, charts.GRID],
        ),
    )

    readme = root / "README.md"
    if readme.exists():
        block = report.live_block(rows, {**known, **companies}, tickers, now, WINDOW_DAYS)
        updated = report.replace_block(readme.read_text(encoding="utf-8"), block)
        if updated is None:
            warn("README.md has no live:start / live:end markers, so it was left alone")
        else:
            write_text(readme, updated)

    print(f"{len(tickers) - len(failed)} of {len(tickers)} companies read, {added} new filings, {len(rows)} stored")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="filingclock", description=__doc__)
    parser.add_argument("command", choices=["update"])
    parser.add_argument("--root", type=Path, default=Path("."), help="the project folder (default: here)")
    args = parser.parse_args(argv)
    try:
        sec.user_agent()
        return update(args.root)
    except sec.SecError as error:
        print(f"error: {error}")
        return 2
