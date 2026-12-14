# Card 9: First year without a previous year (issue 004)

**Labels:** experiment, ready-for-agent
**Status:** done 2026-12-14. Rejected: C 20.41 % vs A 18.62 % (card 3 as redefined 2026-12-14); first year stays out. Result: `experiments/LOG.md` (2026-12-14, card 9).

## Hypothesis
Leaving out the first year (2013-07-01 – 2014-06-29) throws away about a quarter of the training data in validation, and one of five seasons of seasonal bread. Keeping it with a filled previous-year value may help, especially group 6.

## Change
Compare on the current best model, **card 3** (card 2 `mixed` + holiday flags; since 2026-12-14 card 2 uses the day-of-year wave instead of months: 18.62 %):
- **A:** leave the first year out (current = card 3 itself).
- **C (linear form):** keep the first year (2013-07-01 – 2014-06-29) in training. Its missing previous-year value is set to 0 and a 0/1 column `no_prev_year` (1 only in the first year) is added. This is the missing-indicator method: the flag lets the model learn its own level for these rows, while weekday, month, trend, holidays are learned from all years. The calendar columns of the first year (missing in `calendar_features.csv`) are computed with the same formulas as `0_DataPreparation/features/katharina-previous-year.ipynb`; `calendar_features.csv` itself is not changed.

**Variant choice (Lennard Goronzy, 2026-12-14, before any result):** only A vs C. B (fill with a typical value) and D (two models) are not run: B risks putting a row's own turnover into its feature, D is more work for the same question. In the validation year and the Kaggle test year `no_prev_year` is always 0.

Owner: Lennard Goronzy. Notebook `3_Model/card9_first_year.ipynb`, code `lr_first_year` in `2_BaselineModel/pipeline.py`, Kaggle file `3_Model/submission_card9_first_year.csv`, values `experiments/card9_mape.csv`.

## Decision rule
Adopt C if overall validation MAPE is **at least 0.1 points lower** (team rule since 2026-12-14; 0.5 when this card was written) than A and **no group 1–5 is worse by more than 1 point**. Group 6 cannot veto, but its change is reported. Otherwise keep A, the simplest option. Record the choice in `DECISIONS.md` and close issue 004.

## Checks
- **Must stay green:** all of `uv run pytest checks`, especially the leakage test (the filled values may only use turnover up to the cut-off).
- **New** (in `checks/test_pipeline.py`, red before the code exists):
  - the first-year calendar columns equal `calendar_features.csv` wherever both exist (same formulas);
  - `no_prev_year` is 1 exactly on training rows before 2014-06-30 and 0 everywhere else (validation, test); no empty input in the rows used;
  - training rows = all sales rows 2013-07-01 – 2017-07-31 minus `excluded_days.csv`, counted from the raw file;
  - forecasts cover the same 1,841 validation rows and ignore validation-year turnover (leakage);
  - recorded MAPE reproduces; Kaggle file plausible.

## Blocked by
007 (card 2). It can run any time after card 2; it is compared against the current best at that moment.
