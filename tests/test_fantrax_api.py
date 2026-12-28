"""Offline tests for fantrax_api.py (no network). Shapes taken from the live API, 2026-11-15."""
import json
import re
import traceback
from pathlib import Path

import pytest
import requests

import fantrax_api as fa


class FakeResp:
    def __init__(self, status=200, payload=None):
        self.status_code, self._p = status, payload

    def json(self):
        return self._p


class FakeSession:
    def __init__(self, resps):
        self.headers, self.calls, self._r = {}, [], list(resps)

    def post(self, url, params=None, json=None, timeout=None, allow_redirects=True):
        self.calls.append((url, params, json, allow_redirects))
        r = self._r.pop(0)
        if isinstance(r, Exception):
            raise r
        return r


KEY = "FAKE-KEY-123"


def make_api(*resps, sleep=lambda _: None):
    s = FakeSession(resps)
    return fa.FantraxApi("T/1", session=s, sleep=sleep, api_key=KEY), s


def test_user_agent_required(monkeypatch):
    monkeypatch.delenv("FANTRAX_USER_AGENT", raising=False)
    with pytest.raises(RuntimeError):
        fa.FantraxApi(session=FakeSession([]), api_key=KEY)


def test_sends_user_agent_sleeps_and_caches():
    sleeps = []
    api, s = make_api(FakeResp(payload={"a": 1}), sleep=sleeps.append)
    assert api.get("getStandings", leagueId="x") == {"a": 1}
    assert api.get("getStandings", leagueId="x") == {"a": 1}  # cached, no 2nd call
    assert len(s.calls) == 1 and s.headers["User-Agent"] == "T/1"
    assert sleeps == [fa.CALL_DELAY]


def test_retries_then_succeeds_and_raises_on_4xx():
    assert make_api(FakeResp(503), FakeResp(payload={"ok": 1}))[0].get("e") == {"ok": 1}
    with pytest.raises(fa.FantraxApiError, match="e: HTTP 403"):
        make_api(FakeResp(403))[0].get("e")


# ── API key: one per league, in the POST body, never in a URL or an error (#66) ──

def test_parameters_go_in_the_url_but_the_key_only_in_the_body_and_no_redirects():
    api, s = make_api(FakeResp(payload={"a": 1}))
    api.get("getStandings", leagueId="x")
    url, params, body, allow_redirects = s.calls[0]
    assert url == f"{fa.BASE}/getStandings"
    assert params == {"leagueId": "x"}  # Fantrax ignores a leagueId sent only in the body (#66)
    assert body == {"leagueId": "x", "apiKey": KEY}
    assert allow_redirects is False


class NotJson(FakeResp):
    def json(self):
        raise ValueError(f"bad body {KEY}")


@pytest.mark.parametrize("resp", [
    FakeResp(403), FakeResp(307), NotJson(),
    FakeResp(payload={"error": f"bad key {KEY}"}),
    FakeResp(payload={"pageError": {"text": f"bad key {KEY}"}}),
    requests.ConnectionError(f"refused: https://example.invalid/?apiKey={KEY}"),
    requests.Timeout(f"timeout: https://example.invalid/?apiKey={KEY}"),
])
def test_a_failed_call_names_the_endpoint_and_never_shows_the_key(resp):
    with pytest.raises(fa.FantraxApiError) as e:
        make_api(resp)[0].get("getStandings", leagueId="x")
    shown = "".join(traceback.format_exception(e.type, e.value, e.tb))
    assert "getStandings" in str(e.value) and KEY not in shown


def test_each_league_uses_its_own_key(monkeypatch):
    monkeypatch.setenv("FANTRAX_USER_AGENT", "T/1")
    monkeypatch.setenv("FANTRAX_API_KEY_HOD", "fake-hod")
    monkeypatch.setenv("FANTRAX_API_KEY_HOOPS", " fake-hoops\n")  # stray whitespace from a paste
    assert fa.client_for({"key": "hod"})._api_key == "fake-hod"
    assert fa.client_for({"key": "hoops"})._api_key == "fake-hoops"


