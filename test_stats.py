from datetime import UTC, date, datetime, timedelta

import pytest

from filingclock import stats
from filingclock.times import sec_open_on

NOW = datetime(2026, 3, 18, 20, 0, tzinfo=UTC)  # Wednesday, 4 pm in New York


def row(ticker, accepted):
    return {"ticker": ticker, "accepted_utc": accepted}


def test_half_hour_slots_and_the_market_session():
    rows = [
        row("A", "2026-03-17T13:30:00Z"),  # 9:30 am New York (EDT): the market opens
        row("A", "2026-03-17T19:59:00Z"),  # 3:59 pm: last minute of the session
        row("A", "2026-03-17T20:00:00Z"),  # 4:00 pm: the market has closed
        row("A", "2026-01-15T21:30:00Z"),  # winter: 4:30 pm
    ]
    counts = stats.half_hour_counts(rows, NOW, 90)
    assert counts[19] == 1 and counts[31] == 1 and counts[32] == 1 and counts[33] == 1
    assert 19 in stats.MARKET_SLOTS and 31 in stats.MARKET_SLOTS and 32 not in stats.MARKET_SLOTS
    assert sum(counts) == 4


def test_window_drops_old_filings():
    assert sum(stats.half_hour_counts([row("A", "2025-01-01T15:00:00Z")], NOW, 90)) == 0


def test_weekday_counts_skip_weekends_and_today():
    rows = [row("A", "2026-03-17T15:00:00Z"), row("A", "2026-03-17T16:00:00Z"), row("A", "2026-03-18T15:00:00Z")]
    history = stats.weekday_counts(rows, "A", NOW, 7)  # newest first: Tue 17 (2), Mon 16, Fri 13, Thu 12, Wed 11
    assert history == [2, 0, 0, 0, 0]
    assert stats.today_count(rows, "A", NOW) == 1


def test_percentile_puts_ties_in_the_middle():
    assert stats.percentile([0, 0, 0, 1], 1) == pytest.approx(87.5)
    assert stats.percentile([0, 0, 0, 1], 0) == pytest.approx(37.5)
    assert stats.percentile([5, 5], 5) == 50
    assert stats.percentile([], 3) is None


def stamped(gaps):
    """Filings for company A whose gaps (in minutes) are exactly `gaps`."""
    moment, rows = datetime(2026, 3, 10, 14, 0, tzinfo=UTC), []
    rows.append(row("A", moment.strftime("%Y-%m-%dT%H:%M:%SZ")))
    for gap in gaps:
        moment += timedelta(minutes=gap)
        rows.append(row("A", moment.strftime("%Y-%m-%dT%H:%M:%SZ")))
    return rows


def test_burstiness_matches_hand_calculation():
    # Twenty gaps: ten of 1 minute and ten of 19 minutes. Mean 10, spread 9, so B = (9 - 10) / (9 + 10).
    assert stats.burstiness(stamped([1] * 10 + [19] * 10), "A", NOW, 90) == pytest.approx(-1 / 19)


def test_regular_filings_score_minus_one_and_too_few_filings_score_nothing():
    assert stats.burstiness(stamped([60] * 25), "A", NOW, 90) == pytest.approx(-1.0)
    assert stats.burstiness(stamped([60] * 19), "A", NOW, 90) is None


def test_past_days_skip_holidays_and_stop_at_the_current_time():
    now = datetime(2027, 1, 4, 15, 0, tzinfo=UTC)  # Monday, 10 am in New York
    rows = [
        {"ticker": "AAPL", "accepted_utc": "2026-12-31T14:00:00Z"},  # 9 am, counts
        {"ticker": "AAPL", "accepted_utc": "2026-12-31T21:00:00Z"},  # 4 pm, too late in the day
    ]
    # the 4 days before: Jan 3 and 2 are a weekend, Jan 1 is a holiday, Dec 31 is left
    assert stats.weekday_counts(rows, "AAPL", now, 4) == [1]


def test_holiday_rules_work_for_later_years():
    closed = [
        date(2027, 12, 31),
        date(2028, 11, 23),
        date(2029, 5, 28),
    ]  # observed New Year, Thanksgiving, Memorial Day
    assert not any(sec_open_on(day) for day in closed)
    assert sec_open_on(date(2028, 1, 3))  # an ordinary Monday
