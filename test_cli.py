from datetime import UTC, datetime

import pytest
from real_samples import FORM_D_2022, FORM_D_2026

from filingclock import cli, report, sec

# The SEC's ticker list in its real format, with two stand-in tickers for the two real records.
LISTING = {
    "0": {"cik_str": 1917376, "ticker": "AAA", "title": "Alpha Fund"},
    "1": {"cik_str": 2091505, "ticker": "BBB", "title": "Beta Fund"},
}
NOW = datetime(2022, 4, 26, 22, 0, tzinfo=UTC)  # Tuesday 6 pm in New York, hours after AAA's filing
README = f"# Title\n\n{report.START}\nplaceholder\n{report.END}\n\nthe end\n"


def make_fetch(broken=()):
    def fetch(url):
        if url == sec.TICKERS_URL:
            return LISTING
        for cik, answer in (("0001917376", FORM_D_2022), ("0002091505", FORM_D_2026)):
            if cik in url:
                if cik in broken:
                    raise sec.SecError("pretend the SEC is down")
                return answer
        raise AssertionError(f"unexpected request: {url}")

    return fetch


@pytest.fixture
def root(tmp_path):
    (tmp_path / "watchlist.txt").write_text("AAA\nbbb  # a comment\n\nAAA\n")
    (tmp_path / "README.md").write_text(README)
    return tmp_path


def snapshot(root):
    return {p: p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()}


def test_watchlist_ignores_comments_blanks_and_repeats(root):
    assert cli.read_watchlist(root / "watchlist.txt") == ["AAA", "BBB"]
    (root / "empty.txt").write_text("# nothing\n")
    with pytest.raises(sec.SecError, match="no tickers"):
        cli.read_watchlist(root / "empty.txt")


def test_a_full_update_writes_data_charts_and_readme(root, capsys):
    assert cli.update(root, NOW, make_fetch()) == 0
    assert "2 of 2 companies read, 2 new filings, 2 stored" in capsys.readouterr().out
    csv_text = (root / "data" / "filings.csv").read_text()
    assert "0001917376-22-000001" in csv_text and "0002091505-26-000005" in csv_text
    assert (root / "data" / "companies.csv").read_text().count("\n") == 3
    for name in ("clock", "who", "kinds"):
        assert (root / "charts" / f"{name}.svg").read_text().startswith("<svg")
    readme = (root / "README.md").read_text()
    assert readme.startswith("# Title") and readme.endswith("the end\n")
    assert "**Newest filing:** BBB" in readme and "Mar 16, 4:04 pm New York time" in readme
    assert "| AAA (Alpha Fund) | 1 | 1 | busier than 100% of days by this time |" in readme


def test_running_again_changes_nothing_so_git_stays_quiet(root, capsys):
    cli.update(root, NOW, make_fetch())
    before = snapshot(root)
    assert cli.update(root, NOW, make_fetch()) == 0
    assert "0 new filings" in capsys.readouterr().out
    assert snapshot(root) == before


def test_one_company_failing_does_not_stop_the_others(root, capsys):
    assert cli.update(root, NOW, make_fetch(broken={"0002091505"})) == 0
    out = capsys.readouterr().out
    assert "BBB" in out and "1 of 2 companies read" in out
    csv_text = (root / "data" / "filings.csv").read_text()
    assert "0001917376-22-000001" in csv_text and "0002091505" not in csv_text


def test_if_every_company_fails_nothing_is_touched(root, capsys):
    assert cli.update(root, NOW, make_fetch(broken={"0001917376", "0002091505"})) == 1
    assert "Nothing was changed" in capsys.readouterr().out
    assert not (root / "data").exists() and not (root / "charts").exists()
    assert (root / "README.md").read_text() == README


def test_a_readme_without_markers_is_left_alone(root, capsys):
    (root / "README.md").write_text("no markers here\n")
    assert cli.update(root, NOW, make_fetch()) == 0
    assert (root / "README.md").read_text() == "no markers here\n"
    assert "live:start" in capsys.readouterr().out


def test_main_explains_a_missing_user_agent(root, monkeypatch, capsys):
    monkeypatch.delenv("SEC_USER_AGENT", raising=False)
    assert cli.main(["update", "--root", str(root)]) == 2
    assert "SEC_USER_AGENT" in capsys.readouterr().out


def test_a_ticker_the_sec_does_not_know_is_skipped_not_fatal(root, capsys):
    (root / "watchlist.txt").write_text("AAA\nZZZ\n")
    assert cli.update(root, NOW, make_fetch()) == 0
    out = capsys.readouterr().out
    assert "ZZZ is not in the SEC ticker list" in out and "1 of 1 companies read" in out
