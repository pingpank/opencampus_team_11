# Card 1: End-to-end baseline

**Labels:** experiment, ready-for-agent
**Status:** done 2026-12-07. Result: `experiments/LOG.md` (2026-12-07, card 1). Added at the user's request: a lag-free average baseline (group × weekday × month), used for `submission_baseline.csv`. Regression baseline and starting model for card 2: one model per product group (DECISIONS.md 2026-12-07).

## Hypothesis
A narrow but complete pipeline gives every later card a working base and a fixed reference MAPE: raw data → joins → all checkpoints green → baselines → validation MAPE → `submission.csv`. The linear regression should beat the previous-year rule, because it averages over several years instead of copying one day.

## Change
Build the pipeline once, end to end:
- **Code:** shared code in `2_BaselineModel/pipeline.py` (load, join, split, MAPE), so that every later card changes only one thing. The notebook is `2_BaselineModel/baseline.ipynb`, with a purpose cell and plain-language explanations.
- **Data:** sales file as the base, left joins on `Datum`. Remove the excluded days with `excluded_days.py` (`drop_excluded_days`: 2014-05-05 and 2016-05-01), from training only.
- **Rows:** start at 2014-06-30, as `calendar_features.csv` does (first year left out for now, issue 004), so that all later cards are scored on the same rows.
- **Split:** train 2013-07-01 – 2017-07-31 (in practice from 2014-06-30), validate 2017-08-01 – 2018-07-31, using turnover only up to 2017-07-31 as input.
- **Baseline 1, previous-year rule** (analysis plan, `DECISIONS.md` 2026-11-30): same group, same weekday, 52 weeks earlier. If that day is after the cut-off, use 104 weeks. If it has no value, go back one more week at a time.
- **Baseline 2, linear regression** on calendar features only (weekday, month, `trend`; one column per one-hot block dropped). **Two versions, as the team decided:**
  - (a) one regression per product group;
  - (b) one regression for all groups, with the product group as a one-hot feature.
- **Scoring:** MAPE per group and overall for the previous-year rule and both regressions, on the validation year and on the same rows.
- **Kaggle file:** retrain the chosen regression on all data up to 2018-07-31 and write `submission_baseline.csv`.
- **Log:** record all MAPEs in `experiments/LOG.md`. These are the reference values for the "reproducible baseline" check.

## Decision rule
No adopt/reject for the pipeline itself. For the regression, version (a) or (b) becomes **the linear-regression baseline** and the starting model for card 2: the one with the lower overall validation MAPE, unless it is more than 1 point worse in any group 1–5. In that case, report both and let the team choose. Done when all checks pass, the MAPEs are in `LOG.md`, and `submission_baseline.csv` passes `checks/test_submission.py`.

## Checks
- **Must stay green:** everything in `uv run pytest checks` (53 passed, 1 skipped on 2026-12-07).
- **New**, in `checks/test_pipeline.py` (checkpoints confirmed in `issues/001-analysis-plan-daily-forecast.md`):
  - **2 Merge:** 9,334 rows and a unique (date, group) key after every join (before the excluded days are removed); `kiwo` only 0/1 with 45 days; no missing weather.
  - **3 Features:**
    - leakage test: replacing all turnover after the cut-off with nonsense values changes no feature;
    - cut-off check for `prev_year` / `prev_year_smooth` (up to 2017-07-31 for rows up to 2018-07-31; up to 2018-07-31 for test rows);
    - no empty values except where documented (`prev_year_smooth`, one group-6 training row).
  - **4 Split:** latest training date < earliest validation date; nothing from 2018-08-01 onwards in training or validation.
  - **6 Metrics:**
    - model and baselines scored on the same rows;
    - 7 MAPE values (6 groups + overall) each;
    - validation year only;
    - baseline MAPEs reproduce the values recorded in `LOG.md`.
  - **5 Predictions:** covered by `checks/test_submission.py`, plus: forecasts > 0 and not far above the group's highest turnover; group 6 only in its season.

## Blocked by
None (can start immediately).
