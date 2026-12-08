"""Holiday features (feature package 2, owner: Thore Pingpank).

Turns the holiday and special-day tags of the event calendar (`events.csv`, see `EVENTS.md`)
into 0/1 model features. Everything here follows from the fixed calendar, so it is known in
advance (CANVAS block 6). Kiel Week and home games are other packages and are not used here.

How to use it in a notebook (from the repository root or any project folder):

    import sys; sys.path.append("../0_DataPreparation")   # path to this folder
    from thore_holiday_features import add_holiday_features, drop_special_training_days

    train = drop_special_training_days(sales)   # removes 2016-05-01 (see DECISIONS.md)
    train = add_holiday_features(train)          # adds the 0/1 columns, row count unchanged

Feature columns (one row per calendar date 2012-01-01 - 2019-12-31):

- `hol_<name>`        the holiday / special day itself, only for days the bakery is OPEN.
                      Closed days have no sales rows, so a same-day flag would always be 0.
- `daybefore_<name>`  the calendar day before the holiday / special day. Before a closed
                      day this is also the last open day (people stock up).
- `dtnh_2`, `dtnh_3`  the next holiday or special day is 2 / 3 days away (run-up, e.g. 22 Dec).
- `bridge_day`        Friday after a Thursday holiday, Monday before a Tuesday holiday,
                      and 27-29 Dec ("zwischen den Jahren").
- `after_closed_day`  first open day after one or more closed holidays (e.g. 2 Jan, 27 Dec).

Holidays next to each other (Christmas, turn of the year, Easter, Whitsun) would produce
two flags that are 1 on exactly the same days every year (e.g. 31 Dec is always both
Silvester and the day before Neujahr). A linear regression cannot tell such columns apart
(perfect collinearity), so those `daybefore_*` flags are not created; see REMOVED_DAYBEFORE.
"""

from pathlib import Path

import pandas as pd

FOLDER = Path(__file__).resolve().parent
EVENTS_CSV = FOLDER / "events.csv"

FIRST_DATE, LAST_DATE = "2012-01-01", "2019-12-31"

# Days on which the bakery is closed (no sales rows). Maifeiertag counts as closed:
# it is closed in the period we predict (team decision, DECISIONS.md 2026-12-01).
CLOSED = ["neujahr", "karfreitag", "maifeiertag", "weihnachten_1", "weihnachten_2", "reformationstag"]

# Holidays and special days on which the bakery is open: these get a same-day flag.
OPEN = [
    "einheit", "himmelfahrt", "ostermontag", "pfingstmontag",                 # statutory holidays
    "heiligabend", "silvester", "ostersonntag", "pfingstsonntag",             # special days
]

# Statutory public holidays in Schleswig-Holstein (tags holiday_*); used for bridge days.
STATUTORY = [n for n in CLOSED + OPEN if n not in ("heiligabend", "silvester", "ostersonntag", "pfingstsonntag")]

# "Day before" flags that are NOT created, with the reason (also listed in EVENTS.md).
REMOVED_DAYBEFORE = {
    "neujahr": "31 Dec is always hol_silvester",
    "weihnachten_1": "24 Dec is always hol_heiligabend",
    "weihnachten_2": "25 Dec is closed, no training rows",
    "ostermontag": "Easter Sunday is always hol_ostersonntag",
    "pfingstmontag": "Whit Sunday is always hol_pfingstsonntag",
}

# Training days removed as one-off special cases (DECISIONS.md 2026-12-01):
# 2016-05-01 is the only Maifeiertag with sales; in the predicted period 1 May is closed.
SPECIAL_TRAINING_DAYS = ["2016-05-01"]


def load_events():
    """Read the event calendar (columns Datum, tag) with Datum as a date."""
    events = pd.read_csv(EVENTS_CSV)
    events["Datum"] = pd.to_datetime(events["Datum"], format="%Y-%m-%d")
    return events