def test_missing_key_names_the_secret(monkeypatch):
    monkeypatch.delenv("FANTRAX_API_KEY_HOOPS", raising=False)
    with pytest.raises(fa.FantraxApiError, match="FANTRAX_API_KEY_HOOPS is not set"):
        fa.client_for({"key": "hoops"})


def test_workflow_passes_a_key_for_every_configured_league():
    root = Path(fa.__file__).parent
    leagues = json.loads((root / "leagues.json").read_text(encoding="utf-8"))["leagues"]
    wf = (root / ".github/workflows/fantrax_api_etl.yml").read_text(encoding="utf-8")
    for lg in leagues:
        name = fa.api_key_env(lg)
        assert f"{name}: ${{{{ secrets.{name} }}}}" in wf, f"{name} is not passed to the job"


def test_scheduled_run_loads_only_hoops():
    """A scheduled run has no inputs. A blank league would load every league, HoD included."""
    root = Path(fa.__file__).parent
    wf = (root / ".github/workflows/fantrax_api_etl.yml").read_text(encoding="utf-8")
    hoops = [l for l in json.loads((root / "leagues.json").read_text(encoding="utf-8"))["leagues"]
             if l["key"] == "hoops"]
    assert len(re.findall(r"^\s*- cron:", wf, re.M)) == 1
    on_schedule = dict(re.findall(
        r"^\s*(\w+): \$\{\{ github\.event_name == 'schedule' && '([^']+)' \|\| inputs\.\w+ \}\}$", wf, re.M))
    assert on_schedule == {"DRY_RUN": "false", "LEAGUE": hoops[0]["league_id"], "PLAYERS": "true"}


def test_workflow_uploads_only_the_log():
    """The repo is public: fetched rosters, salaries and team names must not reach an artifact."""
    wf = (Path(fa.__file__).parent / ".github/workflows/fantrax_api_etl.yml").read_text(encoding="utf-8")
    code = "\n".join(line.split("#")[0] for line in wf.splitlines())
    assert "--out" not in code
    assert code.count("actions/upload-artifact") == 1
    upload = code.split("actions/upload-artifact", 1)[1]
    assert [l.strip() for l in upload.splitlines() if l.strip().startswith("path:")] == ["path: api_etl_log.txt"]


def test_unexpected_standings_shape_is_named():
    with pytest.raises(fa.FantraxApiError, match=r"expected a list, got dict; top-level keys: \['rows'\]"):
        fa.norm_standings("L", {"rows": []})


def test_norm_rosters_with_and_without_contracts():
    data = {"period": 187, "rosters": {"t1": {"teamName": "A", "rosterItems": [
        {"contract": {"smallId": "0", "name": "1st"}, "id": "05tzn", "position": "P",
         "salary": 7480000.0, "status": "RESERVE"},
        {"id": "03qyv", "position": "OF", "status": "ACTIVE"}]}}}
    r = fa.norm_rosters("L", data)
    assert r[0] == {"league_id": "L", "team_id": "t1", "period": 187, "player_id": "05tzn",
                    "position": "P", "status": "RESERVE", "contract": "1st", "salary": 7480000.0}
    assert r[1]["contract"] is None and r[1]["salary"] is None  # non-contract league


def test_norm_league_and_teams():
    info = {"leagueName": "N", "seasonYear": 2026, "scoringSystem": {"type": "HEAD_TO_HEAD_POINTS_BASED"},
            "teamInfo": {"t1": {"division": "Topps", "name": "Chief (T)", "id": "t1"}}}
    lg = fa.norm_league("L", info, "NBA")
    assert lg["scoring_type"] == "HEAD_TO_HEAD_POINTS_BASED" and lg["sport"] == "NBA"
    assert fa.norm_teams("L", info) == [{"league_id": "L", "team_id": "t1", "name": "Chief (T)", "division": "Topps"}]


