-- APPLIED 2026-12-23 to Supabase project rlwidfirrdwolaywjpca, with the owner's go-ahead, as the
-- migration `fantrax_api_read_views` (#87). Read path for the Fantrax API tables (fantrax_api.*), for
-- the Decision Engine. Kept here as the record. Any change to it is a live change and needs the
-- owner's go-ahead first (CLAUDE.md, "Live data").
--
-- WHAT BECOMES PUBLIC: anyone holding the site's anon key can read team names, rosters, salaries,
-- contracts, standings and drafts of the leagues listed in fantrax_api.public_leagues, and the player
-- names of those leagues' sports. Owner decisions: 2026-11-22 (same openness as today's public.*
-- tables) and 2026-12-23 (#87: Hoops too, and each league is allowed by name).
--
-- Design:
--   * A league is readable only if its league_id is in fantrax_api.public_leagues. A league loaded
--     later stays hidden until the owner adds it. A renewed league has a NEW league_id, so it needs
--     its own row each season:
--       insert into fantrax_api.public_leagues (league_id, note) values ('<league_id>', '<name, season>');
--     To hide a league again, delete its row.
--   * The fantrax_api schema is NOT added to the API's Exposed schemas, so PostgREST cannot serve its
--     tables directly. The only way in over the API is the public.v_api_* views below.
--   * The views are security_invoker, so Postgres checks the caller's rights and the RLS policies on
--     the base tables. (The older public.v_* views run as the owner and bypass RLS.) Any new view on
--     these tables must be security_invoker too, or it would show every league.
--   * Views created in `public` can get ALL privileges for anon/authenticated by default, so each
--     view is revoked first and then granted SELECT only.
--   * Read only: there are no INSERT/UPDATE/DELETE policies or grants.
-- Safe to re-run, except that a re-run puts back the two leagues in step 1 if they were removed.
--
-- FOR THE SITE: start from v_api_leagues and filter every other view by league_id, not by season:
-- Fantrax gives season 2026 for both Hoops 2026-27 and HoD 2026. Hoops division names end in a space.
-- player_name is NULL until a load with --players fills fantrax_api.players.

-- 1. The leagues anyone may read. The owner edits this list; anon can only read it.
create table if not exists fantrax_api.public_leagues (
  league_id text primary key,
  note      text,
  added_at  timestamptz not null default now()
);
alter table fantrax_api.public_leagues enable row level security;
revoke all on fantrax_api.public_leagues from anon, authenticated;

insert into fantrax_api.public_leagues (league_id, note) values
  ('cwp6mey5mk1ubete', 'HoD, 2026 season'),
  ('p5pgetzsmqlu7ool', 'Hoops, 2026-27 season')
on conflict (league_id) do nothing;

-- 2. Let anon/authenticated read the base tables, through RLS policies.
grant usage on schema fantrax_api to anon, authenticated;
grant select on fantrax_api.public_leagues, fantrax_api.leagues, fantrax_api.teams, fantrax_api.rosters,
               fantrax_api.standings, fantrax_api.draft_picks, fantrax_api.draft_results, fantrax_api.players
  to anon, authenticated;

drop policy if exists api_read_public_leagues on fantrax_api.public_leagues;
create policy api_read_public_leagues on fantrax_api.public_leagues
  for select to anon, authenticated using (true);

do $$
declare t text;
begin
  foreach t in array array['leagues','teams','rosters','standings','draft_picks','draft_results']
  loop
    execute format('drop policy if exists api_read_%1$s on fantrax_api.%1$s', t);
    execute format('create policy api_read_%1$s on fantrax_api.%1$s for select to anon, authenticated '
                   'using (league_id in (select p.league_id from fantrax_api.public_leagues p))', t);
  end loop;
end $$;

-- Players belong to a sport, not a league: readable when a readable league plays that sport. The
-- policy on fantrax_api.leagues applies inside this subquery, so hidden leagues do not count.
drop policy if exists api_read_players on fantrax_api.players;
create policy api_read_players on fantrax_api.players
  for select to anon, authenticated using (sport in (select l.sport from fantrax_api.leagues l));

-- 3. Views in public. loaded_at is the league's last load.
create or replace view public.v_api_leagues with (security_invoker = true) as
select l.league_id, l.name as league_name, l.sport, l.season, l.scoring_type,
       l.start_date, l.end_date, l.fetched_at as loaded_at
from fantrax_api.leagues l;

create or replace view public.v_api_rosters with (security_invoker = true) as
select r.league_id, l.name as league_name, l.season, r.team_id, t.name as team_name, t.division,
       r.player_id, p.name as player_name, r.position, r.status, r.contract, r.salary, r.period,
       l.fetched_at as loaded_at
from fantrax_api.rosters r
join fantrax_api.leagues l on l.league_id = r.league_id
join fantrax_api.teams   t on t.league_id = r.league_id and t.team_id = r.team_id
left join fantrax_api.players p on p.player_id = r.player_id and p.sport = l.sport;

create or replace view public.v_api_standings with (security_invoker = true) as
select s.league_id, l.name as league_name, l.season, s.team_id, t.name as team_name, t.division,
       s.rank, s.record, s.win_pct, s.games_back, s.total_points_for, l.fetched_at as loaded_at
from fantrax_api.standings s
join fantrax_api.leagues l on l.league_id = s.league_id
join fantrax_api.teams   t on t.league_id = s.league_id and t.team_id = s.team_id;

create or replace view public.v_api_draft_results with (security_invoker = true) as
select d.league_id, l.name as league_name, l.season, d.division, d.round, d.pick, d.team_id,
       t.name as team_name, d.player_id, p.name as player_name, d.picked_at, l.fetched_at as loaded_at
from fantrax_api.draft_results d
join fantrax_api.leagues l on l.league_id = d.league_id
left join fantrax_api.teams t on t.league_id = d.league_id and t.team_id = d.team_id
left join fantrax_api.players p on p.player_id = d.player_id and p.sport = l.sport;

create or replace view public.v_api_draft_picks with (security_invoker = true) as
select k.league_id, l.name as league_name, l.season, k.year, k.round,
       k.original_team_id, o.name as original_team_name,
       k.current_team_id,  c.name as current_team_name, l.fetched_at as loaded_at
from fantrax_api.draft_picks k
join fantrax_api.leagues l on l.league_id = k.league_id
left join fantrax_api.teams o on o.league_id = k.league_id and o.team_id = k.original_team_id
left join fantrax_api.teams c on c.league_id = k.league_id and c.team_id = k.current_team_id;

-- 4. SELECT only for anon/authenticated (new views can start with every privilege).
do $$
declare v text;
begin
  foreach v in array array['v_api_leagues','v_api_rosters','v_api_standings','v_api_draft_results','v_api_draft_picks']
  loop
    execute format('revoke all on public.%I from anon, authenticated', v);
    execute format('grant select on public.%I to anon, authenticated', v);
  end loop;
end $$;

-- ROLLBACK (closes the read path again; the loaded data is not touched):
--   drop view if exists public.v_api_leagues, public.v_api_rosters, public.v_api_standings,
--                       public.v_api_draft_results, public.v_api_draft_picks;
--   drop policy if exists api_read_leagues       on fantrax_api.leagues;
--   drop policy if exists api_read_teams         on fantrax_api.teams;
--   drop policy if exists api_read_rosters       on fantrax_api.rosters;
--   drop policy if exists api_read_standings     on fantrax_api.standings;
--   drop policy if exists api_read_draft_picks   on fantrax_api.draft_picks;
--   drop policy if exists api_read_draft_results on fantrax_api.draft_results;
--   drop policy if exists api_read_players       on fantrax_api.players;
--   drop table if exists fantrax_api.public_leagues;
--   revoke all on all tables in schema fantrax_api from anon, authenticated;
--   revoke usage on schema fantrax_api from anon, authenticated;
--
-- Power BI is NOT covered here. It connects over ODBC (DSN PostgreSQL35W) straight to Postgres, not
-- through the API, so it needs no policy or view. If that DSN logs in as `postgres` (not checked) it
-- can already see fantrax_api.* because the owner bypasses RLS. A dedicated read-only role is the
-- tidier option later: create role ... login; grant usage on schema fantrax_api; grant select on all
-- tables in schema fantrax_api; and point the DSN at it.
