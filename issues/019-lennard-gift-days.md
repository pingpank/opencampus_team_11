# Card 019 (Lennard Goronzy): card 2 + gift days

**Labels:** experiment, ready-for-agent
**Status:** done 2026-12-14. Rejected: 19.48 % overall (card 2: 19.50 %). Result: `experiments/LOG.md` (2026-12-14, card 019).
**Owner:** Lennard Goronzy (week 6, "one card each"; DECISIONS.md 2026-12-14). Replaces the chained card 6 (issue 011): it builds on card 2, not on card 5.

## Hypothesis
Confectionery (group 4) sells much more on gift days, in every training year: Valentine's Day +82 %, Mother's Day +41 %, Black Friday +29 % (`1_DatasetCharacteristics/exploratory_analyses/Lennard-short_term_events.ipynb`). These are the only short-term events with an effect we trust. A 0/1 flag per gift day should let the model raise the forecast on these days.

**Expected gain is small:** 16 of the 1,841 validation rows fall on a gift day (3 of them confectionery). Even a perfect forecast on these rows moves the overall MAPE by well under 0.5 points.

## Change
Card 2's model (`lr_prev_year`, variant `mixed`: one linear regression per product group on weekday, month, trend and last year's turnover) **plus** the three 0/1 inputs `valentines_day`, `mothers_day`, `black_friday` from `0_DataPreparation/short_term_events.py`, for all six groups. Nothing else changes: same rows, same split.
- Code: `lr_gift_days` in `2_BaselineModel/pipeline.py`.
- Notebook: `3_Model/lennard-gift-days.ipynb`.
- Kaggle file: `3_Model/submission_lennard-gift-days.csv` (trained on all data up to 2018-07-31).
- Values: `experiments/lennard-gift-days_mape.csv`.

## Decision rule
Taken unchanged from issue 011 (team rule, 2026-12-07, fixed before any result), measured against the **best linear card so far, card 2 (19.50 %)**:
adopt if the overall validation MAPE is **at least 0.5 points lower** than card 2 and **no group 1–5 is worse by more than 1 point**. Group 6 cannot veto. Otherwise reject.

Also report: card 1 (20.48 %) next to it; group-4 MAPE on the three gift days of the validation year (2017-11-24, 2018-02-14, 2018-05-13), before and after; a bootstrap interval over weeks as in card 2.

**Honest note:** a quick test run on 2026-12-13 (scratchpad, not in the repository) already gave 19.50 → 19.48 %. The rule above was not changed after that.

## Checks
- **Must stay green:** all of `uv run pytest checks` (incl. `test_short_term_events.py`).
- **New** (in `checks/test_pipeline.py`, red before the code exists):
  - each gift-day flag is 1 on exactly one day per year, 2013–2019 (the calendar has no 2012 entries; there are no sales in 2012);
  - the model uses exactly card 2's inputs plus the three flags;
  - the forecasts cover every validation row and do not change when the validation-year turnover is replaced by nonsense (leakage);
  - the recorded MAPE values are reproduced.

## Blocked by
007 (card 2, done).
