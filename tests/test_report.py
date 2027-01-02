from datetime import UTC, datetime

from filingclock import report

NOW = datetime(2026, 3, 18, 20, 0, tzinfo=UTC)  # a Wednesday


def filing(ticker, accepted, form="8-K", url="https://www.sec.gov/Archives/edgar/data/1/2/x.htm"):
    return {
        "accession": accepted + ticker,
        "ticker": ticker,
        "form": form,
        "accepted_utc": accepted,
        "description": "",
        "items": "",
        "url": url,
    }


ROWS = [
    filing("AAA", "2026-03-18T15:30:00Z"),
    filing("AAA", "2026-03-17T15:30:00Z", "4"),
    filing("BBB", "2026-03-16T15:30:00Z", "10-K/A"),
    filing("BBB", "2026-03-16T14:30:00Z", "SC 13G"),
]


def test_counts_and_kinds():
    assert report.who_counts(ROWS, ["BBB", "AAA", "CCC"], NOW, 90) == [("AAA", 2), ("BBB", 2), ("CCC", 0)]
    kinds = dict(report.kind_counts(ROWS, NOW, 90))
    assert kinds["Company news (8-K)"] == 1 and kinds["Insider trades (Form 4)"] == 1
    assert kinds["Reports (10-Q, 10-K)"] == 1 and kinds["Everything else"] == 1  # 10-K/A counts as a 10-K


def test_text_from_outside_cannot_break_a_table():
    assert report.cell("a | b [c](d) `e`\nf") == "a \\| b \\[c\\](d) \\`e\\` f"


def test_the_latest_table_shows_new_york_time_and_only_links_to_the_sec():
    rows = [filing("AAA", "2026-03-18T15:30:00Z"), filing("BBB", "2026-03-18T15:00:00Z", url="https://evil.example/x")]
    table = report.latest_table(rows)
    assert (
        "| Mar 18, 11:30 am | AAA | company news (8-K) | [open](https://www.sec.gov/Archives/edgar/data/1/2/x.htm) |"
        in table
    )
    assert "evil.example" not in table


def test_glance_table_says_what_today_looks_like():
    companies = {"AAA": (1, "Alpha Inc."), "BBB": (2, "Beta Corp.")}
    table = report.glance_table(ROWS, companies, ["AAA", "BBB"], NOW, 90)
    assert "| AAA (Alpha Inc.) | 2 | 1 | busier than" in table  # one filing today
    assert "| BBB (Beta Corp.) | 2 | 0 | none yet |" in table
    weekend = report.glance_table(ROWS, companies, ["AAA"], datetime(2026, 3, 21, 20, 0, tzinfo=UTC), 90)
    assert "SEC closed" in weekend


def test_live_block_and_markers():
    block = report.live_block(ROWS, {}, ["AAA", "BBB"], NOW, 90)
    assert block.startswith("**Newest filing:** AAA, company news (8-K), Mar 18, 11:30 am New York time.")
    assert "No filings stored yet" in report.live_block([], {}, [], NOW, 90)
    readme = f"top\n{report.START}\nold\n{report.END}\nbottom"
    updated = report.replace_block(readme, "NEW")
    assert updated == f"top\n{report.START}\nNEW\n{report.END}\nbottom"
    assert report.replace_block("no markers", "NEW") is None
