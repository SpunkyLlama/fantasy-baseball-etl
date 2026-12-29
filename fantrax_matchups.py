"""Weekly head-to-head scores from Fantrax's getMatchupScores (#93).

Used by fantrax_api_load.py for leagues with "matchups": true in leagues.json. Each week is replaced on
its own, in its own transaction, so loading one week never touches another. A week is fetched until it
has been saved after its results are final (its end plus FINAL_AFTER, because Fantrax applies stat
corrections for up to 7 days after a game). Then it is left alone. The first load fetches every week
played so far.

"Period" here is a scoring period (a week). rosters.period is a roster period (a day): never join them.
Prints counts and week numbers only: the run log is public.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import fantrax_api as fa

SCHEMA = "fantrax_api"
FINAL_AFTER = timedelta(days=8)  # 7 days of stat corrections, plus one for time zones

WEEK_COLS = ["league_id", "period", "starts_at", "ends_at", "is_playoff"]
SCORE_COLS = ["league_id", "period", "team_id", "opponent_team_id", "is_home", "score", "games_played"]
CATEGORY_COLS = ["league_id", "period", "team_id", "scoring_group", "category", "category_name",
                 "total", "points"]


def _when(text) -> datetime:
    try:
        d = datetime.fromisoformat(text)
    except (TypeError, ValueError):
        raise fa.FantraxApiError("getLeagueInfo: a scoring period date is not an ISO date") from None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def norm_weeks(lid: str, info: dict) -> list[dict]:
    last_regular = (info.get("playoffs") or {}).get("lastRegularSeasonPeriod")
    weeks = [
        {"league_id": lid, "period": p.get("number"), "starts_at": _when(p.get("startDate")),
         "ends_at": _when(p.get("endDate")),
         "is_playoff": None if last_regular is None else p.get("number") > last_regular}
        for p in info.get("scoringPeriods") or []
    ]
    if not weeks:
        raise fa.FantraxApiError("getLeagueInfo: no scoring periods")
    return weeks


def norm_matchups(week: dict, data: dict, team_ids: set[str]) -> tuple[list[dict], list[dict]]:
    """One getMatchupScores reply -> (score rows, category rows). Raises if the week is not whole."""
    lid, period = week["league_id"], week["period"]
    where = f"getMatchupScores week {period}"
    if not isinstance(data, dict) or data.get("period") != period:
        raise fa.FantraxApiError(f"{where}: the reply is not for that week")
    scores, categories = [], []
    for m in data.get("matchups") or []:
        sides = {s: m.get(s) or {} for s in ("home", "away")}
        for side, other in (("home", "away"), ("away", "home")):
            tid = sides[side].get("teamId")
            if not tid:  # a playoff bye, or a slot whose team is not known yet
                continue
            score = sides[side].get("score")
            if isinstance(score, bool) or not isinstance(score, (int, float)):
                raise fa.FantraxApiError(f"{where}: a score is not a number")
            scores.append({"league_id": lid, "period": period, "team_id": tid,
                           "opponent_team_id": sides[other].get("teamId") or None,
                           "is_home": side == "home", "score": score,
                           "games_played": sides[side].get("gamesPlayed")})
            for c in m.get("categories") or []:
                v = c.get(side) or {}  # a value Fantrax leaves out stays NULL, never 0
                categories.append({"league_id": lid, "period": period, "team_id": tid,
                                   "scoring_group": c.get("group"), "category": c.get("shortName"),
                                   "category_name": c.get("name"), "total": v.get("value"),
                                   "points": v.get("points")})
    teams = [r["team_id"] for r in scores]
    if len(teams) != len(set(teams)):
        raise fa.FantraxApiError(f"{where}: a team appears twice")
    if not teams or set(teams) - team_ids:
        raise fa.FantraxApiError(f"{where}: no teams, or a team that is not in the league")
    if week["is_playoff"] is False and set(teams) != team_ids:
        raise fa.FantraxApiError(f"{where}: {len(teams)} teams, expected {len(team_ids)}")
    return scores, categories


def weeks_to_fetch(weeks: list[dict], saved: dict[int, datetime], now: datetime) -> list[dict]:
    """Weeks that have started and have not been saved since their results became final."""
    return [w for w in weeks if w["starts_at"] <= now
            and (w["period"] not in saved or saved[w["period"]] <= w["ends_at"] + FINAL_AFTER)]


# ── database ─────────────────────────────────────────────────────────────────

def _insert(cur, table: str, cols: list[str], rows: list[dict]) -> None:
    from psycopg2.extras import execute_batch
    execute_batch(cur, f"INSERT INTO {SCHEMA}.{table} ({', '.join(cols)}) "
                       f"VALUES ({', '.join(['%s'] * len(cols))})",
                  [tuple(r[c] for c in cols) for r in rows], page_size=500)


def tables_present(cur) -> bool:
    cur.execute("SELECT to_regclass(%s)", (f"{SCHEMA}.matchup_scores",))
    return cur.fetchone()[0] is not None


def saved_weeks(cur, lid: str) -> dict[int, datetime]:
    cur.execute(f"SELECT period, min(saved_at) FROM {SCHEMA}.matchup_scores WHERE league_id = %s GROUP BY 1",
                (lid,))
    return dict(cur.fetchall())


def save_calendar(cur, lid: str, weeks: list[dict]) -> None:
    cur.execute(f"DELETE FROM {SCHEMA}.scoring_periods WHERE league_id = %s", (lid,))
    _insert(cur, "scoring_periods", WEEK_COLS, weeks)


def save_week(cur, lid: str, period: int, scores: list[dict], categories: list[dict]) -> None:
    for table in ("matchup_scores", "matchup_categories"):
        cur.execute(f"DELETE FROM {SCHEMA}.{table} WHERE league_id = %s AND period = %s", (lid, period))
    _insert(cur, "matchup_scores", SCORE_COLS, scores)
    _insert(cur, "matchup_categories", CATEGORY_COLS, categories)


# ── entry points for fantrax_api_load.py ─────────────────────────────────────

def _league(api, lid: str) -> tuple[list[dict], set[str]]:
    # The same call fetch_league made, so the client answers it from its cache.
    info = api.get("getLeagueInfo", leagueId=lid, excludePlayerInfo="true")
    return norm_weeks(lid, info), set(info.get("teamInfo") or {})


def _fetch(api, lid: str, week: dict, team_ids: set[str]) -> tuple[list[dict], list[dict]]:
    return norm_matchups(week, api.get("getMatchupScores", leagueId=lid, period=week["period"]), team_ids)


def check(api, lid: str, now: datetime) -> bool:
    """Dry run: fetch and validate the newest started week. No database."""
    try:
        weeks, team_ids = _league(api, lid)
        started = [w for w in weeks if w["starts_at"] <= now]
        if not started:
            print("  matchups: the season has not started")
            return True
        week = max(started, key=lambda w: w["period"])
        scores, categories = _fetch(api, lid, week, team_ids)
    except fa.FantraxApiError as exc:
        print(f"  FAILED matchups: {exc}")
        return False
    print(f"  matchups: week {week['period']} ok, {len(scores)} teams, {len(categories)} category rows")
    return True


def load(conn, api, lid: str, now: datetime) -> bool:
    """Save every week that needs it. A bad week is reported and skipped; the others still load."""
    ok, done = True, []
    try:
        with conn.cursor() as cur:
            if not tables_present(cur):
                conn.rollback()
                print("  matchups: not saved, tables not found (sql/fantrax_api_matchups.sql)")
                return True
            weeks, team_ids = _league(api, lid)
            save_calendar(cur, lid, weeks)
            todo = weeks_to_fetch(weeks, saved_weeks(cur, lid), now)
        conn.commit()  # nothing stays open while we wait on Fantrax
    except Exception as exc:
        conn.rollback()
        print(f"  FAILED matchups: {_describe(exc)}")
        return False
    for week in todo:
        try:
            scores, categories = _fetch(api, lid, week, team_ids)
            with conn.cursor() as cur:
                save_week(cur, lid, week["period"], scores, categories)
            conn.commit()
            done.append(week["period"])
        except Exception as exc:
            conn.rollback()
            ok = False
            print(f"  FAILED matchups week {week['period']}, its saved rows are kept: {_describe(exc)}")
    print(f"  matchups: saved weeks {', '.join(map(str, done)) or 'none'}")
    return ok


def _describe(exc: Exception) -> str:
    # A database error can quote row values, and the log is public. Our own messages never do.
    return str(exc) if isinstance(exc, fa.FantraxApiError) else type(exc).__name__
