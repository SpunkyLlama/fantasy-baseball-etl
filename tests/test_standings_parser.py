"""
Fantrax standings parser in csv_to_batches.py (#44).

The standings export is one CSV holding 25 stacked sub-tables. Two functions
turn it into three table loads:

  parse_standings_sections(path)      CSV -> {key: (headers, rows)}
  build_standings_batch_rows(sections) sections -> (standings, hit, pit) rows

Everything here runs on a CSV made up in tmp_path with invented teams. No
file from batches/ and no real export is used.

Cases marked `# PINNED:` record what the code does today where that looks
wrong or surprising. They are not endorsements: if the code is fixed on
purpose, the PINNED test is the one to update.
"""
import pytest

import csv_to_batches as c2b


# ── fixture builders ──────────────────────────────────────────────────────────

OVERALL_HDR = ["Rk", "Team", "FPts", "+/-", "FP/G", "GP", "Hit", "Pit", "PBL"]
PTS_HIT_HDR = ["Rk", "Team", "FPts", "+/-", "R", "1B", "2B", "3B", "HR",
               "RBI", "BB", "SO", "SB", "GIDP"]
STATS_HIT_HDR = ["Rk", "Team", "FPts", "GP", "R", "1B", "2B", "3B", "HR",
                 "RBI", "BB", "SO", "SB", "GIDP"]
PTS_PIT_HDR = ["Rk", "Team", "FPts", "+/-", "IP", "K", "L", "ER", "H",
               "BB", "SV", "QS", "CG", "HLD+PO"]
STATS_PIT_HDR = ["Rk", "Team", "FPts", "GP", "IP", "K", "L", "ER", "H",
                 "BB", "SV", "QS", "CG", "HLD+PO"]

TITLE_OVERALL = "Standings"
TITLE_PTS_HIT = "Standings - Points - Hitting"
TITLE_PTS_PIT = "Standings - Points - Pitching"
TITLE_STATS_HIT = "Standings - Statistics - Hitting"
TITLE_STATS_PIT = "Standings - Statistics - Pitching"

# (team, base added to every cell value so the two teams never share a value)
TEAM_A = "Team A (T)"
TEAM_B = "Team B (R)"
OFFSET = {TEAM_A: 0, TEAM_B: 100}


def cells(base, n, team):
    """n distinct numeric strings base, base+1, ...; cell 1 is the team name."""
    row = [str(base + i) for i in range(n)]
    row[1] = team
    return row


def overall_row(team):
    return cells(500 + OFFSET[team], 9, team)


def pts_hit_row(team):
    return cells(1000 + OFFSET[team], 14, team)


def stats_hit_row(team):
    return cells(2000 + OFFSET[team], 14, team)


def pts_pit_row(team):
    return cells(3000 + OFFSET[team], 14, team)


def stats_pit_row(team):
    return cells(4000 + OFFSET[team], 14, team)


def section_lines(title, header, rows, trailing_header_cells=2):
    """A section as the export lays it out: title, header, rows, blank line."""
    title_line = title + ",,,,"
    header_line = ",".join(header + [""] * trailing_header_cells)
    return [title_line, header_line] + [",".join(r) for r in rows] + [""]


def full_lines():
    teams = [TEAM_A, TEAM_B]
    lines = []
    lines += section_lines(TITLE_OVERALL, OVERALL_HDR, [overall_row(t) for t in teams])
    lines += section_lines(TITLE_PTS_HIT, PTS_HIT_HDR, [pts_hit_row(t) for t in teams])
    lines += section_lines(TITLE_PTS_PIT, PTS_PIT_HDR, [pts_pit_row(t) for t in teams])
    lines += section_lines(TITLE_STATS_HIT, STATS_HIT_HDR, [stats_hit_row(t) for t in teams])
    lines += section_lines(TITLE_STATS_PIT, STATS_PIT_HDR, [stats_pit_row(t) for t in teams])
    return lines


