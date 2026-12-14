# Card 3: + holiday features (package 2)

**Labels:** experiment, ready-for-agent
**Status:** done, adopted (`DECISIONS.md` 2026-12-14), see `experiments/LOG.md` 2026-12-14

## Hypothesis
Holidays, the days before them and bridge days cause large peaks and dips that come back every year (`thore-holidays.ipynb`). The New Year's Eve peak in cakes is the largest single value. A model without these flags must miss them.

## Change
Add the holiday features from `0_DataPreparation/thore_holiday_features.py` (`add_holiday_features`): `hol_*`, `daybefore_*`, `dtnh_2`, `dtnh_3`, `bridge_day` and `after_closed_day`. Everything else as in the current best.

## Decision rule
Adopt if overall validation MAPE is **at least 0.5 points lower** than the current best and **no group 1–5 is worse by more than 1 point**. Group 6 cannot veto. Also report the MAPE on holiday-related days alone (any of the flags = 1), before and after. Otherwise reject.

## Checks
- **Must stay green:** all of `uv run pytest checks` (incl. `test_holiday_features.py`).
- **New:** row count and key unchanged after adding the features; no empty feature values.

## Blocked by
007 (card 2).
