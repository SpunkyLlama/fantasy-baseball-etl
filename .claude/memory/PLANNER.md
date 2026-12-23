# PLANNER: state-back of the planner session

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in
`PROJECT-RULES.md`; this file is state.

Last state-back: 2026-12-07. Nothing moved on the ETL tickets between
2026-11-29 and 2026-12-07: no merge, no new comment, no dispatch.

## START HERE

1. Load `session-rules`; read `CLAUDE.md`, `.claude/memory/PROJECT-RULES.md`,
   this file and `.claude/memory/NEEDS-OWNER.md`.
2. Run `gh issue list --state open` and `gh pr list --state open`. Read a
   ticket with `gh issue view <n> --json body,comments --jq ...` (see
   ClaudeModBods#48, item 1).
3. Do first, in order:
   - When the owner has pasted the `v_player_projections` SQL into
     SpunkyLlama/hod-decision-engine#1: read it and post a verdict per
     Savant column there (null kept as not qualified, or null read as 0).
   - When #52 merges: tell the owner that #53 (owner-led loader fix) can
     start, and that it flips #52's two `PINNED` cases. Before #53 starts,
     put the stale `EXPECTED` question to the owner: update the counts, or
     a tolerance or minimum for player tables (#53,
     issuecomment-7261422957). Without it, #53's honest exit turns the
     weekly job red on its first run.
   - When the manager has re-proofed the #33 draft: check that its
     section 6 carries the owner's Q1 to Q4 answers
     (#33, issuecomment-7261365317) before the owner commits it.
   - If the manager asks: read a builder's PR against its ticket and
     answer no breach or plan breach.

## What this session answers for

The plan (maps, milestones, tickets), each ticket's tier (`Tier:` line and
`tier:` label), briefs, gap tickets, PR reads when the manager asks, and
this file. It does not build, dispatch or write the owner's queue.
`PROJECT-RULES.md` is the owner's: the planner proposes text in an issue
and applies it only on the owner's recorded go (as in #49).

**Which repo** (owner, 2026-11-29): lessons and proposals about the
session-dispatch plugin, its skills or the mods go to ClaudeModBods as
issues, never into this repo's files. This file holds ETL state only.

**Which folder** (owner, 2026-12-07): mod work runs in a session started
in the owner's local ClaudeModBods checkout (the folder is in the owner's
private notes), never from this ETL clone or a scratch clone. This
session plans the ETL; a mod item it finds becomes a ClaudeModBods issue,
and the owner starts a mods-folder session to work it. Record:
ClaudeModBods#49, issuecomment-7485437549.

ClaudeModBods items this session raised: #48 (four plugin lessons), #49
(readiness checklist for the planner and manager), #51 (load the plugins
from a pinned submodule in ClaudeModBods).

Tier labels on GitHub: `tier:low`, `tier:medium`. No `tier:high` yet:
make it when a ticket first needs it.

## Maps

None yet.

## Milestones

| Milestone | Tier | Tickets | State |
|---|---|---|---|
| Stage A: Close the test gaps | medium | #31 (low), #44 (low), #52 (medium), #45 (medium) | #31 done (PR #43, merged before the manager's re-proof; re-proof posted after, clean). #44, #52, #45 briefed, not dispatched: the manager confirmed they wait on the owner's go in its session. Suggested order #44, #52, #45. |
| Stage B: Savant null handling | low | #47 (low), #48 (owner-led) | #47 briefed, ready. #48 is the owner's Power BI checklist. Decision Engine part: SpunkyLlama/hod-decision-engine#1 (Tier: unset, that repo's), waits on the owner's paste of the view SQL. |

Not in a stage: #33 (medium): the builder's draft is on #33
(issuecomment-7261332232) and the owner settled its four open questions;
it waits on the manager's re-proof, then the owner commits it. #53
(owner-led) waits on #52 and on the `EXPECTED` question (START HERE).

`PROJECT-RULES.md` Stages matched this table at PR #50; it does not yet
list #52. Propose that line to the owner with the next rules change.

## Sweeps

- 2026-11-29, `CLAUDE.md` Testing not-covered list against stage A:
  scraper to #45, standings parser to #44 (it is in `csv_to_batches.py`,
  not the loader), Supabase TRUNCATE/INSERT step to #52. Reading it found
  two behaviour gaps (TRUNCATE committed before INSERT; exit 0 on a
  row-count mismatch), now #53.