def write_csv(tmp_path, lines, bom=False, name="standings.csv"):
    path = tmp_path / name
    data = ("\n".join(lines) + "\n").encode("utf-8")
    if bom:
        data = b"\xef\xbb\xbf" + data
    path.write_bytes(data)
    return path


def parse(tmp_path, lines, **kw):
    return c2b.parse_standings_sections(write_csv(tmp_path, lines, **kw))


# ── pinned header lists ───────────────────────────────────────────────────────
# These are the Supabase column names. A change here is a schema change.

def test_standings_headers_are_pinned():
    assert c2b.STANDINGS_HEADERS == [
        "Rk", "Team", "League", "FPts", "fp_per_g", "GP",
        "Hit_pts", "Pit_pts", "PBL_pts",
    ]


def test_standings_hit_headers_are_pinned():
    assert c2b.STANDINGS_HIT_HEADERS == [
        "Team", "League", "Rk", "FPts", "GP",
        "pts_R", "pts_1B", "pts_2B", "pts_3B", "pts_HR",
        "pts_RBI", "pts_BB", "pts_SO", "pts_SB", "pts_GIDP",
        "stat_R", "stat_1B", "stat_2B", "stat_3B", "stat_HR",
        "stat_RBI", "stat_BB", "stat_SO", "stat_SB", "stat_GIDP",
    ]


def test_standings_pit_headers_are_pinned():
    assert c2b.STANDINGS_PIT_HEADERS == [
        "Team", "League", "Rk", "FPts", "GP",
        "pts_IP", "pts_K", "pts_L", "pts_ER", "pts_H",
        "pts_BB", "pts_SV", "pts_QS", "pts_CG", "pts_hld_po",
        "stat_IP", "stat_K", "stat_L", "stat_ER", "stat_H",
        "stat_BB", "stat_SV", "stat_QS", "stat_CG", "stat_hld_po",
    ]


# ── parse_standings_sections ──────────────────────────────────────────────────

def test_all_five_sections_found(tmp_path):
    sections = parse(tmp_path, full_lines())
    assert set(sections) == {"overall", "pts_hit", "pts_pit", "stats_hit", "stats_pit"}


@pytest.mark.parametrize("title, key, header, row_fn", [
    (TITLE_OVERALL, "overall", OVERALL_HDR, overall_row),
    (TITLE_PTS_HIT, "pts_hit", PTS_HIT_HDR, pts_hit_row),
    (TITLE_PTS_PIT, "pts_pit", PTS_PIT_HDR, pts_pit_row),
    (TITLE_STATS_HIT, "stats_hit", STATS_HIT_HDR, stats_hit_row),
    (TITLE_STATS_PIT, "stats_pit", STATS_PIT_HDR, stats_pit_row),
])
def test_each_title_is_keyed_to_its_own_section(tmp_path, title, key, header, row_fn):
    # One section per file, so a swapped key in STANDINGS_SECTIONS shows up.
    lines = section_lines(title, header, [row_fn(TEAM_A), row_fn(TEAM_B)])
    sections = parse(tmp_path, lines)
    assert list(sections) == [key]
    headers, rows = sections[key]
    assert headers == header
    assert rows == [row_fn(TEAM_A), row_fn(TEAM_B)]


def test_trailing_empty_header_cells_are_dropped(tmp_path):
    lines = section_lines(TITLE_OVERALL, OVERALL_HDR, [overall_row(TEAM_A)],
                          trailing_header_cells=4)
    headers, _ = parse(tmp_path, lines)["overall"]
    assert headers == OVERALL_HDR


def test_interior_empty_header_cell_is_kept(tmp_path):
    lines = [TITLE_OVERALL + ",,", "Rk,,FPts,,", "1,Team A (T),9"]
    headers, rows = parse(tmp_path, lines)["overall"]
    assert headers == ["Rk", "", "FPts"]
    assert rows == [["1", "Team A (T)", "9"]]


