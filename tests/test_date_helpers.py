"""Offline tests for the date helpers in load_supabase_actions.py.

_parse_date, _period_to_date and _excel_serial set date_cdt and the Excel
serial date_number on transaction rows. Every expected value below is a
literal worked out by hand, never computed by calling the helper under test.

Tests marked "PINNED" record what a helper does today in a case that may be
surprising. They are not a statement that the behaviour is right; they make a
change to it visible.
"""
import datetime

import pytest

import load_supabase_actions as lsa


# ── _parse_date ───────────────────────────────────────────────────────────────

def test_date_formats_are_the_ones_tested_here():
    # If a format is added or removed, add or remove its case below too.
    assert lsa._DATE_FORMATS == (
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M:%S.%f",
        "%Y-%m-%d",
        "%m/%d/%Y",
        "%m/%d/%y",
    )


@pytest.mark.parametrize("text, expected", [
    # %Y-%m-%d %H:%M:%S
    ("2026-04-01 13:45:07", datetime.datetime(2026, 4, 1, 13, 45, 7)),
    # %Y-%m-%d %H:%M:%S.%f
    ("2026-04-01 13:45:07.250000", datetime.datetime(2026, 4, 1, 13, 45, 7, 250000)),
    # %Y-%m-%d
    ("2026-04-01", datetime.datetime(2026, 4, 1)),
    # %m/%d/%Y
    ("04/01/2026", datetime.datetime(2026, 4, 1)),
    # %m/%d/%y
    ("04/01/26", datetime.datetime(2026, 4, 1)),
])
def test_parse_date_each_format(text, expected):
    assert lsa._parse_date(text) == expected


def test_parse_date_datetime_passes_through_unchanged():
    dt = datetime.datetime(2026, 4, 1, 9, 30)
    assert lsa._parse_date(dt) is dt


def test_parse_date_date_becomes_midnight():
    result = lsa._parse_date(datetime.date(2026, 4, 1))
    assert type(result) is datetime.datetime
    assert result == datetime.datetime(2026, 4, 1, 0, 0, 0)


def test_parse_date_none_is_none():
    assert lsa._parse_date(None) is None


def test_parse_date_strips_surrounding_whitespace():
    assert lsa._parse_date("  2026-04-01\t\n") == datetime.datetime(2026, 4, 1)


@pytest.mark.parametrize("text", ["", "   ", "not a date", "2026-13-01", "04/31/2026"])
def test_parse_date_unparseable_is_none(text):
    assert lsa._parse_date(text) is None


def test_parse_date_two_digit_year_century_pivot():
    # PINNED: %y uses Python's pivot. 00-68 map to 20xx and 69-99 to 19xx, so
    # "04/01/69" is 1969, not 2069.
    assert lsa._parse_date("04/01/68") == datetime.datetime(2068, 4, 1)
    assert lsa._parse_date("04/01/69") == datetime.datetime(1969, 4, 1)


# ── _period_to_date ───────────────────────────────────────────────────────────

def test_period_one_is_season_start():
    assert lsa._period_to_date(1) == lsa.SEASON_START


def test_period_offset_is_one_day_per_period():
    assert lsa._period_to_date(2) == lsa.SEASON_START + datetime.timedelta(days=1)
    assert lsa._period_to_date(11) == lsa.SEASON_START + datetime.timedelta(days=10)


def test_period_38_is_2026_05_01():
    # The inference quoted in the code comment. 2026-03-25 + 37 days:
    # 6 days to Mar 31, then 30 days to Apr 30, then 1 day to May 1.
    # This test is tied to the 2026 SEASON_START on purpose.
    assert lsa._period_to_date(38) == datetime.datetime(2026, 5, 1)


def test_period_numeric_string_works():
    assert lsa._period_to_date("38") == lsa.SEASON_START + datetime.timedelta(days=37)
    assert lsa._period_to_date(" 38 ") == lsa.SEASON_START + datetime.timedelta(days=37)


def test_period_none_is_none():
    assert lsa._period_to_date(None) is None


@pytest.mark.parametrize("period", ["abc", "", "38.0"])
def test_period_non_numeric_string_is_none(period):
    assert lsa._period_to_date(period) is None


def test_period_zero_and_negative_give_dates_before_season_start():
    # PINNED: no range check. Period 0 is the day before SEASON_START, and a
    # negative period goes further back. Neither returns None.
    assert lsa._period_to_date(0) == lsa.SEASON_START - datetime.timedelta(days=1)
    assert lsa._period_to_date(-1) == lsa.SEASON_START - datetime.timedelta(days=2)


def test_period_float_is_truncated():
    # PINNED: int() truncates a float, so 38.9 is period 38. The string "38.0"
    # gives None instead (see above).
    assert lsa._period_to_date(38.9) == lsa.SEASON_START + datetime.timedelta(days=37)


# ── _excel_serial ─────────────────────────────────────────────────────────────

def test_excel_serial_none_is_none():
    assert lsa._excel_serial(None) is None


def test_excel_serial_known_date():
    # 2026-03-25: 2 (1899-12-30 -> 1900-01-01) + 36524 (1900 -> 2000: 100*365
    # + 24 leap days) + 9497 (2000 -> 2026: 26*365 + 7 leap days) + 83
    # (Jan 1 -> Mar 25: 31 + 28 + 24) = 46106.
    assert lsa._excel_serial(datetime.datetime(2026, 3, 25)) == "46106"


def test_excel_serial_drops_time_of_day():
    assert lsa._excel_serial(datetime.datetime(2026, 3, 25, 23, 59, 59)) == "46106"


def test_excel_serial_consecutive_days_differ_by_one():
    a = int(lsa._excel_serial(datetime.datetime(2026, 2, 28)))
    b = int(lsa._excel_serial(datetime.datetime(2026, 3, 1)))
    assert b - a == 1


def test_excel_serial_plain_date_raises():
    # PINNED: the helper calls dt.date(), which a plain datetime.date lacks.
    # Callers pass _parse_date / _period_to_date output, always a datetime.
    with pytest.raises(AttributeError):
        lsa._excel_serial(datetime.date(2026, 3, 25))