def holiday_dates():
    """Dates per holiday / special day, keyed by the name without prefix (e.g. 'silvester')."""
    events = load_events()
    events = events[events["tag"].str.startswith(("holiday_", "special_"))]
    names = events["tag"].str.split("_", n=1).str[1]
    return {name: pd.DatetimeIndex(group["Datum"]) for name, group in events.groupby(names)}


def holiday_features():
    """One row per calendar date 2012-2019: column Datum (date) plus the 0/1 holiday features."""
    days = pd.date_range(FIRST_DATE, LAST_DATE, freq="D")
    feats = pd.DataFrame({"Datum": days})
    dates = holiday_dates()
    one_day = pd.Timedelta(days=1)

    # 1. Same-day flags for open holidays / special days.
    for name in OPEN:
        feats[f"hol_{name}"] = days.isin(dates[name])

    # 2. The calendar day before each holiday / special day (except the removed ones).
    for name in sorted(dates):
        if name not in REMOVED_DAYBEFORE:
            feats[f"daybefore_{name}"] = days.isin(dates[name] - one_day)

    # 3. Run-up: the next holiday or special day is exactly 2 or 3 days away
    #    (and none is nearer, so 23 Dec is a "day before", not "2 days to Christmas").
    all_dates = pd.DatetimeIndex(sorted(set().union(*dates.values())))
    next_pos = all_dates.searchsorted(days, side="right")       # first holiday strictly after the day
    next_holiday = pd.Series(all_dates.append(pd.DatetimeIndex([pd.NaT]))[next_pos], index=feats.index)
    days_to_next = (next_holiday - feats["Datum"]).dt.days
    feats["dtnh_2"] = days_to_next == 2
    feats["dtnh_3"] = days_to_next == 3

    # 4. Bridge days. Only statutory holidays count; days that are themselves a holiday
    #    or special day are not bridge days.
    statutory = pd.DatetimeIndex(sorted(set().union(*(dates[n] for n in STATUTORY))))
    special_or_holiday = days.isin(all_dates)
    friday_after_thursday = days.isin(statutory[statutory.dayofweek == 3] + one_day)
    monday_before_tuesday = days.isin(statutory[statutory.dayofweek == 1] - one_day)
    between_the_years = (days.month == 12) & days.day.isin([27, 28, 29])
    feats["bridge_day"] = (friday_after_thursday | monday_before_tuesday | between_the_years) & ~special_or_holiday

    # 5. First open day after one or more closed holidays (25+26 Dec -> 27 Dec).
    closed_dates = pd.DatetimeIndex(sorted(set().union(*(dates[n] for n in CLOSED))))
    closed = days.isin(closed_dates)
    feats["after_closed_day"] = ~closed & pd.Series(closed).shift(1, fill_value=False).to_numpy()

    flag_cols = feats.columns.drop("Datum")
    feats[flag_cols] = feats[flag_cols].astype(int)
    return feats


def feature_columns():
    """Names of all holiday feature columns."""
    return list(holiday_features().columns.drop("Datum"))


def add_holiday_features(df):
    """Left-join the holiday features onto df by Datum (string or date). Row count stays the same."""
    feats = holiday_features()
    key = pd.to_datetime(df["Datum"])
    out = df.assign(_key=key).merge(feats.rename(columns={"Datum": "_key"}), on="_key", how="left")
    out = out.drop(columns="_key")
    cols = feats.columns.drop("Datum")
    out[cols] = out[cols].fillna(0).astype(int)  # dates outside 2012-2019 get 0 (no holiday known)
    out.index = df.index
    assert len(out) == len(df)
    return out


def drop_special_training_days(df):
    """Remove one-off special days (SPECIAL_TRAINING_DAYS) from training data."""
    dates = pd.to_datetime(df["Datum"])
    return df[~dates.isin(pd.to_datetime(SPECIAL_TRAINING_DAYS))]
