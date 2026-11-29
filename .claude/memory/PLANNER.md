# PLANNER: state-back of the planner session

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in
`PROJECT-RULES.md`; this file is state.

Last state-back: 2026-11-29.

## START HERE

1. Load `session-rules`; read `CLAUDE.md`, `.claude/memory/PROJECT-RULES.md`,
   this file and `.claude/memory/NEEDS-OWNER.md`.
2. Run `gh issue list --state open` and `gh pr list --state open`. Read a
   ticket with `gh issue view <n> --json body,comments --jq ...`: in this
   shell, `gh issue view <n> --comments` printed nothing (Lessons).
3. Do first, in order:
   - Stage B: settle its scope with the owner, one question at a time,
     then make its milestone and tickets. It partly waits on the owner's
     one-planner-or-two decision (queue).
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

Tier labels on GitHub: `tier:low`, `tier:medium` (made 2026-11-29). No
`tier:high` label yet: make it when a ticket first needs it.

## Maps

None yet.

## Milestones

| Milestone | Tier | Tickets | State |
|---|---|---|---|
| Stage A: Close the test gaps (#1) | medium | #31 (low), #44 (low), #45 (medium) | #31 in build, PR #43 open; #44, #45 briefed, not dispatched. #24 closed before the milestone existed (PR #30). |
| Stage B: Savant null handling | low | none yet | No milestone. Waits on the owner to confirm scope. |

Suggested dispatch order sent to the manager: #31, #44, #45. #45 closes
undone if the owner retires the weekly Selenium job.

## Sweeps

- 2026-11-29, `CLAUDE.md` Testing not-covered list against stage A:
  scraper to #45, standings parser to #44 (it is in `csv_to_batches.py`,
  not the loader), Supabase TRUNCATE/INSERT step not ticketed (START
  HERE).

## Gaps

| Ticket | Tier | From | Brief |
|---|---|---|---|
| #31 | low | advisory F1, review of PR #30 | issuecomment-7260568039 |
| #44 | low | stage A sweep | issuecomment-7260665520 |
| #45 | medium | stage A sweep | issuecomment-7260666442 |
| #33 | medium | owner decision in #29, item 2 | issuecomment-7260584833 |

## Queue entries raised

- 2026-11-29, to the manager: Action, commit the ETL code-review ruleset
  from #33, to be added to the queue when the builder's draft lands on #33.

## Asked by the manager

- 2026-11-29: tier and brief for #31. Answered the same day (Tier: low,
  brief posted, manager told).

## Decided since

- 2026-11-29, owner, in the planner session: the ETL code-review ruleset
  skill lives in this repo at `.claude/skills/etl-code-review/`, not in
  ClaudeModBods. Record: #33, issuecomment-7260584486. Builders cannot
  write under `.claude/`, so the builder posts the draft as a comment on
  #33 and the owner commits it, with the `PROJECT-RULES.md` Green line
  that still names `tools-code-review`.

## Lessons

- In the Bash tool, `gh issue view <n> --comments` gave empty output; use
  `gh issue view <n> --json body,comments --jq ...` and read each
  comment's `author.login`.
- A heredoc holding mixed quotes and backticks failed in the Bash tool;
  write issue and brief bodies with the Write tool, then
  `gh issue create --body-file`.
- A deliverable that must live under `.claude/` cannot be built by a
  builder: brief it as text posted on the ticket, for the owner to commit.
- Stage A brief limits: no Fantrax read, invented fixtures only (real
  exports name other owners and teams, and the repo is public), and the
  code under test always parks, so a found bug is pinned, not fixed.
