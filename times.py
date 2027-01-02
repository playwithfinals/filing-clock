"""Time helpers. The SEC stamps every filing in UTC; people think in New York time."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo

NEW_YORK = ZoneInfo("America/New_York")

# One-off days the government closed by special order. No rule can predict these. Missing one
# breaks nothing: that day just counts as a quiet working day.
EXTRA_CLOSURES = {date(2026, 12, 24)}


def _weekday_of_month(year: int, month: int, weekday: int, n: int) -> date:
    """The n-th weekday of a month (Monday is 0). For example, the 3rd Monday of January."""
    first = date(year, month, 1)
    return first + timedelta(days=(weekday - first.weekday()) % 7 + 7 * (n - 1))


def sec_holidays(year: int) -> set[date]:
    """US federal holidays, when the SEC's filing system is closed, worked out for any year."""
    fixed = [date(year, 1, 1), date(year, 6, 19), date(year, 7, 4), date(year, 11, 11), date(year, 12, 25)]
    # A holiday on a Saturday is taken on Friday, and on a Sunday it is taken on Monday.
    days = {d + timedelta(days={5: -1, 6: 1}.get(d.weekday(), 0)) for d in fixed}
    # Next New Year's Day on a Saturday closes Dec 31 of this year.
    if date(year + 1, 1, 1).weekday() == 5:
        days.add(date(year, 12, 31))
    return days | {
        _weekday_of_month(year, 1, 0, 3),  # Martin Luther King Jr. Day
        _weekday_of_month(year, 2, 0, 3),  # Washington's Birthday
        _weekday_of_month(year, 6, 0, 1) - timedelta(days=7),  # Memorial Day: last Monday of May
        _weekday_of_month(year, 9, 0, 1),  # Labor Day
        _weekday_of_month(year, 10, 0, 2),  # Columbus Day
        _weekday_of_month(year, 11, 3, 4),  # Thanksgiving
    }


def sec_open_on(day: date) -> bool:
    return day.weekday() < 5 and day not in sec_holidays(day.year) | EXTRA_CLOSURES


def parse_utc(text: str) -> datetime:
    """'2026-03-16T16:04:44.000Z' -> an aware UTC datetime."""
    return datetime.fromisoformat(text).astimezone(UTC)


def stamp(moment: datetime) -> str:
    """The one text format we store: '2026-03-16T16:04:44Z'."""
    return moment.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def to_new_york(text: str) -> datetime:
    return parse_utc(text).astimezone(NEW_YORK)


def nice(moment: datetime) -> str:
    """'Mar 16, 12:04 pm'"""
    hour = moment.hour % 12 or 12
    return f"{moment:%b} {moment.day}, {hour}:{moment.minute:02d} {'am' if moment.hour < 12 else 'pm'}"
