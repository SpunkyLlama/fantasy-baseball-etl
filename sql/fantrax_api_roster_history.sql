-- APPLIED 2026-12-29 (UTC) to Supabase project rlwidfirrdwolaywjpca, with the owner's go-ahead, as the
-- migration `fantrax_api_roster_history`. Weekly copies of league rosters (#93). Builds on
-- sql/fantrax_api_schema.sql. Kept here as the record. Any change to it is a live change and needs the
-- owner's go-ahead first (CLAUDE.md, "Live data").
--
-- Why: every load replaces a league's rows in fantrax_api.rosters, so past rosters, salaries and
-- contracts are lost. Weekly copies are the owner's decision (2026-12-28, #93).
--
-- fantrax_api_load.py fills it: after a league loads, its rosters are copied here if that league has no
-- copy for the current week yet (weeks start Monday, UTC). So each week holds one complete copy, from
-- the first good load of that week. A missed day only delays the copy. Until this table exists, the
-- loader skips the step. Nothing ever deletes from it.
--
-- NOT PUBLIC: row-level security is on with no policies, so only the database owner can read it. Add a
-- read path like sql/fantrax_api_read_views.sql when the site needs it. Safe to re-run.
create table if not exists fantrax_api.roster_history (
  league_id  text not null,
  week_start date not null,               -- Monday of the week the copy was made
  team_id    text not null,
  player_id  text not null,
  period     int,
  position   text,
  status     text,
  contract   text,
  salary     numeric,
  saved_at   timestamptz not null default now(),
  primary key (league_id, week_start, team_id, player_id)
);
alter table fantrax_api.roster_history enable row level security;
revoke all on fantrax_api.roster_history from anon, authenticated;

-- ROLLBACK (this deletes the saved history, which cannot be fetched again):
--   drop table if exists fantrax_api.roster_history;
