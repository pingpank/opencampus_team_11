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
**Config / seed(s):** linear regression per group, no randomness (seed 0 for the bootstrap only). Notebook `3_Model/card4_weather.ipynb`; code `lr_card4_weather` in `2_BaselineModel/pipeline.py` (renamed from `lr_weather` on 2026-12-14, because Katharina's card-2 weather model uses that name).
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

## 2026-12-14: Card 5 (issue 010) + Kiel Week
**Change vs. previous best:** the 0/1 flag `kiwo` added to card 3 (the current best; card 4 was rejected). Card 4 is shown alongside for comparison (user's request).
**Data / features:** as card 3, plus `kiwo` from `events.csv`. Same rows (5,663 training, 1,841 validation). Training holds 3 Kiel Weeks (2015–2017, 27 days), validation 1 (2018-06-16 – 06-24, 9 days, 45 rows); the Kaggle test rows include Kiel Week 2019.
**Config / seed(s):** linear regression per group, no randomness (seed 0 for the bootstrap only). Notebook `3_Model/card5_kiel_week.ipynb`; code `lr_kiwo` in `2_BaselineModel/pipeline.py`.
**Validation result:** MAPE overall: card 5 18.66 % (card 3: 18.64 %; card 4: 18.64 %). Kiel Week days 2018 only: 21.8 % (card 3: 27.6 %; card 4: 27.8 %).
**By segment:**

| Group | card 3 | card 4 | card 5 | 5 vs 3 | Kiel Week days card 3 → card 5 |
|---|---|---|---|---|---|
| 1 Bread | 18.11 | 18.15 | 18.12 | +0.01 | 28.2 → 21.2 |
| 2 Rolls | 12.57 | 12.41 | 12.61 | +0.04 | 24.1 → 10.7 |
| 3 Croissants | 20.35 | 20.38 | 20.31 | −0.04 | 28.0 → 14.4 |
| 4 Confectionery | 23.03 | 23.14 | 23.08 | +0.06 | 27.0 → 34.2 |
| 5 Cakes | 14.34 | 14.38 | 14.38 | +0.04 | 30.9 → 28.4 |
| 6 Seasonal bread | 49.35 | 48.75 | 49.35 | −0.00 | (not sold in June) |
| Overall | 18.64 | 18.64 | 18.66 | +0.02 | 27.6 → 21.8 |

Uncertainty (weeks resampled): card 5 vs. card 3 −0.27 to +0.26 points. Learned Kiel Week effect per day: rolls +24 %, croissants +27 %, bread +13 %, confectionery +9 %, cakes +6 % (matches hypothesis 2, "a fifth more rolls"). Why not better overall: normal June days get 2.5 points worse (17.9 → 20.4 %), because without the flag the June input carried the Kiel Week boost and lifted all June forecasts, which helped a model that forecasts too low anyway.
Exact values: `experiments/card5_mape.csv`. Kaggle file (for comparison): `3_Model/submission_card5_kiel_week.csv`.
**Checks:** all passing (92 passed; local Anaconda Python). 3 new in `checks/test_pipeline.py`: flag present on test rows, no leakage from validation turnover, recorded MAPE reproduces. The 45-day / 0-1 check on `kiwo` already existed. Before this run, unresolved merge-conflict markers in `2_BaselineModel/pipeline.py` (from merging card 4 with card 019) were removed, keeping both sides.
**Verdict:** **rejected** under the common rule (+0.02 points overall). Card 3 stays the best model. Open for the team: the card asked whether Kiel Week should be judged on its own days instead (there it is −5.8 points).
**Commit:** not committed yet.

## 2026-12-14: Card 6 (issue 011) + gift days, on card 3
**Change vs. previous best:** `valentines_day`, `mothers_day`, `black_friday` added to card 3. (Card 019, Lennard, tested the same flags on card 2: rejected.)
**Data / features:** as card 3, plus the three flags from `short_term_events.py`. 3 training days and 1 validation day per gift day.
**Config / seed(s):** linear regression per group, no randomness (seed 0 for the bootstrap only); same rows as cards 2–5 (5,663 training, 1,841 validation). Base: card 3, the best model (cards 4 and 5 rejected). Notebook `3_Model/card6_gift_days.ipynb`; code `lr_card6_gift_days` in `2_BaselineModel/pipeline.py`.
**Validation result:** MAPE overall 18.63 % (card 3: 18.64 %). Confectionery on the 3 gift days: 47.8 % (card 3: 21.6 %).
**By segment:**

| Group | card 3 | card 6 | change |
|---|---|---|---|
| 1 Bread | 18.11 | 18.13 | +0.02 |
| 2 Rolls | 12.57 | 12.55 | −0.03 |
| 3 Croissants | 20.35 | 20.36 | +0.01 |
| 4 Confectionery | 23.03 | 23.05 | +0.03 |
| 5 Cakes | 14.34 | 14.30 | −0.03 |
| 6 Seasonal bread | 49.35 | 48.94 | −0.41 |
| Overall | 18.64 | 18.63 | −0.01 |

Uncertainty: −0.07 to +0.05 points. Confectionery per gift day (actual / card 3 / card 6, €): Black Friday 71 / 72 / 91; Valentine's 108 / 99 / 126; Mother's Day 80 / 124 / 159.
Exact values: `experiments/card6_mape.csv`. Kaggle file: `3_Model/submission_card6_gift_days.csv`.
**Checks:** all passing (local Anaconda Python).
**Verdict:** **rejected** (−0.01 points; needs −0.5). Card 3 stays the best model. Same conclusion as card 019: 3 examples per gift day are too few.
**Commit:** not committed yet.

## 2026-12-14: Card 7 (issue 012) + other short-term events, on card 3
**Change vs. previous best:** the 14 other flags of `short_term_events.py` (`match_holstein`, `match_thw`, `bootshafensommer`, `football_tournament`, `football_germany_group`, `handball_tournament`, `handball_germany_group`, `cruise_call`, `cruise_call_multi`, `kiellauf`, `kieler_umschlag`, `election_sunday`, `dst_start`, `dst_end`) added to card 3 (card 6 rejected).
**Data / features:** as card 3, plus the 14 flags; scheduled dates only.
**Config / seed(s):** linear regression per group, no randomness (seed 0 for the bootstrap only); same rows as cards 2–5 (5,663 training, 1,841 validation). Base: card 3, the best model (cards 4 and 5 rejected). Notebook `3_Model/card7_short_term_events.ipynb`; code `lr_card7_short_term` in `2_BaselineModel/pipeline.py`.
**Validation result:** MAPE overall 19.48 % (card 3: 18.64 %; +0.84).
**By segment:**

| Group | card 3 | card 7 | change |
|---|---|---|---|
| 1 Bread | 18.11 | 18.60 | +0.49 |
| 2 Rolls | 12.57 | 13.64 | +1.07 |
| 3 Croissants | 20.35 | 21.89 | +1.54 |
| 4 Confectionery | 23.03 | 23.71 | +0.68 |
| 5 Cakes | 14.34 | 14.83 | +0.50 |
| 6 Seasonal bread | 49.35 | 49.58 | +0.23 |
| Overall | 18.64 | 19.48 | +0.84 |

Uncertainty: +0.40 to +1.32 points (does not contain 0: clearly worse). Per event day: football tournament 22.1 → 28.1 %, Kieler Umschlag 15.6 → 22.4 %, election Sundays 11.8 → 17.1 %; only THW home games, Bootshafensommer, clock change (spring) and Germany's handball group games slightly better (≤ 0.9 points).
Exact values: `experiments/card7_mape.csv`. Kaggle file: `3_Model/submission_card7_short_term.csv`.
**Checks:** all passing.
**Verdict:** **rejected**, as expected (+0.84 points; croissants +1.54 also breaks the group limit). Answers the canvas open question: no short-term event flags in the model (`DECISIONS.md` 2026-12-14, confirmed by Thore Pingpank).
**Commit:** not committed yet.

## 2026-12-14: Card 8 (issue 013) + school holidays, on card 3
**Change vs. previous best:** four school-holiday flags (`school_easter_spring`, `school_summer`, `school_autumn`, `school_christmas`; Anne's encoding, `DECISIONS.md` 2026-12-14) added to card 3 (card 7 rejected). (Anne's card tested the same flags on card 2: rejected.)
**Data / features:** as card 3, plus `0_DataPreparation/anne-school-vacation-features.csv` (via `add_school_vacation`). No empty flag on any row incl. Kaggle test rows.
**Config / seed(s):** linear regression per group, no randomness (seed 0 for the bootstrap only); same rows as cards 2–5 (5,663 training, 1,841 validation). Base: card 3, the best model (cards 4 and 5 rejected). Notebook `3_Model/card8_school_holidays.ipynb`; code `lr_card8_school` in `2_BaselineModel/pipeline.py`.
**Validation result:** MAPE overall 18.88 % (card 3: 18.64 %; +0.24). Summer-holiday days 17.8 % (19.3 %), Easter/spring 15.3 % (16.9 %); days without school holidays 19.25 % (18.49 %).
**By segment:**

| Group | card 3 | card 8 | change |
|---|---|---|---|
| 1 Bread | 18.11 | 17.98 | −0.13 |
| 2 Rolls | 12.57 | 12.67 | +0.10 |
| 3 Croissants | 20.35 | 21.46 | +1.11 |
| 4 Confectionery | 23.03 | 23.11 | +0.08 |
| 5 Cakes | 14.34 | 14.35 | +0.01 |
| 6 Seasonal bread | 49.35 | 49.74 | +0.39 |
| Overall | 18.64 | 18.88 | +0.24 |

Uncertainty: −0.27 to +0.70 points. Learned summer-holiday effect: croissants +40 %, rolls +23 %, bread +15 %. As with Kiel Week (card 5): better on the event days, worse on the other days, because the month inputs no longer carry the holiday boost.
Exact values: `experiments/card8_mape.csv`. Kaggle file: `3_Model/submission_card8_school.csv`.
**Checks:** all passing.
**Verdict:** **rejected** (+0.24 points; croissants +1.11 also breaks the group limit). Card 3 stays the best model.
**Commit:** not committed yet.

## 2026-12-14: Card 2.1 (issue 020, Katharina) card 2 + day of year
**Change vs. previous best:** reference is card 2 (`mixed`). Two variants with the calendar features `doy_sin`, `doy_cos` (day of year as a wave, `calendar_features.csv`): **A `add_doy`** = card 2 + wave; **B `doy_not_month`** = card 2 with the wave instead of the 11 month columns (10 inputs per group instead of 19).
**Data / features:** as card 2. Same rows (5,663 training, 1,841 validation).
**Config / seed(s):** linear regression per group, no randomness (seed 0 for the bootstrap only). Notebook `3_Model/katharina-card2.1-calendar.ipynb`; code `lr_card2_1` in `2_BaselineModel/pipeline.py`.
**Validation result:** MAPE overall: A 19.42 %, **B 18.97 %** (card 2: 19.50 %; card 1: 20.48 %; card 3, current best: 18.64 %).
**By segment:**

| Group | card 2 | A add_doy | B doy_not_month | B vs card 2 | card 3 |
|---|---|---|---|---|---|
| 1 Bread | 19.92 | 19.90 | 19.09 | −0.83 | 18.11 |
| 2 Rolls | 12.89 | 12.88 | 12.48 | −0.41 | 12.57 |
| 3 Croissants | 20.04 | 20.40 | 19.72 | −0.32 | 20.35 |
| 4 Confectionery | 23.39 | 23.43 | 23.19 | −0.20 | 23.03 |
| 5 Cakes | 16.07 | 16.28 | 15.61 | −0.45 | 14.34 |
| 6 Seasonal bread | 52.43 | 46.16 | 49.43 | −3.00 | 49.35 |
| Overall | 19.50 | 19.42 | 18.97 | −0.52 | 18.64 |

Uncertainty (weeks resampled, vs. card 2): A −0.54 to +0.29, B −1.23 to +0.16 points (both contain 0). By month, B is better in Feb, May, Aug, Dec and worse in Jan, Apr, Jul, Sep, Oct. Exact values: `experiments/katharina_card2_1_mape.csv`. Kaggle file (variant B): `3_Model/submission_katharina_card2_1.csv`.
**Checks:** all passing (114 passed). 4 new in `checks/test_pipeline.py`, all red before the code existed.
**Verdict:** by the card's rule, **B passes** (−0.52 overall, needed −0.50; no group 1–5 worse) and A fails (−0.08; croissants +0.36). B passes only just and its interval contains 0. Not tested on card 3, the current best. Forecast and finding verdicts: open, Katharina's decision.
**Commit:** see git log, "Card 2.1 (issue 020)".

## 2026-12-14: Chain of cards 3–8 replayed on card 2.1 B (Katharina)
**Change vs. previous best:** start of the chain replaced: card 2.1 B (weekday, day-of-year wave, trend, previous year `mixed`; 18.97 %) instead of card 2 (months; 19.50 %). Cards 3–8 then added one by one under the common rule, as in the existing chain. Katharina's request, 2026-12-14.
**Data / features:** as cards 2–8. Same rows (5,663 training, 1,841 validation).
**Config / seed(s):** linear regression per group, no randomness (seed 0 for the bootstrap only). Notebook `3_Model/katharina-chain-on-card2.1.ipynb`; code `lr_chain`, `chain_inputs` in `2_BaselineModel/pipeline.py`. Thore's notebooks and results unchanged; the old chain is replayed alongside and reproduces them exactly.
**Validation result (overall):**

| Card | old chain (card 2) | new chain (card 2.1 B) |
|---|---|---|
| start | 19.50 | 18.97 |
| 3 holidays | 18.64 adopted | 18.62 rejected (−0.35) |
| 4 weather | 18.64 rejected | 18.97 rejected |
| 5 Kiel Week | 18.66 rejected | 18.93 rejected |
| 6 gift days | 18.63 rejected | 18.95 rejected |
| 7 other events | 19.48 rejected | 19.91 rejected |
| 8 school holidays | 18.88 rejected | 19.92 rejected |
| final | 18.64 (card 3) | 18.97 (card 2.1 B) |

**By segment (final models):** new vs. old: bread +0.97, rolls −0.09, croissants −0.63, confectionery +0.16, cakes +1.28, seasonal bread +0.07. Both final models beat both baselines in every group. Bootstrap new vs. old final: −0.47 to +1.25 points.
Exact values: `experiments/katharina_chain_card2_1_mape.csv`. Kaggle file `3_Model/submission_katharina_chain_card2_1.csv` (identical to `submission_katharina_card2_1.csv`, since the chain ends at card 2.1 B).
**Checks:** all passing (121 passed). 4 new in `checks/test_pipeline.py`, all red before the code existed; one of them confirms `lr_chain` rebuilds card 3, card 8 and card 2.1 B exactly.
**Verdict:** replacing card 2 by card 2.1 B does **not** improve the best model: the new chain ends at 18.97 %, 0.33 points worse than card 3 (18.64 %), because on the wave base the holidays add only 0.35 points and fail the rule. Wave + holidays (18.62 %) ≈ months + holidays (18.64 %). Card 3 stays the best model. Verdict on whether to keep the chain on card 2: Katharina / team.
**Commit:** not committed yet.

## 2026-12-14: Re-run of all cards on the new card 2, under the 0.1 rule
**Change vs. previous best:** two team decisions (`DECISIONS.md` 2026-12-14): card 2 now uses the day-of-year wave instead of the month columns (card 2.1 B), and the rule needs 0.1 instead of 0.5 points. Every notebook built on card 2 was re-run; it **supersedes the MAPE values of the entries above** for card 2, cards 3–8, card 019 (Lennard), Anne's card and issue 019 (Katharina). Card 1 and card 2.1 are unchanged.
**Data / features:** unchanged. Same rows (5,663 training, 1,841 validation).
**Config / seed(s):** as before; rule in `pipeline.py` (`passes_rule`). Each re-run notebook has a note at the top.
**Validation result (overall):**

| Card | before (card 2 with months, 0.5 rule) | now (card 2 with wave, 0.1 rule) | verdict now |
|---|---|---|---|
| 2 previous year (`mixed`) | 19.50 | **18.97** | adopted |
| 3 + holidays | 18.64 | **18.62** (−0.35 vs. card 2; interval −1.14 to +0.31) | **adopted, best model** |
| 4 + weather | 18.64 | 18.61 (−0.02) | rejected |
| 5 + Kiel Week | 18.66 | 18.59 (−0.04) | rejected |
| 6 + gift days | 18.63 | 18.60 (−0.02) | rejected |
| 7 + other short-term events | 19.48 | 19.59 (+0.96) | rejected |
| 8 + school holidays | 18.88 | 18.85 (+0.22; croissants +1.42) | rejected |
| 019 Lennard: card 2 + gift days | 19.48 | 18.95 (−0.02 vs. card 2) | rejected |
| Anne: card 2 + school vacations | 20.08 | 19.92 (+0.94; croissants +2.23) | rejected |
| 019 Katharina: card 2 + weather | 19.55 | 18.97 (−0.00) | rejected |

**By segment (best model, card 3):** bread 17.79, rolls 12.61, croissants 20.00, confectionery 22.89, cakes 14.90, seasonal bread 50.11 (before: 18.11, 12.57, 20.35, 23.03, 14.34, 49.35). Beats the previous-year rule and the regression baseline in every group.
Exact values: `experiments/card2_mape.csv` … `card8_mape.csv`, `lennard-gift-days_mape.csv`, `katharina_weather_mape.csv`, `katharina_chain_card2_1_mape.csv` (all re-recorded). Kaggle files re-written; card plots in `plots_for_testing/` regenerated.
**Checks:** all passing (123 passed). New: card 2 inputs and card 1 written out from the decision; the rule (0.1 / 1 point, group 6 no veto). The 10 reproducibility checks went red after the redefinition, as intended, and green again after the re-run.
**Verdict:** same verdicts as before: only the holidays are adopted. Best model card 3, 18.62 % (before 18.64 %; difference −0.02, interval −0.60 to +0.54).
**Commit:** not committed yet.

## 2026-12-14: Card 9 (issue 014, Lennard Goronzy) first year kept with a `no_prev_year` flag
**Change vs. previous best:** card 3 (as redefined 2026-12-14: weekday, day-of-year wave, trend, previous year `mixed`, holiday flags) trained from 2013-07-01 instead of 2014-06-30. In the first year the missing previous-year values are set to 0 and a 0/1 input `no_prev_year` (1 only there) is added (missing-indicator method, option C of issue 004). The first-year calendar columns are computed in `pipeline.calendar_columns` with the formulas of `0_DataPreparation/features/katharina-previous-year.ipynb`; `calendar_features.csv` is unchanged.
**Data / features:** as card 3 (merge of commit 9f5f5e6 + this card). Training 7,483 rows (card 3: 5,663; +1,820 first-year rows, excluded day 2014-05-05 removed); same 1,841 validation rows.
**Config / seed(s):** linear regression per group, no randomness (seed 0 for the bootstrap only). Notebook `3_Model/card9_first_year.ipynb`; code `lr_first_year`, `split_first_year` in `2_BaselineModel/pipeline.py`. Variant choice (only A vs C; B and D not run) by Lennard Goronzy before the run. First run on the old card 3 (months, 18.64 %) gave C 19.68 %; it was re-run after merging the redefinition of card 2 and the 0.1 rule, numbers below.
**Validation result:** MAPE overall **20.41 %** (A = card 3: 18.62 %; card 2: 18.97 %; card 1: 20.48 %).
**By segment:**

| Group | card 1 | card 2 | A = card 3 | C = card 9 | C vs A |
|---|---|---|---|---|---|
| 1 Bread | 20.14 | 19.09 | 17.79 | 17.81 | +0.02 |
| 2 Rolls | 13.35 | 12.48 | 12.61 | 15.39 | +2.78 |
| 3 Croissants | 22.19 | 19.72 | 20.00 | 25.59 | +5.60 |
| 4 Confectionery | 24.12 | 23.19 | 22.89 | 23.22 | +0.33 |
| 5 Cakes | 16.16 | 15.61 | 14.90 | 15.38 | +0.49 |
| 6 Seasonal bread | 61.61 | 49.43 | 50.11 | 50.16 | +0.05 |
| Overall | 20.48 | 18.97 | 18.62 | 20.41 | +1.79 |

Uncertainty (weeks resampled): C vs A +1.15 to +2.48 points (95 %), entirely above zero; groups 1–5 alone +1.84.
Why worse: turnover fell in a step (mean daily rolls 438 € in 2013/14, 440 € in 2014/15, 385 € in 2015/16, 363 € in 2017/18), and the model's single straight `trend` line gets steeper downwards with the high first year (rolls −20.8 → −31.7 €/year, croissants −4.9 → −11.3, cakes −16.1 → −20.6). Extended into the validation year it forecasts too low (bias overall −4.5 → −7.2 %, croissants −10.1 → −17.7 %). The learned previous-year effect shrinks too (e.g. rolls 0.49 → 0.21), because trend and last year's level describe the same thing.
Exact values: `experiments/card9_mape.csv`. Kaggle file: `3_Model/submission_card9_first_year.csv` (trained 2013-07-01 – 2018-07-31; Kaggle score: *to be added after upload*).
**Checks:** all passing (131 passed). 7 new in `checks/test_pipeline.py`, all red before the code and notebook existed: first-year calendar equals `calendar_features.csv` on all saved dates; training rows counted from the raw file minus `excluded_days.csv`; `no_prev_year` exactly on the first year and 0 in validation and test; without the flag the inputs rebuild card 3's forecasts exactly; same validation rows as card 3 and no leakage from validation turnover; recorded MAPE reproduces; Kaggle file plausible. Two fixes to checks: the flag check first looked for `prev_year_input` in the table (only built inside the model); the input check compared against the old card 3 inputs and now rebuilds card 3 instead.
**Verdict:** **rejected**: keep A (first year left out). Under the team rule (0.1 points, since 2026-12-14) and under the card's original 0.5 rule: C is 1.79 points worse overall, and croissants (+5.60) and rolls (+2.78) break the group limit. Card 3 stays the best model.
- *Validity verdict* (review 2026-12-14, `/review-results`, run inline): **trustworthy**, no blocking findings. Same validation rows as card 3, no leakage (calendar from dates only; nonsense-turnover check), independent checks against `calendar_features.csv` and the raw sales file, interval excludes zero. Note: the card mixes "more data" with "trend fitted over a longer period"; the result shows the second dominates.
- *Question verdict:* **answers issue 004 for the current model: keep the first year out.** The cost is not the missing value but the straight trend line, which cannot follow the 2015 step. Whether the first year helps with a different trend description (e.g. level per year) is open and would be a new card. B (typical value) and D (two models) were not tested.
Result accepted by Lennard Goronzy, 2026-12-14.
**Commit:** see git log, "Card 9 (issue 014, Lennard): first year with no_prev_year flag".

## 2026-12-16: Card 11 (issue 021) card 3 without the trend line
**Change vs. previous best:** card 3 (weekday, day-of-year wave, trend, previous year `mixed`, holiday flags) with the input `trend` removed. Nothing else changed.
**Data / features:** as card 3; training 5,663 rows (2014-06-30 – 2017-07-31), same 1,841 validation rows.
**Config / seed(s):** linear regression per group, no randomness (seed 0 for the bootstrap only). Notebook `3_Model/card11_no_trend.ipynb`; code `NO_TREND_INPUTS`, `lr_no_trend` in `2_BaselineModel/pipeline.py`. Variant (drop the trend completely; not: freeze it, start it later, drop early years) chosen by Team 11 before the run. Card: `issues/021-no-trend.md`.
**Validation result:** MAPE overall **17.78 %** (card 3: 18.62 %; card 2: 18.97 %; card 1: 20.48 %).
**By segment:**

| Group | card 1 | card 2 | card 3 | card 11 | 11 vs 3 |
|---|---|---|---|---|---|
| 1 Bread | 20.14 | 19.09 | 17.79 | 16.98 | −0.81 |
| 2 Rolls | 13.35 | 12.48 | 12.61 | 11.58 | −1.03 |
| 3 Croissants | 22.19 | 19.72 | 20.00 | 18.49 | −1.51 |
| 4 Confectionery | 24.12 | 23.19 | 22.89 | 22.82 | −0.07 |
| 5 Cakes | 16.16 | 15.61 | 14.90 | 14.20 | −0.70 |
| 6 Seasonal bread | 61.61 | 49.43 | 50.11 | 48.63 | −1.48 |
| Overall | 20.48 | 18.97 | 18.62 | 17.78 | −0.84 |

Uncertainty (weeks resampled): −1.73 to +0.06 points (95 %); groups 1–5 alone −0.82 (−1.79 to +0.15). The interval touches zero.
Bias (mean signed error, + = too high): overall −4.5 → +2.2 %; bread −7.8 → −2.0, rolls −8.2 → +3.0, croissants −10.1 → −3.2, confectionery +5.7 → +5.3, cakes −8.1 → +3.4, seasonal bread +32.6 → +29.4.
Why better: mean daily turnover (Aug–Jul) fell in a step in 2015/16 and rose slightly in 2017/18 (e.g. croissants 175 → 147 → 150 → 160 €), but card 3's straight trend keeps falling (rolls −20.8, cakes −16.1, bread −3.5 €/year). Without it, last year's turnover carries the level (its effect rises: bread 0.13 → 0.21, rolls 0.49 → 0.60, cakes 0.29 → 0.45).
Exact values: `experiments/card11_mape.csv`. Kaggle file: `3_Model/submission_card11_no_trend.csv` (trained 2014-06-30 – 2018-07-31; Kaggle score: *to be added after upload*).
**Checks:** all passing (136 passed). 4 new in `checks/test_pipeline.py`, all red before the code and notebook existed: inputs are card 3 minus `trend` and adding it back rebuilds card 3 exactly; forecasts unchanged when `trend` is scrambled and when validation turnover is set to 1e6 (no leakage), 1,841 rows; recorded MAPE reproduces; Kaggle file plausible.
**Verdict:** **passes the team rule** (−0.84 points ≥ 0.1; no group 1–5 worse, worst −0.07). Adoption as new best model pending the team's verdict.
- Limits: one validation year; the bootstrap interval touches zero. A non-binding rolling-origin calculation on the old card 2 (2026-12-14, scripts not in the repo) found "without trend" worse in 2015/16, the year of the step. Without trend the model follows a level change only through last year's value, one year late.
- *Diagnosis of the surprise* (`/diagnose-surprise`, 2026-12-16): the gain (−0.84) is much larger than the earlier quick estimate on the old card 2 (−0.11), so it was checked as a possible bug. Reproduced exactly (deterministic; recorded-MAPE check). Leakage ruled out: the only input that could carry future turnover is the previous-year value, and for validation days its source (52 weeks back) lies in 2016-08 – 2017-07; it is protected by the existing nonsense-after-cut-off check (and its counter-check). Split by time, same function and rows as card 3, no fitted preprocessing. What it is: the no-trend forecast equals card 3 shifted up by an almost constant amount per group (mean / spread of the difference: bread +6.7 / 1.3 €, rolls +37.3 / 6.3, croissants +9.3 / 1.5, confectionery −0.3 / 0.0, cakes +28.1 / 4.4, seasonal bread −1.5 / 0.1). Change per month (points): Aug −0.57, Sep +1.33, Oct 0.00, Nov +3.03, Dec +2.65, Jan −3.39, Feb −4.82, Mar −4.24, Apr +2.65, May −1.99, Jun −2.21, Jul −3.98. 33 of 53 weeks better; the best 5 weeks give 65 % of the gain. Holiday days −0.63, other days −0.87. No bug found, so no new check; the explanation is a level correction, concentrated in parts of the year.
- *Validity verdict* (review 2026-12-16, `/review-results`, run inline): **trustworthy, no blocking findings.** Notes: (1) uncertainty: interval −1.73 to +0.06 touches zero and the gain is concentrated in few weeks; (2) the idea was found from errors in the same validation year (card 9 bias, card 2 error analysis), so the gain may look slightly too good; (3) of the new checks, the input-list comparison is partly built from the same pipeline constants, but the rebuild of card 3, the scrambled-trend check and the leakage check have independent sources; the MAPE check guards reproducibility, not correctness.
- *Question verdict:* answers the open point of card 9 (`DECISIONS.md` 2026-12-14, "a different trend description") for the current model: the straight trend line hurts; the level from last year's turnover is better in 2017/18. Rule applied as written and fixed beforehand. Limit stated: whether this holds in years with a steady rise or fall cannot be told from one validation year. **Recommendation: accept** as new best model, with the notes above; the verdict is the team's.
**Commit:** see git log, "Card 11: card 3 without trend".

## 2026-12-16: Card 10 (issue 015) log target, on card 3 (10a) and on card 11 (10b)
**Change vs. previous best:** the base model is fitted on `log(Umsatz)` and forecasts are transformed back with `exp`; last year's turnover enters as `log(prev_year_input)`. Run on two bases because the team has not yet decided whether card 11 is the new best model: 10a = card 3 + log target, 10b = card 11 + log target, each compared with its own base.
**Data / features:** as card 3 / card 11; training 5,663 rows (2014-06-30 – 2017-07-31), same 1,841 validation rows.
**Config / seed(s):** linear regression per group, no randomness (seed 0 for the bootstrap only). Notebook `3_Model/card10_log_target.ipynb`; code `add_log_prev_year`, `log_target_inputs`, `lr_log_target` in `2_BaselineModel/pipeline.py`. Variant (last year on log scale, plain `exp` without bias correction, both bases) fixed before the run (Team 11, on the agent's recommendation); rule updated from 0.5 to the team rule 0.1 (since 2026-12-14).
**Validation result:** 10a **18.27 %** (card 3: 18.62 %); 10b **17.14 %** (card 11: 17.78 %); card 1: 20.48 %.
**By segment:**

| Group | card 1 | card 3 | 10a | 10a vs 3 | card 11 | 10b | 10b vs 11 |
|---|---|---|---|---|---|---|---|
| 1 Bread | 20.14 | 17.79 | 18.40 | +0.61 | 16.98 | 16.91 | −0.07 |
| 2 Rolls | 13.35 | 12.61 | 11.71 | −0.90 | 11.58 | 11.41 | −0.17 |
| 3 Croissants | 22.19 | 20.00 | 20.33 | +0.34 | 18.49 | 17.88 | −0.61 |
| 4 Confectionery | 24.12 | 22.89 | 22.10 | −0.79 | 22.82 | 22.02 | −0.80 |
| 5 Cakes | 16.16 | 14.90 | 15.11 | +0.22 | 14.20 | 13.85 | −0.35 |
| 6 Seasonal bread | 61.61 | 50.11 | 41.72 | −8.39 | 48.63 | 40.48 | −8.15 |
| Overall | 20.48 | 18.62 | 18.27 | −0.36 | 17.78 | 17.14 | −0.64 |

Uncertainty (weeks resampled, 95 %): 10a −0.88 to +0.15, groups 1–5 alone −0.11 (−0.57 to +0.35); 10b −1.03 to −0.30, groups 1–5 alone −0.40 (−0.62 to −0.17). Seasonal bread: 56 of 1,841 rows.
Bias (+ = too high), overall: card 3 −4.5 → 10a −6.2 %; card 11 +2.2 → 10b +0.4 %. Seasonal bread +32.6 → +23.1 / +29.4 → +19.5 %.
Day size (quintiles of actual turnover per group): the log target lowers the error on the smallest two fifths of days (e.g. card 11 bin 1: 29.59 → 26.59 %) and raises it on the biggest (bin 5: 19.05 → 20.43 %).
Exact values: `experiments/card10_mape.csv`. Kaggle files: `3_Model/submission_card10a_log_card3.csv`, `3_Model/submission_card10b_log_card11.csv` (trained 2014-06-30 – 2018-07-31; Kaggle score: *to be added after upload*).
**Checks:** all passing (145 passed). 7 new in `checks/test_pipeline.py` (9 test cases with both bases), all red before the code and notebook existed: log input equals log of last year's turnover and is finite in training, validation and test rows; inputs = base model with last year replaced by its log; forecasts > 0, median per group within the training turnover range from the raw file (EUR, not log scale), 1,841 rows, unchanged when validation turnover is set to 1e6 (both bases); recorded MAPE reproduces; both Kaggle files plausible.
**Verdict:** **both variants pass the team rule.** 10a: −0.36 overall, worst group 1–5 +0.61 (bread); 10b: −0.64, every group better. Which one counts depends on the team's choice of base (card 11 open).
- *Validity verdict* (review 2026-12-16, `/review-results`, run inline): **trustworthy, no blocking findings.** No new learned preprocessing (log is a fixed function); same rows and split as the bases; leakage checked. Notes: (1) 10a's gain rests mainly on seasonal bread (56 rows); groups 1–5 alone −0.11 with an interval around zero, and three groups get worse; (2) two variants were run, so one of two passing by chance is a little more likely; (3) logging last year's turnover is a second change on top of the log target, fixed before the run and stated on the card; (4) the input-list check is partly built from pipeline constants; the € range, log-identity and leakage checks have independent sources.
- *Question verdict:* answers card 10 for both possible bases; rule applied as written. The log target fits MAPE better (helps small days, lowers seasonal-bread overshoot) and works best together with card 11, whose bias it brings close to zero. **Recommendation:** if card 11 is adopted, accept 10b (17.14 %) as new best model; if not, 10a passes the rule but with a weak gain on groups 1–5. The verdict is the team's.
**Commit:** see git log, "Card 10: log target on card 3 and card 11".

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
