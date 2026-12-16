# Card 12: Gradient boosting

**Labels:** experiment
**Status:** dropped 2026-12-15 by Team 11, not run (`DECISIONS.md` 2026-12-15).

## Hypothesis
A tree model learns interactions that a linear model misses, e.g. weekday × season, holiday × group, or temperature that matters only in summer. It should beat the linear model with the same features.

## Change
Replace the linear regression with `HistGradientBoostingRegressor` (scikit-learn), using the same features and target as the current best. One model for all groups, with the group as a feature.
- **Tuning, fixed in advance:** a grid of `learning_rate` {0.03, 0.1}, `max_depth` {3, 6, None} and `max_iter` {200, 500}, i.e. 12 settings.
- **Selection:** by overall validation MAPE.
- **Logging:** every setting is recorded, not only the best.

## Decision rule
Adopt if overall validation MAPE is **at least 0.5 points lower** than the current best and **no group 1–5 is worse by more than 1 point**. Group 6 cannot veto. Otherwise reject.

## Checks
- **Must stay green:** all of `uv run pytest checks`.
- **New:** a fixed `random_state` gives the same MAPE on a second run.

## Blocked by
015 (card 10).
