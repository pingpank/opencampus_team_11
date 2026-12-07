"""Checks for the days left out of training (0_DataPreparation/excluded_days.csv).

Run all checks with:  uv run pytest checks
"""

import sys
from functools import lru_cache
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT / "0_DataPreparation"))
import excluded_days as ed  # noqa: E402

BASE_URL = "https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/"


@lru_cache
def sales():
    return pd.read_csv(BASE_URL + "umsatzdaten_gekuerzt.csv")


def test_list_is_complete_and_valid():
    days = ed.load_excluded_days()
    assert list(days.columns) == ["Datum", "Warengruppe", "category", "reason", "source"]
    assert days[["Datum", "category", "reason", "source"]].notna().all().all()
    assert days["category"].isin(["unreliable", "special_case"]).all()
    assert days["Warengruppe"].dropna().between(1, 6).all()
    assert not days.duplicated(["Datum", "Warengruppe"]).any()


def test_every_listed_day_has_sales():
    """Catches typing errors in the list: each row must match at least one sales row."""
    dates = pd.to_datetime(sales()["Datum"])
    for row in ed.load_excluded_days().itertuples():
        hit = dates == row.Datum
        if not pd.isna(row.Warengruppe):
            hit &= sales()["Warengruppe"] == row.Warengruppe
        assert hit.any(), f"no sales on {row.Datum.date()}, group {row.Warengruppe}"


def test_issue_003_day_is_left_out_and_neighbours_stay():
    train = ed.drop_excluded_days(sales())
    assert not (train["Datum"] == "2014-05-05").any()
    assert not (train["Datum"] == "2016-05-01").any()
    for day in ["2014-05-02", "2014-05-06"]:
        assert (train["Datum"] == day).sum() == (sales()["Datum"] == day).sum() > 0


def test_previous_year_feature_ignores_issue_003_day():
    """The day 52 weeks after 2014-05-05 must not simply repeat its unreliable turnover."""
    prev = pd.read_csv(ROOT / "0_DataPreparation" / "previous_year_features.csv")
    rows = prev[prev["Datum"] == "2015-05-04"]
    assert len(rows) == 5
    assert (rows["prev_year_source"] == "mean ±1 week").all()
    assert (rows["prev_year_smooth_n"] < 5).all()


def test_single_group_only_drops_that_group(monkeypatch):
    one = pd.DataFrame({"Datum": pd.to_datetime(["2014-05-06"]), "Warengruppe": pd.array([2], dtype="Int64")})
    monkeypatch.setattr(ed, "load_excluded_days", lambda: one)
    dropped = sales().loc[~sales().index.isin(ed.drop_excluded_days(sales()).index)]
    assert dropped[["Datum", "Warengruppe"]].values.tolist() == [["2014-05-06", 2]]
