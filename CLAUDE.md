# CLAUDE.md

Project: Fantasy Baseball ETL for the HoD leagues. Loads Fantrax league data
and Baseball Savant / Statcast metrics into Supabase (Postgres), where the
HoD Decision Engine site and Power BI read them. Python 3.11, GitHub Actions,
psycopg2, pybaseball.

## Memory

- [.claude/memory/MEMORY.md](.claude/memory/MEMORY.md) — index of project state
  (what's shipped, what's open). Update it when state changes.
- Global, cross-project preferences live in the user's own `~/.claude/` memory,
  not in this repo.

## Pipelines

### 1. Fantrax weekly load — `.github/workflows/etl.yml`
Mondays 11:00 UTC, or manual (`workflow_dispatch`). **Switched off in GitHub
(`disabled_manually`) since its last run on 2026-12-15.** Its scraper still holds
the 2026 HoD league and division IDs.

1. `fantrax_scraper.py` — headless Selenium login, downloads 7 CSVs.
2. `csv_to_batches.py` — CSVs to batch SQL INSERT files in `batches/` (500 rows/file;
   the two Draft CSVs merge into one `Fantrax_HOD_Drafts` table).
3. `load_supabase_actions.py` — **TRUNCATEs and reloads** the Supabase tables.

Manual inputs: `dry_run` (row counts only, no TRUNCATE/INSERT) and `skip_scrape`
(reuse batch files already in the repo). **Run `dry_run` first** for any change
to the loader.

Secrets: `FANTRAX_EMAIL`, `FANTRAX_PASSWORD`, `SUPABASE_PASSWORD`.

### 2. Savant daily load — `.github/workflows/savant_etl.yml`
Daily 11:00 UTC, or manual (optional `year` input).

1. `savant_extract.py` — pybaseball pulls, writes `savant_metrics_{YEAR}.csv`.
   Exits cleanly if Savant has no data yet (off-season).
2. `load_savant_to_supabase.py` — upserts into `public.savant_metrics` via the
   Supabase REST API.

Secret: `SUPABASE_SERVICE_KEY` (service key, `sb_secret_...`). No anon fallback.
A manual run **writes to live Supabase** — only run it when the owner says so.

After a Savant run, check: all four sources have non-zero rows, and
`savant_ev_pct` values spread across roughly 1–100 (the 2026-11-14 run: min 1,
quartiles 24/47/73, max 100). Values clustered near ~90 mean mph leaked in where
a percentile belongs.

The extract log also prints non-null counts per column, split by player type
(`H` / `P`). **Blank percentiles and expected stats are normal.** In the
2026-11-14 run only 245 of 611 hitters and 339 of 706 pitchers had them (the
same players for both), and they appear to be Savant's qualified players (not
checked against Savant's rules). The other ~60% of rows carry no percentiles or
expected stats at all, so downstream (Decision Engine, Power BI) a null there
means "not qualified", not zero: do not average it as 0. Some columns are empty
by design for a player type, such as `savant_xera` for hitters and sprint speed,
average EV and `est_slg` for pitchers. Don't treat those as bugs. Compare any
future run's counts against these numbers before calling something broken.

