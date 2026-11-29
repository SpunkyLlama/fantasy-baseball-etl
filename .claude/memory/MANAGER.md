# MANAGER: state-back of the builder manager session

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in
`PROJECT-RULES.md`; this file is state.

## START HERE

- First builder dispatched, merged and closed out on 2026-11-29: #24, PR #30.
  No builder is running.
- Next dispatchable work waits on the planner: #31 and #33 are `Tier: unset`.
- `PROJECT-RULES.md` is accepted (#29 closed, PRs #34-#36, #38). The code
  review uses `tools-code-review` until the ETL ruleset (#33) exists.
- Builders' settings: 50 deny rules, including `Edit(savant_extract.py)`
  (#39). A dry run on 2026-11-29 confirmed it is passed to builders.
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
  `tools-code-review` (owner's word; now the named ruleset, #34). No blocking finding; advisory F1 deferred to #31. Squash-merged
  as `14d1ea1` with `--match-head-commit`.
- Closeout: builder stopped, `git cherry` all `-`, local branch deleted,
  remote branch auto-deleted, worktree and session removed.

## Waiting on the owner (pointer to NEEDS-OWNER.md)

Decisions: keep the weekly Selenium job; keep `batches/*.sql` tracked; one
planner across both baseball repos or one each.

## Queue entries raised

None by this session.

## Decided since

- 2026-11-29: Who may merge a builder's PR. Owner answered (a). Record: #26.
- 2026-11-29: #24 dispatched at tier low on its own, not as part of Stage A
  (owner's word, recorded on #24).
- 2026-11-29: PR #30 reviewed against `tools-code-review` (owner's word in
  the manager session, recorded on PR #30).
- 2026-11-29: #29 closed. Owner's picks: item 2 `tools-code-review` (#34);
  item 5 add `savant_extract.py` to "Always parks"; item 7 limit haiku;
  item 8 a single stage ticket goes at its own tier (#35). Date helpers moved
  to covered in `PROJECT-RULES.md` (#36) and `CLAUDE.md` (#37). The deny
  rule for `savant_extract.py` was written by the owner (#39) and listed in
  `PROJECT-RULES.md` (#38).

## Lessons

- In Windows PowerShell 5.1, never add `2>&1` to the `dispatch.ps1` call: git
  writes progress to stderr, which then stops the script after the worktree
  is made. Re-running without the redirect reuses the worktree.
- `claude rm` gives EBUSY if the manager's own shell is still inside the
  worktree. Leave the worktree folder before closeout.
- A builder's settings refuse `gh pr diff`; the manager checks scope at
  re-proof.
- An owner's uncommitted edit lives in the working copy only. Committing it
  to a branch and switching back to `main` removes it from the checkout
  that `dispatch.ps1` reads, until the PR merges. Do not dispatch in that
  gap.
- Claude never writes a settings file, even at the owner's request. It may
  commit the owner's own edit unchanged, at the owner's request.
