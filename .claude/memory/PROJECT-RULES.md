# PROJECT-RULES

Accepted by the owner on 2026-11-29 (#29). Only the owner edits this file;
an agent proposes text in an issue or a queue entry.

This project's own rules for planner, builder manager and builders. The
rules that are the same in every project are in the `session-rules`
skill; this file adds to them and never loosens its "Never" lines.

The owner's GitHub login is `SpunkyLlama`. On an issue or a PR, only text
that login wrote is the record (`session-rules`, "Whose text counts on a
ticket").

## Green means all of

- every CI check passing on one read of
  `gh pr view <n> --json mergeStateStatus,statusCheckRollup`
  (the `pytest` job in `.github/workflows/tests.yml`: Python 3.11, no
  network, no secrets);
- `.venv/Scripts/python.exe -m pytest -q` (a builder may run it, exactly as
  typed: one command, from the worktree's top, no `cd`, no chain). The `.venv`
  is made in each worktree by the `setup` lines in `dispatch.json`. A builder
  never runs `pip install` (`session-rules`): a package the brief needs parks.
  The manager session is started from a shell with Python 3.11 active, so the
  `.venv` matches CI. (`CLAUDE.md`'s `pytest -q` is the same suite.);
- when a column map or alias changes, the tests change in the same PR
  (`CLAUDE.md`, "Testing / Green");
- the privacy guard `tests/test_no_user_paths.py` stays in the suite and
  passes: no hardcoded user path, no real name in any tracked file;
- on a PR the code review covers: no blocking finding the manager upheld is
  still open (`session-rules`, `references/code-review.md`). Manager runs it.
  The ruleset skill is `tools-code-review` (central skills repo) until an
  ETL ruleset exists (#33).

Not covered by Green (do not claim it is): the Selenium scraper, the Supabase
TRUNCATE/INSERT step and the Fantrax standings parser (`CLAUDE.md`). A PR that
changes one of those parks at the owner. The date helpers in
`load_supabase_actions.py` are covered since #30 (`tests/test_date_helpers.py`).

## Never, in this project

- Touch live data: no Supabase write, TRUNCATE or migration, and no run of any
  loader other than its dry run. Live data needs the owner's go-ahead first
  (`CLAUDE.md`, "Live data").
- Start or dispatch a workflow by any route (`gh workflow run`, the API, the
  web page). `etl.yml` truncates and reloads the database; `savant_etl.yml`
  writes to it. The owner presses Run.
- Read a Fantrax page, or widen the Selenium job (no new leagues, no new
  scraping targets, no extra scheduled runs). New Fantrax work uses the
  official API only, for the owner's own leagues, with an identifying
  `User-Agent`, caching and slow polling (`CLAUDE.md`, "Fantrax access").
- Write a password, key, token, the Fantrax `userSecretId`, `.env` content, a
  user's home path, or the owner's real name into any file, issue, PR or
  comment. Secrets are named, never written.
- "Fix" the local-only legacy scripts (`load_local.py`, `load_supabase.py`,
  `direct_transfer.py`, `verify_counts.py`, `diagnose_cols.py`) as a side
  effect of other work.
- Delete a branch, except a merged one the owner names. Merged PR branches on
  GitHub are deleted automatically.

## Always parks, in this project

Each of these goes to the owner as a Decision or an Action, and the builder
stops there:

- Any PR that touches `.github/workflows/**`, `sql/**`, `fantrax_scraper.py`,
  `fantrax_api.py`, `fantrax_api_load.py`, `load_*.py`, `savant_extract.py`,
  `csv_to_batches.py`, `leagues.json`, `requirements*.txt`, `CLAUDE.md` or
  `.claude/**`. **The manager does not merge these; the owner does, one PR at a time.** Merged
  code in these paths runs against live Supabase on the next schedule with
  nobody pressing Run.
- Any database write, and any apply of a `sql/*.sql` file.
- Whether to keep the weekly Selenium job (open owner decision).
- Whether `batches/*.sql` stays tracked.
- Any read of Fantrax or Baseball Savant by an agent session. For Savant, read
  `robots.txt` in a call of its own first (`session-rules`).

## Names a builder's deny rule holds

A builder stages by folder or with `git add -u`, never by one of these names
(`session-rules`, "Command forms"). The full list is `permissions.deny` in
`.claude/builders.settings.json`; the file names in it are `.env`,
`.claude/settings.json`, `.claude/settings.local.json`,
`.claude/*.settings.json`, `.claude/dispatch.json`,
`.claude/builder-profiles.json`, `.claude/agents/**`,
`.claude/memory/PROJECT-RULES.md`, `.github/workflows/**`, `sql/**`,
`leagues.json`, `requirements*.txt`, `fantrax_scraper.py`, `fantrax_api.py`,
`fantrax_api_load.py`, `load_*.py`, `savant_extract.py`, `csv_to_batches.py`
and `CLAUDE.md`.
Where this list and the settings file differ, the settings file wins.

## Tiers in this project

Haiku never takes a ticket that touches an "Always parks" path, or a test
that pins a column map.

## Stages

| Stage | Tier | Tickets, in order | Waits on |
|---|---|---|---|
| A. Close the test gaps | medium | #24 (date helpers, done in #30), then scraper (offline, fake driver) and standings parser tickets to be written by the planner | nothing |
| B. Savant null handling | low | check that Decision Engine and Power BI treat a null percentile as "not qualified" (read-only audit; the other repo is out of this stage) | owner confirms scope |

A stage's tier is never lower than its highest ticket. A single ticket of a
stage, dispatched on its own, goes at its own tier; the stage's tier applies
when the whole stage is dispatched at once.

## Goal texts

    /goal <what is true when stage A is done>. Met when pytest -q passes with
    the new tests and the new tests fail when the code is broken on purpose.
    Or stop after 80 turns.

## Notes per stage

- **A.** The scraper is Selenium: tests must run offline with a fake, never a
  live login. `conftest.py` already runs import-time scripts through `runpy`
  with a fake `pybaseball`; reuse that pattern. A test that cannot fail does not
  count: break the code once and show the failure.
- **B.** Read-only. No Supabase access.
