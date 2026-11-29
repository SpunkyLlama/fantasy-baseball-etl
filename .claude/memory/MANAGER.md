# MANAGER: state-back of the builder manager session

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in
`PROJECT-RULES.md`; this file is state.

## START HERE

- First builder dispatched, merged and closed out on 2026-11-29: #24, PR #30.
  No builder is running.
- Next dispatchable work waits on the planner: #31 is `Tier: unset`.
- `gh` is on PATH as of 2026-11-29 (logged in as `SpunkyLlama`).
- Python: the window's default is 3.14. Before a dispatch, put the `etl311`
  conda env (Python 3.11, matches CI) first on PATH in the same PowerShell
  command as `dispatch.ps1`, so the worktree `.venv` is made from 3.11.

## What this session answers for

Dispatch (under `session-dispatch`), the owner's queue, the two-key merge,
closeout, and this file.

## Builders running

None.

## Open PRs

None from builders.

## Dispatch, as proven

- 2026-11-29, #24 at tier low: dry run, then `-Apply`. Builder
  `ticket-24-date-helpers` (Sonnet 5.5, effort medium, turn cap 30, 49 deny
  rules, no profile). Record: #24 comments.
- Re-proof and merge of PR #30: scope by `gh pr diff --name-only`, local
  pytest 104 passed, CI CLEAN, code review at `low` against
  `tools-code-review` (owner's word, standing in until #29 item 2 is
  decided). No blocking finding; advisory F1 deferred to #31. Squash-merged
  as `14d1ea1` with `--match-head-commit`.
- Closeout: builder stopped, `git cherry` all `-`, local branch deleted,
  remote branch auto-deleted, worktree and session removed.

## Waiting on the owner (pointer to NEEDS-OWNER.md)

Decisions: keep the weekly Selenium job; keep `batches/*.sql` tracked; one
planner across both baseball repos or one each. Also #29: the open lines in
the draft `PROJECT-RULES.md`, including which ruleset the code review uses.

## Queue entries raised

None by this session.

## Decided since

- 2026-11-29: Who may merge a builder's PR. Owner answered (a). Record: #26.
- 2026-11-29: #24 dispatched at tier low on its own, not as part of Stage A
  (owner's word, recorded on #24).
- 2026-11-29: PR #30 reviewed against `tools-code-review` (owner's word in
  the manager session, recorded on PR #30).

## Lessons

- In Windows PowerShell 5.1, never add `2>&1` to the `dispatch.ps1` call: git
  writes progress to stderr, which then stops the script after the worktree
  is made. Re-running without the redirect reuses the worktree.
- `claude rm` gives EBUSY if the manager's own shell is still inside the
  worktree. Leave the worktree folder before closeout.
- A builder's settings refuse `gh pr diff`; the manager checks scope at
  re-proof.
