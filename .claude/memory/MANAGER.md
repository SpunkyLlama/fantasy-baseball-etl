# MANAGER: state-back of the builder manager session

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in
`PROJECT-RULES.md`; this file is state.

## START HERE

- No builder has been dispatched yet. Dispatch waits on the owner's
  branch-protection action (see NEEDS-OWNER.md).
- `gh` is installed at `C:\Program Files\GitHub CLI\gh.exe`, logged in as
  `SpunkyLlama`. As of 2026-11-29 its folder was not on the session's PATH
  even after a restart, so call it by full path until it is.

## What this session answers for

Dispatch (under `session-dispatch`), the owner's queue, the two-key merge,
closeout, and this file.

## Builders running

None.

## Open PRs

None from builders.

## Dispatch, as proven

Not yet proven: no dry run of `scripts/dispatch.ps1` has been made.

## Waiting on the owner (pointer to NEEDS-OWNER.md)

Decisions: keep the weekly Selenium job; keep `batches/*.sql` tracked; one
planner across both baseball repos or one each. Actions: branch protection;
check the old database credentials were rotated; delete `master` and the
merged remote branches.

## Queue entries raised

None by this session.

## Decided since

- 2026-11-29: Who may merge a builder's PR. Owner answered (a): the manager
  merges green PRs in a dispatch session, except PRs touching the "Always
  parks" paths in PROJECT-RULES.md, which the owner merges one at a time.
  Record: #26. Entry removed from the queue. PROJECT-RULES.md already says
  this; no text change needed.

## Lessons

- A winget install does not reach an already running session's PATH; a
  restart did not fix it either here. Use the full path to `gh.exe`.
