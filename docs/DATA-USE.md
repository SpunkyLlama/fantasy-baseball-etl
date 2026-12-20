# How this project uses other sites' data

Last updated: 2026-12-20

Material changes are noted here, at the top. Every change to this page goes
through a pull request.

- 2026-12-20: First version of this page.

## 1. Who we are

This page is signed by James Hanna, co-commissioner of two private dynasty
leagues on Fantrax, each with 28 teams, salaries and contracts:

- "Hall of Deferrals" (HoD), baseball;
- "Hoops", basketball.

This repository is the leagues' data pipeline. It loads league data from
Fantrax and player metrics from Baseball Savant into the leagues' own
database. The HoD Decision Engine (a companion website) and the league
reports read from that database.

The project supports leagues hosted on Fantrax. It hosts no leagues itself,
and it does not use Fantrax's data to copy, move or recreate a league on
another service. It adds what the leagues need and Fantrax does not offer,
such as our salary cap and dead money rules.

The project is non-commercial. It sells nothing, shows no ads and makes no
profit.

## 2. Why we publish

We publish the leagues' data so every member can see how their league is
run and check the numbers, such as salary cap and dead money charges, for
themselves.

## 3. How we read

1. **Fantrax, scheduled or automated reads use only its published API**
   (`https://www.fantrax.com/fxea/general/`). Each call sends an identifying
   User-Agent, waits at least one second after the one before, and reads
   only our own leagues. A 403 is never retried; a 429 makes us back off.
   Fantrax requires a key for each league; keys are kept as repository
   secrets and are never published.
2. **These API reads are limited to** league settings, team rosters (with
   salary and contract), standings, draft picks and draft results. We write
   nothing to Fantrax.
3. **No script signs in to Fantrax.** Until mid-December 2026 a weekly
   scheduled job signed in with the commissioner's account and downloaded the
   leagues' exports, including transaction history. It last ran on
   2026-12-15 and is now switched off. Transaction history is now downloaded
   by hand by a commissioner, with the site's own download button.
4. **Baseball Savant** is read once a day, during the season, through the
   open-source `pybaseball` library: player percentile ranks, expected
   stats, sprint speed and exit velocity leaderboards. When Savant has no
   data for the season, the job stops without retrying.
5. We read each site's terms before we build a reader for it, and again
   each season. Fantrax's Terms of Service, robots.txt and API page were
   last read on 2026-11-14.

## 4. What we publish and what we never publish

**Published:**

- the leagues' own data (rosters, salaries, contracts, standings, drafts,
  transactions);
- numbers we compute ourselves from it;
- a source's data, only where its terms allow it, with credit.

**Never published:**

- owners' personal details;
- API keys, passwords or other credentials;
- raw captures of other sites' pages;
- source data that its terms do not allow us to publish.

## 5. Credit

Every place that shows a source's data credits that source by name, and by
link where the site's terms allow it:

- league data: [Fantrax](https://www.fantrax.com);
- player metrics: [Baseball Savant](https://baseballsavant.mlb.com), read
  with [pybaseball](https://github.com/jldbc/pybaseball).

## 6. Takedowns

If a site asks us to stop, then within 72 hours:

- the reader stops;
- that source's rows leave the next published data;
- this page notes the request.

## 7. About AI

The readers are ordinary scripts run by GitHub Actions. AI agents (Claude)
help write the code and run one-off checks. They do not read Fantrax pages
on a schedule.

## 8. Contact

For data-use questions and takedown requests, open an issue on this
repository: <https://github.com/SpunkyLlama/fantasy-baseball-etl/issues>.