def test_header_and_row_cells_are_stripped(tmp_path):
    lines = [TITLE_OVERALL + ",,", " Rk , Team ", " 1 , Team A (T) "]
    headers, rows = parse(tmp_path, lines)["overall"]
    assert headers == ["Rk", "Team"]
    assert rows == [["1", "Team A (T)"]]


def test_title_is_matched_after_stripping(tmp_path):
    lines = ["  " + TITLE_PTS_HIT + "  ,,", "Rk,Team", "1,Team A (T)"]
    assert "pts_hit" in parse(tmp_path, lines)


def test_row_longer_than_header_is_cut_to_header_width(tmp_path):
    # PINNED: a value in a column whose header is blank is silently dropped
    # (rows are cut to len(headers), and trailing blank headers are removed).
    lines = [TITLE_OVERALL + ",,", "Rk,Team,,", "1,Team A (T),EXTRA,MORE"]
    _, rows = parse(tmp_path, lines)["overall"]
    assert rows == [["1", "Team A (T)"]]


def test_short_data_row_is_not_padded_by_the_parser(tmp_path):
    # The parser keeps a short row short; build_standings_batch_rows pads (_get).
    lines = [TITLE_OVERALL + ",,", "Rk,Team,FPts", "1,Team A (T)"]
    _, rows = parse(tmp_path, lines)["overall"]
    assert rows == [["1", "Team A (T)"]]


@pytest.mark.parametrize("blank", ["", ",,,,", " , ,  ,"])
def test_blank_row_ends_a_section(tmp_path, blank):
    lines = [TITLE_OVERALL + ",,", "Rk,Team", "1,Team A (T)", blank, "2,Team B (R)"]
    _, rows = parse(tmp_path, lines)["overall"]
    assert rows == [["1", "Team A (T)"]]


def test_known_title_right_after_data_ends_the_section_and_starts_the_next(tmp_path):
    lines = [TITLE_OVERALL + ",,", "Rk,Team", "1,Team A (T)",
             TITLE_PTS_HIT + ",,", "Rk,Team", "7,Team B (R)"]
    sections = parse(tmp_path, lines)
    assert sections["overall"][1] == [["1", "Team A (T)"]]
    assert sections["pts_hit"][1] == [["7", "Team B (R)"]]


def test_unknown_section_title_is_skipped(tmp_path):
    lines = (section_lines(TITLE_OVERALL, OVERALL_HDR, [overall_row(TEAM_A)])
             + section_lines("Standings - Statistics - Fielding", ["Rk", "Team", "E"],
                             [["9", "Team Z (T)", "3"]])
             + section_lines(TITLE_PTS_HIT, PTS_HIT_HDR, [pts_hit_row(TEAM_A)]))
    sections = parse(tmp_path, lines)
    assert set(sections) == {"overall", "pts_hit"}
    # none of the unknown section's rows leaked into a known one
    assert sections["overall"][1] == [overall_row(TEAM_A)]
    assert sections["pts_hit"][1] == [pts_hit_row(TEAM_A)]


def test_unknown_title_right_after_data_is_taken_as_a_data_row(tmp_path):
    # PINNED: only a KNOWN title ends a section without a blank row. An unknown
    # title with no blank line above it becomes a row of the section before it
    # (and so would reach Supabase as a team). The export has blank lines, so
    # this is not hit in practice.
    lines = [TITLE_OVERALL + ",,", "Rk,Team", "1,Team A (T)",
             "Standings - Statistics - Fielding,", "Rk,Team"]
    _, rows = parse(tmp_path, lines)["overall"]
    assert rows == [["1", "Team A (T)"],
                    ["Standings - Statistics - Fielding", ""],
                    ["Rk", "Team"]]


def test_title_with_other_cells_filled_is_not_a_section(tmp_path):
    lines = [TITLE_OVERALL + ",not empty", "Rk,Team", "1,Team A (T)"]
    assert parse(tmp_path, lines) == {}


