"""Leave unreliable or one-off days out of the training data.

The days are listed in excluded_days.csv, one row per day:

    Datum        date (YYYY-MM-DD)
    Warengruppe  product group 1-6; empty = all product groups
    category     "unreliable" (the value is probably wrong) or
                 "special_case" (the value is right, but will not happen again)
    reason       why the day is left out, in plain words
    source       issue or decision where this was decided

Use it on TRAINING data only, never on validation or test data:

    from excluded_days import drop_excluded_days
    train = drop_excluded_days(train)
"""

from pathlib import Path

import pandas as pd

EXCLUDED_DAYS_FILE = Path(__file__).resolve().parent / "excluded_days.csv"


def load_excluded_days():
    """The list of excluded days; Warengruppe is <NA> where all groups are meant."""
    return pd.read_csv(EXCLUDED_DAYS_FILE, parse_dates=["Datum"], dtype={"Warengruppe": "Int64"})


def drop_excluded_days(train):
    """Return the training data without the excluded days (the input stays unchanged)."""
    dates = pd.to_datetime(train["Datum"])
    drop = pd.Series(False, index=train.index)
    for row in load_excluded_days().itertuples():
        hit = dates == row.Datum
        if not pd.isna(row.Warengruppe):
            hit &= train["Warengruppe"] == row.Warengruppe
        drop |= hit
    return train[~drop]
