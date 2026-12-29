-- APPLIED 2026-12-28 to Supabase project rlwidfirrdwolaywjpca, with the owner's go-ahead, as the
-- migration `fantrax_api_contracts`. Contract rules, salary cap and scoring for the Fantrax API
-- leagues. Builds on sql/fantrax_api_schema.sql and sql/fantrax_api_read_views.sql. Kept here as the
-- record. Any change to it is a live change and needs the owner's go-ahead first (CLAUDE.md, "Live
-- data").
--
-- Why: the API gives each player a contract label ("1st") and a salary, but not what the label means
-- or what the cap is. Those are typed in here from the league's rules page, one set per league_id,
-- because leagues may differ (owner, 2026-12-28).
--
-- WHAT BECOMES PUBLIC: contract rules, cap totals and scoring of the leagues in
-- fantrax_api.public_leagues. Same access model as fantrax_api_read_views.sql: security_invoker
-- views, SELECT only, and a league that is not listed stays hidden.
--
-- A renewed league gets a NEW league_id, so it needs new rows in both tables each season.
-- fantrax_api_load.py never touches these two tables. Safe to re-run: existing rows are kept, so to
-- change a rule, UPDATE the row.

-- 1. What each contract label means, per league.
create table if not exists fantrax_api.contract_rules (
  league_id       text not null,
  contract        text not null,          -- as Fantrax writes it; matches rosters.contract
  description     text,
  contract_years  int not null check (contract_years > 0),
  contract_year   int not null check (contract_year between 1 and contract_years),
  years_remaining int not null check (years_remaining > 0),  -- counts the current season
  is_expiring     boolean not null,       -- ends after the current season
  primary key (league_id, contract)
);

-- Hoops. Fantrax's Contracts page (owner's screenshot, 2026-12-28) lists only 1st, FA and Minor.
-- 2nd and 3rd are the later years of the same 3-year deal, as in HoD (owner: "same contracts as HoD").
-- HoD: copied from fantrax.contract_type_ref on 2026-12-28 (its discount_pct is not copied).
insert into fantrax_api.contract_rules
  (league_id, contract, description, contract_years, contract_year, years_remaining, is_expiring) values
  ('p5pgetzsmqlu7ool', '1st',   '1st year of 3-year deal',   3, 1, 3, false),
  ('p5pgetzsmqlu7ool', '2nd',   '2nd year of 3-year deal',   3, 2, 2, false),
  ('p5pgetzsmqlu7ool', '3rd',   '3rd year of 3-year deal',   3, 3, 1, true),
  ('p5pgetzsmqlu7ool', 'FA',    'Free agent - current year', 1, 1, 1, true),
  ('p5pgetzsmqlu7ool', 'Minor', 'Rookie / Minor eligible',   1, 1, 1, false),
  ('cwp6mey5mk1ubete', '1st',   '1st year of 3-year deal',   3, 1, 3, false),
  ('cwp6mey5mk1ubete', '2nd',   '2nd year of 3-year deal',   3, 2, 2, false),
  ('cwp6mey5mk1ubete', '3rd',   '3rd year of 3-year deal',   3, 3, 1, true),
  ('cwp6mey5mk1ubete', '4th',   '4th year of 6-year deal',   6, 4, 3, false),
  ('cwp6mey5mk1ubete', '5th',   '5th year of 6-year deal',   6, 5, 2, false),
  ('cwp6mey5mk1ubete', '6th',   '6th year of 6-year deal',   6, 6, 1, true),
  ('cwp6mey5mk1ubete', 'FA',    'Free agent - current year', 1, 1, 1, true),
  ('cwp6mey5mk1ubete', 'Minor', 'Minor contract',            1, 1, 1, false),
  ('cwp6mey5mk1ubete', 'X',     'Expiring contract',         1, 1, 1, true),
  ('cwp6mey5mk1ubete', '25pct', 'New owner 25% discount',    3, 1, 3, false)
on conflict (league_id, contract) do nothing;

-- 2. Salary settings, per league.
create table if not exists fantrax_api.salary_rules (
  league_id     text primary key,
  salary_cap    numeric not null check (salary_cap > 0),
  min_salary    numeric,
  fa_salary     numeric,                  -- default free agent salary
  cap_statuses  text[] not null           -- roster statuses that count toward the cap
);

