# NEEDS-OWNER

DRAFT for the owner to review and copy by hand to
`<ETL main checkout>/.claude/memory/NEEDS-OWNER.md`. Entries are seeded from
the ETL `CLAUDE.md` and ClaudeModBods `PLAN.md` as of 2026-11-24. No `Session:`
lines: the owner adds one from `/owner id` where an answer should go back to a
session.

What waits on the owner, in one place. The `owner-queue` pane reads the
main checkout's copy of this file and no other.

(Format notes are in the plugin's `templates/NEEDS-OWNER.md`; this draft
follows them: two sections, `### [ ] Title`, `- Label: value` fields.)

## Decisions

## Actions

### [ ] Add the Fantrax API keys as GitHub secrets when they arrive
Record: https://github.com/SpunkyLlama/fantasy-baseball-etl/issues/66#issuecomment-7891226214
Session: a10f912f-4e43-4d46-8260-0369fc507681
Every Fantrax API call now needs a key, and that is why the dry run failed (#66). Done 2026-12-20: both "Request an API Key" forms sent as "My own league", HoD (xsga9y9bmuylvau6) and Hoops (p5pgetzsmqlu7ool). Left: when Fantrax emails the keys, add each one as a repository secret. Use the names the planner sets on #66, for example FANTRAX_API_KEY_HOD and FANTRAX_API_KEY_HOOPS. Never paste a key into chat, an issue or a file. The builder's fix for #66 reads the keys by name.

### [ ] Ask Fantrax in writing about API coverage and the weekly export job
- Ticket: SpunkyLlama/fantasy-baseball-etl#60
- Steps:
  1. Write to Fantrax support from the owner's own account, by email or the support form
  2. Ask whether the official API (`/fxea/general/`) can give, for the owner's own leagues, per-player hitter and pitcher stats and transaction history, or whether that needs the separate agreement their Terms mention (8.6(c))
  3. Ask whether a weekly automated download of the owner's own league exports, through the site's export buttons, is allowed under their Terms
  4. When they reply, post a summary on #60, with no personal details, and decide there whether the job stays or stops
- Progress 2026-12-20: sent once through Help & Support ("Ask Fantrax", passed to the support team): a `getTransactions` feature request for single-league keys, covering both leagues and linking `docs/DATA-USE.md`. Steps 2 (stats part) and 3 were not asked; step 3 matters only if the job is turned back on. Waiting for Fantrax's reply (#60, issuecomment-7891226837).
- Context: the owner decided on 2026-12-19 to keep the weekly Selenium job until Fantrax answers in writing (#60). Since then the workflow has been switched off in GitHub (`disabled_manually`, last run 2026-12-15). It is not widened, and new Fantrax work uses the API only.
- Blocks: the keep-or-stop decision on the weekly Selenium job, and whether the API can replace it
- Session: a10f912f-4e43-4d46-8260-0369fc507681
- Raised: 2026-12-19 by Claude (manager)

### [ ] Commit the ETL code-review ruleset (etl-code-review)
- Ticket: SpunkyLlama/fantasy-baseball-etl#33
- Steps:
  1. Take the `SKILL.md` text from the fenced block in the draft comment on #33 (issuecomment-7261332232)
  2. Write in the owner's Q1 to Q4 answers (#33, issuecomment-7261365317): rewrite section 6 as settled classes, and change the four `Open (Qn)` cells (E4, E10, E16, E22) to match
  3. Optional: bring E20 and section 4 up to date. Since PR #57, the two standings parsing functions are tested; the standings branch of `main()` is not
  4. Ask the planner to check section 6 before committing
  5. Commit it as `.claude/skills/etl-code-review/SKILL.md`, and change the ruleset line under Green in `PROJECT-RULES.md` from `tools-code-review` to `etl-code-review`
- Context: the builder's draft passed the manager's re-proof on 2026-12-19 (comment on #33): done condition met, and the three cited PRs (2, 3, 18) were spot-checked and match. The path is under `.claude/`, so only the owner commits it. `PROJECT-RULES.md` and `CLAUDE.md` also still list the standings parser as not covered by Green (PR #57), which is the owner's to update.
- Blocks: reviews switching from the stand-in `tools-code-review` to this repo's own ruleset
- Session: a10f912f-4e43-4d46-8260-0369fc507681
- Raised: 2026-11-29 by Claude (planner), entered 2026-12-19 by Claude (manager)

### [ ] Paste the v_player_projections view SQL into hod-decision-engine#1
- Ticket: SpunkyLlama/hod-decision-engine#1 (Stage B, from fantasy-baseball-etl#47)
- Steps:
  1. In the Supabase dashboard, open SQL Editor, or Database, then Views, then `v_player_projections`
  2. Copy the view's definition into a comment on hod-decision-engine#1
- Context: the Decision Engine reads its Savant percentiles and precomputed scores (`format_flag`, `format_mult`, `pts_*`) from this view, and its SQL is in no repo. The owner decided agents do not read the database for it. Claude (planner) posts the verdicts once the SQL is on the ticket.
- Blocks: the Decision Engine half of Stage B
- Raised: 2026-11-29 by Claude (planner), entered by Claude (manager)
