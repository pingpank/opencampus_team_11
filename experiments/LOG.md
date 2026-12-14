# Experiment log

One entry per run that counts. Never delete entries; mark superseded ones.

## 2026-12-07: Card 1 (issue 006) End-to-end baseline
**Change vs. previous best:** first run. Pipeline built (`2_BaselineModel/pipeline.py`, notebook `2_BaselineModel/baseline.ipynb`) with checks for checkpoints 2–6 (`checks/test_pipeline.py`).
**Data / features:** course sales file; `calendar_features.csv`, `previous_year_features.csv`, `weather_features.csv`, `events.csv` as of commit 8fd14bf. Training rows 2014-06-30 – 2017-07-31 without `excluded_days.csv` (5,663 rows); validation 2017-08-01 – 2018-07-31 (1,841 rows), turnover only up to 2017-07-31.
**Config / seed(s):** no randomness. Four lag-free forecasts:
- `average`: mean turnover per group × weekday × month (fallback group × weekday, then group). Added at the user's request, 2026-12-07.
- `prev_year_rule`: same weekday 52 weeks back, or 104 weeks if after the cut-off, then one week further back until a value exists.
- `lr_per_group`: linear regression on weekday + month + trend, one model per group.
- `lr_pooled`: the same inputs, one model for all groups, group as one-hot.

**Validation result:** MAPE overall: average 21.49 %, previous-year rule 22.71 %, LR per group 20.48 %, LR pooled 31.06 %.
**By segment:**

| Group | average | prev_year_rule | lr_per_group | lr_pooled |
|---|---|---|---|---|
| 1 Bread | 20.10 | 25.25 | 20.14 | 43.40 |
| 2 Rolls | 17.34 | 14.02 | 13.35 | 23.63 |
| 3 Croissants | 21.06 | 20.81 | 22.19 | 20.42 |
| 4 Confectionery | 25.09 | 31.25 | 24.12 | 49.65 |
| 5 Cakes | 18.89 | 17.68 | 16.16 | 14.98 |
| 6 Seasonal bread | 53.33 | 51.68 | 61.61 | 51.53 |
| Overall | 21.49 | 22.71 | 20.48 | 31.06 |

Bias (mean of (forecast − actual)/actual): the average forecasts too high overall (+7.7 %; rolls +11.4 %, cakes +10.8 %, seasonal bread +34.3 %), because it has no trend. LR per group forecasts too low (−3.6 %).
Exact values for the reproducible-baseline check: `experiments/baseline_mape.csv`.
**Checks:** all passing (70 passed). New: `checks/test_pipeline.py` (16 checks). It went red first, as intended:
- import error before `pipeline.py` existed;
- recorded MAPE and submission missing before the notebook ran;
- the average-baseline check before the function existed.

