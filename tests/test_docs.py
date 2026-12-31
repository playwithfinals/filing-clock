"""The README and the workflow must not drift away from the code."""

import re
from pathlib import Path

from filingclock import cli, report

ROOT = Path(__file__).resolve().parents[1]
README = (ROOT / "README.md").read_text(encoding="utf-8")
WORKFLOW = (ROOT / ".github" / "workflows" / "update.yml").read_text(encoding="utf-8")


def test_readme_has_its_live_markers_in_order():
    assert README.count(report.START) == 1 and README.count(report.END) == 1
    assert README.index(report.START) < README.index(report.END)


def test_readme_links_point_at_real_files():
    for target in re.findall(r"\]\(([^)#\s]+)\)", README):
        if target.startswith(("http", "charts/", "data/")):
            continue  # web links, and files that the first update creates
        assert (ROOT / target).exists(), target


def test_the_only_command_in_the_docs_is_the_one_that_exists():
    found = re.findall(r"python -m filingclock (\w+)", README + WORKFLOW)
    assert found and all(command == "update" for command in found)


def test_the_workflow_runs_that_command_with_the_secret_and_pins_its_actions():
    assert "python -m filingclock update" in WORKFLOW
    assert "SEC_USER_AGENT: ${{ secrets.SEC_USER_AGENT }}" in WORKFLOW
    for action in re.findall(r"uses:\s*(\S+)", WORKFLOW):
        assert re.search(r"@[0-9a-f]{40}$", action), f"{action} is not pinned to a commit"


def test_the_watchlist_is_a_real_list_of_tickers():
    tickers = cli.read_watchlist(ROOT / "watchlist.txt")
    assert len(tickers) >= 5 and all(re.fullmatch(r"[A-Z.\-]{1,6}", t) for t in tickers)
