# Agentic Data Science Canvas

**Project:** Team 11 – Sales forecasting for a bakery branch
**Team:** Thore Pingpank, Anne Eilrich, Lennard Goronzy, Katharina Helzel
**Version:** 2026-11-30

> Owners: 👤 human decides · 🤖 agent drafts, human approves.
> Keep each block short. Details go in linked files; decisions go in `DECISIONS.md`.

---

## Problem

### 1. Decision 👤
<!-- Who decides what, when and how often? What happens today without this analysis? -->
> **Update 2026-11-30:** the team's goal is the **Kaggle competition**: daily turnover per group for 2018-08-01 – 2019-07-31, forecast a whole year ahead without that year's sales ([`DECISIONS.md`](DECISIONS.md), [analysis plan](issues/001-analysis-plan-daily-forecast.md)). The next-day setting below is kept as background and is out of scope.

The **branch manager** decides **every day at closing time** how much of each of the six product groups to bake **for the next day** (forecast horizon: 1 day ahead). The forecast gives the expected **turnover in € per product group** as a guide for the baking quantity.
- Scope: baking only; staffing is parked (see Open questions).
- Today without the model: **unknown** (see Open questions).
- Limits: turnover ≠ pieces (no prices in the data); on sold-out days turnover understates true demand.

### 2. Questions 👤
<!-- The analysis questions that would change the decision. For each: what the data can answer, and what it cannot. -->
**Main question:** What turnover (€) will each of the six product groups have tomorrow?
- *Answer looks like:* one number in € per group for the next day, plus the typical error (MAPE) of the model for that group.
- *Data can answer:* daily turnover per group 2013-07-01 – 2018-07-31, with weekday, holidays, Kiel Week and weather as possible influences.
- *Data cannot answer:* number of pieces to bake (no prices); true demand on sold-out days; anything about other branches.
- *Thin basis:* group 6 (seasonal bread) – only 5 seasons (2013/14 – 2017/18), 292 days; result reported separately and flagged as uncertain. Kiel Week effect rests on only 5 Kiel Weeks (2014–2018).

**Hypotheses about what drives sales** (team, 2026-11-23; not yet tested):
1. **Warm and dry weather → higher croissant sales (group 3).** *Data:* temperature available; "dry" needs `Wettercode`, which is currently not used (see Open questions). *Limit:* measured weather as forecast stand-in; separate weather from season.
2. **During Kiel Week → more roll sales (group 2).** *Data:* `KielerWoche` flag. *Limit:* only 5 Kiel Weeks (2014–2018) – a thin basis.
3. **On rainy days → lower cake sales (group 5).** *Data:* "rainy" needs `Wettercode` (not used); `Bewoelkung` is only a rough stand-in. *Limit:* as for 1.

### 3. Audiences 👤
<!-- Who receives which result, in which form? At least: the decision-maker and the technical reader. -->
- **Branch manager (decision-maker):** a simple table "expected turnover tomorrow per product group" and a presentation with the key message and limits in plain words.
- **Technical readers (course instructors, other teams):** notebooks and README with MAPE per group, baselines, data decisions and limits.

### 4. Success 👤
<!-- Metric(s), the baseline to beat, what is good enough to act on. Which errors are worse than others? -->
- **Metric:** MAPE per product group (course metric), plus overall.
- **Baselines to beat:** (1) previous-year rule "same weekday 52 weeks earlier" (replaces the last-week rule, which cannot be computed a year ahead; 2026-11-30); (2) linear regression (course baseline model).
- **Good enough to recommend:** lower MAPE than both baselines, overall **and** in every product group (group 6 only with a caveat).
- **Error costs:** too little and too much count equally (as in MAPE). We also report whether the model tends to forecast too high or too low.
- **Analysis plan:** [`issues/001-analysis-plan-daily-forecast.md`](issues/001-analysis-plan-daily-forecast.md) (segments, evaluation, open questions).

---

## Data and method

