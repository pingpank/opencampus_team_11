# Card 2.1: card 2 + day of year (Katharina)

**Labels:** experiment, ready-for-agent
**Status:** done 2026-12-14. Variant B (wave instead of months) passes the rule: 18.97 % vs. 19.50 % for card 2; A fails (19.42 %). Verdicts open. Result: `experiments/LOG.md` (2026-12-14, card 2.1).
**Owner:** Katharina Helzel

## Hypothesis
Card 2 uses only part of the calendar features of package 1 (`calendar_features.csv`, `DECISIONS.md` 2026-12-03): weekday, month and trend. The day of year as a smooth wave (`doy_sin`, `doy_cos`) has never been used. Month columns make the season jump on the 1st of each month; the wave changes gradually. It may describe the season better, either on top of the months or instead of them.

## Change
Two variants of card 2 (one linear regression per group, previous-year input `mixed`):
- **A `add_doy`:** card 2 + `doy_sin`, `doy_cos` (all calendar features).
- **B `doy_not_month`:** card 2 with `doy_sin`, `doy_cos` **instead of** the 11 month columns.

Everything else as in card 2. Notebook `3_Model/katharina-card2.1-calendar.ipynb`; Kaggle file `3_Model/submission_katharina_card2_1.csv` from the better variant (retrained on all rows up to 2018-07-31).

## Decision rule
Adopt a variant if, on the validation year 2017-08-01 – 2018-07-31, overall MAPE is **at least 0.5 points lower** than card 2 (19.50 %) and **no group 1–5 is worse by more than 1 point**. Group 6 cannot veto. If both pass, keep the one with the lower overall MAPE. Otherwise reject. Card 3 (18.64 %, the current best) is reported for reference.

## Checks
- **Must stay green:** all of `uv run pytest checks`.
- **New:**
  - each variant uses exactly the inputs named above (independent refit);
  - every validation row is forecast, and nonsense turnover in the validation year changes no forecast;
  - the recorded MAPE (`experiments/katharina_card2_1_mape.csv`) is reproduced on every run;
  - the Kaggle file is plausible (> 0, seasonal bread only in its season).

## Blocked by
007 (card 2, done).
