import gzip
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest
from real_samples import FORM_D_2022, FORM_D_2026, TICKER_LIST

from filingclock import sec, times


def test_a_real_record_becomes_one_row():
    (row,) = sec.recent_filings(FORM_D_2022, "XYZ", 1917376)
    assert row == {
        "accession": "0001917376-22-000001",
        "ticker": "XYZ",
        "form": "D",
        "accepted_utc": "2022-04-26T17:17:39Z",
        "description": "D",  # the SEC left the description empty, so we show the form
        "items": "06c,3C,3C.1",
        "url": "https://www.sec.gov/Archives/edgar/data/1917376/000191737622000001/xslFormDX01/primary_doc.xml",
    }


def test_new_york_time_follows_daylight_saving():
    (row,) = sec.recent_filings(FORM_D_2026, "XYZ", 2091505)
    local = times.to_new_york(row["accepted_utc"])
    assert (local.hour, local.minute) == (16, 4)  # 20:04 UTC in March is 4:04 pm in New York (EDT)
    assert times.nice(local) == "Mar 16, 4:04 pm"
    assert times.to_new_york("2026-01-15T21:30:00.000Z").hour == 16  # in winter 21:30 UTC is 4:30 pm (EST)


def test_missing_or_uneven_columns_say_what_is_wrong():
    with pytest.raises(sec.SecError, match="missing"):
        sec.recent_filings({"filings": {}}, "XYZ", 1)
    uneven = {"filings": {"recent": {"accessionNumber": ["a", "b"], "acceptanceDateTime": ["x"], "form": ["D"]}}}
    with pytest.raises(sec.SecError, match="different lengths"):
        sec.recent_filings(uneven, "XYZ", 1)


def test_a_filing_without_a_document_links_to_its_index_page():
    url = sec.filing_url(320193, "0000320193-26-000020", "")
    assert url == "https://www.sec.gov/Archives/edgar/data/320193/000032019326000020/0000320193-26-000020-index.htm"


def test_resolve_asks_the_sec_only_when_it_has_to():
    def boom(url):
        raise AssertionError("should not ask")

    assert sec.resolve(["aapl"], {"AAPL": (320193, "Apple Inc.")}, boom) == {"AAPL": (320193, "Apple Inc.")}
    assert sec.resolve(["aapl"], {}, lambda url: TICKER_LIST) == {"AAPL": (320193, "Apple Inc.")}
    with pytest.raises(sec.SecError, match="NOPE"):
        sec.resolve(["NOPE"], {}, lambda url: TICKER_LIST)
    assert sec.resolve(["AAPL", "NOPE"], {}, lambda url: TICKER_LIST) == {"AAPL": (320193, "Apple Inc.")}
    with pytest.raises(sec.SecError, match="different than expected"):
        sec.resolve(["AAPL"], {}, lambda url: {"0": {"oops": 1}})


def test_user_agent_is_required(monkeypatch):
    monkeypatch.delenv("SEC_USER_AGENT", raising=False)
    with pytest.raises(sec.SecError, match="SEC_USER_AGENT"):
        sec.user_agent()
    monkeypatch.setenv("SEC_USER_AGENT", "Ada Lovelace ada@example.com")
    assert sec.user_agent() == "Ada Lovelace ada@example.com"


class _Server:
    """A tiny local web server so the real download code can be tested without the internet."""

    def __init__(self, replies):
        self.replies, self.seen = list(replies), []
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                outer.seen.append(self.headers.get("User-Agent"))
                status, body = outer.replies.pop(0)
                self.send_response(status)
                if status == 200:
                    self.send_header("Content-Encoding", "gzip")
                    body = gzip.compress(json.dumps(body).encode())
                else:
                    body = b""
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args):
                pass

        self.httpd = HTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.httpd.server_port}/x.json"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()


@pytest.fixture
def fast(monkeypatch):
    monkeypatch.setenv("SEC_USER_AGENT", "Ada Lovelace ada@example.com")
    monkeypatch.setattr(sec.time, "sleep", lambda seconds: None)


def test_download_reads_gzip_json_and_says_who_we_are(fast):
    server = _Server([(200, {"hello": "world"})])
    assert sec.fetch_json(server.url) == {"hello": "world"}
    assert server.seen == ["Ada Lovelace ada@example.com"]


def test_download_retries_temporary_errors_but_not_refusals(fast):
    flaky = _Server([(503, None), (429, None), (200, {"ok": True})])
    assert sec.fetch_json(flaky.url) == {"ok": True}
    refused = _Server([(403, None), (200, {"ok": True})])
    with pytest.raises(sec.SecError, match="403.*SEC_USER_AGENT"):
        sec.fetch_json(refused.url)
    assert len(refused.replies) == 1  # it did not retry a refusal


def test_download_gives_up_clearly(fast):
    server = _Server([(500, None)] * 3)
    with pytest.raises(sec.SecError, match="HTTP 500"):
        sec.fetch_json(server.url)
