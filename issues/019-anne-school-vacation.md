# Anne's parallel week 6 card 3: card 2 + school-vacation features

**Labels:** experiment  
**Status:** done; rejected by the predeclared rule (see `experiments/LOG.md`). The adopted holiday model remains the team's current best.  
**Owner:** Anne Eilrich  
**Starting point:** card 2, using the adopted `mixed` previous-year input  
**Feature source:** `0_DataPreparation/anne-school-vacation-features.csv`

## Hypothesis

School vacation dates shift bakery demand. Because summer, autumn, Christmas and Easter / spring breaks occur in different seasons and have different durations, separate indicators may explain sales better than the existing weekday, month, trend and previous-year inputs.

## Change

Add four 0/1 indicators to card 2's per-product-group linear regressions:

- `school_easter_spring`
- `school_summer`
- `school_autumn`
- `school_christmas`

Dates outside a school vacation are the reference (all four indicators are 0). Do not change the training/validation split, target, card 2 `mixed` input, or estimator. Feature dates and codes come from Anne's prepared vacation feature CSV.

## Decision rule

For this parallel week 6 card, compare against card 2 (`mixed`, 19.50% overall validation MAPE), the agreed reference when these cards were set up. Adopt if overall validation MAPE falls by at least 0.5 points and no group 1–5 gets worse by more than 1 point. Group 6 is reported, but it cannot veto adoption. If adopted, report it as the new best linear card. If rejected, card 2 remains the reference for this parallel comparison; the team's adopted holiday model remains the current best.

## Outputs

- Notebook: `3_Model/anne-vacation.ipynb`
- Kaggle candidate: `3_Model/submission_anne_vacation.csv`
- Results and both verdicts: `experiments/LOG.md`

## Checks

- The join preserves the sales rows and keys.
- No vacation feature values are missing after encoding; dates outside vacations map to the all-zero reference.
- Validation and Kaggle rows receive dates from the provided calendar feature file.
- The validation model uses training turnover only through 2017-07-31, and the Kaggle model only through 2018-07-31.
- The submission has the sample's IDs in the same order and one finite prediction per ID.