-- Hoops: Fantrax's Salaries page (owner's screenshot, 2026-12-28): "Bench, Injured Reserves" count
-- toward the team salary, on top of active players. Minors is not listed, so it does not count.
-- HoD has no row: its cap has not been confirmed, so its cap columns below are NULL.
insert into fantrax_api.salary_rules (league_id, salary_cap, min_salary, fa_salary, cap_statuses) values
  ('p5pgetzsmqlu7ool', 300000000, 2000000, 2000000, array['ACTIVE','RESERVE','INJURED_RESERVE'])
on conflict (league_id) do nothing;

-- 3. Read access, by the same allow list as the other tables.
do $$
declare t text;
begin
  foreach t in array array['contract_rules','salary_rules']
  loop
    execute format('alter table fantrax_api.%I enable row level security', t);
    execute format('revoke all on fantrax_api.%I from anon, authenticated', t);
    execute format('grant select on fantrax_api.%I to anon, authenticated', t);
    execute format('drop policy if exists api_read_%1$s on fantrax_api.%1$s', t);
    execute format('create policy api_read_%1$s on fantrax_api.%1$s for select to anon, authenticated '
                   'using (league_id in (select p.league_id from fantrax_api.public_leagues p))', t);
  end loop;
end $$;

-- 4. Views. team_id is the owner ID: Fantrax gives one per team, so an owner with a team in each
-- division has two.

-- One row per team and player. A label with no rule shows NULL years, so it can be spotted.
create or replace view public.v_api_contracts with (security_invoker = true) as
select r.league_id, l.name as league_name, l.season, r.team_id, t.name as team_name, t.division,
       r.player_id, p.name as player_name, r.position, r.status,
       r.contract, c.description as contract_description, round(r.salary) as salary,
       c.contract_years, c.contract_year, c.years_remaining, c.is_expiring,
       r.status = any (s.cap_statuses) as counts_toward_cap, l.fetched_at as loaded_at
from fantrax_api.rosters r
join fantrax_api.leagues l on l.league_id = r.league_id
join fantrax_api.teams   t on t.league_id = r.league_id and t.team_id = r.team_id
left join fantrax_api.contract_rules c on c.league_id = r.league_id and c.contract = r.contract
left join fantrax_api.salary_rules   s on s.league_id = r.league_id
left join fantrax_api.players        p on p.player_id = r.player_id and p.sport = l.sport;

-- One row per team. Added up from current rosters, so a cap penalty or adjustment entered in Fantrax
-- is not included. cap_salary and cap_space are NULL for a league with no salary_rules row.
create or replace view public.v_api_team_cap with (security_invoker = true) as
select v.league_id, v.league_name, v.season, v.team_id, v.team_name, v.division,
       count(*) as players, sum(v.salary) as total_salary, s.salary_cap,
       case when s.league_id is not null
            then coalesce(sum(v.salary) filter (where v.counts_toward_cap), 0) end as cap_salary,
       s.salary_cap - coalesce(sum(v.salary) filter (where v.counts_toward_cap), 0) as cap_space,
       v.loaded_at
from public.v_api_contracts v
left join fantrax_api.salary_rules s on s.league_id = v.league_id
group by v.league_id, v.league_name, v.season, v.team_id, v.team_name, v.division, v.loaded_at,
         s.league_id, s.salary_cap;

-- One row per scoring category, from the rules the loader already saves in leagues.scoring.
create or replace view public.v_api_scoring with (security_invoker = true) as
select l.league_id, l.name as league_name, l.season, g.item -> 'group' ->> 'name' as scoring_group,
       c.item -> 'scoringCategory' ->> 'code' as category_code,
       c.item -> 'scoringCategory' ->> 'shortName' as category,
       c.item -> 'scoringCategory' ->> 'name' as category_name,
       c.item -> 'position' ->> 'code' as position_code,
       (c.item ->> 'points')::numeric as points, l.fetched_at as loaded_at
from fantrax_api.leagues l
cross join lateral jsonb_array_elements(l.scoring) as g(item)
cross join lateral jsonb_array_elements(g.item -> 'configs') as c(item);

do $$
declare v text;
begin
  foreach v in array array['v_api_contracts','v_api_team_cap','v_api_scoring']
  loop
    execute format('revoke all on public.%I from anon, authenticated', v);
    execute format('grant select on public.%I to anon, authenticated', v);
  end loop;
end $$;

-- ROLLBACK (the loaded league data is not touched):
--   drop view if exists public.v_api_team_cap, public.v_api_contracts, public.v_api_scoring;
--   drop table if exists fantrax_api.contract_rules, fantrax_api.salary_rules;
