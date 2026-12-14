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

## 2026-12-14: Card 3 (issue 008) + holiday features
**Change vs. previous best:** the 21 holiday flags of `0_DataPreparation/thore_holiday_features.py` (`hol_*`, `daybefore_*`, `dtnh_2`, `dtnh_3`, `bridge_day`, `after_closed_day`) added to card 2 (`mixed`).
**Data / features:** as card 2, plus the holiday flags. Same rows (5,663 training, 1,841 validation); no empty flag on any row incl. Kaggle test rows. `daybefore_reformationstag` is never 1 in training (holiday in SH only since 2018), so its weight stays 0.
**Config / seed(s):** linear regression per group, no randomness (seed 0 for the bootstrap only). Notebook `3_Model/card3_holidays.ipynb`; code `lr_holidays` in `2_BaselineModel/pipeline.py`.
**Validation result:** MAPE overall: card 3 **18.64 %** (card 2: 19.50 %). Holiday-related days only (any flag = 1, 192 rows): 20.74 % (card 2: 28.38 %); all other days 18.40 % (18.46 %).
**By segment:**

| Group | card 2 | card 3 | change | holiday days card 2 → card 3 |
|---|---|---|---|---|
| 1 Bread | 19.92 | 18.11 | −1.81 | 33.28 → 18.53 |
| 2 Rolls | 12.89 | 12.57 | −0.32 | 23.32 → 14.79 |
| 3 Croissants | 20.04 | 20.35 | +0.31 | 27.87 → 22.82 |
| 4 Confectionery | 23.39 | 23.03 | −0.37 | 28.29 → 29.15 |
| 5 Cakes | 16.07 | 14.34 | −1.73 | 23.36 → 15.94 |
| 6 Seasonal bread | 52.43 | 49.35 | −3.08 | 59.01 → 33.79 |
| Overall | 19.50 | 18.64 | −0.85 | 28.38 → 20.74 |

Uncertainty (weeks resampled): card 3 vs. card 2 −1.58 to −0.25 points. Largest gains per flag: Easter Monday 68 → 16 %, New Year's Eve 86 → 51 %, day before Good Friday 45 → 19 %. Slightly worse: `dtnh_2`/`dtnh_3` (+0.4/+1.0), Whit Sunday (+1.5). Bias overall −4.4 % (card 2: −3.0 %).
Exact values: `experiments/card3_mape.csv`. Kaggle file: `3_Model/submission_card3_holidays.csv`.
**Checks:** all passing (local Anaconda Python, `uv` not installed on this machine). 3 new in `checks/test_pipeline.py`: rows/key unchanged and no empty flags, no leakage from validation turnover, recorded MAPE reproduces.
**Verdict:** **adopted** under the common rule (−0.85 points overall; worst group 1–5 croissants +0.31). New best model and starting point for card 4. Confirmed by Thore Pingpank, 2026-12-14 (`DECISIONS.md`).
**Commit:** bfb969f "Card 3" (notebook, results); code and checks not committed yet.

## 2026-12-14: Card 4 (issue 009) + weather features
**Change vs. previous best:** `rainy_day`, `temp_mean`, `cloud_cover` added to card 3 (card 2 `mixed` + 21 holiday flags). A first run on the same day compared card 4 with card 2 by mistake (+0.05 points, would have been rejected); superseded by this run.
**Data / features:** as card 3, plus `0_DataPreparation/weather_features.csv`. Same rows (5,663 training, 1,841 validation); no empty weather value on any row incl. Kaggle test rows. Inputs not scaled (OLS forecasts do not change with scaling, so there is no scaler to fit).
**Config / seed(s):** linear regression per group, no randomness (seed 0 for the bootstrap only). Notebook `3_Model/card4_weather.ipynb`; code `lr_weather` in `2_BaselineModel/pipeline.py`.
**Validation result:** MAPE overall: card 4 18.64 % (card 3: 18.64 %; −0.01 points).
**By segment:**

