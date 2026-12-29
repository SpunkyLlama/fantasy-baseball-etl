"""Offline tests for check_matchup_scores.py. Its log is public, so nothing from the league may show."""
import re
from pathlib import Path

import check_matchup_scores as ck

SECRETS = ["Secret Team", "abc123def456ghi7", "secretteamname", "987.25", "Some Player"]


def reply(period=9):
    side = {"teamId": "abc123def456ghi7", "teamName": "Secret Team", "score": 987.25,
            "categories": {"Secret Team": {"value": 987.25}, "secretteamname": {"value": 987.25}}}
    return {"period": period, "matchups": [{"home": side, "away": dict(side, score=0, teamId="zz9")}]}


class FakeApi:
    def __init__(self, fail_period="none"):
        self.calls, self.fail_period = [], fail_period

    def get(self, endpoint, **params):
        self.calls.append((endpoint, params))
        if endpoint == "getLeagueInfo":
            return {"leagueName": "Secret Team", "teamInfo": {"abc123def456ghi7": {"name": "Some Player"}}}
        if params["period"] == self.fail_period:
            raise ck.fa.FantraxApiError("getMatchupScores: HTTP 400")
        return reply(params["period"] or 9)


def run(monkeypatch, capsys, api):
    monkeypatch.setattr(ck.fa, "client_for", lambda league: api)
    code = ck.main()
    out = capsys.readouterr()
    return code, out.out + out.err


def test_output_has_field_names_and_counts_but_no_league_data(monkeypatch, capsys):
    code, out = run(monkeypatch, capsys, FakeApi())
    assert code == 0
    assert "$.matchups[].home.teamId: str x1" in out
    assert "$.matchups[].home.categories.<key>.value: float x2" in out  # both keys hidden
    assert "$.teamInfo.<key>.name: str x1" in out
    assert "period returned: 9, matchups: 1, teams: 2, numeric scores: 2, above zero: 1" in out
    assert [s for s in SECRETS if s in out] == []


def test_asks_only_for_hoops_with_and_without_a_period(monkeypatch, capsys):
    api = FakeApi()
    run(monkeypatch, capsys, api)
    assert {p["leagueId"] for _e, p in api.calls} == {"p5pgetzsmqlu7ool"}
    assert [p["period"] for e, p in api.calls if e == "getMatchupScores"] == [None, 1, 2]


def test_one_failed_call_does_not_stop_the_others(monkeypatch, capsys):
    code, out = run(monkeypatch, capsys, FakeApi(fail_period=1))
    assert code == 1 and "3 of 4 calls worked" in out


def test_unexpected_replies_are_described_not_printed():
    for odd in (["Secret Team"], "Secret Team", None, {"period": "Secret Team", "matchups": "Secret Team"},
                {"matchups": ["Secret Team", {"home": None}]}):
        text = ck.summary(odd) + str(dict(ck.shape(odd)))
        assert "Secret Team" not in text


def test_workflow_is_manual_and_has_no_database_or_upload():
    wf = (Path(ck.__file__).parent / ".github/workflows/fantrax_matchup_check.yml").read_text(encoding="utf-8")
    assert "schedule:" not in wf and "upload-artifact" not in wf
    assert set(re.findall(r"secrets\.(\w+)", wf)) == {"FANTRAX_USER_AGENT", "FANTRAX_API_KEY_HOOPS"}
