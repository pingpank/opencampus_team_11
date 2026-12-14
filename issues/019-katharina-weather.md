# Card 2 + weather (Katharina)

**Labels:** experiment, ready-for-agent
**Status:** done 2026-12-14. Forecast: rejected by the rule (19.55 % overall vs. 19.50 % for card 2). Finding verdict: open. Result: `experiments/LOG.md` (2026-12-14, issue 019).
**Owner:** Katharina Helzel (week-6 homework: one change to the linear model per person, `DECISIONS.md` 2026-12-14)

## Hypothesis
Beyond weekday, month, trend and last year's level, weather changes turnover by a few percent. Rainy days (≥ 2 mm) sell less (cakes −5 %, mean of groups 1–5 −2 %), and warm days sell more croissants and rolls (`DECISIONS.md` 2026-12-03, `0_DataPreparation/features/katharina-weather.ipynb`). The gain will be small.

## Change
Add `rainy_day`, `temp_mean` and `cloud_cover` (`0_DataPreparation/weather_features.csv`) as inputs to the card-2 model (one linear regression per product group on weekday, month, trend and the previous-year input, variant `mixed`). Everything else as in card 2.
- No scaling: a plain linear regression gives exactly the same forecasts with or without scaling, so there is no scaler to fit.
- Notebook `3_Model/katharina-weather.ipynb`, Kaggle file `3_Model/submission_katharina_weather.csv` (model retrained on all rows up to 2018-07-31).

## Decision rule
Adopt if, on the validation year 2017-08-01 – 2018-07-31, overall MAPE is **at least 0.5 points lower** than the best linear card so far (card 2, 19.50 %) and **no group 1–5 is worse by more than 1 point**. Group 6 cannot veto. Otherwise reject. Also report the MAPE next to card 1 (20.48 %).

## Checks
- **Must stay green:** all of `uv run pytest checks` (incl. `test_no_missing_weather` and `test_dwd_weather.py`).
- **New:**
  - the model uses exactly the card-2 inputs plus the three weather columns;
  - it forecasts every validation row, and nonsense turnover in the validation year changes no forecast;
  - the recorded MAPE (`experiments/katharina_weather_mape.csv`) is reproduced on every run;
  - the Kaggle file exists, has a forecast > 0 for every test id, and seasonal bread only in its season.

## Blocked by
007 (card 2, done).
