"""Checks for the end-to-end pipeline (card 1, issues/006-end-to-end-baseline.md).

The pipeline lives in 2_BaselineModel/pipeline.py. These checks follow the checkpoints confirmed in the
analysis plan (issues/001-analysis-plan-daily-forecast.md). Each one compares the pipeline with something
the pipeline does not compute itself: the raw course files, the written feature rule (DECISIONS.md
2026-12-03), the split dates of the plan, the sample submission, or the MAPE values recorded when the
baselines were first computed.

Run all checks with:  uv run pytest checks
"""

import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT / "0_DataPreparation"))
sys.path.append(str(ROOT / "2_BaselineModel"))
import pipeline as pl  # noqa: E402

BASE_URL = "https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/"
PREP = ROOT / "0_DataPreparation"
KEY = ["Datum", "Warengruppe"]

# Fixed by the analysis plan / decision log, not by the pipeline
SALES_ROWS = 9334
VALID_START, VALID_END = pd.Timestamp("2017-08-01"), pd.Timestamp("2018-07-31")
CUTOFF_VALID, CUTOFF_KAGGLE = pd.Timestamp("2017-07-31"), pd.Timestamp("2018-07-31")
RECORDED = ROOT / "experiments" / "baseline_mape.csv"


@lru_cache
def raw_sales():
    s = pd.read_csv(BASE_URL + "umsatzdaten_gekuerzt.csv")
    s["Datum"] = pd.to_datetime(s["Datum"])
    return s


@lru_cache
def table():
    return pl.build_table()


@lru_cache
def validation_predictions():
    return pl.validation_predictions()


# --- Checkpoint 2: merge ---------------------------------------------------------------------------

def test_join_keeps_every_sales_row_once():
    t = table()
    assert len(t) == len(raw_sales()) == SALES_ROWS
    assert not t.duplicated(KEY).any(), "a (Datum, Warengruppe) key occurs twice after the joins"


def test_kiel_week_flag_matches_course_file():
    kiwo = pd.read_csv(BASE_URL + "kiwo.csv", parse_dates=["Datum"])
    course_days = set(kiwo.loc[kiwo["KielerWoche"] == 1, "Datum"]) & set(raw_sales()["Datum"])
    t = table()
    assert set(t["kiwo"].unique()) <= {0, 1}
    assert set(t.loc[t["kiwo"] == 1, "Datum"]) == course_days
    assert len(course_days) == 45


def test_no_missing_weather():
    for name, t in [("sales rows", table()), ("Kaggle test rows", pl.test_table())]:
        gaps = t[pl.WEATHER_COLS].isna().sum()
        assert gaps.sum() == 0, f"{name}: missing weather values\n{gaps[gaps > 0]}"


# --- Checkpoint 3: features ------------------------------------------------------------------------

def _reference_previous_year(sales):
    """Second, independent implementation of the written rule (DECISIONS.md 2026-12-03).

    Returns a frame with Datum, Warengruppe, prev_year, prev_year_smooth for every row of
    previous_year_features.csv. Each row may only use turnover up to its own cut-off.
    """
    events = pd.read_csv(PREP / "events.csv", parse_dates=["Datum"])
    event_days = set(events.loc[events["tag"].str.startswith(("holiday_", "special_", "kiwo")), "Datum"])
    excl = pd.read_csv(PREP / "excluded_days.csv", parse_dates=["Datum"])
    excl = excl[excl["category"] == "unreliable"]
    bad = {(r.Datum, g) for r in excl.itertuples() for g in range(1, 7)
           if pd.isna(r.Warengruppe) or r.Warengruppe == g}
    lookup = sales.set_index(KEY)["Umsatz"].to_dict()

    def normal(day, group, cutoff):
        if day > cutoff or day in event_days or (day, group) in bad:
            return None
        return lookup.get((day, group))

    rows = pd.read_csv(PREP / "previous_year_features.csv", parse_dates=["Datum"])[KEY]
    single, smooth = [], []
    for day, group in zip(rows["Datum"], rows["Warengruppe"]):
        cutoff = CUTOFF_VALID if day <= CUTOFF_KAGGLE else CUTOFF_KAGGLE
        base = day - pd.Timedelta(days=364)
        value = normal(base, group, cutoff)
        if value is None:
            value = np.nan
            for step in range(1, 5):
                around = [normal(base + pd.Timedelta(weeks=s), group, cutoff) for s in (-step, step)]
                around = [v for v in around if v is not None]
                if around:
                    value = sum(around) / len(around)
                    break
        single.append(value)
        window = [normal(base + pd.Timedelta(weeks=s), group, cutoff) for s in range(-2, 3)]
        window = [v for v in window if v is not None]
        smooth.append(sum(window) / len(window) if window else np.nan)
    return rows.assign(prev_year=single, prev_year_smooth=smooth)


def _nonsense_after_cutoff(sales):
    """Turnover after the validation cut-off replaced with nonsense (the Kaggle test year has no turnover)."""
    out = sales.copy()
    out.loc[out["Datum"] > CUTOFF_VALID, "Umsatz"] = 1e6
    return out


def _mismatches(saved, reference):
    cols = ["prev_year", "prev_year_smooth"]
    a, b = saved[cols].to_numpy(), reference[cols].to_numpy()
    same = np.isclose(a, b, rtol=1e-9, atol=1e-9) | (np.isnan(a) & np.isnan(b))
    return saved[~same.all(axis=1)]


def test_leakage_previous_year_unchanged_by_future_turnover():
    """Leakage test: with all turnover after the cut-off replaced by nonsense, the saved features still come out.

    Rows up to 2018-07-31 (cut-off 2017-07-31) are recomputed from data with nonsense after 2017-07-31.
    Kaggle test rows (cut-off 2018-07-31) are recomputed from the real data: the sales file ends at their
    cut-off, so there is nothing to replace; this confirms the saved values follow the written rule."""
    assert raw_sales()["Datum"].max() == CUTOFF_KAGGLE, "sales file reaches past the Kaggle cut-off"
    saved = pd.read_csv(PREP / "previous_year_features.csv", parse_dates=["Datum"])
    is_test = saved["Datum"] > CUTOFF_KAGGLE
    perturbed = _reference_previous_year(_nonsense_after_cutoff(raw_sales()))
    real = _reference_previous_year(raw_sales())
    reference = perturbed.where(~is_test, real)
    bad = _mismatches(saved, reference)
    assert bad.empty, f"{len(bad)} rows depend on turnover after their cut-off:\n{bad.head()}"


