"""Time helpers. The SEC stamps every filing in UTC; people think in New York time."""

from __future__ import annotations

from datetime import UTC, datetime
from zoneinfo import ZoneInfo

NEW_YORK = ZoneInfo("America/New_York")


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
