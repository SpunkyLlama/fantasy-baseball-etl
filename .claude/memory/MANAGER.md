# MANAGER: state-back of the builder manager session

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in
`PROJECT-RULES.md`; this file is state.

## START HERE

- **The plan, in order** (owner's decisions of 2026-12-19 and 2026-12-20):
  1. **#66 first.** Fantrax's official API now needs a key on every call
     (`apiKey`), and the client sends none. That is why the 2026-12-20 dry
     run failed. The owner requests one single-league key per league and
     adds each as a GitHub secret (queue Action). A builder then sends the
     key in a POST body, never in a URL, stops on any `error` body, and
     saves raw responses. Needs a tier.
  2. **#64, load the basketball league (`hoops`).** Owner: commissioner
     counts as "own league"; contracts stay on; the Decision Engine gets a
     league-choosing front page. Dry run, then a live load on the owner's
     go-ahead. Supabase is paused; the owner restores it before the live
     load.
  3. **#65, integrate benjamininja's football ETL into this repo.** One
     Supabase database for every league, keyed by league ID and owner ID.
     Its open questions (Fantrax access for football, what "owner ID" means,
     whose login counts) wait until #64 is done.
- **Six tickets wait for the planner to set a tier:** #66 (first), #64,
  #65, #61, #62 and #58. No planner session was running on 2026-12-20.
  Dispatch none of them before the planner sets a tier and the owner gives
  the word.
- **`etl.yml` is disabled** (`disabled_manually`, confirmed 2026-12-20) until
  #61's review is done. Re-enabling it is the owner's step. Agents never
  start, stop or change a workflow.
- **#33 (ETL code-review ruleset)** passed re-proof on 2026-12-19. It waits
  on the owner's Action to commit it. Until then the code review uses
  `tools-code-review`.
- No builder is running. Two stopped builders, both started by an earlier
  manager session, are still the owner's to remove (see "Builders running").
- Python: the window's default is 3.14. Before a dispatch, put the `etl311`
  conda env (Python 3.11, matches CI) first on PATH in the same PowerShell
  command as `dispatch.ps1`, so the worktree `.venv` is made from 3.11.

## What this session answers for

Dispatch (under `session-dispatch`), the owner's queue, the two-key merge,
closeout, and this file.

## Builders running

None. Stopped, and left for the owner to remove. Neither was started by
the session that wrote this, so that session does not close them out.
Both were still present on 2026-12-20.

- `etl-44` (#44, session `3dd40dda`, idle): PR #57 merged as `e514fb9`. Its
  worktree and the local branch `worktree-etl-44` remain. After the squash,
  `git cherry` shows `+`, but the tree diff against `main` is empty. Owner
  runs `claude rm 3dd40dda`, then `git branch -D worktree-etl-44`.
- `ticket-33-etl-ruleset` (#33, session `3183cbbe`): done. Its worktree has
  only ignored files, and its branch has no commits of its own. Owner
  runs `claude rm 3183cbbe`, then `git branch -d worktree-ticket-33-etl-ruleset`.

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
- 2026-11-29, #33 at tier medium (earlier manager session): builder
  `ticket-33-etl-ruleset`, no setup. Re-proof on 2026-12-19: done condition
  met, cited PRs 2, 3 and 18 spot-checked and matching. Record: #33
  comments.
- 2026-12-19, PR #57 (#44, tier low): review round 1 at `e55205d` found
  three advisories. The builder fixed F1 at `e13765d` and answered F3.
  F2 (the PR body) was refused to the builder and parked as an owner
  Action. The owner ran it. A different reviewer did the re-check.
  Re-proof at `e13765d`: CI SUCCESS / CLEAN, local pytest 154 passed,
  privacy guard 2 passed. Squash-merged as `e514fb9` with
  `--match-head-commit`. Record: PR #57 and #44 comments.

## Waiting on the owner (pointer to NEEDS-OWNER.md)

No Decisions open. Actions, in the queue's order:
- Request Fantrax API keys (one per league) and add them as GitHub secrets
  (#66).
- Ask Fantrax in writing (after #61). The email draft should now also
  cover the commissioner role and the basketball and football leagues.
- Commit the ETL code-review ruleset (#33).
- Paste the `v_player_projections` SQL into hod-decision-engine#1.

Also the owner's, outside the queue: restore the paused Supabase project
before #64's live load, and remove the two stopped builders.

## Queue entries raised

Each entry names session `a10f912f-4e43-4d46-8260-0369fc507681`. A session
after a `/clear` re-keys them.

- Request Fantrax API keys (one per league) and add them as GitHub secrets
  (2026-12-20)
- Ask Fantrax in writing about API coverage and the weekly export job
- Commit the ETL code-review ruleset (etl-code-review). The planner raised
  it on 2026-11-29, and the manager entered it on 2026-12-19.

Removed once done: "Disable the weekly Fantrax workflow (etl.yml)",
confirmed `disabled_manually` on 2026-12-20 and recorded on #61 and #60.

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
- 2026-12-19: one planner and one queue across the baseball repos (owner's
  answer (a) in the pane). Record: #58. The owner later added that
  benjamininja's football ETL will eventually join. Its Fantrax data comes
  mostly from the same internal `/fxpa/req` call #61 reviews. Note on #58.
- 2026-12-19: keep the weekly Selenium job until Fantrax answers in writing
  (owner's words; option (c)). Record: #60. A draft email was given to the
  owner in chat. Send it only after #61 answers, so that it describes the
  internal call too.
- 2026-12-19: #61 opened on the owner's word: the scraper replays Fantrax's
  internal `/fxpa/req` call for the other division's transaction history,
  and the public repo's workflow artifacts hold its logs. The owner
  decided to disable `etl.yml` until #61 is reviewed. Record: #61, #60.
- 2026-12-19: stop tracking `batches/*.sql` and keep them as workflow
  artifacts (owner's answer (b)). Record: #62.
- 2026-12-19: #64 opened (load `hoops` through the official API) and #65
  opened (integrate benjamininja's football ETL). Record: #64, #65.
- 2026-12-19: `benjamininja` is another person (not the owner's second
  account), a collaborator and a Fantrax user. They have write access, and
  `main`'s ruleset requires a PR and `pytest` but 0 approvals. Record: #65.
- 2026-12-19: "bring in" means integrate the football code into this repo.
  All leagues share one Supabase database, keyed by league ID and owner ID
  (owner's words). Record: #65.
- 2026-12-19: #65's remaining questions wait until the basketball league is
  integrated (owner's words). Record: #65, #64.
- 2026-12-19: #64 answers. The owner is commissioner (not a team owner),
  contracts stay on, and the Decision Engine gets a league-choosing front
  page. Commissioner counts as "own league" (pop-up answer). Record: #64,
  #60.
- 2026-12-20: the `hoops` dry run (run 50558539121) failed on HoD's
  `getStandings`. Its `league` input was blank. Gap ticket #66, `Tier:
  unset`.
- 2026-12-20: `etl.yml` disabled by the owner; confirmed. Record: #61, #60.
- 2026-12-20: the owner reported the Supabase project paused. The dry run
  did not depend on it. Record: #64.
- 2026-12-20: Fantrax's developer page and the 2026-12-15 Terms reviewed,
  from text the owner pasted (agents do not read Fantrax pages). Findings:
  a key is required on every call; use single-league keys, since a
  multiple-league key is tied to fixed IPs, which Actions lacks; new 8.12
  limits API use. The API still has no per-player stats or transactions.
  The owner asked to emulate the football project's public data-use page.
  Record: #66, #60.

## Drift for the owner (rule text only the owner edits)

- `PROJECT-RULES.md` and `CLAUDE.md` still list the Fantrax standings parser
  as not covered by Green. Since PR #57, its two parsing functions are
  tested; the standings branch of `main()` is not.
- `PROJECT-RULES.md` and `CLAUDE.md` still call the Selenium job an open
  decision. It is decided (#60), and the job is disabled until #61.
- `CLAUDE.md`'s "Fantrax Terms and API" section predates the 2026-12-15
  Terms (new 8.12) and the API key (#60, #66).
- The Fantrax rule says "own leagues only" and does not mention the
  commissioner role, which the owner decided counts (#64).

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
- Record every dispatch here at once. #33's re-proof waited three weeks
  because the dispatch was not in this file.
- A pane tick with no `Answer:` line is not an answer. Ask the owner which
  option was chosen before recording anything.
- Never use `claude <word>` to try out a subcommand. A word it does not know
  becomes a prompt, and a one-off session starts.
- A dry run with a blank `league` input fetches every league, in
  `leagues.json` order. To test one league, the owner sets the input.
- Fantrax's `fxea` errors can come back as HTTP 200 with an `error` object,
  which `raise_for_status()` passes. Read a parsing crash on a live reply
  as a possible error body first.
- A secret sent as a URL parameter can leak through exception messages and
  logs. Prefer a POST body.
