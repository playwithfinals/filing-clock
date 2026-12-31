# Sources

Everything here was checked at the source. Nothing in the project depends on a source that isn't listed.

## Data (official)

| What I use | Where | Used in |
|---|---|---|
| Each company's recent filings: accession number, accepted time (UTC), form, document, items. Updated as filings arrive, no key needed, max 10 requests a second, every script must send a User-Agent with a name and email | https://www.sec.gov/search-filings/edgar-application-programming-interfaces | `filingclock/sec.py` |
| Ticker to company number (CIK) list | https://www.sec.gov/files/company_tickers.json | `sec.resolve` |
| The real answers used as test samples (CIK 1917376 and CIK 2091505, copied unchanged) | https://data.sec.gov/submissions/CIK0001917376.json and https://data.sec.gov/submissions/CIK0002091505.json | `tests/real_samples.py` |
| SpaceX filed its IPO paperwork with the SEC (May 20, 2026), which is why SPCX is on the watchlist | https://techcrunch.com/2026/05/20/the-spacex-ipo-filing-has-arrived/ | `watchlist.txt` |
| Regular market session, 9:30 am to 4:00 pm New York time (the orange bars) | https://www.nasdaq.com/discover/events/trading-hours/index.html | `stats.MARKET_SLOTS` |

## Why a name and an email go to the SEC

The SEC has no accounts, passwords or API keys for this data. Its rule (on the EDGAR API page above) is that every
automated script declares itself in the request header called User-Agent, with a name and an email. It is not a login
and it unlocks nothing: it only says who is asking. The limit of 10 requests a second applies to everyone. In this
project the value is read from the environment variable `SEC_USER_AGENT`, and on GitHub it is stored as a secret so it
isn't published in the repo.

## Papers

| Paper | Link | Why it is here |
|---|---|---|
| Rogers, Skinner, Zechman (2017), Run EDGAR Run: SEC Dissemination in a High-Frequency World, Journal of Accounting Research 55(2), 459-505 | https://doi.org/10.1111/1475-679X.12167 | Our times are when the SEC accepted a filing; this is about the seconds before the public sees it |
| DellaVigna, Pollet (2009), Investor Inattention and Friday Earnings Announcements, Journal of Finance 64(2), 709-749 | https://www.nber.org/papers/w11683 (working paper) | Why time of day and weekday of announcements is worth looking at |
| Summary of a later study, Are Friday Announcements Special? Overcoming Selection Bias (2016) | https://corpgov.law.harvard.edu/2016/10/23/are-friday-announcements-special-overcoming-selection-bias | The counterpoint to the one above |
| Goh, Barabasi (2008), Burstiness and memory in complex systems, EPL 81, 48002 | https://doi.org/10.1209/0295-5075/81/48002 | The rhythm number B = (sigma - mu) / (sigma + mu) in `stats.burstiness` |
| Kim, Jo (2016), Measuring burstiness for finite event sequences, Physical Review E 94, 032311 | https://doi.org/10.1103/PhysRevE.94.032311 | Why `stats.MIN_GAPS` is 20: the number is unreliable with few events |

## GitHub

| What | Where |
|---|---|
| Scheduled workflows run best-effort, only on the default branch, and in a public repo are switched off after 60 days without repository activity | GitHub docs, "Events that trigger workflows", the `schedule` event |
| `actions/checkout` v7.0.1 and `actions/setup-python` v7.1.0, pinned by commit | https://github.com/actions/checkout and https://github.com/actions/setup-python |

## Not found

I looked for work from Jane Street, Hudson River Trading and Citadel Securities that is really about this topic
(filing times and disclosure timing) and didn't find anything I could check, so there is nothing from them on the
list. I'd rather leave a gap than pad it.