def test_leakage_check_catches_a_leaky_feature():
    """The leakage test must fail on a feature that uses the forecast year (here: same-day turnover)."""
    leaky = raw_sales().rename(columns={"Umsatz": "prev_year"}).assign(prev_year_smooth=lambda d: d["prev_year"])
    rows = pd.read_csv(PREP / "previous_year_features.csv", parse_dates=["Datum"])[KEY]
    leaky = rows.merge(leaky[KEY + ["prev_year", "prev_year_smooth"]], on=KEY, how="left")
    reference = _reference_previous_year(_nonsense_after_cutoff(raw_sales()))
    assert not _mismatches(leaky, reference).empty


def test_cutoff_previous_year_source_day():
    """Cut-off check: where the single-day value comes from exactly 52 weeks back, that day lies on or
    before the row's cut-off and the value equals the raw turnover of that day."""
    saved = pd.read_csv(PREP / "previous_year_features.csv", parse_dates=["Datum"])
    exact = saved[saved["prev_year_source"] == "52 weeks"].copy()
    exact["source_day"] = exact["Datum"] - pd.Timedelta(days=364)
    exact["cutoff"] = np.where(exact["Datum"] <= CUTOFF_KAGGLE, CUTOFF_VALID, CUTOFF_KAGGLE)
    late = exact[exact["source_day"] > exact["cutoff"]]
    assert late.empty, f"{len(late)} rows take last year's value from after their cut-off:\n{late.head()}"
    raw = raw_sales().rename(columns={"Datum": "source_day", "Umsatz": "raw"})
    joined = exact.merge(raw[["source_day", "Warengruppe", "raw"]], on=["source_day", "Warengruppe"], how="left")
    assert np.allclose(joined["prev_year"], joined["raw"]), "value differs from the raw turnover 52 weeks back"


def test_pipeline_features_ignore_future_turnover():
    """No feature built by the pipeline itself changes when turnover after the cut-off changes."""
    normal = table()
    perturbed = pl.build_table(sales=_nonsense_after_cutoff(raw_sales()))
    cols = [c for c in normal.columns if c not in ("Umsatz", "id")]
    pd.testing.assert_frame_equal(normal[cols].reset_index(drop=True), perturbed[cols].reset_index(drop=True))


DOCUMENTED_GAPS = {("prev_year_smooth", pd.Timestamp("2015-01-06"), 6)}  # DECISIONS.md 2026-12-07


def test_no_missing_features_except_documented():
    t = pd.concat([table()[table()["Datum"] >= pl.TRAIN_START], pl.test_table()])
    found = {(col, row.Datum, row.Warengruppe)
             for col in pl.FEATURE_COLS for row in t[t[col].isna()].itertuples()}
    assert found == DOCUMENTED_GAPS, f"undocumented empty values: {sorted(found - DOCUMENTED_GAPS)[:10]}"


# --- Checkpoint 4: split ---------------------------------------------------------------------------

def test_time_order_and_test_period_untouched():
    train, valid = pl.split(table())
    assert train["Datum"].max() < valid["Datum"].min()
    assert train["Datum"].max() <= CUTOFF_VALID
    assert valid["Datum"].min() >= VALID_START and valid["Datum"].max() <= VALID_END
    for part in (train, valid):
        assert (part["Datum"] < pd.Timestamp("2018-08-01")).all()


def test_excluded_days_only_left_out_of_training():
    train, valid = pl.split(table())
    for day in ["2014-05-05", "2016-05-01"]:
        assert not (train["Datum"] == day).any()
    raw = raw_sales()
    in_valid = raw[(raw["Datum"] >= VALID_START) & (raw["Datum"] <= VALID_END)]
    assert len(valid) == len(in_valid), "validation rows were dropped"


def test_average_baseline_is_lag_free():
    """The average baseline (group x weekday x month) learns only from training rows: changing the
    turnover of the validation year to nonsense must not change a single forecast."""
    train, valid = pl.split(table())
    normal = pl.group_weekday_month_mean(train, valid)
    nonsense = valid.assign(Umsatz=1e6)
    assert normal.equals(pl.group_weekday_month_mean(train, nonsense))
    # and the forecast for a row is the plain average of the matching training rows
    row = valid[(valid["Warengruppe"] == 1)].iloc[0]
    same = train[(train["Warengruppe"] == 1) & (train["Datum"].dt.weekday == row["Datum"].weekday())
                 & (train["Datum"].dt.month == row["Datum"].month)]
    assert normal[row.name] == pytest.approx(same["Umsatz"].mean())


# --- Checkpoint 6: metrics -------------------------------------------------------------------------

def test_mape_formula():
    assert pl.mape(pd.Series([100.0, 200.0]), pd.Series([110.0, 180.0])) == pytest.approx(10.0)


def test_same_rows_for_all_methods():
    """Every method has a forecast for every row of the validation year in the raw file, and no other rows."""
    p = validation_predictions()
    raw = raw_sales()
    raw_keys = raw.loc[(raw["Datum"] >= VALID_START) & (raw["Datum"] <= VALID_END), KEY]
    assert sorted(map(tuple, p[KEY].to_numpy())) == sorted(map(tuple, raw_keys.to_numpy()))
    assert p[pl.METHODS].notna().all().all(), "a method has no forecast for some rows"


def test_seven_values_per_method_on_validation_year_only():
    p = validation_predictions()
    assert p["Datum"].between(VALID_START, VALID_END).all()
    scores = pl.mape_table(p)
    assert list(scores.index) == [1, 2, 3, 4, 5, 6, "overall"]
    assert list(scores.columns) == pl.METHODS
    assert scores.notna().all().all() and (scores > 0).all().all()