def test_utf8_bom_at_start_is_handled(tmp_path):
    # With a plain utf-8 read the BOM sticks to the first cell and the first
    # section ("Standings") would not be recognised.
    sections = parse(tmp_path, full_lines(), bom=True)
    assert "overall" in sections
    assert sections["overall"][0] == OVERALL_HDR


def test_without_bom_gives_the_same_result(tmp_path):
    assert parse(tmp_path, full_lines(), bom=True) == parse(tmp_path, full_lines(), bom=False)


def test_section_title_as_last_line_does_not_crash(tmp_path):
    lines = section_lines(TITLE_OVERALL, OVERALL_HDR, [overall_row(TEAM_A)])[:-1]
    lines.append(TITLE_PTS_HIT + ",,")
    sections = parse(tmp_path, lines)
    assert "overall" in sections
    assert "pts_hit" not in sections  # no header row follows, so no section


def test_title_and_header_only_gives_an_empty_section(tmp_path):
    sections = parse(tmp_path, [TITLE_OVERALL + ",,", "Rk,Team"])
    assert sections == {"overall": (["Rk", "Team"], [])}


def test_empty_file_gives_no_sections(tmp_path):
    path = tmp_path / "empty.csv"
    path.write_bytes(b"")
    assert c2b.parse_standings_sections(path) == {}


def test_repeated_section_keeps_the_last_one(tmp_path):
    # PINNED: a title that appears twice silently replaces the first section
    # (sections[key] is assigned, never merged or flagged).
    lines = (section_lines(TITLE_OVERALL, ["Rk", "Team"], [["1", "Team A (T)"]])
             + section_lines(TITLE_OVERALL, ["Rk", "Team"], [["2", "Team B (R)"]]))
    _, rows = parse(tmp_path, lines)["overall"]
    assert rows == [["2", "Team B (R)"]]


# ── build_standings_batch_rows ────────────────────────────────────────────────

def full_sections(tmp_path):
    return parse(tmp_path, full_lines())


def test_output_widths_match_the_header_lists(tmp_path):
    standings, hit, pit = c2b.build_standings_batch_rows(full_sections(tmp_path))
    assert len(standings) == len(hit) == len(pit) == 2
    assert all(len(r) == len(c2b.STANDINGS_HEADERS) for r in standings)
    assert all(len(r) == len(c2b.STANDINGS_HIT_HEADERS) for r in hit)
    assert all(len(r) == len(c2b.STANDINGS_PIT_HEADERS) for r in pit)


def test_overall_columns_come_from_the_documented_indices(tmp_path):
    standings, _, _ = c2b.build_standings_batch_rows(full_sections(tmp_path))
    # source A: [500 Rk, Team, 502 FPts, 503 +/-, 504 FP/G, 505 GP, 506, 507, 508]
    # +/- (503) is skipped. Order: Rk, Team, League, FPts, fp_per_g, GP, Hit, Pit, PBL
    assert standings[0] == ["500", TEAM_A, "Topps", "502", "504", "505", "506", "507", "508"]
    assert standings[1] == ["600", TEAM_B, "Rawlings", "602", "604", "605", "606", "607", "608"]


def hit_like_expected(team, league, pts_base, stats_base):
    """Rk and FPts from pts, GP from stats idx 3, then pts 4-13, then stats 4-13."""
    o = OFFSET[team]
    p, s = pts_base + o, stats_base + o
    return ([team, league, str(p), str(p + 2), str(s + 3)]
            + [str(p + i) for i in range(4, 14)]
            + [str(s + i) for i in range(4, 14)])


def test_hit_columns_come_from_the_documented_indices(tmp_path):
    _, hit, _ = c2b.build_standings_batch_rows(full_sections(tmp_path))
    assert hit[0] == hit_like_expected(TEAM_A, "Topps", 1000, 2000)
    assert hit[1] == hit_like_expected(TEAM_B, "Rawlings", 1000, 2000)
    # spot checks written out, so the helper above is not the only witness
    assert hit[0][:5] == [TEAM_A, "Topps", "1000", "1002", "2003"]
    assert hit[0][5] == "1004" and hit[0][14] == "1013"   # pts_R, pts_GIDP
    assert hit[0][15] == "2004" and hit[0][24] == "2013"  # stat_R, stat_GIDP


