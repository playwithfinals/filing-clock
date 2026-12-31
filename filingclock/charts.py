"""Charts as plain SVG text. No plotting library needed, and GitHub shows SVGs right in the README."""

from __future__ import annotations

import math
from xml.sax.saxutils import escape

from .stats import MARKET_SLOTS

FONT = "-apple-system, 'Segoe UI', Helvetica, Arial, 'DejaVu Sans', sans-serif"
BACKGROUND, BORDER, TEXT, MUTED, GRID = "#0d1117", "#30363d", "#e6edf3", "#8b949e", "#21262d"
BLUE, ORANGE = "#58a6ff", "#f0883e"
HOUR_LABELS = {0: "12 am", 3: "3 am", 6: "6 am", 9: "9 am", 12: "noon", 15: "3 pm", 18: "6 pm", 21: "9 pm"}


def _text(x, y, content, size=13, fill=TEXT, anchor="start", weight="normal") -> str:
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" fill="{fill}" '
        f'text-anchor="{anchor}" font-weight="{weight}">{escape(str(content))}</text>'
    )


def _svg(width: int, height: int, title: str, description: str, body: list[str]) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" '
        f'height="{height}" role="img" aria-labelledby="t d">\n'
        f'<title id="t">{escape(title)}</title>\n<desc id="d">{escape(description)}</desc>\n'
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="12" fill="{BACKGROUND}" '
        f'stroke="{BORDER}"/>\n' + "\n".join(body) + "\n</svg>\n"
    )


def clock_svg(counts: list[int], days: int) -> str:
    """A 24-hour clock face. Each of the 48 bars is one half hour; a longer bar means more filings."""
    cx, cy, inner, outer = 360.0, 400.0, 90.0, 250.0
    peak = max(counts) or 1

    def point(radius: float, angle: float) -> str:
        return f"{cx + radius * math.sin(angle):.1f} {cy - radius * math.cos(angle):.1f}"

    body = [
        _text(28, 42, "When do big companies talk to the SEC?", 22, weight="bold"),
        _text(28, 66, f"Filings per half hour, New York time, last {days} days", 13, MUTED),
        f'<circle cx="{cx}" cy="{cy}" r="{inner}" fill="none" stroke="{BORDER}"/>',
        f'<circle cx="{cx}" cy="{cy}" r="{outer}" fill="none" stroke="{GRID}" stroke-dasharray="3 5"/>',
    ]
    for slot, count in enumerate(counts):
        start, end = math.radians(slot * 7.5 + 0.5), math.radians((slot + 1) * 7.5 - 0.5)
        length = 3.0 if count == 0 else 6.0 + (outer - inner - 6.0) * count / peak
        color = GRID if count == 0 else (ORANGE if slot in MARKET_SLOTS else BLUE)
        r = inner + length
        body.append(
            f'<path d="M {point(inner, start)} L {point(r, start)} A {r:.1f} {r:.1f} 0 0 1 {point(r, end)} '
            f'L {point(inner, end)} A {inner} {inner} 0 0 0 {point(inner, start)} Z" fill="{color}"/>'
        )
    for hour, label in HOUR_LABELS.items():
        angle = math.radians(hour * 15)
        body.append(
            _text(
                cx + (outer + 26) * math.sin(angle), cy - (outer + 26) * math.cos(angle) + 5, label, 13, MUTED, "middle"
            )
        )
    body += [
        _text(cx, cy - 16, "New York", 12, MUTED, "middle"),
        _text(cx, cy + 16, sum(counts), 34, TEXT, "middle", "bold"),
        _text(cx, cy + 36, "filings", 12, MUTED, "middle"),
        f'<rect x="28" y="716" width="14" height="14" rx="3" fill="{ORANGE}"/>',
        _text(50, 728, "stock market open (9:30 am to 4 pm)", 13, MUTED),
        f'<rect x="330" y="716" width="14" height="14" rx="3" fill="{BLUE}"/>',
        _text(352, 728, "market closed", 13, MUTED),
    ]
    return _svg(720, 750, "Filings by time of day", f"A 24-hour clock of {sum(counts)} SEC filings.", body)


def bars_svg(title: str, subtitle: str, items: list[tuple[str, int]], colors: list[str] | None = None) -> str:
    """Horizontal bars, biggest first. `items` is [(label, number), ...]."""
    row, top, label_edge, bar_left, bar_width = 32, 96, 214, 226, 400
    peak = max((n for _, n in items), default=0) or 1
    body = [_text(28, 42, title, 22, weight="bold"), _text(28, 66, subtitle, 13, MUTED)]
    if not items:
        body.append(_text(28, top + 20, "Nothing here yet.", 14, MUTED))
    for i, (label, number) in enumerate(items):
        y = top + i * row
        width = max(2.0, bar_width * number / peak) if number else 2.0
        color = colors[i] if colors else BLUE
        body += [
            _text(label_edge, y + 17, label, 14, TEXT, "end"),
            f'<rect x="{bar_left}" y="{y}" width="{width:.1f}" height="22" rx="4" fill="{color}"/>',
            _text(bar_left + width + 8, y + 17, number, 14, MUTED),
        ]
    height = top + max(len(items), 1) * row + 24
    return _svg(720, height, title, f"{subtitle}. " + ", ".join(f"{a}: {b}" for a, b in items), body)