def test_baseline_mape_reproduces_recorded_values():
    """Reproducible baseline: each run gives the MAPE recorded when the baselines were first computed."""
    assert RECORDED.exists(), "no recorded baseline MAPE yet (experiments/baseline_mape.csv)"
    recorded = pd.read_csv(RECORDED, dtype={"segment": str}).set_index(["method", "segment"])["mape"]
    scores = pl.mape_table(validation_predictions())
    scores.index = scores.index.astype(str)
    now = scores.stack().swaplevel()
    now.index.names = ["method", "segment"]
    diff = (now - recorded.reindex(now.index)).abs()
    assert recorded.reindex(now.index).notna().all(), "a recorded value is missing"
    assert (diff < 0.01).all(), f"baseline MAPE changed:\n{diff[diff >= 0.01]}"


# --- Checkpoint 5: predictions (format: test_submission.py) -----------------------------------------

def test_baseline_submission_is_plausible():
    _check_plausible_submission(pl.SUBMISSION)


def _check_plausible_submission(path):
    assert path.exists(), f"{path.name} has not been written yet"
    sub = pd.read_csv(path)
    sub["Warengruppe"] = sub["id"] % 10
    sub["Datum"] = pd.to_datetime((sub["id"] // 10).astype(str), format="%y%m%d")
    assert (sub["Umsatz"] > 0).all(), "forecasts must be > 0"
    highest = raw_sales().groupby("Warengruppe")["Umsatz"].max()
    too_high = sub[sub["Umsatz"] > 1.5 * sub["Warengruppe"].map(highest)]
    assert too_high.empty, f"forecasts far above the highest turnover seen:\n{too_high.head()}"
    g6_months = sub.loc[sub["Warengruppe"] == 6, "Datum"].dt.month
    assert g6_months.isin([10, 11, 12, 1]).all(), "seasonal bread forecast outside its season"


# --- Card 2: previous-year input (issues/007-previous-year-feature.md) --------------------------------

PREV_YEAR_VARIANTS = ["smooth", "single", "mixed"]


def test_previous_year_input_follows_the_card():
    """Each variant takes exactly the column the card names, read here from the saved feature file.
    Only the documented empty value may be filled, and only with prev_year of the same row."""
    saved = pd.read_csv(PREP / "previous_year_features.csv", parse_dates=["Datum"])
    assert set(saved.loc[saved["prev_year"].isna(), KEY].itertuples(index=False, name=None)) == set()
    gaps = set(saved.loc[saved["prev_year_smooth"].isna(), KEY].itertuples(index=False, name=None))
    assert gaps == {(day, g) for _, day, g in DOCUMENTED_GAPS}, f"undocumented empty values: {gaps}"
    filled = saved["prev_year_smooth"].where(saved["prev_year_smooth"].notna(), saved["prev_year"])
    expected = {"smooth": filled, "single": saved["prev_year"],
                "mixed": filled.where(saved["Warengruppe"] != 6, saved["prev_year"])}
    for variant in PREV_YEAR_VARIANTS:
        got = pl.add_prev_year_input(saved, variant)
        assert len(got) == len(saved)
        assert np.allclose(got[pl.PREV_YEAR_INPUT], expected[variant]), variant


def test_previous_year_input_refuses_undocumented_gaps():
    saved = pd.read_csv(PREP / "previous_year_features.csv", parse_dates=["Datum"])
    saved.loc[0, "prev_year_smooth"] = np.nan
    with pytest.raises(AssertionError):
        pl.add_prev_year_input(saved, "smooth")


def test_card2_forecasts_ignore_validation_turnover():
    """Card 2 models forecast every validation row, and nonsense turnover in the validation year changes nothing."""
    train, valid = pl.split(table())
    nonsense = valid.assign(Umsatz=1e6)
    for variant in PREV_YEAR_VARIANTS:
        pred = pl.lr_prev_year(train, valid, variant)
        assert pred.notna().all() and len(pred) == len(valid)
        assert pred.equals(pl.lr_prev_year(train, nonsense, variant))


def test_card2_mape_reproduces_recorded_values():
    path = ROOT / "experiments" / "card2_mape.csv"
    assert path.exists(), "card 2 has not been recorded yet (run 3_Model/card2_previous_year.ipynb)"
    recorded = pd.read_csv(path, dtype={"segment": str}).set_index(["method", "segment"])["mape"]
    train, valid = pl.split(table())
    for variant in PREV_YEAR_VARIANTS:
        pred = valid[KEY + ["Umsatz"]].assign(forecast=pl.lr_prev_year(train, valid, variant))
        now = pl.mape_table(pred, ["forecast"])["forecast"]
        now.index = now.index.astype(str)
        assert (now - recorded[variant].reindex(now.index)).abs().max() < 0.01, variant


# --- Card 3: holidays (issues/008) -----------------------------------------------------------------

def test_card3_features_keep_rows_and_have_no_gaps():
    """Adding the holiday flags keeps row count and key, and no flag is empty, on all rows incl. Kaggle test."""
    for name, rows in [("table", table()), ("test", pl.test_table())]:
        assert not rows.duplicated(KEY).any(), name
        assert rows[pl.holiday_columns()].notna().all().all(), name
    assert len(table()) == 9334


def test_card3_forecasts_ignore_validation_turnover():
    train, valid = pl.split(table())
    pred = pl.lr_holidays(train, valid)
    assert pred.notna().all() and len(pred) == len(valid)
    assert pred.equals(pl.lr_holidays(train, valid.assign(Umsatz=1e6)))


def test_card3_mape_reproduces_recorded_values():
    path = ROOT / "experiments" / "card3_mape.csv"
    assert path.exists(), "card 3 has not been recorded yet (run 3_Model/card3_holidays.ipynb)"
    recorded = pd.read_csv(path, dtype={"segment": str}).set_index("segment")["mape"]
    train, valid = pl.split(table())
    pred = valid[KEY + ["Umsatz"]].assign(forecast=pl.lr_holidays(train, valid))
    now = pl.mape_table(pred, ["forecast"])["forecast"]
    now.index = now.index.astype(str)
    assert (now - recorded.reindex(now.index)).abs().max() < 0.01


# --- Card 4: weather (issues/009) ------------------------------------------------------------------

def test_card4_forecasts_ignore_validation_turnover():
    """Card 4 forecasts every validation row, and nonsense turnover in the validation year changes nothing."""
    train, valid = pl.split(table())
    pred = pl.lr_card4_weather(train, valid)
    assert pred.notna().all() and len(pred) == len(valid)
    assert pred.equals(pl.lr_card4_weather(train, valid.assign(Umsatz=1e6)))


def test_card4_weather_complete_on_all_rows():
    """No empty weather value on any training, validation or Kaggle test row."""
    train, valid = pl.split(table())
    for name, rows in [("train", train), ("valid", valid), ("test", pl.test_table())]:
        assert rows[pl.WEATHER_COLS].notna().all().all(), name


def test_card4_mape_reproduces_recorded_values():
    path = ROOT / "experiments" / "card4_mape.csv"
    assert path.exists(), "card 4 has not been recorded yet (run 3_Model/card4_weather.ipynb)"
    recorded = pd.read_csv(path, dtype={"segment": str}).set_index("segment")["mape"]
    train, valid = pl.split(table())
    pred = valid[KEY + ["Umsatz"]].assign(forecast=pl.lr_card4_weather(train, valid))
    now = pl.mape_table(pred, ["forecast"])["forecast"]
    now.index = now.index.astype(str)
    assert (now - recorded.reindex(now.index)).abs().max() < 0.01
# --- Card 019 (Lennard): card 2 + gift days (issues/019-lennard-gift-days.md) ------------------------

GIFT_DAYS = ["valentines_day", "mothers_day", "black_friday"]
LENNARD_GIFT_RECORDED = ROOT / "experiments" / "lennard-gift-days_mape.csv"
LENNARD_GIFT_SUBMISSION = ROOT / "3_Model" / "submission_lennard-gift-days.csv"


def _gift_day_by_rule(name, year):
    """The date each gift day falls on, computed from its calendar rule (not from events.csv)."""
    if name == "valentines_day":
        return pd.Timestamp(year, 2, 14)
    if name == "mothers_day":  # 2nd Sunday of May
        sundays = pd.date_range(f"{year}-05-01", f"{year}-05-31", freq="W-SUN")
        return sundays[1]
    thursdays = pd.date_range(f"{year}-11-01", f"{year}-11-30", freq="W-THU")  # black_friday
    return thursdays[3] + pd.Timedelta(days=1)


def test_gift_day_flags_one_day_per_year():
    """Each gift-day flag is 1 on exactly one day per year 2013-2019 (all years with sales or test rows),
    the day its calendar rule gives."""
    sys.path.append(str(PREP))
    import short_term_events as ste
    feats = ste.short_term_features()
    for name in GIFT_DAYS:
        flagged = feats.loc[feats[name] == 1, "Datum"]
        assert flagged.dt.year.value_counts().sort_index().tolist() == [1] * 7, name
        assert flagged.tolist() == [_gift_day_by_rule(name, y) for y in range(2013, 2020)], name


def test_gift_day_model_inputs_are_card2_plus_three_flags():
    assert pl.GIFT_DAY_INPUTS == pl.CARD2_CALENDAR + [pl.PREV_YEAR_INPUT] + GIFT_DAYS


def test_gift_day_forecasts_ignore_validation_turnover():
    """The gift-day model forecasts every validation row, and nonsense turnover in the validation year changes nothing."""
    train, valid = pl.split(table())
    pred = pl.lr_gift_days(train, valid)
    assert pred.notna().all() and len(pred) == len(valid) == 1841
    assert pred.equals(pl.lr_gift_days(train, valid.assign(Umsatz=1e6)))


def test_gift_day_mape_reproduces_recorded_values():
    assert LENNARD_GIFT_RECORDED.exists(), "card 019 not recorded yet (run 3_Model/lennard-gift-days.ipynb)"
    recorded = pd.read_csv(LENNARD_GIFT_RECORDED, dtype={"segment": str}).set_index(["method", "segment"])["mape"]
    train, valid = pl.split(table())
    pred = valid[KEY + ["Umsatz"]].assign(forecast=pl.lr_gift_days(train, valid))
    now = pl.mape_table(pred, ["forecast"])["forecast"]
    now.index = now.index.astype(str)
    assert (now - recorded["gift_days"].reindex(now.index)).abs().max() < 0.01


def test_gift_day_submission_is_plausible():
    assert LENNARD_GIFT_SUBMISSION.exists(), "card 019 Kaggle file not written yet"
    sub = pd.read_csv(LENNARD_GIFT_SUBMISSION)
    sub["Warengruppe"] = sub["id"] % 10
    assert sub["Umsatz"].notna().all() and (sub["Umsatz"] > 0).all(), "forecasts must be > 0"
    highest = raw_sales().groupby("Warengruppe")["Umsatz"].max()
    assert (sub["Umsatz"] <= 1.5 * sub["Warengruppe"].map(highest)).all(), "forecast far above highest turnover seen"


# --- Katharina: card 2 + weather (issues/019-katharina-weather.md) -----------------------------------

WEATHER_INPUTS = ["rainy_day", "temp_mean", "cloud_cover"]  # DECISIONS.md 2026-12-03


def test_weather_card_uses_card2_inputs_plus_weather():
    """Independent refit: per group, a linear regression on the card-2 inputs (variant mixed) plus the
    three weather columns gives the same forecasts as the pipeline."""
    from sklearn.linear_model import LinearRegression
    train, valid = pl.split(table())
    tr, va = pl.add_prev_year_input(train, "mixed"), pl.add_prev_year_input(valid, "mixed")
    inputs = pl.CARD2_CALENDAR + [pl.PREV_YEAR_INPUT] + WEATHER_INPUTS
    expected = pd.Series(np.nan, index=valid.index)
    for g in pl.GROUPS:
        t, v = tr[tr["Warengruppe"] == g], va[va["Warengruppe"] == g]
        expected[v.index] = LinearRegression().fit(t[inputs], t["Umsatz"]).predict(v[inputs])
    got = pl.lr_weather(train, valid)
    assert np.allclose(got, expected)
    # and it is not simply card 2 again
    assert not np.allclose(got, pl.lr_prev_year(train, valid, "mixed"))


def test_weather_card_ignores_validation_turnover():
    train, valid = pl.split(table())
    pred = pl.lr_weather(train, valid)
    assert pred.notna().all() and len(pred) == len(valid)
    assert pred.equals(pl.lr_weather(train, valid.assign(Umsatz=1e6)))


def test_weather_card_mape_reproduces_recorded_values():
    path = ROOT / "experiments" / "katharina_weather_mape.csv"
    assert path.exists(), "not recorded yet (run 3_Model/katharina-weather.ipynb)"
    recorded = pd.read_csv(path, dtype={"segment": str}).set_index("segment")["mape"]
    train, valid = pl.split(table())
    pred = valid[KEY + ["Umsatz"]].assign(forecast=pl.lr_weather(train, valid))
    now = pl.mape_table(pred, ["forecast"])["forecast"]
    now.index = now.index.astype(str)
    assert (now - recorded.reindex(now.index)).abs().max() < 0.01


def test_weather_card_submission_is_plausible():
    _check_plausible_submission(ROOT / "3_Model" / "submission_katharina_weather.csv")


# --- Card 5: Kiel Week (issues/010) ----------------------------------------------------------------
# kiwo being 0/1 on exactly the course's 45 Kiel Week days is covered by test_kiel_week_flag_matches_course_file.

def test_card5_kiwo_flag_on_test_rows():
    """The Kaggle test rows carry the flag too: 0/1, and set on the 2019 Kiel Week days that are in the test file."""
    test = pl.test_table()
    assert set(test["kiwo"].unique()) <= {0, 1} and test["kiwo"].sum() > 0


def test_card5_forecasts_ignore_validation_turnover():
    train, valid = pl.split(table())
    pred = pl.lr_kiwo(train, valid)
    assert pred.notna().all() and len(pred) == len(valid)
    assert pred.equals(pl.lr_kiwo(train, valid.assign(Umsatz=1e6)))


def test_card5_mape_reproduces_recorded_values():
    path = ROOT / "experiments" / "card5_mape.csv"
    assert path.exists(), "card 5 has not been recorded yet (run 3_Model/card5_kiel_week.ipynb)"
    recorded = pd.read_csv(path, dtype={"segment": str}).set_index("segment")["mape"]
    train, valid = pl.split(table())
    pred = valid[KEY + ["Umsatz"]].assign(forecast=pl.lr_kiwo(train, valid))
    now = pl.mape_table(pred, ["forecast"])["forecast"]
    now.index = now.index.astype(str)
    assert (now - recorded.reindex(now.index)).abs().max() < 0.01


# --- Cards 6-8 (issues/011-013), each on top of card 3 ------------------------------------------------
# Gift-day flags "one day per year" is covered by test_gift_day_flags_one_day_per_year (card 019).

CARDS_6_TO_8 = {"card6": "lr_card6_gift_days", "card7": "lr_card7_short_term", "card8": "lr_card8_school"}


def test_card7_uses_every_other_short_term_flag():
    assert len(pl.OTHER_SHORT_TERM_COLS) == 14
    assert not set(pl.OTHER_SHORT_TERM_COLS) & set(pl.GIFT_DAY_COLS)


def test_card8_school_flags_complete_and_exclusive():
    """No empty school flag on any training, validation or Kaggle test row; at most one flag per day;
    rows and index unchanged."""
    for name, rows in [("table", table()), ("test", pl.test_table())]:
        out = pl.add_school_vacation(rows)
        assert len(out) == len(rows) and out.index.equals(rows.index), name
        assert out[pl.SCHOOL_VACATION_COLS].notna().all().all(), name
        assert out[pl.SCHOOL_VACATION_COLS].sum(axis=1).max() <= 1, name
        assert out[pl.SCHOOL_VACATION_COLS].sum().gt(0).all(), name


@pytest.mark.parametrize("card", CARDS_6_TO_8)
def test_cards_6_to_8_ignore_validation_turnover(card):
    model = getattr(pl, CARDS_6_TO_8[card])
    train, valid = pl.split(table())
    pred = model(train, valid)
    assert pred.notna().all() and len(pred) == len(valid)
    assert pred.equals(model(train, valid.assign(Umsatz=1e6)))


@pytest.mark.parametrize("card", CARDS_6_TO_8)
def test_cards_6_to_8_mape_reproduces_recorded_values(card):
    path = ROOT / "experiments" / f"{card}_mape.csv"
    assert path.exists(), f"{card} has not been recorded yet (run its notebook in 3_Model)"
    recorded = pd.read_csv(path, dtype={"segment": str}).set_index("segment")["mape"]
    train, valid = pl.split(table())
    pred = valid[KEY + ["Umsatz"]].assign(forecast=getattr(pl, CARDS_6_TO_8[card])(train, valid))
    now = pl.mape_table(pred, ["forecast"])["forecast"]
    now.index = now.index.astype(str)
    assert (now - recorded.reindex(now.index)).abs().max() < 0.01


# --- Katharina: card 2.1, card 2 + day of year (issues/020-katharina-card2.1-calendar.md) --------------

_WD = [f"wd_{d}" for d in ["Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]]
_MONTHS = [f"month_{m:02d}" for m in range(2, 13)]
CARD2_1_INPUTS = {  # written out from the card, not taken from the pipeline
    "add_doy": _WD + _MONTHS + ["trend", "doy_sin", "doy_cos"],
    "doy_not_month": _WD + ["trend", "doy_sin", "doy_cos"],
}


def test_card2_1_uses_the_inputs_of_the_card():
    from sklearn.linear_model import LinearRegression
    train, valid = pl.split(table())
    tr, va = pl.add_prev_year_input(train, "mixed"), pl.add_prev_year_input(valid, "mixed")
    for variant, cols in CARD2_1_INPUTS.items():
        inputs = cols + [pl.PREV_YEAR_INPUT]
        expected = pd.Series(np.nan, index=valid.index)
        for g in pl.GROUPS:
            t, v = tr[tr["Warengruppe"] == g], va[va["Warengruppe"] == g]
            expected[v.index] = LinearRegression().fit(t[inputs], t["Umsatz"]).predict(v[inputs])
        assert np.allclose(pl.lr_card2_1(train, valid, variant), expected), variant


def test_card2_1_ignores_validation_turnover():
    train, valid = pl.split(table())
    for variant in CARD2_1_INPUTS:
        pred = pl.lr_card2_1(train, valid, variant)
        assert pred.notna().all() and len(pred) == len(valid)
        assert pred.equals(pl.lr_card2_1(train, valid.assign(Umsatz=1e6), variant))


def test_card2_1_mape_reproduces_recorded_values():
    path = ROOT / "experiments" / "katharina_card2_1_mape.csv"
    assert path.exists(), "not recorded yet (run 3_Model/katharina-card2.1-calendar.ipynb)"
    recorded = pd.read_csv(path, dtype={"segment": str}).set_index(["method", "segment"])["mape"]
    train, valid = pl.split(table())
    for variant in CARD2_1_INPUTS:
        pred = valid[KEY + ["Umsatz"]].assign(forecast=pl.lr_card2_1(train, valid, variant))
        now = pl.mape_table(pred, ["forecast"])["forecast"]
        now.index = now.index.astype(str)
        assert (now - recorded[variant].reindex(now.index)).abs().max() < 0.01, variant


def test_card2_1_submission_is_plausible():
    _check_plausible_submission(ROOT / "3_Model" / "submission_katharina_card2_1.csv")


# --- Card plots (3_Model/card_plots.py) ---------------------------------------------------------------

def _card_plots():
    sys.path.append(str(ROOT / "3_Model"))
    import card_plots
    return card_plots


CARD_FUNCTIONS = {
    "card1": lambda tr, va: pl.lr_per_group(tr, va),
    "card2": lambda tr, va: pl.lr_prev_year(tr, va, "mixed"),
    "card3": pl.lr_holidays, "card4": pl.lr_card4_weather, "card5": pl.lr_kiwo,
    "card6": pl.lr_card6_gift_days, "card7": pl.lr_card7_short_term, "card8": pl.lr_card8_school,
}


def test_card_plots_use_the_same_models_as_the_cards():
    """The plots refit each card from its input list; the forecasts must equal the card's pipeline function."""
    cp = _card_plots()
    assert set(cp.CARDS) == set(CARD_FUNCTIONS)
    train, valid = pl.split(table())
    for card, fn in CARD_FUNCTIONS.items():
        refit, _ = cp.fit_card(card, train, valid)
        assert np.allclose(refit, fn(train, valid)), card


def test_card_plot_writes_one_file_per_group(tmp_path):
    cp = _card_plots()
    files = cp.plot_card("card5", out_dir=tmp_path, table=table())
    assert len(files) == 6 and all(f.exists() and f.stat().st_size > 0 for f in files)


# --- Card 9 (issue 014, Lennard): first year kept with a no_prev_year flag ----------------------------

CARD9_RECORDED = ROOT / "experiments" / "card9_mape.csv"
CARD9_SUBMISSION = ROOT / "3_Model" / "submission_card9_first_year.csv"
FIRST_YEAR_START, FIRST_YEAR_END = pd.Timestamp("2013-07-01"), pd.Timestamp("2014-06-29")


@lru_cache
def card9_split():
    return pl.split_first_year(table())


def test_first_year_calendar_matches_saved_file():
    """The calendar columns computed in code equal calendar_features.csv (Katharina's notebook) on every saved date."""
    saved = pd.read_csv(PREP / "calendar_features.csv", parse_dates=["Datum"])
    computed = pl.calendar_columns(saved["Datum"])
    cols = [c for c in saved.columns if c != "Datum"]
    assert list(computed.columns) == cols
    assert np.allclose(computed[cols].to_numpy(float), saved[cols].to_numpy(float))


def test_first_year_training_rows_counted_from_raw_file():
    """Training = every sales row 2013-07-01 .. 2017-07-31 except the excluded days (read here from the CSV)."""
    train, _ = card9_split()
    raw = raw_sales()
    excluded = pd.read_csv(PREP / "excluded_days.csv", parse_dates=["Datum"])
    assert excluded["Warengruppe"].isna().all(), "this check assumes whole excluded days"
    keep = (raw["Datum"] >= FIRST_YEAR_START) & (raw["Datum"] <= CUTOFF_VALID) & ~raw["Datum"].isin(excluded["Datum"])
    assert len(train) == keep.sum()
    assert train["Datum"].min() == FIRST_YEAR_START and train["Datum"].max() <= CUTOFF_VALID


def test_no_prev_year_flag_marks_exactly_the_first_year():
    train, valid = card9_split()
    first = (train["Datum"] >= FIRST_YEAR_START) & (train["Datum"] <= FIRST_YEAR_END)
    assert first.sum() > 0
    assert (train["no_prev_year"] == first.astype(int)).all()
    assert (train.loc[first, ["prev_year", "prev_year_smooth"]] == 0).all().all()
    assert (valid["no_prev_year"] == 0).all()
    test = pl.add_first_year(pl.test_table())
    assert (test["no_prev_year"] == 0).all()
    used = pl.add_prev_year_input(train, "mixed")[pl.FIRST_YEAR_INPUTS]
    assert not used.isna().any().any(), "empty input in the training rows"


def test_first_year_inputs_are_card3_plus_flag():
    """Card 9 = card 3 + flag: without the flag and on card 3's rows it rebuilds card 3's forecasts exactly."""
    assert pl.FIRST_YEAR_INPUTS[-1] == "no_prev_year"
    train, valid = pl.split(table())
    rebuilt = pl.lr_per_group(pl.add_prev_year_input(train, "mixed"), pl.add_prev_year_input(valid, "mixed"),
                              pl.FIRST_YEAR_INPUTS[:-1])
    assert np.allclose(rebuilt, pl.lr_holidays(train, valid))


def test_first_year_forecasts_ignore_validation_turnover():
    train, valid = card9_split()
    pred = pl.lr_first_year(train, valid)
    assert pred.notna().all() and len(pred) == len(valid) == 1841
    _, card3_valid = pl.split(table())
    assert valid[KEY].reset_index(drop=True).equals(card3_valid[KEY].reset_index(drop=True)), "not the rows of card 3"
    assert pred.equals(pl.lr_first_year(train, valid.assign(Umsatz=1e6)))


def test_card9_mape_reproduces_recorded_values():
    assert CARD9_RECORDED.exists(), "card 9 not recorded yet (run 3_Model/card9_first_year.ipynb)"
    recorded = pd.read_csv(CARD9_RECORDED, dtype={"segment": str}).set_index(["method", "segment"])["mape"]
    train, valid = card9_split()
    pred = valid[KEY + ["Umsatz"]].assign(forecast=pl.lr_first_year(train, valid))
    now = pl.mape_table(pred, ["forecast"])["forecast"]
    now.index = now.index.astype(str)
    assert (now - recorded["first_year"].reindex(now.index)).abs().max() < 0.01


def test_card9_submission_is_plausible():
    assert CARD9_SUBMISSION.exists(), "card 9 Kaggle file not written yet"
    sub = pd.read_csv(CARD9_SUBMISSION)
    sub["Warengruppe"] = sub["id"] % 10
    assert sub["Umsatz"].notna().all() and (sub["Umsatz"] > 0).all(), "forecasts must be > 0"
    highest = raw_sales().groupby("Warengruppe")["Umsatz"].max()
    assert (sub["Umsatz"] <= 1.5 * sub["Warengruppe"].map(highest)).all(), "forecast far above highest turnover seen"


# --- Card 11: card 3 without the trend line (issues/021-no-trend.md) ----------------

NO_TREND_RECORDED = ROOT / "experiments" / "card11_mape.csv"
NO_TREND_SUBMISSION = ROOT / "3_Model" / "submission_card11_no_trend.csv"


def test_no_trend_inputs_are_card3_without_trend():
    """Card 11 = card 3 minus `trend`: adding `trend` back rebuilds card 3's forecasts exactly."""
    card3_inputs = pl.CARD2_CALENDAR + [pl.PREV_YEAR_INPUT] + pl.holiday_columns()
    assert "trend" not in pl.NO_TREND_INPUTS
    assert sorted(pl.NO_TREND_INPUTS) == sorted(c for c in card3_inputs if c != "trend")
    train, valid = pl.split(table())
    rebuilt = pl.lr_per_group(pl.add_prev_year_input(train, "mixed"), pl.add_prev_year_input(valid, "mixed"),
                              pl.NO_TREND_INPUTS + ["trend"])
    assert np.allclose(rebuilt, pl.lr_holidays(train, valid))


def test_no_trend_forecasts_ignore_trend_and_validation_turnover():
    train, valid = pl.split(table())
    pred = pl.lr_no_trend(train, valid)
    assert pred.notna().all() and len(pred) == len(valid) == 1841
    rng = np.random.default_rng(0)
    scrambled = pl.lr_no_trend(train.assign(trend=rng.permutation(train["trend"].to_numpy())),
                               valid.assign(trend=-99.0))
    assert np.allclose(pred, scrambled), "the model still uses the trend column"
    assert pred.equals(pl.lr_no_trend(train, valid.assign(Umsatz=1e6))), "validation turnover leaks into the forecast"


def test_no_trend_mape_reproduces_recorded_values():
    assert NO_TREND_RECORDED.exists(), "card 11 not recorded yet (run 3_Model/card11_no_trend.ipynb)"
    recorded = pd.read_csv(NO_TREND_RECORDED, dtype={"segment": str}).set_index(["method", "segment"])["mape"]
    train, valid = pl.split(table())
    pred = valid[KEY + ["Umsatz"]].assign(forecast=pl.lr_no_trend(train, valid))
    now = pl.mape_table(pred, ["forecast"])["forecast"]
    now.index = now.index.astype(str)
    assert (now - recorded["no_trend"].reindex(now.index)).abs().max() < 0.01


def test_no_trend_submission_is_plausible():
    assert NO_TREND_SUBMISSION.exists(), "card 11 Kaggle file not written yet"
    sub = pd.read_csv(NO_TREND_SUBMISSION)
    sub["Warengruppe"] = sub["id"] % 10
    assert sub["Umsatz"].notna().all() and (sub["Umsatz"] > 0).all(), "forecasts must be > 0"
    highest = raw_sales().groupby("Warengruppe")["Umsatz"].max()
    assert (sub["Umsatz"] <= 1.5 * sub["Warengruppe"].map(highest)).all(), "forecast far above highest turnover seen"

# --- Card 10 (issue 015): log target, on card 3 (10a) and on card 11 (10b) --------------------------------

LOG_RECORDED = ROOT / "experiments" / "card10_mape.csv"
LOG_SUBMISSIONS = {"card3": ROOT / "3_Model" / "submission_card10a_log_card3.csv",
                   "card11": ROOT / "3_Model" / "submission_card10b_log_card11.csv"}


def test_log_input_is_log_of_last_year_and_finite():
    train, valid = pl.split(table())
    for rows in (train, valid, pl.test_table()):
        with_log = pl.add_log_prev_year(pl.add_prev_year_input(rows, "mixed"))
        assert np.isfinite(with_log[pl.LOG_PREV_YEAR_INPUT]).all(), "log of a zero or missing last-year value"
        assert np.allclose(np.exp(with_log[pl.LOG_PREV_YEAR_INPUT]), with_log[pl.PREV_YEAR_INPUT])


def test_log_target_inputs_differ_from_base_only_in_last_year():
    """Card 10 = base model with last year's turnover replaced by its log; nothing added or dropped."""
    bases = {"card3": pl.CARD2_CALENDAR + [pl.PREV_YEAR_INPUT] + pl.holiday_columns(),
             "card11": [c for c in pl.CARD2_CALENDAR if c != "trend"] + [pl.PREV_YEAR_INPUT] + pl.holiday_columns()}
    for base, inputs in bases.items():
        expected = [pl.LOG_PREV_YEAR_INPUT if c == pl.PREV_YEAR_INPUT else c for c in inputs]
        assert sorted(pl.log_target_inputs(base)) == sorted(expected)


@pytest.mark.parametrize("base", ["card3", "card11"])
def test_log_target_forecasts_in_euro_and_ignore_validation_turnover(base):
    train, valid = pl.split(table())
    pred = pl.lr_log_target(train, valid, base)
    assert pred.notna().all() and (pred > 0).all() and len(pred) == len(valid) == 1841
    raw = raw_sales()
    seen = raw[(raw["Datum"] >= pl.TRAIN_START) & (raw["Datum"] <= CUTOFF_VALID)].groupby("Warengruppe")["Umsatz"]
    median = pred.groupby(valid["Warengruppe"]).median()
    assert ((median >= seen.min()) & (median <= seen.max())).all(), "forecasts not in EUR (log scale?)"
    assert pred.equals(pl.lr_log_target(train, valid.assign(Umsatz=1e6), base)), "validation turnover leaks"


def test_log_target_mape_reproduces_recorded_values():
    assert LOG_RECORDED.exists(), "card 10 not recorded yet (run 3_Model/card10_log_target.ipynb)"
    recorded = pd.read_csv(LOG_RECORDED, dtype={"segment": str}).set_index(["method", "segment"])["mape"]
    train, valid = pl.split(table())
    for base in ("card3", "card11"):
        pred = valid[KEY + ["Umsatz"]].assign(forecast=pl.lr_log_target(train, valid, base))
        now = pl.mape_table(pred, ["forecast"])["forecast"]
        now.index = now.index.astype(str)
        assert (now - recorded[f"log_{base}"].reindex(now.index)).abs().max() < 0.01


@pytest.mark.parametrize("base", ["card3", "card11"])
def test_log_target_submission_is_plausible(base):
    path = LOG_SUBMISSIONS[base]
    assert path.exists(), f"card 10 Kaggle file for {base} not written yet"
    sub = pd.read_csv(path)
    sub["Warengruppe"] = sub["id"] % 10
    assert sub["Umsatz"].notna().all() and (sub["Umsatz"] > 0).all(), "forecasts must be > 0"
    highest = raw_sales().groupby("Warengruppe")["Umsatz"].max()
    assert (sub["Umsatz"] <= 1.5 * sub["Warengruppe"].map(highest)).all(), "forecast far above highest turnover seen"


# --- Katharina: chain of cards 3-8 replayed on card 2.1 B (3_Model/katharina-chain-on-card2.1.ipynb) -------

def test_chain_reproduces_the_existing_cards():
    """lr_chain rebuilds existing models exactly: card 3 and card 8 on the old base, card 2.1 B on the new base."""
    train, valid = pl.split(table())
    hol = pl.holiday_columns()
    assert np.allclose(pl.lr_chain(train, valid, "card2", hol), pl.lr_holidays(train, valid))
    assert np.allclose(pl.lr_chain(train, valid, "card2", hol + pl.SCHOOL_VACATION_COLS), pl.lr_card8_school(train, valid))
    assert np.allclose(pl.lr_chain(train, valid, "card2_1", []), pl.lr_card2_1(train, valid, "doy_not_month"))


def test_chain_on_card2_1_has_no_month_columns_and_ignores_validation_turnover():
    train, valid = pl.split(table())
    extra = pl.holiday_columns() + pl.WEATHER_COLS
    assert not any(c.startswith("month_") for c in pl.chain_inputs("card2_1", extra))
    pred = pl.lr_chain(train, valid, "card2_1", extra)
    assert pred.notna().all() and len(pred) == len(valid)
    assert pred.equals(pl.lr_chain(train, valid.assign(Umsatz=1e6), "card2_1", extra))


def test_chain_on_card2_1_mape_reproduces_recorded_values():
    path = ROOT / "experiments" / "katharina_chain_card2_1_mape.csv"
    assert path.exists(), "not recorded yet (run 3_Model/katharina-chain-on-card2.1.ipynb)"
    recorded = pd.read_csv(path, dtype={"segment": str})
    train, valid = pl.split(table())
    for (step, extra), part in recorded.groupby(["step", "extra"]):
        cols = [] if extra == "-" else extra.split("+")
        pred = valid[KEY + ["Umsatz"]].assign(forecast=pl.lr_chain(train, valid, "card2_1", cols))
        now = pl.mape_table(pred, ["forecast"])["forecast"]
        now.index = now.index.astype(str)
        assert (now - part.set_index("segment")["mape"].reindex(now.index)).abs().max() < 0.01, step


def test_chain_on_card2_1_submission_is_plausible():
    _check_plausible_submission(ROOT / "3_Model" / "submission_katharina_chain_card2_1.csv")


# --- Card 2 redefined and rule changed (DECISIONS.md 2026-12-14, Team 11) -----------------------------------

def test_card2_is_weekday_trend_wave_and_card1_unchanged():
    """Written out from the decision, not taken from the pipeline."""
    weekdays = [f"wd_{d}" for d in ["Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]]
    assert pl.CARD2_CALENDAR == weekdays + ["trend", "doy_sin", "doy_cos"]
    assert pl.BASELINE_INPUTS == weekdays + [f"month_{m:02d}" for m in range(2, 13)] + ["trend"]  # card 1


def test_rule_is_0_1_points_and_group_limit_1_point():
    assert pl.ADOPT_POINTS == 0.1 and pl.GROUP_LIMIT == 1.0
    best = pd.Series({1: 20.0, 2: 20.0, 3: 20.0, 4: 20.0, 5: 20.0, 6: 50.0, "overall": 20.0})
    assert pl.passes_rule(best - 0.1, best)                                   # exactly 0.1 better: adopt
    assert not pl.passes_rule(best - 0.09, best)                              # not enough
    assert not pl.passes_rule(best.where(best.index != 3, 21.5) - 0.2, best)  # a group 1-5 worse by > 1
    assert pl.passes_rule(best.where(best.index != 6, 60.0) - 0.2, best)      # group 6 cannot veto

