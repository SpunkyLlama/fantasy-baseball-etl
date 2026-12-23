# PLAN

The order of work for this repo, and what each stage waits on. Written
2026-12-23 from the open issues.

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
| C. Official API working again | #66 | Fantrax sending the two keys |
| D. Basketball load | #64 | C, and the Supabase project running |
| E. Loader and repo cleanup | #53, #62, #33 | #53: #52 and the `EXPECTED` answer. #62: scoping. #33: owner's commit |
| F. Selenium job: keep or retire | #61, then #60 | #60: Fantrax's reply |
| G. Season rollover | `SEASON_START` and its pinned test, one PR | The 2027 opening day |
| H. Security review | Below | Runs last, except the items marked **early** |

A, B, C, F and G do not depend on each other. If #60 retires the Selenium job,
#45 closes undone.

Later, not staged: one planner across both repos (#58) and the football ETL
(#65, which waits on #64).

## Stage H: Security review

The repo is public, so its files, history, Actions logs and artifacts can be
read by others. The review reads code and settings. Any fix is its own PR, and
any database change needs the owner's go-ahead first.

### Early: do these before the stage they protect

- [ ] **Before the first run with an API key (C).** The key goes in the URL
  (`apiKey`), and `requests` puts the full URL in its error messages. The
  workflow saves that output to `api_etl_log.txt` and uploads it. GitHub masks
  secrets in the log view, not inside uploaded files. Send the key in the POST
  body or redact it from errors, and add a test that a failed call never prints it.
- [ ] **Before saving raw API responses (C).** #66 proposes uploading them to
  find the new `getStandings` shape. Check that they hold no key and no
  personal details of league members.
- [ ] **Before the Selenium job is ever re-enabled (F).** Finish #61: the
  scraper logs parts of request and response bodies, and `etl.yml` uploads
  those logs and `debug_*.html` page snapshots.

### Final review

- [ ] **Database access.** Settle #76 (policies that allow writes without
  signing in). It does not have to wait for this stage. Re-check RLS and grants on `public`, `fantrax` and `fantrax_api`, and review
  `sql/fantrax_api_read_views.sql` (a draft, not applied) before it is applied.
- [ ] **Least privilege.** The loaders connect as the database owner, and Savant
  uses the service key. Decide whether narrower roles are worth it, including a
  read-only role for Power BI.
- [ ] **Secrets.** List every GitHub secret and what uses it, and remove unused
  ones. Scan the full git history, not just current files. Credential rotation
  was recorded in #28; confirm that no old credential still works.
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