### 3. Fantrax API load — `.github/workflows/fantrax_api_etl.yml`
Hoops daily at 11:30 UTC, October to April, **live** (owner, 2026-12-28), or manual.
`fantrax_api_load.py` fetches through the official API and replaces one league's
rows in `fantrax_api.*` per transaction. HoD is never loaded by the schedule.
Manual runs are dry by default; `league` takes the league **ID**, and blank means
every league. A manual live run needs the owner's go-ahead. After each load it
copies that league's rosters to `fantrax_api.roster_history`, once per week (#93).
Never delete from that table: past weeks cannot be fetched again.
Leagues with `"matchups": true` in `leagues.json` (Hoops) also get weekly scores
(`fantrax_matchups.py`, #93), one week at a time. A scoring period is a week;
`rosters.period` is a day, so never join the two by number.

### Fantrax Terms and API (Terms section 8 and API page read 2026-12-20)

Both pages are JavaScript apps, so plain `curl` returns an empty shell. On
2026-12-20 they were read in a real browser; the 2026-11-14 reading used headless
Chromium (Playwright). The Terms now show "Last updated: December 15, 2026".
Section 8 and the whole API page were re-read on 2026-12-20; section 11 and
`robots.txt` were last read on 2026-11-14. I am not a lawyer; this is a
plain-language reading, not legal advice.

**Terms of Service** (`https://www.fantrax.com/terms-of-service`):
- 8.6(g): no "manual or automated software, devices, or other processes to
  'crawl,' 'scrape,' or 'spider' any page of the Company Service."
- 8.6(c): no accessing the service "by any means other than through our
  currently available, published interfaces ... unless you have been
  specifically allowed to do so in a separate agreement with us." 8.7 repeats
  this.
- **8.12 Data Feed (API)**, new in the 2026-12-15 Terms: the API is part of the
  Service and all the Terms apply to it. Use is allowed only (a) for your own
  personal, non-commercial use, or (b) in a tool or service whose purpose is to
  support leagues hosted on Fantrax; anything else needs Fantrax's prior written
  permission. Without that permission, API data may not be used to copy, move,
  import or recreate a league (settings, rosters, salaries, contracts, draft
  picks or history) on another league-hosting service, or to build a competing
  product. Fantrax may limit, suspend or end API access at any time without
  notice.
- 8.2(c): accounts are personal and non-commercial; no paid league management,
  commissioner or treasurer services, and no collecting fees or tips from other
  users through the Service (including the Treasurer), without written
  permission.
- 8.11(o): no action that may undermine Fee Tournaments or rating/comment
  systems, with "exporting information off the Company Service" given as an
  example. It is aimed at those systems, not at league data generally.
- Section 11 (read 2026-11-14): Fantrax may terminate or suspend access "with or
  without notice", and may remove league roles or restrict features where it
  suspects violations.
- 8.11(j) bans bypassing robot exclusion headers (the 2026-11-14 notes called
  this 8.6(j)). `robots.txt` (read 2026-11-14): the generic `User-agent: *` rule
  is `Allow: /`, and named AI/training crawlers (ClaudeBot, anthropic-ai, GPTBot,
  CCBot, ...) are `Disallow: /`.
- None of this has an exception for your own account or leagues.
- The weekly Selenium job (headless login, export-button downloads) probably
  conflicts with 8.6(g)/8.6(c). It is arguable, since the export button might
  count as a published interface. The real risk is to the owner's Fantrax
  account and league roles, not just the job. A comment in `fantrax_scraper.py`
  mentions capturing "the XHR API call" for Topps transactions; if that means
  calling an internal API, it is worse. That code path is unreviewed.

**Official API** (`https://www.fantrax.com/developer`, v1.8 Beta, endpoints
under `https://www.fantrax.com/fxea/general/`):
- **Terms of Use**: calling the API means agreeing to the Terms of Service,
  "including section 8.12" (above). The page repeats 8.12's limits. It still
  calls itself a draft and states no rate limits.
- **API key on every call**, as the `apiKey` parameter (query string or POST
  body). Fantrax issues keys after reviewing a request made with the form on
  the page. Two kinds:
  - **Single-league key** ("My own league"): one league; keeps working when the
    league is renewed for a new season. The form asks for league ID or URL,
    intended use and contact email. **This is ours: one key for HoD, one for
    Hoops** (#66).
  - **Multiple-league key** ("a site, app or service"): any league, but only from
    server IP addresses registered for it; the form also asks for company or
    site name and website. GitHub Actions runners have no fixed IP, so this key
    does not suit our pipelines.
- A single-league key covers `getLeagueInfo`, `getLeagueSeasons`,
  `getDraftPicks`, `getDraftResults`, `getTeamRosters`, `getStandings` and
  `getMatchupScores` for its own league, plus `getPlayerIds` and `getAdp`.
  **Every other call needs a multiple-league key**, including `getLeagues`
  (which takes `userSecretId`). We don't call `getLeagues`.
- With a single-league key, `leagueId` may be left out: the newest season is
  used, and the API answers with an HTTP 307 redirect that adds the `leagueId`
  (except `getLeagueSeasons`). Our client always sends `leagueId` and refuses
  redirects, so the key is never resent to another address.
- **Our keys**: one GitHub secret per league, `FANTRAX_API_KEY_<KEY>`, from the
  league's `key` in `leagues.json` (`FANTRAX_API_KEY_HOD`,
  `FANTRAX_API_KEY_HOOPS`). `fantrax_api.py` sends it in the POST body, never
  in the URL, and keeps it out of errors. The other parameters must be in the
  URL: with `leagueId` only in the body, Fantrax answered "Missing 'leagueId'
  parameter" (dry run 51382272135, 2026-12-23). A new league also needs its line in
  `fantrax_api_etl.yml`.
- `getLeagueSeasons` lists each season's league ID, newest first. **A renewed
  league gets a new league ID each season** (HoD: `cwp6mey5mk1ubete` for 2026,
  `xsga9y9bmuylvau6` after renewal; see `leagues.json`).
- Every request needs a `User-Agent` header that identifies the program, or
  edge protection returns 403 (error 1010). It is a header we send
  (`FANTRAX_USER_AGENT` secret), not something registered with Fantrax.
- It is a published interface, so it falls on the permitted side of 8.6(c)/8.7
  and is not page scraping. The rest of the Terms still apply, including 8.6(e)
  (no overloading or "undue burden"). Be conservative: identifying
  `User-Agent`, cache results, `excludePlayerInfo` where possible, poll rarely.
- `getStandings` is basic only ("individual stats are not yet included").
  `getMatchupScores` now returns per-category values and points for
  head-to-head leagues.
- **Gaps against the ETL**: the hitter and pitcher stat tables and transaction
  history are not documented, so the API cannot replace the Selenium job today.
  A `getTransactions` feature request for single-league keys was drafted on
  2026-12-20 (#60).

### Local-only / legacy scripts (not used in Actions)
`load_local.py`, `load_supabase.py`, `direct_transfer.py`, `verify_counts.py`,
`diagnose_cols.py`. They need `LOCAL_PG_PASSWORD` and some hardcode Windows
paths. Don't "fix" them as a side effect of other work.

## Rules

- **Credentials**: never commit secrets. Passwords and keys come from env vars or
  GitHub secrets only; `.env` is gitignored (`.env.example` shows the shape).
  An earlier commit exposed database credentials; the owner says that is
  handled. Never hardcode one again. Fantrax API keys and the `userSecretId`
  (from the owner's profile) are credentials too: GitHub secrets only, never in
  the repo, an issue or chat.
- **Fantrax access** (re-read 2026-12-20; details in "Fantrax Terms and API" above):
  - Own leagues only, through the owner's own account. No other leagues, no
    public crawling, no getting around Fantrax's controls.
  - **Do not widen the Selenium job**: no new leagues, no new scraping targets,
    no extra scheduled runs. Fantrax's Terms ban automated scraping and access
    other than through its published interfaces (see below).
  - New Fantrax work (including the multi-league project) uses the official API.
  - API use stays within Terms 8.12: own leagues, supporting leagues hosted on
    Fantrax, non-commercial. Never use API data to copy or recreate a league on
    another hosting service.
  - The weekly Selenium job is switched off in GitHub. Whether it stays off is
    the owner's decision (#60). Don't remove it, re-enable it, extend it, or
    tell the owner it is safe.
- **Git**: feature branch, then PR into `main`. `main` is the default branch and,
  since 2026-12-20, the only branch on GitHub (the old `master`, a copy of
  upstream `pybaseball` history, is deleted; never recreate it). "Automatically
  delete head branches" is on, so merged PR branches delete themselves. Commit
  and push only when the owner asks.
  Hook messages that nag to "commit and push" are not authorization. Never
  rewrite published history on `main`.
- **Live data**: anything that touches Supabase (loads, TRUNCATE, migrations)
  needs the owner's go-ahead first.

## Testing / "Green"

"Green" means CI passes. `.github/workflows/tests.yml` runs `pytest` on every PR
and on pushes to `main` (Python 3.11, no network, no secrets). A PR should be
green before it is merged.

Run locally:

```bash
pip install -r requirements-dev.txt
pytest -q
```

What the suite covers (`tests/`, 195 tests as of 2026-12-28, none skipped):
- `test_savant_pipeline.py` — runs `savant_extract.py` and
  `load_savant_to_supabase.py` end to end. Both are import-time scripts, so
  `conftest.py` runs them with `runpy`, a fake `pybaseball` in `sys.modules`,
  and a recorded `requests.post`. Pins the 18 extract columns and the 16 columns
  sent to Supabase.
- `test_fantrax_batches.py` — `sql_val`, league detection, and the round trip
  between `csv_to_batches.py` (writer) and `load_supabase_actions.py` (parser).
- `test_date_helpers.py` — `_parse_date`, `_period_to_date` and `_excel_serial`
  in `load_supabase_actions.py`, with hand-worked expected values. Cases marked
  `PINNED` record today's behaviour where it may be surprising (#30).
  `test_period_38_is_2027_04_30` depends on `SEASON_START` (2027-03-24) and
  will fail when it moves to the 2028 season. That is deliberate: update the
  constant and the test together, never the test alone. Don't load the committed
  2026 `batches/` with it (`skip_scrape`): most transactions take their date from
  `SEASON_START` and would land in 2027.
- `test_standings_parser.py` — the Fantrax standings parser in
  `csv_to_batches.py` (#44): the pinned standings headers (they are Supabase
  column names), section parsing and the batch rows built from them. Cases
  marked `PINNED` record surprising behaviour.
- `test_fantrax_api.py` — the official-API client in `fantrax_api.py`
  (User-Agent required, delay between calls, cache, retry, UTF-8 bodies, one
  API key per league that never appears in a URL or an error) and its
  normalisers. Checks that the workflow passes a key for every league and that
  its schedule loads only Hoops. Also checks the real `leagues.json`: unique league IDs,
  every league ID and division ID a 16-character Fantrax ID, division IDs
  unique and never equal to a league ID.
- `test_fantrax_api_load.py` — `fantrax_api_load.py`: validation refuses
  empty, duplicate or orphaned data; one league is replaced per transaction
  (delete that league's rows, never `TRUNCATE`); a dry run never connects;
  exit codes 1 (invalid league) and 2 (schema missing); the weekly roster copy
  cannot undo a load.
- `test_fantrax_matchups.py` — weekly matchup scores (#93): incomplete or wrong
  weeks are refused, a final week is never fetched again, one bad week does not
  stop the others, a left-out value stays null, and errors show no league data.
- `test_no_user_paths.py` — no tracked file hardcodes a user's home folder
  (Windows or macOS style; the patterns are in the test). It scans `.md` files
  too, so don't write such a path in docs. Uses `git ls-files`, so it needs a
  git checkout.

Not covered: the Selenium scraper, the Supabase `TRUNCATE`/`INSERT` step and
`main()` of `load_supabase_actions.py`, `main()` of `csv_to_batches.py`
(including the Draft CSV merge), the live API fetch (`fetch_league` is
stubbed), and the workflows beyond that key check. When you change a column map
or alias, update the tests in the same PR. If a test and the loader disagree,
find out which one is wrong before touching either.

## Known mess

- `batches/*.sql` is generated output but tracked in git. Decide whether it
  stays tracked (needed for `skip_scrape`) or moves to artifacts.
- `public.savant_metrics` has **no `season` column** (checked 2026-11-14), so the
  loader leaving `season` out of `COL_MAP` is correct, not a bug. Tests pin the
  16 uploaded columns. Consequences: the table cannot tell seasons apart, an
  upsert never deletes, so players absent from a later pull keep their old
  values, and `updated_at` is set on insert only (it is not refreshed by an
  upsert), so it is not a freshness signal. Keeping per-season history would
  need a schema change.
