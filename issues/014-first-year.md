# Card 9: First year without a previous year (issue 004)

**Labels:** experiment, ready-for-agent
**Status:** open

## Hypothesis
Leaving out the first year (2013-07-01 – 2014-06-29) throws away about a quarter of the training data in validation, and one of five seasons of seasonal bread. Keeping it with a filled previous-year value may help, especially group 6.

## Change
Compare the options of issue 004 on the current best model:
- **A:** leave the first year out (current).
- **B:** fill the previous-year value with a typical value (mean of the same group, month and weekday from training data up to 2017-07-31 only).
- **D:** two models (with the previous-year feature from 2014-06-30; calendar only on all years), each used where it applies.

## Decision rule
Adopt B or D if overall validation MAPE is **at least 0.5 points lower** than A and **no group 1–5 is worse by more than 1 point**. Group 6 cannot veto, but its change is reported. Otherwise keep A, the simplest option. Record the choice in `DECISIONS.md` and close issue 004.

## Checks
- **Must stay green:** all of `uv run pytest checks`, especially the leakage test (the filled values may only use turnover up to the cut-off).
- **New:** the check from issue 004: no empty previous-year value in the rows used (B), or exactly the documented rows (A/D).

## Blocked by
007 (card 2). It can run any time after card 2; it is compared against the current best at that moment.