| Group | card 3 | card 4 | change |
|---|---|---|---|
| 1 Bread | 18.11 | 18.15 | +0.04 |
| 2 Rolls | 12.57 | 12.41 | −0.16 |
| 3 Croissants | 20.35 | 20.38 | +0.02 |
| 4 Confectionery | 23.03 | 23.14 | +0.12 |
| 5 Cakes | 14.34 | 14.38 | +0.04 |
| 6 Seasonal bread | 49.35 | 48.75 | −0.60 |
| Overall | 18.64 | 18.64 | −0.01 |

Uncertainty (weeks resampled): −0.23 to +0.21 points. Learned effects: rainy day bread −4.3 %, croissants −2.1 %, cakes −2.0 % (−5.0 % on top of card 2: part of the rain effect was holidays); per °C croissants +0.9 %, rolls +0.6 %. Bias overall −4.6 % (card 3: −4.4 %).
Exact values: `experiments/card4_mape.csv`. Kaggle file (for comparison only): `3_Model/submission_card4_weather.csv`.
**Checks:** all passing (local Anaconda Python). 3 new in `checks/test_pipeline.py`: no leakage from validation turnover, weather complete on all rows, recorded MAPE reproduces.
**Verdict:** **rejected** under the common rule (needs ≥ 0.5 points better; got −0.01). Card 3 stays the best model and is the starting point for card 5. Pending team review.
**Commit:** not committed yet.
## 2026-12-14: Card 019 (Lennard Goronzy) card 2 + gift days
**Change vs. previous best:** three 0/1 inputs `valentines_day`, `mothers_day`, `black_friday` (`0_DataPreparation/short_term_events.py`) added to card 2 (`lr_prev_year`, `mixed`), all six groups. Week 6 "one card each", parallel to the other cards on top of card 2.
**Data / features:** as card 2 (commit 3462543 + this card). Same rows: 5,663 training, 1,841 validation. 16 validation rows fall on a gift day (0.9 %), 3 of them confectionery (2017-11-24, 2018-02-14, 2018-05-13).
**Config / seed(s):** linear regression, no randomness (seed 0 for the bootstrap only). Notebook `3_Model/lennard-gift-days.ipynb`; code `lr_gift_days` in `2_BaselineModel/pipeline.py`.
**Validation result:** MAPE overall **19.48 %** (card 2: 19.50 %, card 1: 20.48 %).
**By segment:**

| Group | card 1 | card 2 | gift days | Δ vs card 2 |
|---|---|---|---|---|
| 1 Bread | 20.14 | 19.92 | 19.93 | +0.01 |
| 2 Rolls | 13.35 | 12.89 | 12.88 | −0.02 |
| 3 Croissants | 22.19 | 20.04 | 20.04 | −0.00 |
| 4 Confectionery | 24.12 | 23.39 | 23.43 | +0.03 |
| 5 Cakes | 16.16 | 16.07 | 16.04 | −0.03 |
| 6 Seasonal bread | 61.61 | 52.43 | 51.98 | −0.45 |
| Overall | 20.48 | 19.50 | 19.48 | −0.01 |

