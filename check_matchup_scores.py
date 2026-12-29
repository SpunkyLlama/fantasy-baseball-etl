"""Show what Fantrax's getMatchupScores returns for Hoops, without showing any league data (#93).

Prints field names, value types and counts only: the repo is public, so its run logs are too. No
team, player, ID or score is printed. Never connects to a database and writes no files. Makes four
API calls. Temporary: delete it, its test and its workflow once the matchup table is built.

The `period` parameter and the matchups/home/away layout come from the football project's public notes
(benjamininja/Python-PowerBI-DynastyFantasyFootball, notebooks/04m_fantrax_matchup_scores.py).

Env: FANTRAX_USER_AGENT, FANTRAX_API_KEY_HOOPS.  Exit codes: 0 ok, 1 a call failed.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

import fantrax_api as fa

# Looks like a field name (teamId, gamesPlayed). Anything else used as a key could be data: an ID, a
# team name, a date. No digits allowed, because Fantrax IDs are lower-case letters and digits.
FIELD_NAME = re.compile(r"[a-z][A-Za-z]{0,29}")
PERIODS = (None, 1, 2)  # None = whatever Fantrax gives when no period is asked for


def shape(value, path="$", out=None) -> Counter:
    """Count (path, type) over a JSON value. List items are merged. Values are never kept."""
    out = Counter() if out is None else out
    out[(path, type(value).__name__)] += 1
    if isinstance(value, dict):
        named = all(FIELD_NAME.fullmatch(k) for k in value)  # one odd key hides all keys beside it
        for k, v in value.items():
            shape(v, f"{path}.{k if named else '<key>'}", out)
    elif isinstance(value, list):
        for v in value:
            shape(v, f"{path}[]", out)
    return out


def print_shape(value) -> None:
    for (path, kind), n in sorted(shape(value).items()):
        print(f"  {path}: {kind} x{n}")


def _is_number(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def summary(data) -> str:
    """Counts only. The period number is the one value shown."""
    if not isinstance(data, dict):
        return f"top level is {type(data).__name__}"
    matchups = data.get("matchups")
    items = [m for m in matchups if isinstance(m, dict)] if isinstance(matchups, list) else []
    sides = [m[s] for m in items for s in ("home", "away") if isinstance(m.get(s), dict)]
    scores = [s.get("score") for s in sides]
    period = data.get("period")
    return (f"period returned: {period if isinstance(period, int) else type(period).__name__}, "
            f"matchups: {len(items)}, teams: {len({str(s.get('teamId')) for s in sides})}, "
            f"numeric scores: {sum(map(_is_number, scores))}, "
            f"above zero: {sum(_is_number(x) and x > 0 for x in scores)}")


def main() -> int:
    config = json.loads((Path(__file__).parent / "leagues.json").read_text(encoding="utf-8"))
    league = next(l for l in config["leagues"] if l["key"] == "hoops")
    lid = league["league_id"]
    try:
        api = fa.client_for(league)
    except (fa.FantraxApiError, RuntimeError) as exc:
        print(f"FAILED: {exc}", file=sys.stderr)
        return 1

    calls = [("getLeagueInfo", "getLeagueInfo", {"excludePlayerInfo": "true"})]
    calls += [(f"getMatchupScores, period {p if p else 'not given'}", "getMatchupScores", {"period": p})
              for p in PERIODS]
    failed = 0
    for title, endpoint, params in calls:
        print(f"\n== {title}")
        try:
            data = api.get(endpoint, leagueId=lid, **params)
        except fa.FantraxApiError as exc:  # keep going: the other calls still tell us something
            failed += 1
            print(f"  FAILED: {exc}")
            continue
        if endpoint == "getMatchupScores":
            print(f"  {summary(data)}")
        print_shape(data)
    print(f"\n{len(calls) - failed} of {len(calls)} calls worked. No database connection.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
