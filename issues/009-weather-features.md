# Card 4: + weather features (package 5)

**Labels:** experiment, ready-for-agent
**Status:** done, rejected against card 3 (pending team review), see `experiments/LOG.md` 2026-12-14

## Hypothesis
Beyond month and weekday, weather changes turnover by a few percent. Rainy days (≥ 2 mm) sell less (cakes −5 %), and warm days sell more croissants and rolls (`DECISIONS.md` 2026-12-03). The gain will be small.

## Change
Add `rainy_day`, `temp_mean` and `cloud_cover` from `0_DataPreparation/weather_features.csv`. Any scaling is fitted on training rows only. Everything else as in the current best.

## Decision rule
Adopt if overall validation MAPE is **at least 0.5 points lower** than the current best and **no group 1–5 is worse by more than 1 point**. Group 6 cannot veto. Otherwise reject. (The team kept the common rule for all cards, 2026-12-07.)

## Checks
- **Must stay green:** all of `uv run pytest checks` (incl. `test_dwd_weather.py`).
- **New:** no empty weather values on any training, validation or Kaggle test row; the scaler is fitted on training rows only (checked by refitting on training rows and comparing the parameters).

## Blocked by
008 (card 3).
