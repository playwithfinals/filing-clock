"""Turns the numbers into what you read: the chart inputs and the live part of the README."""

from __future__ import annotations

from datetime import datetime

from . import stats
from .times import NEW_YORK, nice, parse_utc, sec_open_on

START, END = "<!-- live:start -->", "<!-- live:end -->"

FORM_WORDS = {
    "8-K": "company news",
    "10-Q": "quarterly report",
    "10-K": "yearly report",
    "4": "insider trade",
    "144": "plan to sell shares",
    "DEF 14A": "shareholder meeting info",
}
KINDS = [
    ("Company news (8-K)", {"8-K"}),
    ("Insider trades (Form 4)", {"4"}),
    ("Reports (10-Q, 10-K)", {"10-Q", "10-K"}),
    ("Plans to sell shares (144)", {"144"}),
]


def base_form(form: str) -> str:
    """'8-K/A' (an amended 8-K) counts as an 8-K."""
    return form.split("/")[0]


def who_counts(rows: list[dict], tickers: list[str], now: datetime, days: int) -> list[tuple[str, int]]:
    recent = stats.in_window(rows, now, days)
    counts = [(t, sum(1 for r in recent if r["ticker"] == t)) for t in tickers]
    return sorted(counts, key=lambda item: (-item[1], item[0]))


def kind_counts(rows: list[dict], now: datetime, days: int) -> list[tuple[str, int]]:
    recent = stats.in_window(rows, now, days)
    counts = []
    named = set()
    for label, forms in KINDS:
        named |= forms
        counts.append((label, sum(1 for r in recent if base_form(r["form"]) in forms)))
    counts.append(("Everything else", sum(1 for r in recent if base_form(r["form"]) not in named)))
    return counts


def cell(text) -> str:
    """Make text safe inside a markdown table cell."""
    out = " ".join(str(text).split())
    for char in "|[]`<>*_":
        out = out.replace(char, "\\" + char)
    return out


def what(form: str) -> str:
    words = FORM_WORDS.get(base_form(form))
    return f"{words} ({form})" if words else form


def latest_table(rows: list[dict], count: int = 10) -> str:
    lines = ["| New York time | Company | What | |", "|---|---|---|---|"]
    for row in rows[:count]:
        when = nice(parse_utc(row["accepted_utc"]).astimezone(NEW_YORK))
        link = f"[open]({row['url']})" if row["url"].startswith("https://www.sec.gov/Archives/") else ""
        lines.append(f"| {when} | {cell(row['ticker'])} | {cell(what(row['form']))} | {link} |")
    return "\n".join(lines)


def rhythm_word(value: float | None) -> str:
    if value is None:
        return "not enough filings yet"
    word = "bursty" if value >= 0.3 else "regular" if value <= -0.3 else "mixed"
    return f"{word} ({value:+.2f})"


def glance_table(
    rows: list[dict], companies: dict[str, tuple[int, str]], tickers: list[str], now: datetime, days: int
) -> str:
    sec_open = sec_open_on(now.astimezone(NEW_YORK).date())
    lines = [
        f"| Company | Last {days} days | Today | Today vs usual | Rhythm |",
        "|---|---|---|---|---|",
    ]
    for ticker, total in who_counts(rows, tickers, now, days):
        today = stats.today_count(rows, ticker, now)
        if not sec_open:
            usual = "SEC closed"
        elif today == 0:
            usual = "none yet"
        else:
            busier = stats.percentile(stats.weekday_counts(rows, ticker, now, days), today)
            usual = f"busier than {busier:.0f}% of days by this time"
        name = companies.get(ticker, (0, ""))[1]
        lines.append(
            f"| {cell(ticker)} ({cell(name)}) | {total} | {today} | {usual} | "
            f"{rhythm_word(stats.burstiness(rows, ticker, now, days))} |"
        )
    return "\n".join(lines)


def today_line(rows: list[dict], tickers: list[str], now: datetime) -> str:
    """How busy is today? One line, counted across all the watched companies."""
    if not sec_open_on(now.astimezone(NEW_YORK).date()):
        return "💤 SEC closed today"
    count = sum(stats.today_count(rows, t, now) for t in tickers)
    mood = "☀️ Calm day" if count < 5 else "🌤️ Normal day" if count < 15 else "⛈️ Filing storm"
    return f"{mood}: {count} filing{'' if count == 1 else 's'} so far today"


def live_block(
    rows: list[dict], companies: dict[str, tuple[int, str]], tickers: list[str], now: datetime, days: int
) -> str:
    if not rows:
        return "No filings stored yet. The first update fills this in."
    newest = rows[0]
    when = nice(parse_utc(newest["accepted_utc"]).astimezone(NEW_YORK))
    return "\n\n".join(
        [
            f"**Newest filing:** {cell(newest['ticker'])}, {cell(what(newest['form']))}, {when} New York time.",
            f"**Today in New York:** {now.astimezone(NEW_YORK):%A, %b %d, %Y}",
            today_line(rows, tickers, now),
            "**The latest filings**\n\n" + latest_table(rows),
            f"**The companies at a glance** (last {days} days)\n\n" + glance_table(rows, companies, tickers, now, days),
        ]
    )

def replace_block(readme: str, block: str) -> str | None:
    """Swap what sits between the two markers. None if the markers are missing."""
    start, end = readme.find(START), readme.find(END)
    if start == -1 or end == -1 or end < start:
        return None
    return readme[: start + len(START)] + "\n" + block + "\n" + readme[end:]