def test_norm_standings_and_picks_and_results():
    st = fa.norm_standings("L", [{"teamName": "A", "totalPointsFor": 9161.33, "teamId": "t1",
                                  "gamesBack": 0.0, "rank": 1, "points": "18-2-0", "winPercentage": 0.9}])
    assert st[0]["record"] == "18-2-0" and st[0]["rank"] == 1
    pk = fa.norm_draft_picks("L", {"futureDraftPicks": [
        {"currentOwnerTeamId": "b", "round": 1, "year": 2027, "originalOwnerTeamId": "a"}]})
    assert pk == [{"league_id": "L", "year": 2027, "round": 1, "original_team_id": "a", "current_team_id": "b"}]
    dr = fa.norm_draft_results("L", {"draftPicks": [
        {"division": "Topps", "round": 1, "pick": 1, "teamId": "t", "time": 1769480235000, "playerId": "02yc4"}]})
    assert dr[0]["picked_at"].startswith("2026-01-27") and dr[0]["player_id"] == "02yc4"


def test_empty_responses_do_not_crash():
    assert fa.norm_rosters("L", {}) == [] and fa.norm_standings("L", None) == []
    assert fa.norm_draft_picks("L", None) == [] and fa.norm_draft_results("L", {}) == []


def test_norm_players_tags_sport():
    r = fa.norm_players({"050w9": {"name": "Henderson, Gunnar", "team": "BAL", "position": "SS"}}, "MLB")
    assert r == [{"player_id": "050w9", "sport": "MLB", "name": "Henderson, Gunnar", "team": "BAL", "position": "SS"}]


def test_leagues_config_valid():
    import json
    from pathlib import Path
    lg = json.loads((Path(fa.__file__).parent / "leagues.json").read_text(encoding="utf-8"))["leagues"]
    ids = [l["league_id"] for l in lg]
    assert len(ids) == len(set(ids)) and all(l["sport"] for l in lg)


# Fantrax league and division IDs are "the 16 letters and digits" from the URL
# (developer page, 2026-12-20). Catches a stray prefix such as "_" or "DIV_".
FANTRAX_ID = re.compile(r"[a-z0-9]{16}")


def test_leagues_config_ids_and_divisions():
    import json
    from pathlib import Path
    lg = json.loads((Path(fa.__file__).parent / "leagues.json").read_text(encoding="utf-8"))["leagues"]
    league_ids = {l["league_id"] for l in lg}
    assert all(FANTRAX_ID.fullmatch(i) for i in league_ids), league_ids
    div_ids = []
    for l in lg:
        if "divisions" not in l:
            continue
        divs = l["divisions"]
        assert isinstance(divs, dict) and divs, f"{l['key']}: divisions must be a non-empty object"
        for name, did in divs.items():
            assert name == name.lower() and name, f"{l['key']}: division name {name!r}"
            assert FANTRAX_ID.fullmatch(did), f"{l['key']}.{name}: {did!r} is not a 16-character Fantrax ID"
            div_ids.append(did)
    assert len(div_ids) == len(set(div_ids)), "division IDs must be unique"
    assert not league_ids & set(div_ids), "a division ID must not equal a league ID"


def test_utf8_body_with_text_plain_content_type():
    """Regression: Fantrax sends text/plain without a charset; names with emoji must survive."""
    import requests

    class Raw(requests.Response):
        pass

    r = Raw()
    r.status_code = 200
    r.headers["Content-Type"] = "text/plain"
    r.encoding = "ISO-8859-1"  # what requests assigns to text/plain with no charset
    r._content = '{"leagueName": "H\U0001F3C0Ps \u2014 Est. 2026"}'.encode("utf-8")
    api, _ = make_api(r)
    assert api.get("getLeagueInfo", leagueId="x")["leagueName"] == "H\U0001F3C0Ps \u2014 Est. 2026"
