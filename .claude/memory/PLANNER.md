# PLANNER: state-back of the planner session

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in
`PROJECT-RULES.md`; this file is state.

Last state-back: 2026-11-29 (second).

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
   - Gap noted, not ticketed: the Supabase TRUNCATE/INSERT step in
     `load_supabase_actions.py` is on `CLAUDE.md`'s not-covered list but
     in no stage. Decide whether it is a ticket (it would need a fake
     `psycopg2`), then ticket it or drop it.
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

Tier labels on GitHub: `tier:low`, `tier:medium`. No `tier:high` yet:
make it when a ticket first needs it.

## Maps

None yet.

## Milestones

| Milestone | Tier | Tickets | State |
|---|---|---|---|
| Stage A: Close the test gaps | medium | #31 (low), #44 (low), #45 (medium) | #31 done (PR #43). #44, #45 briefed; the owner said dispatch A, relayed to the manager as a report; dispatch needs the owner's go in the manager's session. |
| Stage B: Savant null handling | low | #47 (low), #48 (owner-led) | #47 briefed, ready. #48 is the owner's Power BI checklist. Decision Engine part: SpunkyLlama/hod-decision-engine#1 (Tier: unset, that repo's), waits on the owner's paste of the view SQL. |

`PROJECT-RULES.md` Stages matches this table since PR #50.

## Sweeps

- 2026-11-29, `CLAUDE.md` Testing not-covered list against stage A:
  scraper to #45, standings parser to #44 (it is in `csv_to_batches.py`,
  not the loader), Supabase TRUNCATE/INSERT step not ticketed (START
  HERE).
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
| #33 | medium | owner decision in #29, item 2 | issuecomment-7260584833 |
| #47 | low | Stage B scope | issuecomment-7260958010 |

## Queue entries raised

- To the manager, for when the #33 draft lands: Action, commit the ETL
  code-review ruleset.
- To the manager, now: Action, paste the `v_player_projections` SQL into
  hod-decision-engine#1.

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

## Lessons

ETL-only; plugin and tooling lessons are in ClaudeModBods#48.

- Stage A brief limits: no Fantrax read, invented fixtures only (real
  exports name other owners and teams, and the repo is public), and the
  code under test always parks, so a found bug is pinned, not fixed.
- Check where downstream logic actually lives before scoping an audit:
  here it was a Supabase view, not the repo that reads it.
