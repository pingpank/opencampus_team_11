# Card 14: Final submission

**Labels:** experiment, ready-for-agent
**Status:** open

## Hypothesis
The best model from the earlier cards, retrained on all data up to 2018-07-31, gives our best Kaggle forecast for 2018-08-01 – 2019-07-30.

## Change
- **Retrain:** the best model (from cards 10–12) with its chosen settings, on all training data up to 2018-07-31. The previous-year features use turnover up to 2018-07-31 for the test rows.
- **Submission:** write `submission_final.csv`.
- **Write-up, for technical readers:** MAPE per group and overall on the validation year, for the model and both baselines, and whether the model tends to forecast too high or too low.
- **No choosing on the leaderboard:** the Kaggle leaderboard is not used to choose or tune anything (analysis plan).

## Decision rule
Recommend the model only if it beats **both** baselines (the previous-year rule and the linear regression from card 1) on the validation year, **overall and in every product group** (canvas block 4; group 6 only with a caveat). Otherwise report honestly which groups it does not beat, and submit the best model anyway.

## Checks
- **Must stay green:** all of `uv run pytest checks`.
- **Applies to `submission_final.csv`:**
  - `checks/test_submission.py` (one forecast per test id, none missing);
  - forecasts > 0 and not far above the highest turnover seen for the group;
  - group 6 only in its season.

## Blocked by
017 (card 13). Card 12 (gradient boosting, issue 016) was dropped on 2026-12-15.
