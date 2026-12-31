# Filing Clock

**When do the big US companies talk to the SEC?**

Every public company in the US has to report what it is doing to the SEC, the government's market regulator, and
the SEC publishes each report the moment it accepts it. I wanted to watch that happen, so I built a clock for it.
A small script checks the SEC every 15 minutes for new filings from companies I'm curious about (Apple, Nvidia,
Tesla, Take-Two, Rocket Lab, Nasdaq itself, SpaceX once it trades, and a few more), then redraws the charts on this page. It runs by itself on GitHub.

![A 24-hour clock of SEC filings by time of day](charts/clock.svg)

Download: [PNG](charts/clock.png) or [SVG](charts/clock.svg)

*How to read it: each bar is one half hour of the day in New York. A longer bar means more filings in that half
hour. Orange bars are while the stock market is open (9:30 am to 4 pm), blue bars are while it is closed.*

## Right now

<!-- live:start -->
No filings stored yet. The first update fills this in.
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

**Today vs usual.** For each company I count today's filings and compare that with each of the last weekdays.
"Busier than 87% of weekdays" means that today beat most of the past ones. Days that tie count as half, so a
completely normal day lands near 50%.

**Rhythm.** Do a company's filings arrive evenly, or in bursts? I use the burstiness number from Goh and Barabasi
(2008): B = (sigma - mu) / (sigma + mu), where mu is the average gap between filings and sigma is how much those gaps
vary. B is -1 for a perfectly regular rhythm, about 0 for random timing, and close to +1 for bursts. With only a few
filings this number is unreliable (Kim and Jo, 2016), so a company needs at least 20 gaps before I show it.

## How it works

1. Every 15 minutes a GitHub Action runs `python -m filingclock update` ([the workflow](.github/workflows/update.yml)).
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