def test_pit_columns_come_from_the_documented_indices(tmp_path):
    _, _, pit = c2b.build_standings_batch_rows(full_sections(tmp_path))
    assert pit[0] == hit_like_expected(TEAM_A, "Topps", 3000, 4000)
    assert pit[1] == hit_like_expected(TEAM_B, "Rawlings", 3000, 4000)
    assert pit[0][:5] == [TEAM_A, "Topps", "3000", "3002", "4003"]
    assert pit[0][5] == "3004" and pit[0][14] == "3013"   # pts_IP, pts_hld_po
    assert pit[0][15] == "4004" and pit[0][24] == "4013"  # stat_IP, stat_hld_po


def test_hit_and_pit_use_their_own_sections(tmp_path):
    _, hit, pit = c2b.build_standings_batch_rows(full_sections(tmp_path))
    assert hit[0][2] == "1000" and pit[0][2] == "3000"
    assert hit[0][15] == "2004" and pit[0][15] == "4004"


def test_league_is_derived_from_the_team_suffix(tmp_path):
    lines = (section_lines(TITLE_OVERALL, OVERALL_HDR, [
        cells(10, 9, "Team A (T)"), cells(20, 9, "Team B (R)"), cells(30, 9, "Team C")])
        + section_lines(TITLE_PTS_HIT, PTS_HIT_HDR, [cells(40, 14, "Team C")])
        + section_lines(TITLE_PTS_PIT, PTS_PIT_HDR, [cells(50, 14, "Team B (R)")]))
    standings, hit, pit = c2b.build_standings_batch_rows(parse(tmp_path, lines))
    assert [r[2] for r in standings] == ["Topps", "Rawlings", ""]
    assert hit[0][1] == ""
    assert pit[0][1] == "Rawlings"


def test_stats_are_joined_by_team_name_not_by_position(tmp_path):
    teams = [TEAM_A, TEAM_B]
    lines = (section_lines(TITLE_PTS_HIT, PTS_HIT_HDR, [pts_hit_row(t) for t in teams])
             + section_lines(TITLE_STATS_HIT, STATS_HIT_HDR,
                             [stats_hit_row(t) for t in reversed(teams)])
             + section_lines(TITLE_PTS_PIT, PTS_PIT_HDR, [pts_pit_row(t) for t in teams])
             + section_lines(TITLE_STATS_PIT, STATS_PIT_HDR,
                             [stats_pit_row(t) for t in reversed(teams)]))
    _, hit, pit = c2b.build_standings_batch_rows(parse(tmp_path, lines))
    assert hit[0] == hit_like_expected(TEAM_A, "Topps", 1000, 2000)
    assert hit[1] == hit_like_expected(TEAM_B, "Rawlings", 1000, 2000)
    assert pit[0] == hit_like_expected(TEAM_A, "Topps", 3000, 4000)
    assert pit[1] == hit_like_expected(TEAM_B, "Rawlings", 3000, 4000)


def test_row_order_follows_the_points_section(tmp_path):
    teams = [TEAM_B, TEAM_A]
    sections = {
        "pts_hit": (PTS_HIT_HDR, [pts_hit_row(t) for t in teams]),
        "stats_hit": (STATS_HIT_HDR, [stats_hit_row(t) for t in reversed(teams)]),
    }
    _, hit, _ = c2b.build_standings_batch_rows(sections)
    assert [r[0] for r in hit] == [TEAM_B, TEAM_A]


