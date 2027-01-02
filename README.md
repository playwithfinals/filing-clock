# Filing Clock

**When do the big US companies talk to the SEC?**

Every public company in the US has to report what it is doing to the SEC, the government's market regulator, and
the SEC publishes each report the moment it accepts it. I wanted to watch that happen, so I built a clock for it.
A small script checks the SEC a few times a day for new filings from companies I'm curious about (Apple, Nvidia,
Tesla, Take-Two, Rocket Lab, Nasdaq itself, SpaceX once it trades, and a few more), then redraws the charts on this page. It runs by itself on GitHub.

![A 24-hour clock of SEC filings by time of day](charts/clock.svg)

Download: [PNG](charts/clock.png) or [SVG](charts/clock.svg)

*How to read it: each bar is one half hour of the day in New York. A longer bar means more filings in that half
hour. Orange bars are while the stock market is open (9:30 am to 4 pm), blue bars are while it is closed.*

## Right now

<!-- live:start -->
**Newest filing:** WMT, insider trade (4), Dec 31, 9:31 pm New York time.

**Today in New York:** Saturday, Jan 02, 2027

💤 SEC closed today

**The latest filings**

| New York time | Company | What | |
|---|---|---|---|
| Dec 31, 9:31 pm | WMT | insider trade (4) | [open](https://www.sec.gov/Archives/edgar/data/104169/000205830926000025/xslF345X06/wk-form4_1798770671.xml) |
| Dec 31, 5:36 pm | GOOGL | insider trade (4) | [open](https://www.sec.gov/Archives/edgar/data/1652044/000119312526516472/xslF345X06/ownership.xml) |
| Dec 31, 4:09 pm | TTWO | insider trade (4) | [open](https://www.sec.gov/Archives/edgar/data/946581/000094658126000116/xslF345X06/form4.xml) |
| Dec 31, 4:07 pm | INTC | company news (8-K) | [open](https://www.sec.gov/Archives/edgar/data/50863/000005086326000199/intc-20261224.htm) |
| Dec 31, 4:07 pm | GOOGL | plan to sell shares (144) | [open](https://www.sec.gov/Archives/edgar/data/1652044/000192109426001379/xsl144X01/primary_doc.xml) |
| Dec 30, 9:45 pm | SPCX | insider trade (4) | [open](https://www.sec.gov/Archives/edgar/data/1181412/000110465926141783/xslF345X06/tm2632913-1_4seq1.xml) |
| Dec 30, 6:46 pm | META | insider trade (4) | [open](https://www.sec.gov/Archives/edgar/data/1326801/000095010326020033/xslF345X06/ownership.xml) |
| Dec 30, 6:30 pm | AAPL | insider trade (4) | [open](https://www.sec.gov/Archives/edgar/data/320193/000114036126049908/xslF345X06/form4.xml) |
| Dec 30, 4:16 pm | PLTR | plan to sell shares (144) | [open](https://www.sec.gov/Archives/edgar/data/1321655/000195004726012740/xsl144X01/primary_doc.xml) |
| Dec 29, 9:18 pm | GOOGL | insider trade (4) | [open](https://www.sec.gov/Archives/edgar/data/1652044/000119312526513823/xslF345X06/ownership.xml) |

**The companies at a glance** (last 90 days)

| Company | Last 90 days | Today | Today vs usual | Rhythm |
|---|---|---|---|---|
| META (Meta Platforms, Inc.) | 76 | 0 | SEC closed | mixed (+0.18) |
| GOOGL (Alphabet Inc.) | 60 | 0 | SEC closed | bursty (+0.39) |
| MSFT (MICROSOFT CORP) | 53 | 0 | SEC closed | mixed (+0.26) |
| WMT (Walmart Inc.) | 51 | 0 | SEC closed | mixed (+0.27) |
| PLTR (Palantir Technologies Inc.) | 43 | 0 | SEC closed | mixed (+0.21) |
| DIS (Walt Disney Co) | 40 | 0 | SEC closed | mixed (+0.30) |
| AMZN (AMAZON COM INC) | 36 | 0 | SEC closed | bursty (+0.42) |
| NDAQ (NASDAQ, INC.) | 36 | 0 | SEC closed | mixed (+0.15) |
| NFLX (NETFLIX INC) | 36 | 0 | SEC closed | bursty (+0.51) |
| AAPL (Apple Inc.) | 34 | 0 | SEC closed | mixed (-0.04) |
| AMD (ADVANCED MICRO DEVICES INC) | 32 | 0 | SEC closed | bursty (+0.31) |
| NVDA (NVIDIA CORP) | 31 | 0 | SEC closed | mixed (+0.29) |
| TSLA (Tesla, Inc.) | 30 | 0 | SEC closed | mixed (+0.02) |
| RKLB (Rocket Lab Corp) | 29 | 0 | SEC closed | bursty (+0.30) |
| TTWO (TAKE TWO INTERACTIVE SOFTWARE INC) | 27 | 0 | SEC closed | mixed (+0.18) |
| UBER (Uber Technologies, Inc) | 25 | 0 | SEC closed | bursty (+0.39) |
| SPCX (SPACE EXPLORATION TECHNOLOGIES CORP) | 14 | 0 | SEC closed | not enough filings yet |
| COIN (Coinbase Global, Inc.) | 11 | 0 | SEC closed | not enough filings yet |
| INTC (INTEL CORP) | 7 | 0 | SEC closed | not enough filings yet |
<!-- live:end -->

*This part is rewritten by the script every time something new arrives.*

## More charts

![Filings per company](charts/who.svg)

Download: [PNG](charts/who.png) or [SVG](charts/who.svg)

![Filings by kind](charts/kinds.svg)

Download: [PNG](charts/kinds.png) or [SVG](charts/kinds.svg)

## The kinds of filing

- **8-K**: a company announcing news (results, deals, leadership changes).
- **Form 4**: an insider, like an executive or a director, reporting that they bought or sold company shares.
- **10-Q and 10-K**: the quarterly and the yearly report.
- **144**: a notice that someone plans to sell shares.

## Two small ideas I used

**Today vs usual.** For each company I count today's filings so far and compare that with past SEC working days,
counted up to the same time of day. Weekends and holidays are left out. "Busier than 87% of days by this time" means
that today beat most of the past ones. Days that tie count as half, so a completely normal day lands near 50%.

**Rhythm.** Do a company's filings arrive evenly, or in bursts? I use the burstiness number from Goh and Barabasi
(2008): B = (sigma - mu) / (sigma + mu), where mu is the average gap between filings and sigma is how much those gaps
vary. B is -1 for a perfectly regular rhythm, about 0 for random timing, and close to +1 for bursts. With only a few
filings this number is unreliable (Kim and Jo, 2016), so a company needs at least 20 gaps before I show it.

## How it works

1. A few times a day, a GitHub Action runs `python -m filingclock update` ([the workflow](.github/workflows/update.yml)).
2. It asks the SEC's public API for each company's recent filings. That is about 13 requests, far under the SEC's
   limit of 10 a second.
3. New filings go into `data/filings.csv`. Each filing has a unique accession number, so nothing is stored twice, and
   I keep 180 days.
4. It redraws everything in `charts/` and rewrites the "Right now" part of this page. When a chart changes, the
   workflow also makes PNG copies of it.
5. It saves a commit only if something changed.

The code is plain Python with no packages to install, and each file does one thing: `sec.py` talks to the SEC,
`store.py` keeps the CSV files, `stats.py` has the maths, `charts.py` draws the SVGs, `report.py` writes the tables,
and `cli.py` ties it together. Which companies to watch is in [watchlist.txt](watchlist.txt).

## Run it yourself

```bash
export SEC_USER_AGENT="Your Name you@example.com"
python -m filingclock update
```

You need Python 3.12 or newer. To run the tests: `pip install pytest`, then `python -m pytest`.

**Why does it want my name and email?** There are no accounts, passwords or keys for this SEC data. The SEC's rule is
that every automated script says who it is by putting a name and an email in its request (the "User-Agent"). It is not
a login. The SEC uses it to know who is sending automated requests. On GitHub I keep mine in a secret, so it doesn't
show up in the repo.

## My own copy on GitHub

Copy the repo, then add a secret called `SEC_USER_AGENT` with your name and email (Settings, then Secrets and
variables, then Actions). Open the Actions tab, pick Update, and click Run workflow. After that it keeps going on its
own. If GitHub ever pauses the schedule (it can in a public repo after 60 days without activity), open the Actions tab
and enable the workflow again. The SVG charts are always current; the PNG copies are refreshed once a day, in the
evening New York time.

## What it can't tell you

- It doesn't show stock prices. I couldn't find an official, free, real-time source for them, and I didn't want to use
  an unofficial one.
- The time shown is when the SEC accepted the filing, not when the company decided to file.
- It only reads the filing's label and time. It doesn't read the text, so it can't tell you what an insider traded.
- GitHub runs scheduled jobs when it can, so a run can be a few minutes late.
- It's a curiosity project, not advice.

## Reading

Official sources:

- [SEC: EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces), where the data comes
  from. It updates as filings arrive, needs no key, and asks scripts to stay under 10 requests a second.
- [Nasdaq: trading schedule](https://www.nasdaq.com/discover/events/trading-hours/index.html), for the 9:30 am to 4 pm
  session on the clock.

Papers:

- Rogers, Skinner and Zechman (2017), ["Run EDGAR Run: SEC Dissemination in a High-Frequency World"](https://doi.org/10.1111/1475-679X.12167),
  Journal of Accounting Research. About the seconds between the SEC accepting a filing and everyone being able to see it.
- DellaVigna and Pollet (2009), "Investor Inattention and Friday Earnings Announcements", Journal of Finance,
  [NBER working paper](https://www.nber.org/papers/w11683). Does it matter that a company announces on a Friday?
- [A 2016 summary](https://corpgov.law.harvard.edu/2016/10/23/are-friday-announcements-special-overcoming-selection-bias)
  of a later study that asks whether the Friday pattern is just selection bias. Good to read next to the one above.
- Goh and Barabasi (2008), ["Burstiness and memory in complex systems"](https://doi.org/10.1209/0295-5075/81/48002),
  EPL. Where the rhythm number comes from.
- Kim and Jo (2016), ["Measuring burstiness for finite event sequences"](https://doi.org/10.1103/PhysRevE.94.032311),
  Physical Review E. Why that number needs enough events.

I only listed things I checked at the source. [SOURCES.md](SOURCES.md) has every link and what I used it for.

## Credits and license

The code is MIT ([LICENSE](LICENSE)). The filing data comes from the SEC's EDGAR system. I built this with help from
Claude.
