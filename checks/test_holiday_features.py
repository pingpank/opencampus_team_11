"""Checks for the holiday features (feature package 2), built by 0_DataPreparation/thore_holiday_features.py.

Run all checks with:  uv run pytest checks
"""

import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT / "0_DataPreparation"))
import thore_holiday_features as hf  # noqa: E402

BASE_URL = "https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/"


@lru_cache
def feats():
    return hf.holiday_features()


@lru_cache
def sales():
    return pd.read_csv(BASE_URL + "umsatzdaten_gekuerzt.csv")


def flag_cols():
    return [c for c in feats().columns if c != "Datum"]


def dates_of(col):
    f = feats()
    return f.loc[f[col] == 1, "Datum"]


def test_one_row_per_date_without_gaps():
    f = feats()
    expected = pd.date_range("2012-01-01", "2019-12-31", freq="D")
    assert f["Datum"].tolist() == expected.tolist()


def test_flags_are_zero_or_one_without_missing():
    values = feats()[flag_cols()]
    assert not values.isna().any().any()
    assert values.isin([0, 1]).all().all()


def test_per_tag_flags_once_per_year():
    for col in flag_cols():
        if col.startswith(("hol_", "daybefore_")):
            per_year = dates_of(col).dt.year.value_counts().sort_index().to_dict()
            years = range(2017, 2020) if col == "daybefore_reformationstag" else range(2012, 2020)
            assert per_year == {y: 1 for y in years}, (col, per_year)


def test_daybefore_is_one_day_before_its_holiday():
    holidays = hf.holiday_dates()
    for col in flag_cols():
        if col.startswith("daybefore_"):
            name = col.removeprefix("daybefore_")
            expected = sorted(holidays[name] - pd.Timedelta(days=1))
            assert dates_of(col).tolist() == expected, col


def test_removed_flags_do_not_exist():
    for name in hf.REMOVED_DAYBEFORE:
        assert f"daybefore_{name}" not in feats().columns
    for name in hf.CLOSED:
        assert f"hol_{name}" not in feats().columns  # closed days have no sales rows


def test_cluster_examples():
    d = feats().set_index("Datum")

    def on(day):
        return {c for c in flag_cols() if d.loc[day, c] == 1}

    assert on("2016-12-22") == {"dtnh_2"}
    assert on("2016-12-23") == {"daybefore_heiligabend"}
    assert on("2016-12-24") == {"hol_heiligabend"}
    assert on("2016-12-27") == {"bridge_day", "after_closed_day"}
    assert on("2016-12-30") == {"daybefore_silvester"}
    assert on("2016-12-31") == {"hol_silvester"}
    assert on("2017-01-02") == {"after_closed_day"}
    # Easter 2017: Karfreitag 14 Apr, Easter Sunday 16 Apr
    assert on("2017-04-13") == {"daybefore_karfreitag"}
    assert on("2017-04-15") == {"daybefore_ostersonntag", "after_closed_day"}
    assert on("2017-04-16") == {"hol_ostersonntag"}
    assert on("2017-04-17") == {"hol_ostermontag"}
    assert on("2017-04-18") == set()


def test_bridge_days_only_mon_fri_or_end_of_december():
    days = dates_of("bridge_day")
    end_of_dec = (days.dt.month == 12) & days.dt.day.isin([27, 28, 29])
    assert (days.dt.dayofweek.isin([0, 4]) | end_of_dec).all(), days[~end_of_dec]


def training_with_features():
    return hf.add_holiday_features(hf.drop_special_training_days(sales()))


def test_join_keeps_rows_and_special_day_is_dropped():
    assert len(hf.add_holiday_features(sales())) == 9334
    train = training_with_features()
    assert len(train) == 9329
    assert not (train["Datum"] == "2016-05-01").any()


def test_test_period_has_features():
    ids = pd.read_csv(ROOT / "sample_submission.csv")["id"].astype(str)
    test = pd.DataFrame({"Datum": pd.to_datetime(ids.str[:6], format="%y%m%d")})
    joined = hf.add_holiday_features(test)
    assert len(joined) == len(test)
    assert not joined[flag_cols()].isna().any().any()


def test_every_flag_occurs_in_training():
    counts = training_with_features()[flag_cols()].sum()
    assert (counts > 0).all(), counts[counts == 0]


def test_no_collinear_flags_on_training_days():
    # No column may be a copy of another or a sum of others (incl. the intercept),
    # otherwise a linear regression cannot separate their effects.
    days = training_with_features().drop_duplicates("Datum")[flag_cols()]
    assert not days.T.duplicated().any(), list(days.columns[days.T.duplicated()])
    matrix = np.column_stack([np.ones(len(days)), days.to_numpy(dtype=float)])
    assert np.linalg.matrix_rank(matrix) == matrix.shape[1]
