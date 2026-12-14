# Card 2: + previous-year feature

**Labels:** experiment, ready-for-agent
**Status:** done 2026-12-08. Adopted: variant 3 (19.50 % overall). Result: `experiments/LOG.md` (2026-12-08, card 2).

## Hypothesis
Last year's level of the same group is the strongest single signal for a forecast one year ahead. Used directly as a forecast, the smoothed value `prev_year_smooth` had a clearly lower MAPE than the single day `prev_year` for groups 1–5 (bread 25.0 → 19.7 %), but a higher one for seasonal bread (48.4 → 58.4 %) (`DECISIONS.md` 2026-12-03, issue 005).

## Change
Add a previous-year feature (`0_DataPreparation/previous_year_features.csv`) to the best regression from card 1 (issue 006): the linear regression with one model per product group (20.48 % overall, DECISIONS.md 2026-12-07). Compare three variants:
1. `prev_year_smooth` for all groups;
2. `prev_year` for all groups;
3. `prev_year` for group 6 and `prev_year_smooth` for groups 1–5 (issue 005, option B).

Notebook in `3_Model/`. All other settings as in card 1.

## Decision rule
Adopt if, on the validation year, overall MAPE is **at least 0.5 points lower** than the current best (card 1) and **no group 1–5 is worse by more than 1 point**. Group 6 is reported but cannot veto. Among the variants that pass, keep the one with the lowest overall MAPE. Record the choice in `DECISIONS.md`; this also settles issue 005. Otherwise reject.

## Checks
- **Must stay green:** all of `uv run pytest checks`, especially the cut-off check and the leakage test from card 1.
- **New:** the "missing values" check accepts empty previous-year values only where documented.

## Blocked by
006 (card 1).
