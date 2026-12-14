# Previous-year value is a weak forecast for seasonal bread (group 6)

**Labels:** analysis-plan
**Status:** decided 2026-12-08: option B (`DECISIONS.md`, card 2). Still open: the next submission has to follow it.

## What the problem is

The smoothed previous-year feature (`prev_year_smooth`) helps groups 1–5 but makes seasonal bread **worse** than the single previous-year day (`prev_year`). MAPE on the validation year (2017-08-01 – 2018-07-31, value used directly as the forecast, 56 rows of group 6):

| Previous-year value | All days | Normal days (no events) |
|---|---|---|
| Single day (`prev_year`) | 48.4 % | 47.8 % |
| Smoothed (`prev_year_smooth`) | 58.4 % | 58.3 % |

Source: `0_DataPreparation/features/katharina-previous-year.ipynb`. Even the better value is off by almost half.

- **Likely reason** (from the notebook): the season starts and ends on different days each year and turnover changes steeply within weeks, so a ±2-week window mixes in days from another stage of the season.
- **Affected in the Kaggle test:** 56 of 1,830 rows (2018-11-01 – 2018-12-28), about 3 %. `submission_prev_year_smooth.csv` uses the smoothed value for them.
- **Caution:** there are only five seasons and one validation season, so the difference is uncertain.

## Options

- [ ] **A: keep `prev_year_smooth` for all groups.** Simplest; accepts the weaker value for group 6.
- [x] **B: use `prev_year` for group 6** and `prev_year_smooth` for groups 1–5.
- [ ] **C: align by stage of the season** instead of by calendar date, e.g. compare days by their distance from the season start. The manager knows in advance when seasonal bread is on sale (`CANVAS.md`).

## How to decide

Compare the validation MAPE of group 6 and overall for the options, using turnover only up to 2017-07-31 as input. Fits card 2 in `experiments/CARDS-DRAFT.md` (`prev_year_smooth` vs. `prev_year`).

## Done when

- The choice is recorded in `DECISIONS.md`.
- The features and the next submission follow it.
