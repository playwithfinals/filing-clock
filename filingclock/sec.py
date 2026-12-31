"""Everything that talks to the SEC. Official endpoints only, one polite request at a time.

The SEC asks every script to say who it is (a User-Agent with a name and an email) and to stay
under 10 requests a second. We send about 13 requests every 15 minutes, with a pause between them.
"""

from __future__ import annotations

import gzip
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

from .times import parse_utc, stamp

TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"
SUBMISSIONS_URL = "https://data.sec.gov/submissions/CIK{cik:010d}.json"
PAUSE_SECONDS = 0.2
TRIES = 3


class SecError(RuntimeError):
    """Something went wrong talking to the SEC. The message says what, in plain words."""


def user_agent() -> str:
    ua = os.environ.get("SEC_USER_AGENT", "").strip()
    if "@" not in ua:
        raise SecError(
            "SEC_USER_AGENT is not set. The SEC wants every script to say who it is. "
            'Set it to your name and email, for example: export SEC_USER_AGENT="Your Name you@example.com"'
        )
    return ua


def fetch_json(url: str) -> dict:
    """GET one SEC JSON file. Retries a few times on temporary problems, then gives up clearly."""
    headers = {"User-Agent": user_agent(), "Accept-Encoding": "gzip"}
    problem = "unknown problem"
    for attempt in range(TRIES):
        try:
            request = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(request, timeout=30) as response:
                body = response.read()
                if response.headers.get("Content-Encoding") == "gzip":
                    body = gzip.decompress(body)
            time.sleep(PAUSE_SECONDS)
            return json.loads(body)
        except urllib.error.HTTPError as error:
            problem = f"HTTP {error.code}"
            if error.code == 403:
                problem += " (the SEC refused the request: check SEC_USER_AGENT)"
            if error.code not in (429, 500, 502, 503, 504):
                break  # not temporary, so retrying would not help
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as error:
            problem = str(error)
        if attempt < TRIES - 1:
            time.sleep(2**attempt)
    raise SecError(f"could not read {url} ({problem})")


def resolve(tickers: list[str], known: dict[str, tuple[int, str]], fetch=fetch_json) -> dict[str, tuple[int, str]]:
    """ticker -> (cik, company name), for the tickers the SEC knows. Only asks the SEC when a ticker
    is not known yet. Unknown tickers are left out (the caller says so); if none are known, that is an error."""
    wanted = [t.upper() for t in tickers]
    if all(t in known for t in wanted):
        return {t: known[t] for t in wanted}
    listing = fetch(TICKERS_URL)
    try:
        by_ticker = {
            entry["ticker"].upper(): (int(entry["cik_str"]), str(entry["title"])) for entry in listing.values()
        }
    except (KeyError, TypeError, ValueError, AttributeError) as error:
        raise SecError(f"the SEC ticker list looks different than expected ({error!r})") from error
    found = {t: known.get(t) or by_ticker[t] for t in wanted if t in known or t in by_ticker}
    if not found:
        raise SecError(f"none of these tickers are in the SEC ticker list: {', '.join(wanted)}")
    return found


def clean(text) -> str:
    """One tidy line of plain text (the SEC's own labels are shown on a web page, so be careful)."""
    return " ".join(str(text or "").split())


def _at(values, index) -> str:
    try:
        return clean(values[index])
    except (IndexError, TypeError):
        return ""


def filing_url(cik: int, accession: str, document: str) -> str:
    folder = accession.replace("-", "")
    if document:
        return f"https://www.sec.gov/Archives/edgar/data/{cik}/{folder}/{urllib.parse.quote(document, safe='/._-')}"
    return f"https://www.sec.gov/Archives/edgar/data/{cik}/{folder}/{accession}-index.htm"


def recent_filings(submission: dict, ticker: str, cik: int) -> list[dict]:
    """Turn the SEC's column-style answer (filings.recent) into one dict per filing."""
    try:
        recent = submission["filings"]["recent"]
        accessions = recent["accessionNumber"]
        accepted = recent["acceptanceDateTime"]
        forms = recent["form"]
    except (KeyError, TypeError) as error:
        raise SecError(f"{ticker}: the SEC answer looks different than expected (missing {error})") from error
    if not len(accessions) == len(accepted) == len(forms):
        raise SecError(f"{ticker}: the SEC answer has columns of different lengths")
    rows = []
    for i, accession in enumerate(accessions):
        if not accepted[i]:
            continue
        form = clean(forms[i])
        rows.append(
            {
                "accession": clean(accession),
                "ticker": ticker,
                "form": form,
                "accepted_utc": stamp(parse_utc(accepted[i])),
                "description": _at(recent.get("primaryDocDescription"), i) or form,
                "items": _at(recent.get("items"), i),
                "url": filing_url(cik, clean(accession), _at(recent.get("primaryDocument"), i)),
            }
        )
    return rows