### 5. Data 🤖
<!-- Sources, unit of observation, period covered, keys, known gaps. Link the data fact sheet. -->
Details: [`docs/data-fact-sheet.md`](docs/data-fact-sheet.md). Source: meteolytix GmbH via opencampus.sh course; license not stated.
- **Sales:** 9,334 rows, one per (day, product group), only days with sales; 2013-07-01 – 2018-07-31. Key (`Datum`, `Warengruppe`) unique. 38 days without any sales (holidays); group 4 missing on 53 further days (2013–2016); group 6 only late Oct – early Jan (5 seasons). 31 Dec = extreme peak in group 5.
- **Weather (observed, Kiel):** 2012-01-01 – 2019-08-01, 169 days without a row (3 in sales period, 13 in test period). `Wettercode` missing on 669 days, not at random (calmer, warmer days); `Bewoelkung` missing on 10 days.
- **Kiel Week:** 9 days per year 2012–2019; 5 Kiel Weeks inside the sales period.
- **DWD weather (Kiel-Holtenau, added 2026-11-24):** measured rain (mm), sunshine (h), cloud cover, temperature min/mean/max; `0_DataPreparation/dwd_weather.csv`. Rain and temperature complete in training and test; sunshine missing on 88 test days (from 2019-05-05). Shows that a missing `Wettercode` means "no notable weather", not "dry" (23 % of those days had rain).
- **Joins:** left joins on `Datum` keep 9,334 rows.
- **Test period** 2018-08-01 – 2019-07-31 held back by the course.

### 6. Known in advance 👤
<!-- What information is available at the moment the result is needed? Everything else is leakage. -->
> **Update 2026-11-30 (Kaggle goal):** turnover only up to a cut-off date (2018-07-31 for Kaggle, the last training day in validation); no lags inside the forecast year; calendar, events and measured weather of the forecast day allowed. This replaces the t/t+1 rule below. For package 1 this means the previous-year feature must not reach past the cut-off (≥ 365 days back, or take the value from the last year before the cut-off).

**Moment of prediction (old next-day setting):** closing time of day *t*, forecast for day *t+1*.
- **Allowed:** turnover of all groups **up to and including day t**; calendar of t+1 (weekday, month, holidays, school holidays); Kiel Week dates (known well in advance); weather of t+1 – measured weather used as a stand-in for the forecast (limit: real-use results will be slightly worse).
- **Not allowed:** any turnover from day t+1 or later; aggregates that include t+1 (e.g. un-shifted rolling means, monthly totals).

