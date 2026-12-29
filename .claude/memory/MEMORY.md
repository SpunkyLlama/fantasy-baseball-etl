# MEMORY.md — project state index

Last updated: 2026-12-28

## Shipped
- Savant ETL runs with the service key (PR #2 merged), combined-name column fix (#3),
  percentile column aliases (#4).
- `CLAUDE.md` and this memory index (PR #5).
- First Green (PR #6): 43 offline pytest tests plus `.github/workflows/tests.yml`,
  which runs on every PR and on pushes to `main`. The PR's check passed on
  Python 3.11. Details and how to run locally are in `CLAUDE.md`.
- Live Savant ETL run 2026-11-14 (run 43640273764, owner-approved): 1,317 rows
  upserted, 0 errors. All sources non-zero; `savant_ev_pct` in the DB runs 1–100
  with quartiles 24/47/73, so it is a percentile, not mph.
- Non-null counts per column in the Savant extract log (PR #10). Second live run
  2026-11-14 (run 43646213135, owner-approved): 1,317 rows, 0 errors. Hitters 245
  of 611 and pitchers 339 of 706 have percentiles/expected stats, the same players
  for both, so the blanks are Savant's (apparently unqualified players), not a
  loading bug. Details in `CLAUDE.md`.
- `savant_metrics` has no `season` column, so omitting it from `COL_MAP` is
  correct (see `CLAUDE.md`, Known mess).
- Fantrax `robots.txt`, Terms of Service and API page read 2026-11-14 (rendered in
  headless Chromium). Terms ban automated scraping and non-published access; the
  API page has no usage terms, only a required `User-Agent`, and does not cover
  the stat tables or transactions. Full findings in `CLAUDE.md`, "Fantrax Terms
  and API". Superseded 2026-12-20: Terms now have 8.12 (API) and the API needs
  a key on every call (#70).
- Remote branches cleaned up (checked 2026-12-20): `main` is the only branch on
  GitHub, `master` and all merged branches are gone, and "Automatically delete
  head branches" is on.
- **Official API working with keys (2026-12-23, #66 closed).** One single-league
  key per league (#79), `leagueId` in the URL and the key only in the POST body
  (#80). Dry run 51384451904 passed for both leagues: hod 28 teams, 1,594
  rosters, 28 standings, 1,960 picks, 1,540 draft results; hoops 28, 841, 28,
  280, 700. `getStandings` had not changed shape: the 2026-12-20 failure was the
  missing key.
- **Hoops loaded (2026-12-23, #64 closed).** Owner-run load 51391572050, `league`
  `p5pgetzsmqlu7ool` only. A read-only count matched the log: 28 teams, 841
  rosters (all with salary and contract), 28 standings, 280 picks, 700 draft
  results (14 with no player). HoD's 2026 rows were not touched.
- The API workflow uploads only its log, not league data (#84).
- **The Decision Engine can read the API tables (2026-12-23, #87).** Migration
  `fantrax_api_read_views` (`sql/fantrax_api_read_views.sql`, #88), owner-approved:
  five read-only views `public.v_api_*`. Checked over the web API with the public
  key: only HoD 2026 and Hoops show, counts match the tables, and signed-out
  visitors have no write rights. The site does not use the views yet.
- NBA player names loaded (owner-run 51395301726): 1,319 players, no Hoops roster
  or draft row without a name. Draft results are now 686: the 14 slots with no
  player are left out (#86).
- `PLAN.md` (#77): the order of work, with a security review as the last stage.
- Signed-out writes to Supabase are closed (read-only check 2026-12-23, #76; note
  in `sql/rls_fix_fantrax.sql` updated in #78). #76 stays open for leftovers.

## In progress (as of 2026-12-23; all merged work is on `main`)
- **Waiting on Fantrax** (asked 2026-12-20, logged on #60): a `getTransactions`
  call for single-league keys.
- **Which leagues are public:** only those with a row in
  `fantrax_api.public_leagues` (owner, 2026-12-23). A renewed league has a new ID
  and needs a new row, HoD 2027 included.
- **Hoops contracts, cap and scoring are live (2026-12-28, #90).** Migration
  `fantrax_api_contracts` (`sql/fantrax_api_contracts.sql`): views
  `v_api_contracts`, `v_api_team_cap`, `v_api_scoring`. Checked as a signed-out
  visitor: every roster row has contract details, no Hoops team is over the cap,
  no write rights. Rules are stored per `league_id` (owner, 2026-12-28: same
  contracts as HoD for now, but leagues may differ). Cap $300M; active, bench and
  injured reserve count, minors do not. A renewed league needs new rows in
  `contract_rules` and `salary_rules`.
  Open: HoD's cap (waiting on the owner), and comparing one team's cap room with
  Fantrax, since penalties entered there are not in our totals.
- **Roster history (#93, #94):** one full copy per league per week, saved by the
  loader after each load (owner, 2026-12-28). Table applied 2026-12-28 (UTC
  2026-12-29) as migration `fantrax_api_roster_history`; not public. First copy
  due with the first scheduled run: check it.
- **Matchup scores (#93), Hoops only:** `fantrax_matchups.py` and
  `sql/fantrax_api_matchups.sql` are tested on a local Postgres, not applied; until
  then the loader skips the step. The first load after that fetches every week so
  far. Then compare each team's weekly scores with `standings.total_points_for`.
- **Hoops refreshes daily (#91),** 11:30 UTC, October to April, live. First
  scheduled run due 2026-12-29: check that it passed.
- **For the league page (hod-decision-engine#5):** filter by
  `league_id`, not season (Fantrax gives 2026 for both Hoops 2026-27 and HoD's
  last season). In Hoops 397 players are on two teams, one per division, so show
  the division. HoD has no player names yet (no MLB names loaded).
- **Football is not coming into this repo (owner, 2026-12-23, #65 closed).** It
  has its own site, which will be linked with the Decision Engine.
- **Reloading Hoops:** `fantrax_api_etl.yml` with `dry_run` false and `league`
  `p5pgetzsmqlu7ool` (the ID, not `hoops`). A blank `league` loads HoD too.
- **HoD 2027 not loaded through the API, on purpose.** Its 1,540 draft results are
  empty slots of the 2027 draft (no `player_id`). Since #86 the loader leaves
  those out, but the 1,540 matching 2027 rows in `draft_picks` would still load.
  The new league ID means a load leaves the 2026 rows (`cwp6mey5mk1ubete`) in
  place, so readers must filter by `league_id`. No ticket yet.
- #81: check the API workflow's output for keys before uploading. Not urgent.
- `leagues.json` now has HoD's renewed league `xsga9y9bmuylvau6` with divisions
  topps `yxsazfpsmuylvavk` and rawlings `93i1n9pcmuylvavk` (#69). The 2026 ID
  `cwp6mey5mk1ubete` is still in `fantrax_scraper.py` on purpose (job off).
- Weekly Selenium job switched off since 2026-12-15; keep or drop is the
  owner's call on #60.
- `SEASON_START` is 2027-03-24 (#83, confirmed by the owner). **Do not load the
  committed 2026 `batches/` with it:** 284 of 327 transactions take their date
  from it. Before `etl.yml` is ever re-enabled, the scraper needs the 2027 IDs
  and `batches/` needs 2027 data.

## Planner to-do (from PLANNER.md START HERE, checked 2026-12-20)
- Now: check that section 6 of the #33 draft carries the owner's Q1 to Q4
  answers (#33, issuecomment-7261365317) before the owner commits
  `.claude/skills/etl-code-review/SKILL.md`. Re-proofed 2026-12-19.
- When the owner pastes the `v_player_projections` SQL into
  hod-decision-engine#1: post a verdict per Savant column (null kept as
  not qualified, or read as 0). Not pasted yet.
- When #52 merges: tell the owner #53 can start and flips #52's two `PINNED`
  cases. Before that, ask the stale `EXPECTED` question (update the counts, or
  a tolerance or minimum; #53, issuecomment-7261422957). #52 not merged yet.
- Ready to dispatch on the owner's go: #52, #45 (Stage A), #47 (Stage B).
- On the manager's request: read a builder's PR against its ticket.

## History: official-API client (merged; originally branch `feat/fantrax-api-client`)
- `fantrax_api.py` + `leagues.json` + `tests/test_fantrax_api.py`: official-API client
  (identifying User-Agent, 1s delay, cache, retry) and normalizers keyed by `league_id`.
  Live read-only run against HoD 2026-11-15: 28 teams, 1,594 roster rows (salary +
  contract included), 28 standings, 420 future picks, 1,540 draft results. `getLeagueInfo`
  needs no `userSecretId`. Writes JSON only; no Supabase writes yet.
- `sql/fantrax_api_schema.sql`: generic multi-league schema (`fantrax_api.*`), APPLIED 2026-11-16 as migration
  `create_fantrax_api_schema` (7 tables, RLS on, no policies, empty until the first live load, 2026-11-22; see below).
- Reconciled 2026-11-15 (read-only SELECTs, owner-approved): API rosters vs the Selenium-loaded
  `Fantrax_Players_*` tables, per league + owner, hash of player id:salary:contract. All 28 groups
  match once two-way players are de-duplicated. The Selenium tables list a two-way player in BOTH the
  hitter and pitcher tables (7 cases: Ohtani, Tolbert, Sanoja, Cortes, Williamson...), so any sum or
  count over both tables double-counts them. The API lists each once. Draft rows match (1,540).
- Basketball league p5pgetzsmqlu7ool added to `leagues.json` (NBA). The NFL
  league is not added and will not be (#65).
- Still missing from the API: hitter/pitcher stat tables, transaction history. Selenium stays for those.
- `fantrax_api_load.py` + `.github/workflows/fantrax_api_etl.yml` (PR #16, on top of PR #15):
  loader is DRY RUN by default (no DB connection); `--load` replaces one league per transaction
  (upsert league, delete that league's rows, insert), refuses empty/duplicate/orphaned data, exits 2
  if the `fantrax_api` schema is missing. Workflow is manual only, `dry_run` defaults to true, no
  schedule. The schema's tables have RLS on, no policies.
- **First live load 2026-11-22 (owner-approved, HoD only: `league=cwp6mey5mk1ubete`, `dry_run=false`).**
  `FANTRAX_USER_AGENT` secret added; Actions dry run passed first (both leagues fetched and validated:
  hoops 28 teams, 834 rosters, 28 standings, 280 picks, 700 draft results; not loaded). Live log:
  leagues=1, teams=28, rosters=1594, standings=28, draft_picks=420, draft_results=1540, no errors.
  Read-only check afterwards: the same counts in `fantrax_api.*`, `hoops` has 0 rows, `players` empty, all
  1,594 roster rows have salary and contract. Roster reconciliation redone on the loaded tables: per
  division, hash of player id:salary:contract per team vs the `fantrax.Fantrax_Players_*` tables
  (free agents dropped, two-way players de-duplicated, ids stripped of `*`): 14 of 14 Topps and 14 of 14
  Rawlings groups match. Not compared: position, status, standings, draft tables. This was the first run
  of the loader against a real database (earlier tests used a fake cursor). The Selenium tables live in
  the `fantrax` schema and carry the owning team abbreviation in `Status` (`FA` = free agent).
- Settled for `hoops`: a league the owner commissions counts as the owner's own (2026-12-19, #64), and all
  841 roster rows have a salary and contract (2026-12-23). Still open: Power BI access (not covered
  by #87) and the front end league switcher.

## Open
- Check downstream (Decision Engine, Power BI) treats a null Savant percentile
  or expected stat as "not qualified", not zero (about 60% of rows are null).
- Test gaps: Selenium scraper (#45), Supabase load step (#52). Standings parser
  and date helpers are covered now.
- **Decide the weekly Selenium job** (#60). The Terms (8.6(g), 8.6(c), 8.7) ban
  automated scraping and any access except Fantrax's published interfaces, with
  no exception for your own account. Also review the scraper's internal API
  replay (`fxpa/req`) for Topps transactions (#61).
- Not yet asked of Fantrax: per-player stats through the API, and whether a
  weekly export-button job is allowed (#60).
- Decide: keep `batches/` tracked? (#62)
- Owner queue, untouched: commit the #33 ruleset; paste the
  `v_player_projections` SQL into hod-decision-engine#1.
- Decide whether to turn off Pages on this repo.
