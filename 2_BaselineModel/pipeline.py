"""Shared pipeline for all experiment cards (card 1: issues/006-end-to-end-baseline.md).

Every model notebook uses these functions, so that each card changes only one thing:

    load -> join all features -> split -> forecast -> MAPE per group and overall -> submission

    import sys; sys.path.append("../2_BaselineModel"); sys.path.append("../0_DataPreparation")
    import pipeline as pl
    table = pl.build_table()                 # 9,334 sales rows with all features joined
    train, valid = pl.split(table)           # train 2014-06-30 .. 2017-07-31, validate 2017-08-01 .. 2018-07-31
    preds = pl.validation_predictions()      # baselines on the validation year
    pl.mape_table(preds)                     # MAPE per group and overall

Rules this file follows (DECISIONS.md / analysis plan):
- sales file is the base, all features are left-joined (row count stays the same);
- excluded days (excluded_days.csv) are removed from TRAINING only;
- rows start at 2014-06-30, the first day with calendar and previous-year features (issue 004, option A);
- turnover is used only up to the cut-off (2017-07-31 in validation, 2018-07-31 for Kaggle).

Checked by checks/test_pipeline.py.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

ROOT = Path(__file__).resolve().parent.parent
PREP = ROOT / "0_DataPreparation"
sys.path.append(str(PREP))
from excluded_days import drop_excluded_days  # noqa: E402
from short_term_events import add_short_term_features  # noqa: E402
from short_term_events import feature_columns as short_term_columns  # noqa: E402
from thore_holiday_features import add_holiday_features  # noqa: E402
from thore_holiday_features import feature_columns as holiday_columns  # noqa: E402

BASE_URL = "https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/"
SAMPLE = ROOT / "sample_submission.csv"
SUBMISSION = Path(__file__).resolve().parent / "submission_baseline.csv"

KEY = ["Datum", "Warengruppe"]
GROUPS = [1, 2, 3, 4, 5, 6]
GROUP_NAMES = {1: "Bread", 2: "Rolls", 3: "Croissants", 4: "Confectionery", 5: "Cakes", 6: "Seasonal bread"}

TRAIN_START = pd.Timestamp("2014-06-30")    # first day with calendar + previous-year features
CUTOFF_VALID = pd.Timestamp("2017-07-31")   # last training day in validation
VALID_START, VALID_END = pd.Timestamp("2017-08-01"), pd.Timestamp("2018-07-31")
CUTOFF_KAGGLE = pd.Timestamp("2018-07-31")  # last day with known turnover

WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
CALENDAR_COLS = [f"wd_{d}" for d in WEEKDAYS] + [f"month_{m:02d}" for m in range(1, 13)] + ["doy_sin", "doy_cos", "trend"]
PREV_YEAR_COLS = ["prev_year", "prev_year_smooth"]
WEATHER_COLS = ["rainy_day", "temp_mean", "cloud_cover"]
FEATURE_COLS = CALENDAR_COLS + PREV_YEAR_COLS + WEATHER_COLS + ["kiwo"] + holiday_columns() + short_term_columns()

# Card 1 regression inputs: weekday, month, trend. One column per one-hot block is dropped
# (Monday, January) because the rest of the block already determines it.
BASELINE_INPUTS = [f"wd_{d}" for d in WEEKDAYS[1:]] + [f"month_{m:02d}" for m in range(2, 13)] + ["trend"]

# Card 2 calendar inputs since 2026-12-14 (DECISIONS.md, Team 11): weekday, trend and the day of year as a wave
# (doy_sin, doy_cos) instead of the 11 month columns (card 2.1 B, issues/020). Card 1 keeps BASELINE_INPUTS.
DOY_COLS = ["doy_sin", "doy_cos"]
CARD2_CALENDAR = [f"wd_{d}" for d in WEEKDAYS[1:]] + ["trend"] + DOY_COLS

# Common decision rule (Team 11; 0.5 points until 2026-12-14, 0.1 since): adopt a card if the overall validation
# MAPE is at least ADOPT_POINTS lower than the current best and no group 1-5 is worse by more than GROUP_LIMIT.
ADOPT_POINTS = 0.1
GROUP_LIMIT = 1.0


def passes_rule(new, best):
    """The common rule on two MAPE tables/series indexed 1-6 and 'overall' (lower is better)."""
    change = new - best
    return bool(change["overall"] <= -ADOPT_POINTS and change[[1, 2, 3, 4, 5]].max() <= GROUP_LIMIT)

METHODS = ["average", "prev_year_rule", "lr_per_group", "lr_pooled"]


# --- Load and join ---------------------------------------------------------------------------------

def load_sales():
    """The course sales file, read-only: id, Datum (date), Warengruppe, Umsatz."""
    sales = pd.read_csv(BASE_URL + "umsatzdaten_gekuerzt.csv")
    sales["Datum"] = pd.to_datetime(sales["Datum"])
    return sales


def add_features(rows):
    """Left-join every feature onto rows (columns Datum, Warengruppe). The row count never changes."""
    n = len(rows)
    out = rows.reset_index(drop=True)
    calendar = pd.read_csv(PREP / "calendar_features.csv", parse_dates=["Datum"])
    prev = pd.read_csv(PREP / "previous_year_features.csv", parse_dates=["Datum"])[KEY + PREV_YEAR_COLS]
    weather = pd.read_csv(PREP / "weather_features.csv", parse_dates=["Datum"])
    events = pd.read_csv(PREP / "events.csv", parse_dates=["Datum"])
    out = out.merge(calendar, on="Datum", how="left")
    out = out.merge(prev, on=KEY, how="left")
    out = out.merge(weather, on="Datum", how="left")
    out["kiwo"] = out["Datum"].isin(events.loc[events["tag"] == "kiwo", "Datum"]).astype(int)
    out = add_holiday_features(out)
    out = add_short_term_features(out)
    assert len(out) == n and not out.duplicated(KEY).any(), "a join changed the rows"
    return out


def build_table(sales=None):
    """All sales rows (9,334) with all features. `sales` can be given to test the pipeline on changed data."""
    sales = load_sales() if sales is None else sales
    return add_features(sales[["id", "Datum", "Warengruppe", "Umsatz"]])


def test_table():
    """The Kaggle test rows (one per id of sample_submission.csv) with all features, without turnover."""
    ids = pd.read_csv(SAMPLE)["id"]
    rows = pd.DataFrame({
        "id": ids,
        "Datum": pd.to_datetime((ids // 10).astype(str), format="%y%m%d"),
        "Warengruppe": ids % 10,
    })
    return add_features(rows)


test_table.__test__ = False  # not a pytest test, despite the name


def split(table):
    """Training (2014-06-30 .. 2017-07-31, excluded days removed) and validation year (2017-08-01 .. 2018-07-31)."""
    train = table[(table["Datum"] >= TRAIN_START) & (table["Datum"] <= CUTOFF_VALID)]
    valid = table[(table["Datum"] >= VALID_START) & (table["Datum"] <= VALID_END)]
    return drop_excluded_days(train), valid


# --- Baselines -------------------------------------------------------------------------------------

def previous_year_rule(rows, sales, cutoff):
    """Baseline 1 (analysis plan): turnover of the same group on the same weekday 52 weeks earlier.
    If that day is after the cut-off, 104 weeks earlier. If it has no turnover, one more week back, and so on."""
    history = sales[sales["Datum"] <= cutoff]
    lookup = history.set_index(KEY)["Umsatz"].to_dict()
    first = history["Datum"].min()
    out = []
    for day, group in zip(rows["Datum"], rows["Warengruppe"]):
        source = day - pd.Timedelta(weeks=52)
        if source > cutoff:
            source -= pd.Timedelta(weeks=52)
        while (source, group) not in lookup and source >= first:
            source -= pd.Timedelta(weeks=1)
        out.append(lookup.get((source, group), float("nan")))
    return pd.Series(out, index=rows.index)


def group_weekday_month_mean(train, rows):
    """Lag-free baseline: the average training turnover of the same product group, weekday and month.
    If a combination never occurs in training, fall back to group + weekday, then to the group alone.
    Uses only `train`; the turnover of `rows` is never read."""
    def key(df, cols):
        return pd.DataFrame({"g": df["Warengruppe"], "wd": df["Datum"].dt.weekday, "m": df["Datum"].dt.month})[cols]
    pred = pd.Series(float("nan"), index=rows.index)
    for cols in (["g", "wd", "m"], ["g", "wd"], ["g"]):
        means = train["Umsatz"].groupby([key(train, cols)[c] for c in cols]).mean()
        lookup = pd.MultiIndex.from_frame(key(rows, cols)) if len(cols) > 1 else key(rows, cols)["g"]
        found = pd.Series(means.reindex(lookup).to_numpy(), index=rows.index)
        pred = pred.fillna(found)
    return pred


def lr_per_group(train, rows, inputs=BASELINE_INPUTS):
    """Baseline 2a: one linear regression per product group."""
    pred = pd.Series(float("nan"), index=rows.index)
    for g in GROUPS:
        tr, ro = train[train["Warengruppe"] == g], rows[rows["Warengruppe"] == g]
        if len(ro):
            model = LinearRegression().fit(tr[inputs], tr["Umsatz"])
            pred[ro.index] = model.predict(ro[inputs])
    return pred


def _with_group_dummies(df):
    dummies = pd.get_dummies(df["Warengruppe"], prefix="grp").reindex(columns=[f"grp_{g}" for g in GROUPS[1:]], fill_value=0)
    return pd.concat([df, dummies.astype(int)], axis=1)


def lr_pooled(train, rows, inputs=BASELINE_INPUTS):
    """Baseline 2b: one linear regression for all groups, product group as one-hot input (group 1 dropped)."""
    cols = inputs + [f"grp_{g}" for g in GROUPS[1:]]
    tr, ro = _with_group_dummies(train), _with_group_dummies(rows)
    model = LinearRegression().fit(tr[cols], tr["Umsatz"])
    return pd.Series(model.predict(ro[cols]), index=rows.index)


def validation_predictions():
    """Forecasts of every method for every row of the validation year, using turnover up to 2017-07-31 only."""
    sales = load_sales()
    train, valid = split(build_table(sales))
    out = valid[KEY + ["Umsatz"]].copy()
    out["average"] = group_weekday_month_mean(train, valid)
    out["prev_year_rule"] = previous_year_rule(valid, sales, CUTOFF_VALID)
    out["lr_per_group"] = lr_per_group(train, valid)
    out["lr_pooled"] = lr_pooled(train, valid)
    return out.reset_index(drop=True)


# --- Metrics ---------------------------------------------------------------------------------------

def mape(actual, forecast):
    """Mean absolute percentage error in % (course metric)."""
    return float(100 * ((actual - forecast).abs() / actual).mean())


def mape_table(preds, methods=None):
    """MAPE per product group (1-6) and overall, one column per method."""
    methods = methods or [m for m in METHODS if m in preds.columns]
    rows = {g: {m: mape(d["Umsatz"], d[m]) for m in methods} for g, d in preds.groupby("Warengruppe")}
    rows["overall"] = {m: mape(preds["Umsatz"], preds[m]) for m in methods}
    return pd.DataFrame.from_dict(rows, orient="index")[methods]


def bias_table(preds, methods=None):
    """Mean of (forecast - actual) / actual in %: positive = the method forecasts too high on average."""
    methods = methods or [m for m in METHODS if m in preds.columns]
    def bias(d, m):
        return float(100 * ((d[m] - d["Umsatz"]) / d["Umsatz"]).mean())
    rows = {g: {m: bias(d, m) for m in methods} for g, d in preds.groupby("Warengruppe")}
    rows["overall"] = {m: bias(preds, m) for m in methods}
    return pd.DataFrame.from_dict(rows, orient="index")[methods]


# --- Card 2: previous-year input (issues/007) -------------------------------------------------------

PREV_YEAR_INPUT = "prev_year_input"
PREV_YEAR_GAP = (pd.Timestamp("2015-01-06"), 6)  # the one documented empty prev_year_smooth value


def add_prev_year_input(rows, variant):
    """Add the column `prev_year_input`: last year's turnover level, in one of three variants.
      smooth: prev_year_smooth for all groups
      single: prev_year for all groups
      mixed:  prev_year for seasonal bread (group 6), prev_year_smooth for groups 1-5
    The one documented empty smooth value is filled with prev_year of the same row; any other gap is an error."""
    gap = rows["prev_year_smooth"].isna()
    documented = (rows["Datum"] == PREV_YEAR_GAP[0]) & (rows["Warengruppe"] == PREV_YEAR_GAP[1])
    smooth = rows["prev_year_smooth"].where(~(gap & documented), rows["prev_year"])
    single = rows["prev_year"]
    values = {"smooth": smooth, "single": single, "mixed": smooth.where(rows["Warengruppe"] != 6, single)}[variant]
    assert values.notna().all(), "undocumented empty previous-year values"
    return rows.assign(**{PREV_YEAR_INPUT: values})


def lr_prev_year(train, rows, variant, extra_inputs=(), calendar=None):
    """Card 2 model: one linear regression per group on weekday, trend, day-of-year wave and the previous-year input
    (since 2026-12-14; before: weekday, month, trend -> pass calendar=BASELINE_INPUTS for that old version).
    `extra_inputs` adds further feature columns (used by later cards, e.g. card 4: weather)."""
    calendar = CARD2_CALENDAR if calendar is None else calendar
    inputs = calendar + [PREV_YEAR_INPUT] + list(extra_inputs)
    return lr_per_group(add_prev_year_input(train, variant), add_prev_year_input(rows, variant), inputs)


# --- Card 3: holidays (issues/008) -----------------------------------------------------------------

def lr_holidays(train, rows):
    """Card 3 model: card 2 (`mixed`) plus the holiday flags of thore_holiday_features.py
    (hol_*, daybefore_*, dtnh_2, dtnh_3, bridge_day, after_closed_day)."""
    return lr_prev_year(train, rows, "mixed", holiday_columns())


def holiday_related(rows):
    """True for rows where any holiday flag is 1 (the card's 'holiday-related days')."""
    return rows[holiday_columns()].eq(1).any(axis=1)


# --- Card 4: weather (issues/009) ------------------------------------------------------------------
# Unscaled on purpose: an ordinary linear regression gives the same forecasts with or without scaling,
# so there is no scaler that could be fitted on the wrong rows.

def lr_card4_weather(train, rows):
    """Card 4 model: card 3 (card 2 `mixed` + holiday flags) plus rainy_day, temp_mean and cloud_cover."""
    return lr_prev_year(train, rows, "mixed", holiday_columns() + WEATHER_COLS)


# --- Card 5: Kiel Week (issues/010) ----------------------------------------------------------------

def lr_kiwo(train, rows):
    """Card 5 model: card 3 (the current best; card 4 was rejected) plus the 0/1 flag `kiwo`."""
    return lr_prev_year(train, rows, "mixed", holiday_columns() + ["kiwo"])


# --- Card 019 (Lennard): card 2 + gift days (issues/019-lennard-gift-days.md) -------------------------

GIFT_DAY_COLS = ["valentines_day", "mothers_day", "black_friday"]
GIFT_DAY_INPUTS = CARD2_CALENDAR + [PREV_YEAR_INPUT] + GIFT_DAY_COLS


def lr_gift_days(train, rows):
    """Card 019 model: card 2 (`mixed`) plus the 0/1 inputs Valentine's Day, Mother's Day and Black Friday."""
    return lr_per_group(add_prev_year_input(train, "mixed"), add_prev_year_input(rows, "mixed"), GIFT_DAY_INPUTS)


def kaggle_training_rows(table=None):
    """All rows with known turnover up to 2018-07-31 (from 2014-06-30, excluded days removed), for a Kaggle file."""
    table = build_table() if table is None else table
    return drop_excluded_days(table[(table["Datum"] >= TRAIN_START) & (table["Datum"] <= CUTOFF_KAGGLE)])


# --- Katharina: card 2 + weather (issues/019-katharina-weather.md) -----------------------------------

def lr_weather(train, rows):
    """Card 2 (variant mixed) plus rainy_day, temp_mean and cloud_cover, one linear regression per group.
    No scaling: it would not change the forecasts of a plain linear regression."""
    inputs = CARD2_CALENDAR + [PREV_YEAR_INPUT] + WEATHER_COLS
    return lr_per_group(add_prev_year_input(train, "mixed"), add_prev_year_input(rows, "mixed"), inputs)


# --- Katharina: card 2.1, card 2 + day of year (issues/020-katharina-card2.1-calendar.md) ---------------

CARD2_1_INPUTS = {  # both relative to the OLD card 2 (weekday, month, trend), which card 2.1 was compared with
    "add_doy": BASELINE_INPUTS + DOY_COLS,                                          # A: all calendar features
    "doy_not_month": [c for c in BASELINE_INPUTS if not c.startswith("month_")] + DOY_COLS,  # B: = card 2 since 12-14
}


def lr_card2_1(train, rows, variant):
    """Card 2.1 model: old card 2 (`mixed`) with the day of year as a wave, added (A) or instead of months (B).
    B became card 2 on 2026-12-14."""
    inputs = CARD2_1_INPUTS[variant] + [PREV_YEAR_INPUT]
    return lr_per_group(add_prev_year_input(train, "mixed"), add_prev_year_input(rows, "mixed"), inputs)


# --- Cards 6-8 (issues/011-013), each on top of card 3, the best model when they ran --------------------
# Cards 4 (weather) and 5 (Kiel Week) were rejected, and so was each of cards 6-8, so all three are compared
# with card 3 (experiments/LOG.md 2026-12-14).

CARD3_EXTRA = holiday_columns()
OTHER_SHORT_TERM_COLS = [c for c in short_term_columns() if c not in ("valentines_day", "mothers_day", "black_friday")]

# School vacations (package 3, Anne): encoding as in DECISIONS.md 2026-12-14 and 3_Model/anne-vacation.ipynb.
SCHOOL_VACATION_FILE = PREP / "anne-school-vacation-features.csv"
SCHOOL_VACATION_FLAGS = {2: "school_easter_spring", 3: "school_summer", 4: "school_autumn", 5: "school_christmas"}
SCHOOL_VACATION_COLS = list(SCHOOL_VACATION_FLAGS.values())


def add_school_vacation(rows):
    """Add four 0/1 school-vacation flags (all 0 = no vacation). Row count and index stay the same."""
    vacation = pd.read_csv(SCHOOL_VACATION_FILE, parse_dates=["Datum"])[["Datum", "vacation"]]
    codes = rows[["Datum"]].merge(vacation, on="Datum", how="left", validate="many_to_one")["vacation"]
    assert codes.notna().all(), "a date is outside the school-vacation calendar"
    flags = {col: codes.eq(code).astype(int).to_numpy() for code, col in SCHOOL_VACATION_FLAGS.items()}
    return rows.assign(**flags)


def lr_card6_gift_days(train, rows):
    """Card 6 model: card 3 plus valentines_day, mothers_day, black_friday."""
    return lr_prev_year(train, rows, "mixed", CARD3_EXTRA + GIFT_DAY_COLS)


def lr_card7_short_term(train, rows):
    """Card 7 model: card 3 plus the 14 other short-term event flags (home games, tournaments, cruise calls, ...)."""
    return lr_prev_year(train, rows, "mixed", CARD3_EXTRA + OTHER_SHORT_TERM_COLS)


def lr_card8_school(train, rows):
    """Card 8 model: card 3 plus the four school-vacation flags."""
    return lr_prev_year(add_school_vacation(train), add_school_vacation(rows), "mixed", CARD3_EXTRA + SCHOOL_VACATION_COLS)


# --- Card 9 (issues/014, Lennard): keep the first year, flag its missing previous year -------------------
# Missing-indicator method: in the first year (2013-07-01 .. 2014-06-29) there is no previous year, so the
# previous-year values are set to 0 and `no_prev_year` = 1. The model learns a separate level for these rows,
# and everything else (weekday, wave, trend, holidays) from all years. In validation and test the flag is 0.
# Built on card 3 as redefined on 2026-12-14 (card 2 with the day-of-year wave instead of months).

FIRST_SALES_DAY = pd.Timestamp("2013-07-01")


def calendar_columns(dates):
    """Calendar inputs for any dates, with the formulas of 0_DataPreparation/features/katharina-previous-year.ipynb
    (weekday and month one-hot, day-of-year sin/cos, trend in years since 2013-07-01). Index as `dates`."""
    dates = pd.Series(pd.to_datetime(dates))
    out = pd.DataFrame(index=dates.index)
    for i, d in enumerate(WEEKDAYS):
        out[f"wd_{d}"] = (dates.dt.dayofweek == i).astype(int)
    for m in range(1, 13):
        out[f"month_{m:02d}"] = (dates.dt.month == m).astype(int)
    day_of_year = dates.dt.dayofyear
    out["doy_sin"] = np.sin(2 * np.pi * day_of_year / 365.25)
    out["doy_cos"] = np.cos(2 * np.pi * day_of_year / 365.25)
    out["trend"] = (dates - FIRST_SALES_DAY).dt.days / 365.25
    return out


def add_first_year(rows):
    """Add `no_prev_year` (1 before 2014-06-30, else 0). For those rows fill the calendar columns
    (missing in calendar_features.csv) and set prev_year / prev_year_smooth to 0. Rows from 2014-06-30 stay unchanged."""
    out = rows.copy()
    first = out["Datum"] < TRAIN_START
    out["no_prev_year"] = first.astype(int)
    if first.any():
        cal = calendar_columns(out.loc[first, "Datum"])
        out.loc[first, cal.columns] = cal
        out.loc[first, PREV_YEAR_COLS] = 0.0
    return out


def split_first_year(table):
    """Like split(), but training starts on 2013-07-01 (first sales day). Validation rows are the same 1,841."""
    train = table[(table["Datum"] >= FIRST_SALES_DAY) & (table["Datum"] <= CUTOFF_VALID)]
    valid = table[(table["Datum"] >= VALID_START) & (table["Datum"] <= VALID_END)]
    return add_first_year(drop_excluded_days(train)), add_first_year(valid)


FIRST_YEAR_INPUTS = CARD2_CALENDAR + [PREV_YEAR_INPUT] + CARD3_EXTRA + ["no_prev_year"]  # card 3 (wave) + flag


def lr_first_year(train, rows):
    """Card 9 model: card 3 (card 2 with wave, `mixed`, + holiday flags) plus `no_prev_year`, trained from 2013-07-01."""
    return lr_per_group(add_prev_year_input(train, "mixed"), add_prev_year_input(rows, "mixed"), FIRST_YEAR_INPUTS)


def kaggle_training_rows_first_year(table=None):
    """All rows with known turnover 2013-07-01 .. 2018-07-31 (excluded days removed), with the first-year flag."""
    table = build_table() if table is None else table
    rows = table[(table["Datum"] >= FIRST_SALES_DAY) & (table["Datum"] <= CUTOFF_KAGGLE)]
    return add_first_year(drop_excluded_days(rows))


# --- Card 11: card 3 without the trend line (issues/021-no-trend.md) -----------------
# Turnover fell during the training years but not in the validation year; the straight `trend` line extends
# the decline. Without it the level comes from last year's turnover. Same training rows as card 3.

NO_TREND_INPUTS = [c for c in CARD2_CALENDAR if c != "trend"] + [PREV_YEAR_INPUT] + CARD3_EXTRA


def lr_no_trend(train, rows):
    """Card 11 model: card 3 (weekday, wave, previous year `mixed`, holiday flags) without `trend`."""
    return lr_per_group(add_prev_year_input(train, "mixed"), add_prev_year_input(rows, "mixed"), NO_TREND_INPUTS)


# --- Card 10 (issue 015): log target, on card 3 (10a) and on card 11 (10b) -----------------------------
# The model is fitted on log(Umsatz) and its forecasts are transformed back with exp, so it minimises relative
# instead of absolute errors. Last year's turnover enters on the log scale too (ratio to last year).

LOG_PREV_YEAR_INPUT = "log_prev_year_input"
LOG_TARGET_BASES = {"card3": CARD2_CALENDAR + [PREV_YEAR_INPUT] + CARD3_EXTRA, "card11": NO_TREND_INPUTS}


def add_log_prev_year(rows):
    """Add log(prev_year_input). Last year's turnover must be > 0 (MAPE data: turnover is always > 0)."""
    assert (rows[PREV_YEAR_INPUT] > 0).all(), "last year's turnover <= 0, log not defined"
    return rows.assign(**{LOG_PREV_YEAR_INPUT: np.log(rows[PREV_YEAR_INPUT])})


def log_target_inputs(base):
    """Inputs of the base model with last year's turnover replaced by its log."""
    return [LOG_PREV_YEAR_INPUT if c == PREV_YEAR_INPUT else c for c in LOG_TARGET_BASES[base]]


def lr_log_target(train, rows, base):
    """Card 10 model: one linear regression per group on log(Umsatz), forecasts back-transformed with exp."""
    train = add_log_prev_year(add_prev_year_input(train, "mixed"))
    rows = add_log_prev_year(add_prev_year_input(rows, "mixed"))
    inputs = log_target_inputs(base)
    pred = pd.Series(float("nan"), index=rows.index)
    for g in GROUPS:
        tr, ro = train[train["Warengruppe"] == g], rows[rows["Warengruppe"] == g]
        if len(ro):
            model = LinearRegression().fit(tr[inputs], np.log(tr["Umsatz"]))
            pred[ro.index] = np.exp(model.predict(ro[inputs]))
    return pred


# --- Katharina: the chain of cards 3-8 on a chosen base (3_Model/katharina-chain-on-card2.1.ipynb) -----

CHAIN_BASES = {
    "card2": CARD2_CALENDAR,                                 # card 2 since 2026-12-14: weekday, trend, wave
    "card2_1": CARD2_1_INPUTS["doy_not_month"],              # the same (card 2.1 B)
    "card2_months": BASELINE_INPUTS,                         # card 2 until 2026-12-14: weekday, month, trend
}


def chain_inputs(base, extra):
    """All inputs of a chain model: the base's calendar inputs, the previous-year input (`mixed`), then `extra`."""
    return CHAIN_BASES[base] + [PREV_YEAR_INPUT] + list(extra)


def lr_chain(train, rows, base, extra):
    """One linear regression per group on `chain_inputs(base, extra)`. School-vacation flags are added if needed."""
    if any(c in SCHOOL_VACATION_COLS for c in extra):
        train, rows = add_school_vacation(train), add_school_vacation(rows)
    inputs = chain_inputs(base, extra)
    return lr_per_group(add_prev_year_input(train, "mixed"), add_prev_year_input(rows, "mixed"), inputs)



# --- Kaggle submission -----------------------------------------------------------------------------

def kaggle_submission(method, path=SUBMISSION):
    """Retrain `method` (average, lr_per_group, lr_pooled or lr_weather) on all data up to 2018-07-31
    and write the submission."""
    fit = method if callable(method) else {"average": group_weekday_month_mean, "lr_per_group": lr_per_group, "lr_pooled": lr_pooled,
           "card2_mixed": lambda tr, ro: lr_prev_year(tr, ro, "mixed"), "card3_holidays": lr_holidays,
           "card4_weather": lr_card4_weather, "card5_kiwo": lr_kiwo,
           "card6_gift_days": lr_card6_gift_days, "card7_short_term": lr_card7_short_term,
           "card8_school": lr_card8_school,
           "lr_weather": lr_weather,
           "card2_1_add_doy": lambda tr, ro: lr_card2_1(tr, ro, "add_doy"),
           "card2_1_doy_not_month": lambda tr, ro: lr_card2_1(tr, ro, "doy_not_month")}[method]
    table = build_table()
    train = drop_excluded_days(table[(table["Datum"] >= TRAIN_START) & (table["Datum"] <= CUTOFF_KAGGLE)])
    test = test_table()
    sub = pd.DataFrame({"id": test["id"], "Umsatz": fit(train, test)})
    sub.to_csv(path, index=False)
    return sub