**Planned features** (5 packages, owners in [`DECISIONS.md`](DECISIONS.md) 2026-11-30). Leakage check by the agent on 2026-11-30 against the rules above; ✅ = inside the boundary, ⚠️ = allowed only under the condition named.
| # | Package | Features | Known in advance? |
|---|---------|----------|-------------------|
| 1 | Previous-year baseline | Turnover of the same group one year earlier (e.g. same weekday 52 weeks back, or a mean around that date) | ✅ lies ≥ 1 year in the past. ⚠️ Any window around last year's date must end before t+1 (no window reaching into the present year). ⚠️ No value for the first year (2013-07 – 2014-06): how to fill is open. |
| 2 | Public holidays | Holiday flag(s) of t+1; bridge days; day before a holiday (and New Year's Eve, see 2026-11-23) | ✅ fixed calendar, `holiday_*`/`special_*` in `events.csv`. |
| 3 | Medium-term events (several days) | School holidays, Kiel Week, Christmas market (e.g. flag, day number within the event) | ✅ school holidays (KMK, years ahead) and Kiel Week. ⚠️ Christmas market: use only the planned dates, not yet in `events.csv`. |
| 4 | Short-term events | Football (Holstein Kiel, World Cup / Euro), handball (THW), Bootshafensommer, cruise ship calls | ✅ home games, Bootshafensommer, planned cruise calls. ⚠️ World Cup / Euro knockout games: only usable once the pairing is fixed (usually ≥ 1 day ahead – fine for t+1). ⚠️ Never use results, attendance or actual (instead of scheduled) ship calls. |
| 5 | Weather | **Decided 2026-12-03:** `rainy_day` (DWD rain ≥ 2 mm), `temp_mean` (°C), `cloud_cover` (eighths), all from DWD, in `0_DataPreparation/weather_features.csv` | ⚠️ Measured weather of the forecast day stands in for a forecast (the course provides it for the test year): results in real use will be somewhat worse. ✅ Gaps filled from neighbouring stations on the same day (no fitting). ⚠️ Any scaling fitted on training data only. |

For all packages: any effect learned from the data (e.g. mean turnover per event, target encoding, scaling) is fitted on training data only.
Leakage boundary and test-year use in the analysis plan: [`issues/001-analysis-plan-daily-forecast.md`](issues/001-analysis-plan-daily-forecast.md).

### 7. Data decisions 👤
<!-- Joins, missing values, encodings, exclusions, each with a reason. Link the entries in DECISIONS.md. -->
See [`DECISIONS.md`](DECISIONS.md), entries of 2026-11-23. Summarised in the analysis plan: [`issues/001-analysis-plan-daily-forecast.md`](issues/001-analysis-plan-daily-forecast.md).
- **Join:** sales file is the base; weather and Kiel Week are left-joined on `Datum` (9,334 rows stay 9,334). No days or zeros are added.
- **Closed days (38):** not in the data → no training, no forecast.
- **Group 4 gaps (53 days):** not in the data → treated as unknown, not as 0.
- **Group 6:** forecast only on days when seasonal bread is on sale (manager knows this in advance).
- **Kiel Week:** missing after the join → 0 (file lists only Kiel Week days).
- **Wettercode:** not used in training (669 missing, not at random). In data exploration only, "rain" = codes 60–69 (narrow, conservative); missing codes stay a separate group.
- **Weather source (2026-12-01):** model weather features only from DWD (`dwd_weather_filled.csv`); course weather columns not used in the model; Kaggle allows external data (team, 2026-12-07) ([`DECISIONS.md`](DECISIONS.md)).
- **Missing weather:** ~~filled with the previous day's value~~ – replaced 2026-12-01: gaps come as several days in a row (up to 11 days; DWD sunshine 87 days), so they are filled with measurements from neighbouring DWD stations: Dörnick for sunshine, wind, gusts, humidity, pressure; Schönhagen −0.5 for cloud cover. Result `0_DataPreparation/dwd_weather_filled.csv` (no gaps 2013-07-01 – 2019-07-30; column `gefuellt` marks filled values). [`DECISIONS.md`](DECISIONS.md) 2026-12-01, `0_DataPreparation/features/katharina-weather.ipynb`.
- **31 December peaks (group 5):** kept; a "New Year's Eve" feature will be added.
- **Days left out of training (2026-12-07):** listed in `0_DataPreparation/excluded_days.csv`, so far 2014-05-05 (unreliable, issue 003) and 2016-05-01 (special case).
- **Event calendar:** all event dates (holidays, school holidays, Kiel Week, home games, …) are kept in one file, `0_DataPreparation/events.csv` (`Datum`, `tag`, one row per day and event; tags in `EVENTS.md`), for training **and** test period. Only events with dates known in advance are added. Tags become model features (0/1 columns, "day before" flags, …) in the feature step, not in the file.
- **Holidays:** one tag per statutory holiday in Schleswig-Holstein (`holiday_*`); Christmas Eve, New Year's Eve, Easter and Whit Sunday kept apart as `special_*`.
- **School holidays:** SH dates from the KMK calendars (`school_*`), every day from first to last holiday day, weekends included.
- **Holiday features (package 2, 2026-12-01):** one 0/1 flag per open holiday / special day (`hol_*`) and per day before a holiday (`daybefore_*`), plus run-up, bridge-day and after-closure flags; built by `0_DataPreparation/thore_holiday_features.py`. Closed holidays only via their day-before flag. 1 May counts as closed; **2016-05-01 removed from training** (one-off, the only open 1 May). Flags that coincide every year (e.g. 31 Dec = Silvester = day before Neujahr) are kept only once. See [`DECISIONS.md`](DECISIONS.md) 2026-12-01.
- **Short-term event features (package 4, 2026-12-01):** one 0/1 flag each for Holstein Kiel and THW home games, Bootshafensommer, football WC/Euro days, Germany's football group games, handball WC/Euro days and Germany's handball preliminary-round games; built by `0_DataPreparation/short_term_events.py`. Germany's knockout games left out (not known a year ahead). Cruise ship calls (`cruise_call`, `cruise_call_multi`) from published Kiel call lists, `0_DataPreparation/features/cruise_calls.ipynb` (added 2026-12-07). See [`DECISIONS.md`](DECISIONS.md) 2026-12-01 and 2026-12-07.
- **Feature packages:** 5 packages with one owner each ([`DECISIONS.md`](DECISIONS.md), 2026-11-30); each package records its own data decisions here (e.g. how the previous-year baseline is filled in the first year, how rain is defined).

### 8. Checks 🤖
<!-- Checkpoints and the invariants that must hold at each (row counts, keys, date ranges, IDs, baseline). Link checks/. -->
Confirmed by the team on 2026-11-23. Run with `uv run pytest checks` ([`checks/`](checks/)). Status: only the starter check (data loads) is implemented so far.
1. **Raw data:** (`Datum`, `Warengruppe`) unique; `id` = YYMMDD·10 + group; `Umsatz` > 0 and never missing; `Warengruppe` only 1–6; dates 2013-07-01 – 2018-07-31.
2. **Join:** still 9,334 rows after the joins; `KielerWoche` only 0/1 with exactly 45 days = 1; no missing weather values after filling (from neighbouring stations, 2026-12-01).
3. **Time & leakage:** training strictly before validation; no date ≥ 2018-08-01 in training; lag features from the past only (e.g. lag-1 = previous day's turnover).
4. **Content & baseline:** group 6 only in Oct–Jan; weekdays ordered Mon–Sun; MAPE of the last-week rule is computed and plausible (> 0 %).

**Checkpoints of the analysis plan** (team, 2026-11-30; table in [`issues/001-analysis-plan-daily-forecast.md`](issues/001-analysis-plan-daily-forecast.md)): confirmed for 1 Load (all), 2 Merge (rows/key, Kiel Week = 45 days, event tags documented), 4 Split (nothing from 2018-08-01) and 5 Predictions (all). 3 Features confirmed 2026-12-07 (leakage test, cut-off check, missing values). 4 Split: time order confirmed 2026-12-07. Split-size check dropped. 6 Metrics: same rows, MAPE per group and overall, validation year only, reproducible baseline confirmed 2026-12-07. Weather check at 2 Merge: gaps filled by Katharina (2026-12-01). All checkpoints settled.

---

## Evidence and action

### 9. Experiments 🤖
<!-- Experiment cards and their status; best result so far vs. baseline. Link experiments/LOG.md. -->
Cards approved by the team on 2026-12-07 ([`DECISIONS.md`](DECISIONS.md)). They are worked through in this order; each later card changes one thing compared with the current best. Results go to [`experiments/LOG.md`](experiments/LOG.md).
**Common decision rule:** adopt if the overall validation MAPE is ≥ **0.1** points lower than the current best and no group 1–5 gets worse by more than 1 point (group 6 cannot veto). Lowered from 0.5 on 2026-12-14 (Team 11, [`DECISIONS.md`](DECISIONS.md)).
**Card 2 redefined on 2026-12-14** (Team 11): weekday, trend, day-of-year wave and last year's turnover – the month columns were replaced by the wave (card 2.1 B). All later cards were re-run on it; the table shows the new results ([`experiments/LOG.md`](experiments/LOG.md), re-run 2026-12-14).

| Card | Issue | Change | Blocked by | Status |
|---|---|---|---|---|
| 1 | [006](issues/006-end-to-end-baseline.md) | End-to-end baseline: pipeline, all checks, previous-year rule, linear regression (per group and pooled), `submission_baseline.csv` | – | done 2026-12-07 (regression baseline: one model per group) |
| 2 | [007](issues/007-previous-year-feature.md) | + previous-year feature (`prev_year_smooth` / `prev_year`; settles issue 005) | 006 | done 2026-12-08, adopted: 19.5 %; redefined 2026-12-14 (wave instead of months): 18.97 % |
| 3 | [008](issues/008-holiday-features.md) | + holiday features (package 2) | 007 | done 2026-12-14, adopted: 18.62 % on the new card 2 |
| 4 | [009](issues/009-weather-features.md) | + weather features (package 5) | 008 | done 2026-12-14, rejected: 18.64 % (no change vs card 3) |
| 5 | [010](issues/010-kiel-week.md) | + Kiel Week (package 3) | 009 | done 2026-12-14, rejected: 18.66 % (Kiel Week days 27.6 → 21.8 %) |
| 6 | [011](issues/011-gift-days.md) | + gift days: Valentine's, Mother's Day, Black Friday (package 4) | 010 | 019 on card 2; rerun on card 3 2026-12-14, rejected: 18.63 % |
| 7 | [012](issues/012-other-short-term-events.md) | + other short-term events (package 4; expected: reject) | 011 | done 2026-12-14, rejected: 19.48 % (worse) |
| 8 | [013](issues/013-school-holidays.md) | + school holidays (package 3) | 012, school-holiday tags | done 2026-12-14 (Anne's flags), rejected: 18.88 % |
| 9 | [014](issues/014-first-year.md) | First year without previous year (issue 004) | 007 | done 2026-12-14, rejected: 20.41 % (first year stays out) |
| 10 | [015](issues/015-log-target.md) | Log target (on card 3 and on card 11) | 008–014, 021 | done 2026-12-16, **both pass the rule:** 10a card 3 + log 18.27 % (−0.36; bread, croissants, cakes worse), 10b card 11 + log **17.14 %** (−0.64, every group better); base choice (card 3 or 11) open for the team |
| 11 | [021](issues/021-no-trend.md) | Card 3 without the `trend` input | 008 | done 2026-12-16, **passes the rule: 17.78 %** (−0.84, every group better; interval −1.73 to +0.06); review: accept with notes; adoption as best model pending team verdict |
| 12 | [016](issues/016-gradient-boosting.md) | Gradient boosting | 015 | **dropped** 2026-12-15 (team), not run |
| 13 | [017](issues/017-neural-network.md) | Neural network (≤ 20 configs × 3 seeds, ~1 h CPU) | 015 | open |
| 14 | [018](issues/018-final-submission.md) | Final submission; must beat both baselines overall and per group | 017 | open |

**Week-6 homework cards** (one change to card 2 per person, `DECISIONS.md` 2026-12-14):

| Owner | Issue | Change | Blocked by | Status |
|---|---|---|---|---|
| Katharina | [019](issues/019-katharina-weather.md) | card 2 + weather (`rainy_day`, `temp_mean`, `cloud_cover`) | 007 | done 2026-12-14, rejected by rule: 19.55 % (card 2: 19.50 %); finding verdict open |
| Katharina | [020](issues/020-katharina-card2.1-calendar.md) | card 2.1: card 2 + day-of-year wave (`doy_sin`, `doy_cos`), added (A) or instead of months (B) | 007 | done 2026-12-14: B passes the rule, 18.97 % (card 2: 19.50 %; interval contains 0); verdict open. Not yet tested on card 3 |
| Katharina | – | chain of cards 3–8 replayed on card 2.1 B ([notebook](3_Model/katharina-chain-on-card2.1.ipynb)) | 020 | done 2026-12-14: ends at 18.97 % (holidays add only −0.35 there, rejected); card 3 (18.64 %) stays best. Wave + holidays 18.62 % |
| W6 | [019](issues/019-lennard-gift-days.md) | Lennard: card 2 + gift days (replaces chained card 6) | 007 | done 2026-12-14, rejected: 19.48 % |

**Best so far (validation MAPE, overall):** linear regression per group on weekday, trend, day-of-year wave, previous-year feature and holiday flags **18.62 %** (card 3 on the new card 2, re-run 2026-12-14; starting model for the next cards). **Baselines to beat** (block 4): previous-year rule 22.7 % and linear regression per group 20.5 %, overall and per group. For reference only: average per group × weekday × month 21.5 % (lag-free; used for `submission_baseline.csv`). Details: [`experiments/LOG.md`](experiments/LOG.md) 2026-12-07.

### 10. Findings 🤖
<!-- What we learned, how sure we are, and what the data cannot tell. -->
- **Baselines (card 1, accepted 2026-12-08):** without any model tricks, a forecast one year ahead is off by about 20 % on average ([`experiments/LOG.md`](experiments/LOG.md) 2026-12-07, [`baseline.ipynb`](2_BaselineModel/baseline.ipynb)). Validation year 2017-08 – 2018-07, MAPE overall:
  - linear regression per group 20.5 %;
  - average per group × weekday × month 21.5 %;
  - previous-year rule 22.7 %.

  Seasonal bread is above 50 % for every method. The average forecasts too high (+7.7 %), because it cannot see the trend. One regression for all groups is much worse (31.1 %): the groups do not share one weekday/month pattern. *How sure:* one validation year only; differences of 1–2 points within a group may be chance. First Kaggle file: `submission_baseline.csv` (average).


- **Short-term events (package 4): no trustworthy effect found** (draft, updated 2026-12-07, [`1_DatasetCharacteristics/exploratory_analyses/Lennard-short_term_events.ipynb`](1_DatasetCharacteristics/exploratory_analyses/Lennard-short_term_events.ipynb), training split only). Cruise ship calls: no effect on 187 call days (all groups within ±2 %), and more ships do not mean more turnover. Bootshafensommer days look +21–43 % higher for bread, rolls and croissants, but Thursdays/Sundays of the same weeks are almost as high (placebo check): it is the summer holiday season, not the festival. Football tournament days look lower (rolls −12.7 %), but the same window in years without a tournament is lower too (−10.4 %). Home games of Holstein Kiel / THW: no clear effect (72 / 88 days). Handball results not trustworthy (comparison reaches into Christmas). Limits: few events, weather not controlled, branch location unknown.

### 11. Recommendation 👤
<!-- What the decision-maker should do, under which conditions. Signed off by the team. -->

---

## Open questions
<!-- Parking lot. Each item names who resolves it. -->
- ~~**Which short-term event features go into the model (package 4)**~~ **Answered 2026-12-14 by cards 6 and 7: none.** Gift days change nothing overall and make confectionery worse on the gift days (card 6, also card 019); the other 14 flags make the forecast worse by 0.84 points (card 7). See [`DECISIONS.md`](DECISIONS.md) 2026-12-14 (confirmed by Thore Pingpank).
- **Staffing:** could the same forecast support staff planning? Parked; later use. *Resolves: team.*
- **Current practice:** how does the branch decide baking quantities today without a model? Unknown; the naive rule "same weekday last week" serves as stand-in reference (block 4). *Resolves: team, if instructors can tell.*
- **Rain / dry for hypotheses 1 and 3:** DWD rain amount (`Niederschlag_mm`) is now available and has no gaps in training or test. The Wettercode-based flag used for hypothesis 1 (DECISIONS 2026-11-24, missing code = dry; no clear effect on croissants) counts 23 % of missing-code days as dry although DWD measured rain. Define "rainy day" from DWD (threshold, e.g. > 0 mm or ≥ 1 mm?) and redo the rain explorations? *Resolves: team.*
- **Data split:** decided 2026-11-30 with the Kaggle goal: train 2013-07-01 – 2017-07-31, validate 2017-08-01 – 2018-07-31 (one year ahead).
- **Kaggle rules:** external data is allowed (team, 2026-12-07). Still to look up: submissions per day and selection of the final submission, deadline, whether MAPE is computed over all rows. *Resolves: team.*

## Decision log
See `DECISIONS.md`.
