# Card 10: Log target

**Labels:** experiment, ready-for-agent
**Status:** open

## Hypothesis
MAPE measures relative errors, but a linear regression on turnover in € minimises absolute errors, so it pays most attention to big days. Training on `log(Umsatz)` makes the model care about percentages, which should lower MAPE, mainly on small days and in small groups.

## Change
Train the current best model on `log(Umsatz)` and transform the predictions back with `exp`. Everything else unchanged.

## Decision rule
Adopt if overall validation MAPE is **at least 0.5 points lower** than the current best and **no group 1–5 is worse by more than 1 point**. Group 6 cannot veto. Otherwise reject. Also report whether the model now forecasts too high or too low on average.

## Checks
- **Must stay green:** all of `uv run pytest checks`.
- **New:** predictions after back-transforming are > 0 and in € (not log scale): their median per group lies within the range of the training turnover.

## Blocked by
Cards 3–9 (issues 008–014) decided, so that the feature set is final.
