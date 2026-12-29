"""Offline tests for fantrax_matchups.py: no network, no database."""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

import fantrax_matchups as mu

NOW = datetime(2026, 12, 29, 12, tzinfo=timezone.utc)
WEEK = {"league_id": "L", "period": 1, "is_playoff": False}


def side(tid, score=10.5):
    return {"teamId": tid, "teamName": "Secret Team", "score": score, "gamesPlayed": 3}


def reply(period=1, home=None, away=None):
    return {"period": period, "matchups": [{
        "home": side("t1") if home is None else home, "away": side("t2", 7) if away is None else away,
        "categories": [
            {"group": "Player", "name": "Assists", "shortName": "AST",
             "home": {"value": 4.0, "display": "4", "points": 6.0}, "away": {"points": 0.0}},
        ]}]}


def info():
    def p(n, start, end):
        return {"number": n, "startDate": start, "endDate": end}
    return {"teamInfo": {"t1": {}, "t2": {}}, "playoffs": {"lastRegularSeasonPeriod": 3},
            "scoringPeriods": [p(1, "2026-12-01", "2026-12-07"), p(2, "2026-12-14T08:00:00Z", "2026-12-27T07:59:00Z"),
                               p(3, "2026-12-28", "2027-01-03"), p(4, "2027-01-04", "2027-01-10")]}


# ── one week's reply -> rows ──────────────────────────────────────────────────

def test_both_sides_become_rows_with_their_own_opponent_and_categories():
    scores, cats = mu.norm_matchups(WEEK, reply(), {"t1", "t2"})
    assert [(r["team_id"], r["opponent_team_id"], r["is_home"], r["score"]) for r in scores] == [
        ("t1", "t2", True, 10.5), ("t2", "t1", False, 7)]
    assert [(c["team_id"], c["category"], c["total"], c["points"]) for c in cats] == [
        ("t1", "AST", 4.0, 6.0), ("t2", "AST", None, 0.0)]  # a left-out value is NULL, not 0


def test_playoff_bye_is_skipped_and_the_other_team_kept():
    scores, _ = mu.norm_matchups({**WEEK, "is_playoff": True}, reply(away={"bye": True}), {"t1", "t2"})
    assert [(r["team_id"], r["opponent_team_id"]) for r in scores] == [("t1", None)]


@pytest.mark.parametrize("data, message", [
    (reply(period=2), "not for that week"),
    ({"period": 1, "matchups": []}, "no teams"),
    (reply(away=side("t1")), "appears twice"),
    (reply(away=side("stranger")), "not in the league"),
    (reply(away={"bye": True}), "1 teams, expected 2"),  # not allowed in the regular season
    (reply(home=side("t1", None)), "not a number"),
])
def test_incomplete_or_wrong_weeks_are_refused(data, message):
    with pytest.raises(mu.fa.FantraxApiError, match=message) as e:
        mu.norm_matchups(WEEK, data, {"t1", "t2"})
    assert "Secret Team" not in str(e.value) and "stranger" not in str(e.value)


# ── which weeks to fetch ──────────────────────────────────────────────────────

def pick(saved):
    return [w["period"] for w in mu.weeks_to_fetch(mu.norm_weeks("L", info()), saved, NOW)]


def test_first_load_takes_every_started_week_and_no_future_one():
    assert pick({}) == [1, 2, 3]


def test_a_final_week_is_left_alone_and_recent_ones_are_refreshed():
    yesterday = NOW - timedelta(days=1)
    assert pick({1: yesterday, 2: yesterday, 3: yesterday}) == [2, 3]


def test_a_week_last_saved_before_it_was_final_is_fetched_again_however_late():
    """After an outage, a week saved half-way must not stay half-way."""
    assert 1 in pick({1: datetime(2026, 12, 5, tzinfo=timezone.utc)})


def test_playoff_weeks_are_marked_and_bad_dates_are_refused():
    assert [w["is_playoff"] for w in mu.norm_weeks("L", info())] == [False, False, False, True]
    bad = info()
    bad["scoringPeriods"][0]["endDate"] = "Dec 7"
    with pytest.raises(mu.fa.FantraxApiError, match="not an ISO date"):
        mu.norm_weeks("L", bad)


# ── load() and check() ────────────────────────────────────────────────────────

class Api:
    def __init__(self, bad=()):
        self.bad, self.weeks = bad, []

    def get(self, endpoint, **p):
        if endpoint == "getLeagueInfo":
            return info()
        self.weeks.append(p["period"])
        return reply(period=99 if p["period"] in self.bad else p["period"])


class Conn:
    commits = rollbacks = 0

    def cursor(self):
        return self

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def commit(self):
        self.commits += 1

    def rollback(self):
        self.rollbacks += 1


@pytest.fixture
def db(monkeypatch):
    written = []
    monkeypatch.setattr(mu, "tables_present", lambda cur: True)
    monkeypatch.setattr(mu, "saved_weeks", lambda cur, lid: {})
    monkeypatch.setattr(mu, "save_calendar", lambda cur, lid, weeks: None)
    monkeypatch.setattr(mu, "save_week", lambda cur, lid, period, s, c: written.append(period))
    return written


def test_a_bad_week_is_skipped_reported_and_does_not_stop_the_rest(db, capsys):
    conn = Conn()
    assert mu.load(conn, Api(bad={2}), "L", NOW) is False
    out = capsys.readouterr().out
    assert db == [1, 3] and conn.commits == 3 and conn.rollbacks == 1  # calendar + two weeks
    assert "FAILED matchups week 2" in out and "saved weeks 1, 3" in out and "Secret Team" not in out


def test_missing_tables_are_not_a_failure_and_cost_no_calls(db, monkeypatch, capsys):
    monkeypatch.setattr(mu, "tables_present", lambda cur: False)
    api = Api()
    assert mu.load(Conn(), api, "L", NOW) is True
    assert api.weeks == [] and db == [] and "tables not found" in capsys.readouterr().out


def test_database_errors_are_named_but_not_quoted(db, monkeypatch, capsys):
    def boom(*a):
        raise RuntimeError("Key (team_id)=(Secret Team) already exists")
    monkeypatch.setattr(mu, "save_week", boom)
    assert mu.load(Conn(), Api(), "L", NOW) is False
    out = capsys.readouterr().out
    assert "RuntimeError" in out and "Secret Team" not in out


def test_dry_run_checks_only_the_newest_started_week(capsys):
    api = Api()
    assert mu.check(api, "L", NOW) is True
    assert api.weeks == [3] and "week 3 ok, 2 teams" in capsys.readouterr().out
    assert mu.check(Api(bad={3}), "L", NOW) is False


def test_only_hoops_loads_matchups():
    cfg = json.loads((Path(mu.__file__).parent / "leagues.json").read_text(encoding="utf-8"))
    assert [l["key"] for l in cfg["leagues"] if l.get("matchups")] == ["hoops"]
