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

### [ ] Keep the weekly Selenium job?
- Ticket: none yet
- Context: Fantrax's Terms ban automated scraping and access other than through its published interfaces (8.6(g), 8.6(c), 8.7). The weekly job probably conflicts; the risk is to the owner's Fantrax account and league roles. The official API cannot yet replace it: the hitter and pitcher stat tables and transaction history are not documented there.
- Options: (a) keep the job as it is for now and ask Fantrax in writing about the stat tables and transactions; (b) stop the weekly job now and live without those tables until the API covers them; (c) keep it only until the written answer arrives, then decide
- Recommended: (c), because it keeps the stat tables flowing while the question to Fantrax is open, and gives a date to decide by
- Blocks: the multi-league work, which uses the API only
- Raised: 2026-11-24 by Claude (planner)

### [ ] Keep `batches/*.sql` tracked in git?
- Ticket: none yet
- Context: 35 league-data SQL files are tracked in a public repo. `skip_scrape` reuses them. They are generated output.
- Options: (a) keep them tracked, and decide separately whether the repo stays public; (b) stop tracking them and keep them as workflow artifacts, which means changing `skip_scrape`; (c) keep them tracked but move the repo to private
- Recommended: (b), because the files are generated and public league data adds nothing to review
- Blocks: the choice whether the repo stays public
- Raised: 2026-11-24 by Claude (planner)

### [ ] One planner across both baseball repos, or one each?
- Ticket: none yet
- Context: `hod-decision-engine` is a second repo that reads the same Supabase tables. A shared planner and one shared queue are what the plugin's handoff doc recommends.
- Options: (a) one planner for both repos, with one queue in the ETL repo that sessions in both repos read through the `queues` setting; (b) one planner and one queue per repo
- Recommended: (a), because the Decision Engine's work depends on the ETL's tables
- Blocks: the `queues` setting and the second repo's setup
- Raised: 2026-11-24 by Claude (planner)

## Actions

### [ ] Paste the v_player_projections view SQL into hod-decision-engine#1
- Ticket: SpunkyLlama/hod-decision-engine#1 (Stage B, from fantasy-baseball-etl#47)
- Steps:
  1. In the Supabase dashboard, open SQL Editor, or Database, then Views, then `v_player_projections`
  2. Copy the view's definition into a comment on hod-decision-engine#1
- Context: the Decision Engine reads its Savant percentiles and precomputed scores (`format_flag`, `format_mult`, `pts_*`) from this view, and its SQL is in no repo. The owner decided agents do not read the database for it. Claude (planner) posts the verdicts once the SQL is on the ticket.
- Blocks: the Decision Engine half of Stage B
- Raised: 2026-11-29 by Claude (planner), entered by Claude (manager)