On the gift days themselves: confectionery MAPE 23.9 → 47.5 % (3 days); all 16 gift-day rows 17.3 → 22.1 %. The model adds 20–31 € to confectionery per gift day, but 2018 confectionery was low (Mother's Day 2018: 80 € sold, card 2 already 129 €, gift days 159 €). The group-6 gain comes from one Black Friday.
Uncertainty (weeks resampled): vs card 2 −0.07 to +0.05 points (95 %), i.e. no detectable change; vs card 1 −1.58 to −0.49.
Exact values: `experiments/lennard-gift-days_mape.csv`. Kaggle file: `3_Model/submission_lennard-gift-days.csv` (trained up to 2018-07-31; Kaggle score: *to be added after upload*).
**Checks:** all passing (80 passed). 5 new in `checks/test_pipeline.py`; 4 were red before the code/notebook existed. One fix to a check itself: the flag check first expected one Valentine's/Mother's Day/Black Friday per year from 2012, but the event calendar starts in 2013 (no sales in 2012); now 2013–2019.
**Honest note:** a scratch run on 2026-12-13 had already shown 19.50 → 19.48 %; the rule (issue 011, 2026-12-07) was not changed after that.
**Verdict:** **rejected** under the card's rule (needs ≥ 0.5 points below card 2; got −0.01; no group 1–5 worse by more than 1 point). Card 2 was the best linear card when this card was set up. *Note after merging:* Thore's card 3 (holidays, 18.64 %) was adopted the same day, in parallel; card 019 at 19.48 % is not better than card 3 either, so the verdict stands. Gift days on top of card 3 were not tested.
- *Validity verdict* (review 2026-12-14, `/review-results`): **trustworthy**, no blocking findings. Same rows as cards 1–2, no leakage (calendar flags; nonsense-turnover check), independent rule-based flag check, interval includes zero. Notes: the overall figure hides worse gift-day forecasts for confectionery; group-6 gain rests on one day.
- *Question verdict:* **answers the open canvas question for the gift days: do not use them as a model input.** Three training days per gift day are too few for a stable effect, and the flags touch < 1 % of rows, so they cannot move the overall MAPE. The pattern from the exploration stays true for the branch manager as a note ("more confectionery on gift days"), not as a model input.
Result accepted by Lennard Goronzy, 2026-12-14.
**Commit:** see git log, "Card 019 (Lennard): card 2 + gift days".

## 2026-12-14: Anne's parallel week 6 card 3: card 2 + school-vacation features
**Change vs. card 2 reference:** add four separate school-vacation indicators to card 2's adopted `mixed` model (per-group linear regression). Non-vacation dates are the all-zero reference. The card definition and predeclared rule are in `issues/019-anne-school-vacation.md`; feature encoding was recorded in `DECISIONS.md` before scoring.
**Data / features:** same 5,663 training and 1,841 validation rows as card 2; dates joined from `0_DataPreparation/anne-school-vacation-features.csv`.
**Config / seed(s):** linear regression, no randomness. Notebook `3_Model/anne-vacation.ipynb`.
**Validation result:** card 2 19.50 % overall; card 3 20.08 % overall (worse by 0.58 points).
**By segment:**

| Group | Card 1 LR | Card 2 | Card 3 |
|---|---:|---:|---:|
| 1 Bread | 20.14 | 19.92 | 20.29 |
| 2 Rolls | 13.35 | 12.89 | 13.36 |
| 3 Croissants | 22.19 | 20.04 | 21.68 |
| 4 Confectionery | 24.12 | 23.39 | 23.44 |
| 5 Cakes | 16.16 | 16.07 | 16.76 |
| 6 Seasonal bread | 61.61 | 52.43 | 51.01 |
| Overall | 20.48 | 19.50 | 20.08 |

**Verdict 1 — card rule:** **rejected.** Card 3 is 0.58 points worse overall instead of at least 0.5 points better; croissants also worsen by 1.64 points, beyond the allowed 1 point. Card 2 remains the best in this comparison; the team's adopted holiday model (18.64 % overall) remains the current best.
**Verdict 2 — project baseline recommendation:** **not recommended.** Card 3 beats both project baselines overall (20.08 % vs. 22.71 % previous-year rule and 20.48 % card 1 LR), but not in every group 1–5: bread (20.29 vs. 20.14 LR), rolls (13.36 vs. 13.35 LR), croissants (21.68 vs. 20.81 previous-year rule), and cakes (16.76 vs. 16.16 LR) each miss at least one baseline. Group 6 is reported with the usual caveat.
**Kaggle candidate:** `3_Model/submission_anne_vacation.csv` (1,830 predictions, generated using card 3 trained through 2018-07-31; the candidate is retained even though the feature was rejected for the best-model chain).
**Checks:** notebook asserts complete feature coverage and values, same validation rows, cut-offs, and sample ID order / finite positive submission predictions. Notebook executed end to end.
**Commit:** see git log, "Anne card 3: evaluate school vacation features".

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
