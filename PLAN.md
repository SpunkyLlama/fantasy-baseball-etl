# PLAN

The order of work for this repo, and what each stage waits on. Written
2026-12-23 from the open issues; updated the same day when stage C finished.

This file holds the order only. Details live in the linked issues, rules in
`CLAUDE.md` and `.claude/memory/PROJECT-RULES.md`, and current state in
`.claude/memory/MEMORY.md`. If they disagree, the issue wins on scope and
`PROJECT-RULES.md` wins on who may do what.

## Goal

HoD (baseball) and Hoops (basketball) load into Supabase through Fantrax's
official API, Savant loads daily, and the Decision Engine and Power BI read
both correctly. Nothing depends on scraping unless the owner decides so (#60).

## Stages

| Stage | Work | Waits on |
|---|---|---|
| A. Close the test gaps | #52, then #45 | Owner's go |
| B. Savant null handling | #47, #48, hod-decision-engine#1 | #47: owner's go. #48: owner. hod-decision-engine#1: the view SQL, pasted by the owner |
| C. Official API working again | #66 (fixed in #79 and #80) | **Done 2026-12-23** |
| D. Basketball load | #64 | **Done 2026-12-23** |
| E. Loader and repo cleanup | #53, #62, #33 | #53: #52 and the `EXPECTED` answer. #62: scoping. #33: owner's commit |
| F. Selenium job: keep or retire | #61, then #60 | #60: Fantrax's reply |
| G. Season rollover | `SEASON_START` and its pinned test, one PR | **Done**: 2027-03-24, in #83 |
| H. Security review | Below | Runs last, except the items marked **early** |

A, B and F do not depend on each other. If #60 retires the Selenium job,
#45 closes undone.

Later, not staged: one planner across both repos (#58).

Done outside the stages: the Decision Engine can read the API tables (#87,
applied 2026-12-23). Dropped: bringing the football ETL into this repo (#65). It
has its own site, which will be linked with the Decision Engine.

## Stage H: Security review

The repo is public, so its files, history, Actions logs and artifacts can be
read by others. The review reads code and settings. Any fix is its own PR, and
any database change needs the owner's go-ahead first.

### Early: do these before the stage they protect

- [x] **Before the first run with an API key (C).** Done in #79 and #80: the key
  is sent only in the POST body and removed from errors, with a test that a
  failed call never prints it.
- [x] **Before saving raw API responses (C).** Not needed: `getStandings` had not
  changed shape, so no raw responses are saved.
- [ ] **Before the Selenium job is ever re-enabled (F).** Finish #61: the
  scraper logs parts of request and response bodies, and `etl.yml` uploads
  those logs and `debug_*.html` page snapshots.

### Final review

- [ ] **Database access.** Finish #76. Writes without signing in were already
  closed when checked on 2026-12-23; leftover policies and untested items
  remain. Re-check RLS and grants on `public`, `fantrax` and `fantrax_api`,
  including the read path in `sql/fantrax_api_read_views.sql` (applied and
  checked 2026-12-23, #87).
- [ ] **Least privilege.** The loaders connect as the database owner, and Savant
  uses the service key. Decide whether narrower roles are worth it, including a
  read-only role for Power BI.
- [ ] **Secrets.** List every GitHub secret and what uses it, and remove unused
  ones. Scan the full git history, not just current files. Credential rotation
  was recorded in #28; confirm that no old credential still works.
- [ ] **Leaked-key check.** #81: stop the API workflow from uploading a file that
  holds a key. A second safeguard; no leak is known.
- [ ] **Artifacts.** Check what each workflow uploads and for how long. Delete
  old artifacts that hold more than they should.
- [ ] **League data in public.** `batches/*.sql` stays in the history after #62.
  Decide whether to accept that or make the repo private.
- [ ] **Dependencies.** Versions are unpinned, and `savant_etl.yml` installs
  packages by name in a job that later uses the service key. Pin them, pin
  Actions to commit SHAs, and decide on Dependabot security updates (off as of
  2026-12-23).
- [ ] **Generated SQL.** `csv_to_batches.py` builds SQL text from Fantrax values.
  Check the escaping in `sql_val` against hostile team and player names.
- [ ] **Repo settings.** Confirm branch protection on `main`, and decide whether
  GitHub Pages should stay on. It publishes from the root of `main`.

### Done when

Every box is ticked, or has a linked issue with the owner's decision. No secret
value, key or personal detail is written in this file, an issue or a PR.

## Keeping this current

Change this file when a stage starts, finishes or changes order, in the same PR
where possible. Progress notes go in `MEMORY.md`, not here.
