"""Checks for the short-term event features (feature package 4), built by 0_DataPreparation/short_term_events.py.

Run all checks with:  uv run pytest checks
"""

import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT / "0_DataPreparation"))
import short_term_events as ste  # noqa: E402

BASE_URL = "https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/"


@lru_cache
def feats():
    return ste.short_term_features()


@lru_cache
def sales():
    return pd.read_csv(BASE_URL + "umsatzdaten_gekuerzt.csv")


def dates_of(col):
    f = feats()
    return f.loc[f[col] == 1, "Datum"]


def test_one_row_per_date_without_gaps():
    expected = pd.date_range("2012-01-01", "2019-12-31", freq="D")
    assert feats()["Datum"].tolist() == expected.tolist()


def test_flags_are_zero_or_one_without_missing():
    values = feats()[ste.feature_columns()]
    assert not values.isna().any().any()
    assert values.isin([0, 1]).all().all()


def test_bootshafensommer_twelve_fri_sat_per_year():
    days = dates_of("bootshafensommer")
    assert days.dt.dayofweek.isin([4, 5]).all()          # Friday or Saturday
    assert days.dt.month.isin([7, 8]).all()
    assert days.dt.year.value_counts().sort_index().to_dict() == {y: 12 for y in range(2013, 2020)}


def test_football_tournament_lengths():
    # WC 2014: 12 Jun - 13 Jul (32 days), Euro 2016: 10 Jun - 10 Jul (31), WC 2018: 14 Jun - 15 Jul (32)
    per_year = dates_of("football_tournament").dt.year.value_counts().sort_index().to_dict()
    assert per_year == {2014: 32, 2016: 31, 2018: 32}


def test_handball_tournaments_in_january_each_year():
    days = dates_of("handball_tournament")
    assert (days.dt.month.isin([1]) | (days == "2015-02-01")).all()  # WC 2015 final on 1 Feb
    assert sorted(days.dt.year.unique()) == list(range(2014, 2020))


def test_germany_games_lie_inside_their_tournament():
    for sport in ["football", "handball"]:
        games = set(dates_of(f"{sport}_germany_group"))
        assert games <= set(dates_of(f"{sport}_tournament")), sport
    assert len(dates_of("football_germany_group")) == 9        # 3 group games x 3 tournaments
    assert len(dates_of("handball_germany_group")) == 21       # 5+3+5+3+5; Germany missed Euro 2014


def test_no_test_period_football_tournament():
    # Documented fact the exploration relies on: the football flags are 0 in the whole test year.
    days = dates_of("football_tournament")
    assert not days.between("2018-08-01", "2019-07-31").any()


def test_cruise_calls_match_call_list():
    calls = pd.read_csv(ROOT / "0_DataPreparation" / "cruise_calls_kiel.csv")
    per_day = calls.groupby("Datum").size()
    assert len(calls) == 963                                    # as parsed on 2026-12-07
    assert dates_of("cruise_call").dt.strftime("%Y-%m-%d").tolist() == sorted(per_day.index)
    assert dates_of("cruise_call_multi").dt.strftime("%Y-%m-%d").tolist() == sorted(per_day[per_day >= 2].index)
    assert set(dates_of("cruise_call_multi")) <= set(dates_of("cruise_call"))


def test_cruise_calls_cover_test_period():
    # The forecast year needs call days on both sides of New Year (Aug-Oct 2018 and spring 2019).
    days = dates_of("cruise_call")
    assert days.between("2018-08-01", "2018-12-31").sum() > 20
    assert days.between("2019-01-01", "2019-07-31").sum() > 50


def test_kiellauf_one_september_sunday_per_year():
    days = dates_of("kiellauf")
    assert days.dt.year.tolist() == list(range(2013, 2020))     # exactly one race day per year
    assert (days.dt.dayofweek == 6).all() and (days.dt.month == 9).all()


def test_calendar_rule_events():
    # One day per year 2013-2019, on the weekday / month given by the calendar rule.
    rules = {"mothers_day": (6, 5), "valentines_day": (None, 2), "dst_start": (6, 3), "dst_end": (6, 10), "black_friday": (4, 11)}
    for tag, (weekday, month) in rules.items():
        days = dates_of(tag)
        assert days.dt.year.tolist() == list(range(2013, 2020)), tag
        assert (days.dt.month == month).all(), tag
        if weekday is not None:
            assert (days.dt.dayofweek == weekday).all(), tag
    assert (dates_of("mothers_day").dt.day.between(8, 14)).all()        # 2nd Sunday of May
    assert (dates_of("dst_start").dt.day >= 25).all() and (dates_of("dst_end").dt.day >= 25).all()  # last Sunday
    assert (dates_of("black_friday").dt.day.between(23, 29)).all()      # day after the 4th Thursday


def test_kieler_umschlag_thu_to_first_sunday_of_march():
    days = dates_of("kieler_umschlag")
    assert days.dt.year.value_counts().to_dict() == {y: 4 for y in range(2013, 2020)}
    sundays = days[days.dt.dayofweek == 6]
    assert (sundays.dt.month == 3).all() and (sundays.dt.day <= 7).all()
    # dates confirmed by sources (EVENTS.md)
    assert {"2014-02-27", "2015-03-01", "2018-03-04", "2019-02-28"} <= set(days.dt.strftime("%Y-%m-%d"))


def test_election_sundays():
    days = dates_of("election_sunday")
    assert days.dt.strftime("%Y-%m-%d").tolist() == [
        "2013-05-26", "2013-09-22", "2014-03-23", "2014-05-25", "2017-05-07", "2017-09-24", "2018-05-06", "2019-05-26"]
    assert (days.dt.dayofweek == 6).all()


def test_join_keeps_rows_and_test_period_has_features():
    assert len(ste.add_short_term_features(sales())) == 9334
    ids = pd.read_csv(ROOT / "sample_submission.csv")["id"].astype(str)
    test = pd.DataFrame({"Datum": pd.to_datetime(ids.str[:6], format="%y%m%d")})
    joined = ste.add_short_term_features(test)
    assert len(joined) == len(test)
    assert not joined[ste.feature_columns()].isna().any().any()


def test_features_do_not_use_turnover():
    # Features depend only on the date: same result with or without the turnover column.
    s = sales().head(200)
    with_target = ste.add_short_term_features(s)[ste.feature_columns()]
    without = ste.add_short_term_features(s.drop(columns="Umsatz"))[ste.feature_columns()]
    pd.testing.assert_frame_equal(with_target, without)


def test_every_flag_occurs_in_training():
    train = ste.add_short_term_features(sales())
    counts = train[ste.feature_columns()].sum()
    assert (counts > 0).all(), counts[counts == 0]


def test_no_collinear_flags_on_training_days():
    days = ste.add_short_term_features(sales()).drop_duplicates("Datum")[ste.feature_columns()]
    matrix = np.column_stack([np.ones(len(days)), days.to_numpy(dtype=float)])
    assert np.linalg.matrix_rank(matrix) == matrix.shape[1]