One fix to the check itself: the leakage test first replaced turnover after 2017-07-31 for the Kaggle test rows too, although their cut-off is 2018-07-31. Each row is now tested against its own cut-off.
**Verdict:** **accepted** by Katharina Helzel, 2026-12-08, after review (`/review-results`: no blocking findings; note that one validation year cannot separate 1–2 point differences from chance). Pipeline done; baselines recorded. Kaggle file `2_BaselineModel/submission_baseline.csv` uses the `average` forecast (user's choice). **Regression baseline (decided 2026-12-07, `DECISIONS.md`):** `lr_per_group` is *the* regression baseline and the starting model for card 2. It wins overall by 10.6 points over pooled, but is more than 1 point worse for croissants (+1.8) and cakes (+1.2), so under the card's rule the team decided. Bars for the final model (canvas block 4): `prev_year_rule` and `lr_per_group`; `average` is for reference only.
**Commit:** see git log, "Card 1 (issue 006)".

## 2026-12-08: Card 2 (issue 007) + previous-year feature
**Change vs. previous best:** one extra input, last year's turnover of the same group, added to `lr_per_group` (card 1). Three variants: `smooth` = `prev_year_smooth` for all groups; `single` = `prev_year` for all groups; `mixed` = `prev_year` for group 6, `prev_year_smooth` for groups 1–5.
**Data / features:** as card 1, plus `previous_year_features.csv`. Same rows (5,663 training, 1,841 validation). The one empty `prev_year_smooth` value (2015-01-06, group 6) is filled with `prev_year` of the same row.
**Config / seed(s):** linear regression, no randomness (seed 0 for the bootstrap interval only). Notebook `3_Model/card2_previous_year.ipynb`; code `lr_prev_year` in `2_BaselineModel/pipeline.py`.
**Validation result:** MAPE overall: mixed **19.50 %**, smooth 19.65 %, single 19.73 % (card 1: 20.48 %).
**By segment:**

| Group | card 1 | smooth | single | mixed |
|---|---|---|---|---|
| 1 Bread | 20.14 | 19.92 | 20.08 | 19.92 |
| 2 Rolls | 13.35 | 12.89 | 13.02 | 12.89 |
| 3 Croissants | 22.19 | 20.04 | 20.69 | 20.04 |
| 4 Confectionery | 24.12 | 23.39 | 23.77 | 23.39 |
| 5 Cakes | 16.16 | 16.07 | 15.98 | 16.07 |
| 6 Seasonal bread | 61.61 | 57.38 | 52.43 | 52.43 |
| Overall | 20.48 | 19.65 | 19.73 | 19.50 |

Uncertainty (weeks of the validation year resampled): mixed vs. card 1 −0.99 points, 95 % interval −1.52 to −0.50; groups 1–5 alone −0.73. Mixed vs. smooth: −0.56 to +0.14, so the group-6 choice (56 days, one season) could be chance.
Exact values: `experiments/card2_mape.csv`.
**Checks:** all passing (74 passed). 4 new in `checks/test_pipeline.py`, all red before the code existed.
**Verdict:** adopted, `mixed`. All three variants pass the rule (≥ 0.5 points better overall, no group 1–5 worse by more than 1 point); `mixed` has the lowest overall MAPE. It is the starting model for card 3 and settles issue 005 (option B).
**Commit:** see git log, "Card 2 (issue 007)".

## 2026-12-14: Issue 019 (Katharina, week-6 homework) card 2 + weather
**Change vs. previous best:** `rainy_day`, `temp_mean`, `cloud_cover` (`weather_features.csv`) added to card 2 (`lr_prev_year`, variant `mixed`). No scaling (does not change a plain linear regression).
**Data / features:** as card 2, plus `weather_features.csv`. Same rows (5,663 training, 1,841 validation).
**Config / seed(s):** linear regression per group, no randomness (seed 0 for the bootstrap only). Notebook `3_Model/katharina-weather.ipynb`; code `lr_weather` in `2_BaselineModel/pipeline.py`.
**Validation result:** MAPE overall **19.55 %** (card 2: 19.50 %, card 1: 20.48 %; average baseline 21.49 %).
**By segment:**

| Group | card 1 | card 2 | + weather | vs card 2 |
|---|---|---|---|---|
| 1 Bread | 20.14 | 19.92 | 19.94 | +0.02 |
| 2 Rolls | 13.35 | 12.89 | 12.81 | −0.09 |
| 3 Croissants | 22.19 | 20.04 | 20.01 | −0.03 |
| 4 Confectionery | 24.12 | 23.39 | 23.57 | +0.18 |
| 5 Cakes | 16.16 | 16.07 | 16.22 | +0.15 |
| 6 Seasonal bread | 61.61 | 52.43 | 52.57 | +0.14 |
| Overall | 20.48 | 19.50 | 19.55 | +0.05 |

Uncertainty (weeks resampled): weather vs. card 2 −0.15 to +0.24 points (95 %), contains 0. Learned effects: a rainy day lowers cakes by 5.0 %, bread by 4.1 %, croissants by 2.3 %; temperature and cloud cover under 1 % per unit for groups 1–5. Exact values: `experiments/katharina_weather_mape.csv`.
**Checks:** all passing (79 passed). 4 new in `checks/test_pipeline.py`, all red before the code existed.
**Verdict:** Forecast: **rejected** by the card's rule (+0.05 points overall, needed −0.5 or better); card 2 stays the best linear card. Finding: **open**, Katharina's decision (review found nothing blocking; recommendation: accept). Kaggle file `3_Model/submission_katharina_weather.csv`.
**Commit:** see git log, "Issue 019".

<!--
## YYYY-MM-DD: <card id> <short title>
**Change vs. previous best:** <one line>
**Data / features:** <version or commit>
**Config / seed(s):** <...>
**Validation result:** <metric overall> (baseline: <metric>)
**By segment:** <metric per relevant group>
**Checks:** all passing / <which failed>
**Verdict:** adopted / rejected / inconclusive, with reason
**Commit:** <sha>
-->
