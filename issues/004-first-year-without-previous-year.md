# First year has no previous year (package 1)

**Labels:** analysis-plan
**Status:** done 2026-12-14. Decided: A (first year left out), after card 9 tested C (+1.79 points worse). B and D not tested. `DECISIONS.md` 2026-12-14.

## What the problem is

The previous-year feature takes the turnover of the same product group on the same weekday **52 weeks (364 days) earlier**. Sales start on 2013-07-01, so for every day **before 2014-06-30** that earlier day does not exist, and the feature has no value.

- Affected: 356 of 1,819 training days (2013-07-01 – 2014-06-29), about one fifth of the training data.
- In the validation split (training up to 2017-07-31) it is one of four training years, about a quarter.
- Seasonal bread (group 6) loses one of its five seasons (2013/14).
- The Kaggle test year is **not** affected: 52 weeks before 2018-08-01 – 2019-07-30 is always inside the sales data.

## What we do for now

The first year is left out: `calendar_features.csv` starts on 2014-06-30 (`DECISIONS.md` 2026-12-03, `0_DataPreparation/features/katharina-previous-year.ipynb`). This is provisional.

## Options

- [x] **A: leave the first year out** (current). Simple and clean, but the model learns from less data, and from one season fewer of seasonal bread.
- [ ] **B: fill the gap with a typical value** from the following training years, e.g. the mean of the same group, month and weekday. Keeps all rows, but the filled value is an average, not a real "last year", and it uses later years for earlier rows. In validation it may only use data up to 2017-07-31.
- [ ] **C: leave the value empty and add a flag** `prev_year_missing` = 1. Works for models that handle empty values (e.g. tree models); a linear regression needs a filled value anyway.
- [ ] **D: two models**: one with the previous-year feature (trained from 2014-06-30), one with calendar features only (trained on all years); compare them on the validation year.

## How to decide

Compare the validation MAPE (2017-08-01 – 2018-07-31) for the options once the first model exists. If the difference is small, A is the simplest.

## Done when

- The choice is recorded in `DECISIONS.md`.
- The feature notebook and `calendar_features.csv` follow it.
- A check in `checks/` confirms the chosen handling (e.g. no empty previous-year value, or the flag matches the empty values).