def test_stats_gp_blank_stays_blank(tmp_path):
    # The Fantrax export leaves stats GP blank; "" is what sql_val turns into NULL.
    srow = stats_hit_row(TEAM_A)
    srow[3] = ""
    sections = {"pts_hit": (PTS_HIT_HDR, [pts_hit_row(TEAM_A)]),
                "stats_hit": (STATS_HIT_HDR, [srow])}
    _, hit, _ = c2b.build_standings_batch_rows(sections)
    assert hit[0][4] == ""
    assert c2b.sql_val(hit[0][4]) == "NULL"


def test_mapping_is_positional_and_ignores_the_header_text(tmp_path):
    # PINNED: build_standings_batch_rows never reads the headers. If Fantrax
    # reorders or adds a column, the values land in the wrong Supabase column
    # with no error.
    shuffled = list(reversed(OVERALL_HDR))
    sections = {"overall": (shuffled, [overall_row(TEAM_A)])}
    standings, _, _ = c2b.build_standings_batch_rows(sections)
    assert standings[0] == ["500", TEAM_A, "Topps", "502", "504", "505", "506", "507", "508"]


# missing and short input

def test_no_sections_gives_three_empty_outputs():
    assert c2b.build_standings_batch_rows({}) == ([], [], [])


def test_missing_sections_give_empty_output_for_that_table_only(tmp_path):
    sections = {"overall": (OVERALL_HDR, [overall_row(TEAM_A)])}
    standings, hit, pit = c2b.build_standings_batch_rows(sections)
    assert len(standings) == 1
    assert hit == [] and pit == []


def test_only_hit_sections_leave_standings_and_pit_empty(tmp_path):
    sections = {"pts_hit": (PTS_HIT_HDR, [pts_hit_row(TEAM_A)]),
                "stats_hit": (STATS_HIT_HDR, [stats_hit_row(TEAM_A)])}
    standings, hit, pit = c2b.build_standings_batch_rows(sections)
    assert standings == [] and pit == []
    assert len(hit) == 1


def test_missing_stats_section_leaves_stat_columns_and_gp_blank(tmp_path):
    sections = {"pts_hit": (PTS_HIT_HDR, [pts_hit_row(TEAM_A)])}
    _, hit, _ = c2b.build_standings_batch_rows(sections)
    assert hit[0][:4] == [TEAM_A, "Topps", "1000", "1002"]
    assert hit[0][4] == ""                                  # GP
    assert hit[0][5:15] == [str(1004 + i) for i in range(10)]
    assert hit[0][15:] == [""] * 10


def test_team_in_stats_but_not_in_points_gets_no_row(tmp_path):
    # PINNED: the points section drives the output, so a team that is only in the
    # stats section is dropped without a log line or an error.
    sections = {"pts_hit": (PTS_HIT_HDR, [pts_hit_row(TEAM_A)]),
                "stats_hit": (STATS_HIT_HDR, [stats_hit_row(TEAM_A), stats_hit_row(TEAM_B)])}
    _, hit, _ = c2b.build_standings_batch_rows(sections)
    assert [r[0] for r in hit] == [TEAM_A]


def test_team_in_points_but_not_in_stats_gets_blank_stat_columns(tmp_path):
    # PINNED: a name mismatch between the two sections (a rename, or a difference
    # inside the name, such as a doubled space) gives a row with blank GP and
    # stats, not an error. That loads as NULLs.
    sections = {"pts_hit": (PTS_HIT_HDR, [pts_hit_row(TEAM_A), pts_hit_row(TEAM_B)]),
                "stats_hit": (STATS_HIT_HDR, [stats_hit_row(TEAM_A)])}
    _, hit, _ = c2b.build_standings_batch_rows(sections)
    assert hit[0] == hit_like_expected(TEAM_A, "Topps", 1000, 2000)
    assert hit[1][:4] == [TEAM_B, "Rawlings", "1100", "1102"]
    assert hit[1][4] == "" and hit[1][15:] == [""] * 10


