# Card 6: + gift days (package 4)

**Labels:** experiment, ready-for-agent
**Status:** done 2026-12-14, rejected on top of card 3 (first replaced by [019](019-lennard-gift-days.md) on card 2, also rejected); see `experiments/LOG.md` 2026-12-14

## Hypothesis
Confectionery (group 4) sells much more on gift days, in every training year: Valentine's Day +82 %, Mother's Day +41 %, Black Friday +29 % (`1_DatasetCharacteristics/exploratory_analyses/Lennard-short_term_events.ipynb`). These are the only short-term events with a trustworthy effect.

## Change
Add the 0/1 flags `valentines_day`, `mothers_day` and `black_friday` from `0_DataPreparation/short_term_events.py` (`add_short_term_features`, only these three columns). Everything else as in the current best.

## Decision rule
Adopt if overall validation MAPE is **at least 0.5 points lower** than the current best and **no group 1–5 is worse by more than 1 point**. Group 6 cannot veto. Otherwise reject. (The team kept the common rule, 2026-12-07.) Also report group-4 MAPE on the three gift days of the validation year, before and after.

## Checks
- **Must stay green:** all of `uv run pytest checks` (incl. `test_short_term_events.py`).
- **New:** each flag is 1 on exactly one day per year.

## Blocked by
010 (card 5).
