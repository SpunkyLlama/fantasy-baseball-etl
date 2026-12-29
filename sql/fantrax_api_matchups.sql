-- DRAFT, NOT APPLIED. Weekly matchup scores (#93). Needs sql/fantrax_api_schema.sql and
-- sql/fantrax_api_read_views.sql (both applied). Applying this changes live Supabase: needs the owner's
-- go-ahead first (CLAUDE.md, "Live data"). Apply it as ONE migration.
--
-- fantrax_matchups.py fills these tables, one week at a time, for leagues with "matchups": true in
-- leagues.json (Hoops only; owner, 2026-12-28). Until they exist, the loader skips the step.
--
-- WHAT BECOMES PUBLIC: weekly scores of the leagues in fantrax_api.public_leagues. Same access model as
-- fantrax_api_read_views.sql: security_invoker views, SELECT only. Safe to re-run.
--
-- period here is a scoring period (a week). rosters.period is a roster period (a day). Never join them.
create table if not exists fantrax_api.scoring_periods (
  league_id text not null, period int not null, starts_at timestamptz not null, ends_at timestamptz not null,
  is_playoff boolean,
  primary key (league_id, period));

create table if not exists fantrax_api.matchup_scores (
  league_id text not null, period int not null, team_id text not null,
  opponent_team_id text,                  -- NULL for a playoff bye
  is_home boolean not null, score numeric not null, games_played int,
  saved_at timestamptz not null default now(),
  primary key (league_id, period, team_id));

create table if not exists fantrax_api.matchup_categories (
  league_id text not null, period int not null, team_id text not null,
  scoring_group text not null, category text not null, category_name text,
  total numeric,                          -- the stat itself, e.g. 212 rebounds. NULL if Fantrax left it out
  points numeric,                         -- the fantasy points it earned
  primary key (league_id, period, team_id, scoring_group, category));

do $$
declare t text;
begin
  foreach t in array array['scoring_periods','matchup_scores','matchup_categories']
  loop
    execute format('alter table fantrax_api.%I enable row level security', t);
    execute format('revoke all on fantrax_api.%I from anon, authenticated', t);
    execute format('grant select on fantrax_api.%I to anon, authenticated', t);
    execute format('drop policy if exists api_read_%1$s on fantrax_api.%1$s', t);
    execute format('create policy api_read_%1$s on fantrax_api.%1$s for select to anon, authenticated '
                   'using (league_id in (select p.league_id from fantrax_api.public_leagues p))', t);
  end loop;
end $$;

-- One row per team per week, with its opponent's score beside it. The current week is still changing.
create or replace view public.v_api_matchups with (security_invoker = true) as
select m.league_id, l.name as league_name, l.season, m.period, w.starts_at, w.ends_at, w.is_playoff,
       m.team_id, t.name as team_name, t.division, m.is_home,
       m.opponent_team_id, o.name as opponent_name, m.score, om.score as opponent_score,
       m.games_played, m.saved_at
from fantrax_api.matchup_scores m
join fantrax_api.leagues l on l.league_id = m.league_id
left join fantrax_api.scoring_periods w on w.league_id = m.league_id and w.period = m.period
left join fantrax_api.teams t on t.league_id = m.league_id and t.team_id = m.team_id
left join fantrax_api.teams o on o.league_id = m.league_id and o.team_id = m.opponent_team_id
left join fantrax_api.matchup_scores om
       on om.league_id = m.league_id and om.period = m.period and om.team_id = m.opponent_team_id;

-- One row per team, week and scoring category.
create or replace view public.v_api_matchup_categories with (security_invoker = true) as
select c.league_id, l.name as league_name, l.season, c.period, c.team_id, t.name as team_name, t.division,
       c.scoring_group, c.category, c.category_name, c.total, c.points
from fantrax_api.matchup_categories c
join fantrax_api.leagues l on l.league_id = c.league_id
left join fantrax_api.teams t on t.league_id = c.league_id and t.team_id = c.team_id;

do $$
declare v text;
begin
  foreach v in array array['v_api_matchups','v_api_matchup_categories']
  loop
    execute format('revoke all on public.%I from anon, authenticated', v);
    execute format('grant select on public.%I to anon, authenticated', v);
  end loop;
end $$;

-- ROLLBACK (deletes the saved scores; the next load can fetch the season's weeks again):
--   drop view if exists public.v_api_matchups, public.v_api_matchup_categories;
--   drop table if exists fantrax_api.scoring_periods, fantrax_api.matchup_scores,
--                        fantrax_api.matchup_categories;