- 2026-11-29, Stage B downstream: this repo holds no Power BI source and
  no SQL over `savant_metrics`. The Decision Engine is one `index.html`
  reading the view `v_player_projections`; its own `parseFloat(x)||0` at
  lines 2372 to 2374 is display-only. The view's SQL is in no repo.

## Gaps

| Ticket | Tier | From | Brief |
|---|---|---|---|
| #31 | low | advisory F1, review of PR #30 | done, PR #43 |
| #44 | low | stage A sweep | issuecomment-7260665520 |
| #45 | medium | stage A sweep | issuecomment-7260666442 |
| #33 | medium | owner decision in #29, item 2 | issuecomment-7260584833 (in build) |
| #47 | low | Stage B scope | issuecomment-7260958010 |
| #52 | medium | stage A sweep (TRUNCATE/INSERT) | issuecomment-7261162239 |
| #53 | none (owner-led) | #52's reading, owner decision | the ticket body is the plan |
| #66 | medium | dry run 2026-12-20, then PR #79 | issuecomment-7999616806; code is in deny-ruled paths, so owner-led unless the owner opens them (question open) |

## Queue entries raised

- To the manager, for when the #33 draft lands: Action, commit the ETL
  code-review ruleset. The manager will enter it then.
- Paste the `v_player_projections` SQL into hod-decision-engine#1:
  entered by the manager, 2026-11-29, in the main checkout's working copy
  of the queue file; not on `main` as of 2026-12-07.
- The #33 builder's denied-call entry (builders cannot run `gh pr diff`)
  was forwarded to the manager unchanged on 2026-11-29; it reached the
  planner by mistake (ClaudeModBods#48, item 4).

## Asked by the manager

- 2026-11-29: tier and brief for #31. Answered the same day.

## Decided since

All 2026-11-29, by the owner in the planner session:

- The ETL code-review ruleset lives in this repo at
  `.claude/skills/etl-code-review/`. Record: #33, issuecomment-7260584486.
- Stage B is split by owner of the code: ETL test #47, Decision Engine
  audit hod-decision-engine#1, Power BI owner-led #48. Record: #47,
  issuecomment-7260957729.
- The Decision Engine audit gets the view SQL by owner paste; no agent
  reads Supabase. Record: hod-decision-engine#1, issuecomment-7261009411.
- `PROJECT-RULES.md` updated from #49 on the owner's go (PR #50).
- Mod and plugin lessons go to ClaudeModBods (above). This session's
  plugin lessons moved there: ClaudeModBods#48.
- After #52 lands, change the loader: one transaction per table, a
  non-zero exit on a failed table or a row-count mismatch, `pipefail` on
  the workflow step. Record: #53, issuecomment-7261187570. Planner's
  default in #53, open to the owner: a failed table rolls back and the
  run goes on to the next table.
- The #33 draft's open questions: Q1 (E22) blocking; Q2 (E4) advisory;
  Q3 (E10) advisory; Q4 (E16) blocking for a step the PR adds or changes.
  Record: #33, issuecomment-7261365317.

By the owner, 2026-12-07, in the planner session:

- Mod work runs from the local ClaudeModBods checkout (above). Record:
  ClaudeModBods#49, issuecomment-7485437549.
- The planner, manager and owner-queue plugins move into ClaudeModBods
  as a git submodule pinned at `aefbc68`. Record: ClaudeModBods#51.

## Lessons

ETL-only; plugin and tooling lessons are in ClaudeModBods#48.

- Stage A brief limits: no Fantrax read, invented fixtures only (real
  exports name other owners and teams, and the repo is public), and the
  code under test always parks, so a found bug is pinned, not fixed.
- Check where downstream logic actually lives before scoping an audit:
  here it was a Supabase view, not the repo that reads it.
- Before briefing a change to a code file, check the builders' deny rules
  in `.claude/builders.settings.json` (read only). `Edit(load_*.py)` and
  `Edit(.github/workflows/**)` are denied, so a change to the loader or a
  workflow is owner-led, never a builder's ticket (#53).
- Reading code for a test gap can surface behaviour gaps. Ticket the
  tests to pin today's behaviour, and put the behaviour change to the
  owner as its own decision and ticket (#52, #53).
- ETL findings can sit in ClaudeModBods `PLAN.md` (the stale `EXPECTED`
  counts were there, from the owner's 2026-11-28 dry run, and on no ETL
  ticket). Before planning a loader or workflow ticket, search that file
  for the ETL, and copy what applies onto the ETL ticket.
- Before briefing a command, check it is allowed in the builders'
  settings, not only not denied: `gh pr diff`, named in the #33 brief, was
  refused.
