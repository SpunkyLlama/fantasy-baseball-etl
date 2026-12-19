# MANAGER: state-back of the builder manager session

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in
`PROJECT-RULES.md`; this file is state.

## START HERE

- 2026-12-19: PR #57 (#44, standings parser tests) was re-proved, reviewed
  and squash-merged as `e514fb9`. #44 is closed.
- No builder is running. Two stopped builder sessions, each started by an
  earlier manager session, are still listed (see "Builders running").
  This session may not resume them or close them out
  (`session-dispatch`, "only for a builder this session dispatched").
- #58 records the owner's decision: one planner and one queue across both
  baseball repos. It is `Tier: unset`: the planner sets the tier.
- The code review uses `tools-code-review` until the ETL ruleset (#33)
  exists.
- Python: the window's default is 3.14. Before a dispatch, put the `etl311`
  conda env (Python 3.11, matches CI) first on PATH in the same PowerShell
  command as `dispatch.ps1`, so the worktree `.venv` is made from 3.11.

## What this session answers for

Dispatch (under `session-dispatch`), the owner's queue, the two-key merge,
closeout, and this file.

## Builders running

None. Stopped, and left for the owner to remove:

- `etl-44` (#44): PR #57 merged. The remote branch was auto-deleted. The
  local branch `worktree-etl-44` is still there. Because of the squash,
  `git cherry` shows both commits as `+`, but the branch's tree diff
  against `main` is empty. The worktree holds only ignored files. Owner
  runs `claude rm` on the session, then `git branch -D worktree-etl-44`.
- `ticket-33-etl-ruleset` (#33): no PR seen. Its worktree is at
  `b181ec4`. Its state is not checked.

## Open PRs

None from builders.

## Dispatch, as proven

- 2026-11-29, #24 at tier low: dry run, then `-Apply`. Builder
  `ticket-24-date-helpers` (Sonnet 5.5, effort medium, turn cap 30, 49 deny
  rules, no profile). Record: #24 comments.
- Re-proof and merge of PR #30: scope checked with `gh pr diff --name-only`,
  local pytest 104 passed, CI CLEAN, code review at `low` against
  `tools-code-review`. No blocking finding; advisory F1 deferred to #31.
  Squash-merged as `14d1ea1` with `--match-head-commit`.
- Closeout of #24: builder stopped, `git cherry` all `-`, local branch
  deleted, remote branch auto-deleted, worktree and session removed.
- 2026-12-19, PR #57 (#44, tier low): review round 1 at `e55205d` found
  three advisories. The builder fixed F1 at `e13765d` and answered F3.
  F2 (the PR body) was refused to the builder and parked as an owner
  Action. The owner ran it. A different reviewer did the re-check.
  Re-proof at `e13765d`: CI SUCCESS / CLEAN, local pytest 154 passed,
  privacy guard 2 passed. Squash-merged as `e514fb9` with
  `--match-head-commit`. Record: PR #57 and #44 comments.

## Waiting on the owner (pointer to NEEDS-OWNER.md)

Decisions: keep the weekly Selenium job; keep `batches/*.sql` tracked.
Action: paste the `v_player_projections` SQL into hod-decision-engine#1.

## Queue entries raised

None open by this session.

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
- 2026-12-19: #44 option (a): the owner ran the break-on-purpose proof by
  hand. Record: PR #57.
- 2026-12-19: one planner and one queue across both baseball repos (owner's
  answer (a) in the pane). Record: #58. Next: the planner sets the tier.
  The `queues` setting is the owner's to write.

## Lessons

- Dispatch-plugin lessons (no `2>&1` on `dispatch.ps1`; leave the worktree
  before `claude rm`; no dispatch while a settings PR is open; committing
  the owner's settings edit unchanged): SpunkyLlama/ClaudeModBods#47.
- A builder's settings refuse `gh pr diff`; the manager checks scope at
  re-proof.
- A builder's settings also refuse `gh pr edit` and `gh pr ready`. A brief
  whose done condition needs a PR-body change or the ready mark should say
  that the owner does it, or the planner should ask the owner for an allow
  rule.
- A builder can stop without reporting when no peer session is clearly the
  manager (#44 on 2026-12-10). The owner's message to the builder should
  name the manager session.
- A follow-up or closeout of a builder started by an earlier manager session
  goes to the owner: `claude attach` to resume it, and `claude rm` to
  remove it.
- Never use `claude <word>` to try out a subcommand. A word it does not know
  becomes a prompt, and a one-off session starts.