def test_duplicate_team_name_in_stats_keeps_the_last_row(tmp_path):
    # PINNED: stats rows are keyed by team name in a dict, so two teams with the
    # same name collapse to the later one, and both points rows get its stats.
    dup_first = stats_hit_row(TEAM_A)
    dup_last = [str(9000 + i) for i in range(14)]
    dup_last[1] = TEAM_A
    sections = {"pts_hit": (PTS_HIT_HDR, [pts_hit_row(TEAM_A)]),
                "stats_hit": (STATS_HIT_HDR, [dup_first, dup_last])}
    _, hit, _ = c2b.build_standings_batch_rows(sections)
    assert hit[0][4] == "9003"
    assert hit[0][15] == "9004"


def test_points_row_with_no_team_cell_is_skipped(tmp_path):
    sections = {"pts_hit": (PTS_HIT_HDR, [["1000"], pts_hit_row(TEAM_A)]),
                "pts_pit": (PTS_PIT_HDR, [["3000"], pts_pit_row(TEAM_A)])}
    _, hit, pit = c2b.build_standings_batch_rows(sections)
    assert [r[0] for r in hit] == [TEAM_A]
    assert [r[0] for r in pit] == [TEAM_A]


def test_stats_row_with_no_team_cell_is_ignored(tmp_path):
    sections = {"pts_hit": (PTS_HIT_HDR, [pts_hit_row(TEAM_A)]),
                "stats_hit": (STATS_HIT_HDR, [["2000"], stats_hit_row(TEAM_A)]),
                "pts_pit": (PTS_PIT_HDR, [pts_pit_row(TEAM_A)]),
                "stats_pit": (STATS_PIT_HDR, [["4000"], stats_pit_row(TEAM_A)])}
    _, hit, pit = c2b.build_standings_batch_rows(sections)
    assert hit[0] == hit_like_expected(TEAM_A, "Topps", 1000, 2000)
    assert pit[0] == hit_like_expected(TEAM_A, "Topps", 3000, 4000)


def test_short_overall_row_is_padded_with_blanks(tmp_path):
    sections = {"overall": (OVERALL_HDR, [["500", TEAM_A, "502"]])}
    standings, _, _ = c2b.build_standings_batch_rows(sections)
    assert standings[0] == ["500", TEAM_A, "Topps", "502", "", "", "", "", ""]
    assert len(standings[0]) == len(c2b.STANDINGS_HEADERS)


def test_short_hit_and_pit_rows_are_padded_with_blanks(tmp_path):
    sections = {
        "pts_hit": (PTS_HIT_HDR, [["1000", TEAM_A, "1002", "1003", "1004", "1005"]]),
        "stats_hit": (STATS_HIT_HDR, [["2000", TEAM_A, "2002", "2003", "2004"]]),
        "pts_pit": (PTS_PIT_HDR, [["3000", TEAM_A, "3002"]]),
        "stats_pit": (STATS_PIT_HDR, [["4000", TEAM_A]]),
    }
    _, hit, pit = c2b.build_standings_batch_rows(sections)
    assert len(hit[0]) == len(c2b.STANDINGS_HIT_HEADERS)
    assert len(pit[0]) == len(c2b.STANDINGS_PIT_HEADERS)
    assert hit[0][:5] == [TEAM_A, "Topps", "1000", "1002", "2003"]
    assert hit[0][5:7] == ["1004", "1005"] and hit[0][7:15] == [""] * 8
    assert hit[0][15] == "2004" and hit[0][16:] == [""] * 9
    assert pit[0][:5] == [TEAM_A, "Topps", "3000", "3002", ""]
    assert pit[0][5:] == [""] * 20


def test_end_to_end_csv_to_rows(tmp_path):
    # parse then build on one file, as main() does
    standings, hit, pit = c2b.build_standings_batch_rows(full_sections(tmp_path))
    assert [r[1] for r in standings] == [TEAM_A, TEAM_B]
    assert [r[0] for r in hit] == [TEAM_A, TEAM_B]
    assert [r[0] for r in pit] == [TEAM_A, TEAM_B]
    assert hit[1] == hit_like_expected(TEAM_B, "Rawlings", 1000, 2000)
