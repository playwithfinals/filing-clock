"""The small bits of maths. Plain functions, no network, easy to read."""

from __future__ import annotations

from datetime import datetime, timedelta
from itertools import pairwise
from statistics import mean, pstdev

from .times import NEW_YORK, parse_utc, sec_open_on, stamp

# The regular stock market session is 9:30 am to 4:00 pm New York time (Nasdaq's trading schedule).
# In half-hour slots counted from midnight, that is slot 19 (9:30) up to slot 31 (3:30-4:00).
MARKET_SLOTS = range(19, 32)

# With only a few filings the burstiness number is pulled toward zero (Kim and Jo, 2016), so we wait
# until a company has at least this many gaps between filings before we show it.
MIN_GAPS = 20


def in_window(rows: list[dict], now: datetime, days: int) -> list[dict]:
    cutoff = stamp(now - timedelta(days=days))
    return [r for r in rows if r["accepted_utc"] >= cutoff]


def half_hour_counts(rows: list[dict], now: datetime, days: int) -> list[int]:
    """How many filings landed in each half hour of the New York day (48 slots)."""
    counts = [0] * 48
    for row in in_window(rows, now, days):
        local = parse_utc(row["accepted_utc"]).astimezone(NEW_YORK)
        counts[local.hour * 2 + local.minute // 30] += 1
    return counts


def weekday_counts(rows: list[dict], ticker: str, now: datetime, days: int) -> list[int]:
    """Filings for one company on each SEC working day in the `days` days before today (New York dates).
    Each day is counted only up to the current time of day, so it compares fairly with today so far."""
    local_now = now.astimezone(NEW_YORK)
    today = local_now.date()
    per_day: dict = {}
    for row in rows:
        if row["ticker"] == ticker:
            local = parse_utc(row["accepted_utc"]).astimezone(NEW_YORK)
            if local.time() <= local_now.time():
                per_day[local.date()] = per_day.get(local.date(), 0) + 1
    counts = []
    for back in range(1, days + 1):
        day = today - timedelta(days=back)
        if sec_open_on(day):
            counts.append(per_day.get(day, 0))
    return counts


def today_count(rows: list[dict], ticker: str, now: datetime) -> int:
    today = now.astimezone(NEW_YORK).date()
    return sum(
        1 for r in rows if r["ticker"] == ticker and parse_utc(r["accepted_utc"]).astimezone(NEW_YORK).date() == today
    )


def percentile(history: list[int], value: int) -> float | None:
    """Where does `value` sit among past days? 0 = quieter than all of them, 100 = busier than all.
    Days that tie count half, so a normal day lands near 50."""
    if not history:
        return None
    below = sum(1 for h in history if h < value)
    equal = sum(1 for h in history if h == value)
    return 100 * (below + 0.5 * equal) / len(history)


def burstiness(rows: list[dict], ticker: str, now: datetime, days: int) -> float | None:
    """Do a company's filings arrive in bursts? B = (sigma - mu) / (sigma + mu) of the gaps between
    filings (Goh and Barabasi, 2008). -1 is perfectly regular, 0 is random, +1 is extremely bursty."""
    times = sorted(parse_utc(r["accepted_utc"]) for r in in_window(rows, now, days) if r["ticker"] == ticker)
    gaps = [(b - a).total_seconds() / 60 for a, b in pairwise(times)]
    if len(gaps) < MIN_GAPS:
        return None
    mu, sigma = mean(gaps), pstdev(gaps)
    return (sigma - mu) / (sigma + mu) if sigma + mu > 0 else None
