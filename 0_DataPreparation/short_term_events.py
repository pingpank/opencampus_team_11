"""Short-term event features (feature package 4, owner: Lennard Goronzy).

Turns the short-term event tags of the event calendar (`events.csv`, see `EVENTS.md`) into
0/1 model features. All dates are fixed long before the day (fixtures, festival programme,
tournament schedules), so they are known in advance (CANVAS block 6, DECISIONS.md 2026-11-30).
Holidays, Kiel Week and school holidays are other packages and are not used here.

How to use it in a notebook (from any project folder):

    import sys; sys.path.append("../0_DataPreparation")   # path to this folder
    from short_term_events import add_short_term_features

    train = add_short_term_features(train)   # adds the 0/1 columns, row count unchanged

Feature columns (one row per calendar date 2012-01-01 - 2019-12-31), named like their tag:

- `match_holstein`          home game of Holstein Kiel (football) in Kiel
- `match_thw`               home game of THW Kiel (handball) in Kiel
- `bootshafensommer`        festival day of the Kieler Bootshafensommer (Fri/Sat in Jul/Aug)
- `football_tournament`     any day of a men's football World Cup / Euro (2014, 2016, 2018)
- `football_germany_group`  Germany plays a group-stage game that day
- `handball_tournament`     any day of a men's handball World / European Championship (January)
- `handball_germany_group`  Germany plays a preliminary-round game that day
- `cruise_call`             at least one cruise ship calls at Kiel (scheduled list, see features/cruise_calls.ipynb)
- `cruise_call_multi`       two or more cruise ships call at Kiel that day
- `kiellauf`                race day (Sunday) of the Kiel.Lauf city run, 2nd Sunday of September
- `kieler_umschlag`         Kieler Umschlag city-centre festival, Thu-Sun ending on the 1st Sunday of March
- `mothers_day`             Mother's Day, 2nd Sunday of May
- `valentines_day`          Valentine's Day, 14 February
- `election_sunday`         federal, European, state (SH) or local (SH, Kiel mayor) election day
- `dst_start`               summer time starts (last Sunday of March, one hour less)
- `dst_end`                 summer time ends (last Sunday of October, one hour more)
- `black_friday`            Black Friday, the Friday after the 4th Thursday of November

Germany's later games (main round, knockout) are not included: whether Germany plays them
depends on results, so they are not known a year ahead. Cruise calls come from published call
lists; the list for 2019 (test period) dates from July 2018, i.e. before the test year.
"""

from pathlib import Path

import pandas as pd

FOLDER = Path(__file__).resolve().parent
EVENTS_CSV = FOLDER / "events.csv"

FIRST_DATE, LAST_DATE = "2012-01-01", "2019-12-31"

TAGS = [
    "match_holstein",
    "match_thw",
    "bootshafensommer",
    "football_tournament",
    "football_germany_group",
    "handball_tournament",
    "handball_germany_group",
    "cruise_call",
    "cruise_call_multi",
    "kiellauf",
    "kieler_umschlag",
    "mothers_day",
    "valentines_day",
    "election_sunday",
    "dst_start",
    "dst_end",
    "black_friday",
]


def load_events():
    """Read the event calendar (columns Datum, tag) with Datum as a date."""
    events = pd.read_csv(EVENTS_CSV)
    events["Datum"] = pd.to_datetime(events["Datum"], format="%Y-%m-%d")
    return events


def short_term_features():
    """One row per calendar date 2012-2019: column Datum (date) plus one 0/1 column per tag."""
    days = pd.date_range(FIRST_DATE, LAST_DATE, freq="D")
    feats = pd.DataFrame({"Datum": days})
    events = load_events()
    for tag in TAGS:
        dates = events.loc[events["tag"] == tag, "Datum"]
        assert len(dates) > 0, f"tag {tag} not found in events.csv"
        feats[tag] = days.isin(dates).astype(int)
    return feats


def feature_columns():
    """Names of all short-term event feature columns."""
    return list(TAGS)


def add_short_term_features(df):
    """Left-join the short-term event features onto df by Datum (string or date). Row count stays the same."""
    feats = short_term_features()
    key = pd.to_datetime(df["Datum"])
    out = df.assign(_key=key).merge(feats.rename(columns={"Datum": "_key"}), on="_key", how="left")
    out = out.drop(columns="_key")
    out[TAGS] = out[TAGS].fillna(0).astype(int)  # dates outside 2012-2019 get 0 (no event known)
    out.index = df.index
    assert len(out) == len(df)
    return out
