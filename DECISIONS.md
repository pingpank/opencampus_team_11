# Decisions

Newest first. One entry per decision taken at a stop point.

## 2026-12-16: "Card 3 without trend" becomes card 11; later cards move up by one
**Canvas block:** 9
**Decision:** The no-trend card (issue 021) is card 11. Gradient boosting becomes card 12 (issue 016), the neural network card 13 (issue 017), the final submission card 14 (issue 018). Issue file numbers stay unchanged; card and issue numbers differ, as before (card 1 = issue 006). References updated in `CANVAS.md`, `experiments/CARDS-DRAFT.md`, the issue files, `experiments/LOG.md` and the code comments.
**Reason:** keep one running card number per experiment instead of naming the card after its issue file.
**Decided by:** Team 11. Whether card 11 becomes the new best model is still open (team).

## 2026-12-15: Gradient boosting (card 12) is not tested
**Canvas block:** 9
**Decision:** Card 12 (gradient boosting, issue 016) is dropped and not run. The next model step after the linear cards is the neural network (card 13); the final submission (card 14) depends only on it.
**Reason:** *to be added by the team.*
**Decided by:** Team 11 (2026-12-15; recorded 2026-12-16).

## 2026-12-14: First year stays out of training (card 9, closes issue 004)
**Canvas block:** 7, 9
**Decision:** Training keeps starting on 2014-06-30 (option A of issue 004); the provisional decision of 2026-12-03 becomes final for the linear model. Card 3 (18.62 %) stays the best model.
**Reason:** Card 9 kept the first year with a `no_prev_year` flag (option C) on the redefined card 3: 20.41 % overall (+1.79 points; 95 % interval +1.15 to +2.48), croissants +5.60, rolls +2.78, so it fails the rule (0.1 points and the 1-point group limit). Turnover fell in a step in 2015/16; with the high first year the straight trend line gets steeper and the validation year is forecast too low.
**Alternatives considered:** B (fill with a typical value) and D (two models): not run, chosen by Lennard Goronzy before the result. A different trend description (level per year) with the first year: open, would be a new card.
**Decided by:** the team rule; result accepted by Lennard Goronzy.

## 2026-12-14: Decision rule lowered from 0.5 to 0.1 points
**Canvas block:** 9
**Decision:** From now on a card is adopted if its overall validation MAPE is **at least 0.1 points lower** than the current best (before: 0.5) and no group 1–5 gets worse by more than 1 point (unchanged); group 6 cannot veto (unchanged). Stored once in `2_BaselineModel/pipeline.py` (`ADOPT_POINTS`, `GROUP_LIMIT`, `passes_rule`), checked by `checks/test_pipeline.py`. All cards were re-run under it (`experiments/LOG.md` 2026-12-14, re-run).
**Reason:** On the new card 2 (entry below) the holidays improve the forecast by 0.35 points, which the 0.5 rule would have rejected, although they clearly help on holiday days.
**Note:** The change was made after the results of card 2.1 and the chain replay were known. The bootstrap intervals of single cards are about ±0.1 to ±0.5 points wide, so a gain of 0.1 points alone may be chance. Under the new rule the verdicts of cards 3–8 and the week-6 cards are the same as before.
**Alternatives considered:** Keep 0.5 (then the new chain ends without holidays at 18.97 %); keep card 2 with months instead.
**Decided by:** Team 11

## 2026-12-14: Card 2 redefined: day-of-year wave instead of month columns (card 2.1 B)
**Canvas block:** 9
**Decision:** Card 2 keeps its name but now uses weekday, trend, the day-of-year wave (`doy_sin`, `doy_cos`) and last year's turnover (`mixed`) – the 11 month columns are dropped (card 2.1 variant B, `issues/020-katharina-card2.1-calendar.md`). Defined once in `pipeline.py` (`CARD2_CALENDAR`); every later card builds on it. Card 1 keeps the month columns. The old card 2 stays reproducible (`lr_prev_year(..., calendar=BASELINE_INPUTS)`, chain base `card2_months`).
All notebooks built on card 2 were re-run (cards 2–8, Lennard's gift days, Anne's school vacations, Katharina's weather, card plots); each got a note at the top, and their recorded MAPE files were re-recorded.
**Reason:** Card 2.1 B was 0.52 points better than the old card 2 (19.50 → 18.97 %), in every group. With holidays on top: 18.62 % (before: 18.64 %).
**Alternatives considered:** Keep months (card 3 18.64 %); wave added to the months (variant A, 19.42 %).
**Decided by:** Team 11


## 2026-12-14: Week-6 homework: one change to the linear model per person; Katharina takes weather
**Canvas block:** 9
**Decision:** Following the course's week-6 homework, each team member adds one change to the best linear card so far (card 2, 19.50 %) in their own card and notebook (`3_Model/<name>-<change>.ipynb`, card file with the name in it, own Kaggle file).
- **Katharina Helzel:** card 2 + weather features (`rainy_day`, `temp_mean`, `cloud_cover`, package 5): `issues/019-katharina-weather.md`, team-default decision rule against card 2.
- Thore, Anne and Lennard add their own line when they pick their change.

**Reason:** Course homework, week 6. The weather features were built in week 4 but not yet tested in a model.
**Alternatives considered:** Weekday × product group (already covered, since every group has its own regression); day of year (sin/cos) instead of month.
**Decided by:** Katharina Helzel (own change and rule). How these parallel cards relate to the chained order of 2026-12-07 (issue 009 is the chained weather card) is for the team to settle.
## 2026-12-14: No short-term event flags in the model (cards 6 and 7)
**Canvas block:** 9, open questions
**Decision:** None of the 17 short-term event flags of package 4 go into the model: not the gift days (card 6, issue 011) and not the other 14 (home games, tournaments, cruise calls, Bootshafensommer, Kiel.Lauf, Kieler Umschlag, election Sundays, clock changes; card 7, issue 012). This answers the canvas open question "which short-term event features go into the model". Card 3 (18.64 %) stays the best model.
**Reason:** Both cards fail the common rule, run on top of card 3 (`experiments/LOG.md` 2026-12-14). Card 6: 18.63 % (−0.01; interval −0.07 to +0.05), and confectionery on the gift days gets worse (21.6 → 47.8 %), as in card 019. Card 7: 19.48 % (+0.84; interval +0.40 to +1.32), croissants +1.54; football tournament days worst (22.1 → 28.1 %), because the learned "effect" copies the season of earlier tournaments, as the exploration's placebo checks predicted.
**Alternatives considered:** Keeping single flags that helped on their own days (THW home games, Bootshafensommer, −0.2 points there): too small to matter and not tested alone.
**Decided by:** the common rule the team approved on 2026-12-07; confirmed by Thore Pingpank, 2026-12-14.

## 2026-12-14: Gift days not used as model input (card 019, Lennard)
**Canvas block:** 9, 10
**Decision:** The flags `valentines_day`, `mothers_day`, `black_friday` are not added to the model. Card 2 (19.50 %) was the reference for this card; card 3 (18.64 %, adopted the same day in parallel) is now the best. The result of card 019 (`experiments/LOG.md` 2026-12-14) is accepted.
**Reason:** Card rule (issue 011): needs ≥ 0.5 points below card 2; got 19.48 % (−0.01; 95 % interval −0.07 to +0.05). On the gift days themselves the confectionery forecast got worse (23.9 → 47.5 % on 3 days): three training days per gift day are too few for a stable effect.
**Alternatives considered:** Flags for confectionery only; judging the card on the gift days alone (not done: rule fixed beforehand).
**Decided by:** the card's rule; result accepted by Lennard Goronzy.

## 2026-12-14: Week 6, one card each: who takes which change
**Canvas block:** 9
**Decision:** Each person adds one card on top of card 2 (validation MAPE 19.50 %), with their own notebook, Kaggle file and log entry. Cards run in parallel, each measured against the best linear card so far.

| Person | Change | Card file |
|---|---|---|
| Lennard Goronzy | + gift days (`valentines_day`, `mothers_day`, `black_friday`), all groups; rule of issue 011 | [issues/019-lennard-gift-days.md](issues/019-lennard-gift-days.md) |
| Anne Eilrich | + four school-vacation indicators, all groups | [issues/019-anne-school-vacation.md](issues/019-anne-school-vacation.md) |

(Each person adds their own row.)
**Reason:** Course task week 6. Lennard built feature package 4 (short-term events); the gift days are its only events with an effect we trust.
**Alternatives considered:** Lennard: season as 2 yearly waves instead of month columns; weekend × winter interaction (`docs/test-ideen.md`).
**Decided by:** Lennard Goronzy (own row)

## 2026-12-14: Holiday features adopted (card 3)
**Canvas block:** 9
**Decision:** The model gets the 21 holiday flags from `0_DataPreparation/thore_holiday_features.py` (`hol_*`, `daybefore_*`, `dtnh_2`, `dtnh_3`, `bridge_day`, `after_closed_day`) on top of card 2. New best model: 18.64 % overall on the validation year (card 2: 19.50 %); on holiday-related days 20.74 % (card 2: 28.38 %). It is the starting point for the next cards (`experiments/LOG.md` 2026-12-14, `3_Model/card3_holidays.ipynb`).
**Reason:** It passes card 3's decision rule (issue 008): 0.85 points better overall, and no group 1–5 worse by more than 1 point (croissants +0.31 is the worst). The bootstrap interval over the weeks of the validation year (−1.58 to −0.25 points) stays below 0.
**Alternatives considered:** Keep card 2. Dropping the flags that do not help (`dtnh_2`, `dtnh_3`, slightly worse on their days) was not tested. `daybefore_reformationstag` is kept although it cannot be learned yet (holiday in SH only since 2018).
**Decided by:** Thore Pingpank

## 2026-12-14: Card 3 adds school-vacation features to card 2
**Canvas block:** 9
**Decision:** Anne's parallel week 6 card 3 starts from card 2 (`mixed`: previous-year smooth for groups 1–5, single previous-year value for group 6) and adds four school-vacation indicators: Easter / Spring, Summer, Autumn and Christmas. Dates outside a school vacation are the reference (all four indicators are 0). Vacation type is kept separate rather than collapsed into one flag. The indicators come from `0_DataPreparation/anne-school-vacation-features.csv`.
**Decision rule:** adopt the extension if overall validation MAPE is at least 0.5 points lower than card 2 and no group 1–5 gets worse by more than 1 point; group 6 is reported but cannot veto, following the approved experiment rule.
**Reason:** The feature contains distinct holiday periods with different durations and timing; separate indicators let the model estimate their effects independently. The validation year remains untouched during feature construction.
**Alternatives considered:** one binary flag for any school vacation; using the numeric vacation code as a continuous input.
**Decided by:** Anne Eilrich (card 3 feature encoding and rule, following the team-approved threshold).

## 2026-12-08: Card 1 result accepted
**Canvas block:** 9, 10
**Decision:** The result of card 1 (issue 006, `experiments/LOG.md` 2026-12-07) is accepted. The baseline MAPEs in `experiments/baseline_mape.csv` are the reference values for all later cards. The finding is added to canvas block 10.
**Reason:** All 70 checks pass. The review found no blocking issue: no leakage, and all methods are scored on the same 1,841 validation rows. Its one note is that a single validation year cannot separate differences of 1–2 points from chance.
**Alternatives considered:** Redo with a bootstrap interval first.
**Decided by:** Katharina Helzel
## 2026-12-08: Previous-year feature adopted: single day for seasonal bread, smoothed for groups 1–5 (card 2)
**Canvas block:** 9
**Decision:** The model gets last year's turnover as an input: `prev_year` for group 6 and `prev_year_smooth` for groups 1–5. This settles issue 005 (option B). New best model: 19.50 % overall on the validation year (card 1: 20.48 %).
**Reason:** It follows card 2's decision rule (issue 007): all three variants pass, and this one has the lowest overall MAPE. The group-6 choice rests on one season of 56 days and could be chance.
**Alternatives considered:** `prev_year_smooth` for all groups (19.65 %); `prev_year` for all groups (19.73 %); aligning by stage of the season (issue 005, option C) was not tested.
**Decided by:** the rule the team approved on 2026-12-07. The agent chose to fill the one empty `prev_year_smooth` value (2015-01-06, group 6) with `prev_year` of the same row.

## 2026-12-07: Regression baseline = one linear regression per product group; success criterion unchanged
**Canvas block:** 4
**Decision:**
- The linear-regression baseline is the version with **one model per product group** (weekday + month + trend). It is also the starting model for card 2. Validation MAPE: 20.48 % overall (`experiments/LOG.md`, card 1).
- The success criterion stays as in canvas block 4: the final model must beat the **previous-year rule** and **this linear regression**, overall and in every product group (group 6 with a caveat). The lag-free average (group × weekday × month, 21.49 %) is reported for reference, but it is not a third bar to beat.

**Reason:** The per-group model is 10.6 points better overall than one model for all groups. It is worse only for croissants (+1.8) and cakes (+1.2), differences that a single validation year cannot clearly separate from chance.
**Alternatives considered:** One model for all groups; the better of the two per group as the bar; the average as an additional bar.
**Decided by:** Katharina Helzel

## 2026-12-07: Lag-free average baseline added; first Kaggle file uses it
**Canvas block:** 4
**Decision:** Besides the two baselines of the analysis plan (previous-year rule, linear regression), card 1 computes a third, lag-free forecast: the average training turnover per product group, weekday and month. `2_BaselineModel/submission_baseline.csv` is made from it.
**Reason:** The test year has no sales, so the submission cannot use recent sales. The simplest forecast that respects this is a plain average by group, weekday and month.
**Alternatives considered:** The submission from the per-group linear regression.
**Settled 2026-12-07:** the regression baseline is the per-group version; the average is for reference only (entry above).
**Decided by:** Katharina Helzel

## 2026-12-07: Experiment cards approved (issues 006–018)
**Canvas block:** 9
**Decision:** The 13 experiment cards from `experiments/CARDS-DRAFT.md` are published as `issues/006-…` to `issues/018-…` and listed in canvas block 9.
- **Order:** the cards are chained (each feature card builds on the previous best), not run in parallel.
- **Common decision rule:** adopt if the overall validation MAPE is at least 0.5 points lower than the current best and no group 1–5 gets worse by more than 1 point. Group 6 is reported but cannot veto.
- **Card 1:** fits the linear-regression baseline in both versions, one model per product group and one model for all groups; the better one becomes the regression baseline.
- **Neural network (card 13; card 12 until 2026-12-16):** at most 20 configurations × 3 seeds, CPU, about 1 hour. Search space: 1–3 layers of 16–128 units, learning rate 1e-4 – 1e-2 (log scale), dropout 0–0.3. Early-stopping patience 20. Every run is logged in `experiments/nn_runs.csv`.

**Reason:** Changing one thing per card shows what each change does to the MAPE. A fixed rule and a fixed tuning budget, set before any result is known, stop us from keeping changes that only look better by chance.
**Alternatives considered:** Feature cards in parallel plus a combining card; a lower bar for weather; judging Kiel Week and gift days on their own days only; a smaller or open NN budget.
**Decided by:** Team 11 (order, rule, both regression versions, NN budget as proposed by the agent).

## 2026-12-07: 2014-05-05 counts as unreliable and is left out of training
**Canvas block:** 7
**Decision:** All five rows of Monday 2014-05-05 are left out of training (issue 003). Days like this are collected in `0_DataPreparation/excluded_days.csv`, removed by `excluded_days.py` and checked by `checks/test_excluded_days.py`. The raw data stays untouched. The previous-year features ignore `unreliable` days too and use the neighbouring weeks instead (25 rows from April/May 2015 changed; validation and test rows unchanged).
**Reason:** There are no sales for the weekend before, and the turnover is 2.8 to 4.1 times a usual Monday. It probably includes the weekend's sales.
**Alternatives considered:** Keep the day; spread the turnover over 3–5 May; keep it with a flag feature.
**Decided by:** Team 11 (leave out). The agent proposed the structure of the list.

## 2026-12-07: External data is allowed on Kaggle
**Canvas block:** 5
**Decision:** DWD weather and the event calendar stay in as model inputs. This settles the open point of the weather decision of 2026-12-01.
**Reason:** The team confirmed that the competition allows external data.
**Alternatives considered:** Course weather file as fallback (no longer needed).
**Decided by:** Team 11

## 2026-12-07: Checkpoint 6 (metrics): same rows, MAPE per group and overall, validation year only, reproducible baseline
**Canvas block:** 8
**Decision:** The model and both baselines must be scored on exactly the same rows. MAPE is reported for each of the six product groups and overall. Every reported MAPE is computed on the validation year only (2017-08-01 – 2018-07-31); the training MAPE may be used to spot overfitting, but is not reported as a result. Each run must give the recorded MAPE of both baselines (recorded in `experiments/LOG.md` once the baselines exist); after a deliberate change the new value is recorded.
**Reason:** If one of them skips difficult days, its MAPE looks better and the comparison is not fair. An overall value alone can hide a weak group, and the model must beat both baselines in every group (2026-11-17). The training MAPE looks too good if the model overfits. If the baseline MAPE changes unexpectedly, the data, the split or the formula has changed, and earlier comparisons are no longer valid.
**Alternatives considered:** No check.
**Decided by:** Team 11

## 2026-12-07: Checkpoint 4 (split): time-order check kept, split-size check dropped
**Canvas block:** 8
**Decision:** The latest training date must be before the earliest validation date (training up to 2017-07-31, validation from 2017-08-01).
**Reason:** If validation days slip into training (e.g. through a random split), the model has already seen the answers and its MAPE looks too good. The leakage test checks features, not which rows are used for training.
**Alternatives considered:** Also checking the split sizes: dropped, because the training size is not final (issue 004) and the row count is already checked after the joins.
**Decided by:** Team 11

## 2026-12-07: Checkpoint 3 (features): leakage test, cut-off check and missing-values check kept
**Canvas block:** 8
**Decision:** Three feature checks are kept (analysis plan, `issues/001-analysis-plan-daily-forecast.md`):
- **Leakage test:** replacing all turnover after the cut-off with nonsense values must not change any feature of the forecast year.
- **Cut-off check:** the previous-year features may only use turnover up to 2017-07-31 (rows up to 2018-07-31) or up to 2018-07-31 (Kaggle test rows).
- **Missing-values check:** no feature may have an empty value, except where documented (so far: `prev_year_smooth` in one training row of group 6).

**Reason:** The cut-off check is kept because Katharina was not sure whether the previous-year feature is implemented correctly. Empty values can crash the model or silently drop rows, and Kaggle needs a forecast for every row.
**Alternatives considered:** Leakage test only (the cut-off check looks for the same mistake, but also shows which date caused it).  Spot checks of previous-year values against the raw sales: dropped, because a one-off recalculation on 2026-12-07 matched all 9,339 rows.
**Decided by:** Team 11

## 2026-12-07: Seven more short-term events added (package 4)
**Canvas block:** 5, 7
**Decision:** New tags / features `kieler_umschlag`, `mothers_day`, `valentines_day`, `election_sunday`, `dst_start`, `dst_end`, `black_friday` (2013–2019; dates and sources in `0_DataPreparation/EVENTS.md`, checked by `checks/test_short_term_events.py`). Kieler Umschlag 2016 and 2017 are derived from its fixed rule (Thu–Sun up to the 1st Sunday of March), the other years are confirmed. Shopping Sundays and the CSD parade are **not** added: no complete date list for 2013–2019.
**Reason:** Events that may raise (city-centre crowds, gift days) or lower (one hour less on the spring clock change, elections) sales. All dates are fixed months or years ahead. 1 May stays in the holiday package (package 2).
**Alternatives considered:** Adding shopping Sundays / CSD only for the years found – rejected, because the missing years would count as normal days and blur the comparison.
**Decided by:** Lennard Goronzy

## 2026-12-07: Kiel.Lauf added (package 4)
**Canvas block:** 5, 7
**Decision:** New tag / feature `kiellauf`: the race Sunday of the Kiel.Lauf city run (start and finish in the city centre), 2013–2019, one day per year (dates and sources in `0_DataPreparation/EVENTS.md`). Built like the other short-term events by `short_term_events.py` and checked by `checks/test_short_term_events.py`.
**Reason:** Thousands of runners and spectators in the city centre on one Sunday may change bakery sales. The date is fixed many months ahead (known in advance).
**Alternatives considered:** Also tagging the Saturday before (registration / kids' runs) – not done, no reliable source on side events per year.
**Decided by:** Lennard Goronzy

## 2026-12-07: Cruise ship calls added (package 4)
**Canvas block:** 5, 7
**Decision:** Cruise calls are taken from the yearly Kiel call lists of kreuzfahrtschiffehamburg.de (2013–2019), parsed by `0_DataPreparation/features/cruise_calls.ipynb` into `cruise_calls_kiel.csv` (963 calls on 644 days). Two new tags / features: `cruise_call` (at least one ship, counted on the arrival day) and `cruise_call_multi` (two or more ships). All berths are kept. This replaces "cruise ship calls parked" of 2026-12-01.
**Reason:** The lists give date, ship and berth per call. The 2019 list is dated 27.07.2018, so it is the schedule known before the test year (known in advance). They cover about 95 % of the official totals.
**Alternatives considered:** Number of ships as a count feature; only city-centre berths (Ostseekai, Norwegenkai) – not chosen because the branch location is unknown; can be tested later from the CSV.
**Decided by:** Lennard Goronzy

## 2026-12-01: Short-term event features (package 4): tags, Germany group games only, cruise ships parked
**Canvas block:** 6, 7
**Decision:** Short-term event features are built by `0_DataPreparation/short_term_events.py` (explored in `1_DatasetCharacteristics/exploratory_analyses/Lennard-short_term_events.ipynb`, checked by `checks/test_short_term_events.py`):
- New tags in `events.csv`: `bootshafensommer`, `football_tournament` (WC 2014, Euro 2016, WC 2018), `football_germany_group`, `handball_tournament` (men's WC/Euro, January 2014–2019), `handball_germany_group`. Together with the existing `match_holstein` and `match_thw` they become one 0/1 column each, same day only.
- Germany's games count only in the **group stage / preliminary round** (fixed at the draw, about half a year ahead). Main-round and knockout games are left out, because whether Germany plays them depends on results – not known a year ahead.
- The football flags are kept although there is no football tournament in the test year: they can absorb a tournament effect in the training summers instead of the model carrying it into summer 2019 (control for a confounder).
- **Cruise ship calls parked:** no day-by-day list for 2013–2019 was found (only season totals); added to Open questions in CANVAS.md.
**Reason:** Only dates known in advance may be used (2026-11-30). One flag per event keeps the effects separate; the exploration decides on use (see Open questions).
**Alternatives considered:** All Germany games incl. knockout (leakage); every tournament day only; a cruise-season flag as stand-in (mostly the same as the month).
**Decided by:** Lennard Goronzy
## 2026-12-03: Previous-year features (package 1): single day and smoothed, event days left out, one cut-off-safe column each
**Canvas block:** 6, 7
**Decision:** Two previous-year features are built in `0_DataPreparation/features/katharina-previous-year.ipynb`, Part 3. They are saved as `0_DataPreparation/previous_year_features.csv`, one row per training row from 2014-06-30 and per Kaggle test id. Which one goes into the model is decided in the model step.

| Column | Rule |
|---|---|
| `prev_year` | Turnover of the same group on the same weekday 52 weeks (364 days) earlier. If that day was not a normal day: the mean of the normal days one week before and after, widening to ±2 weeks and so on, up to ±4 weeks. |
| `prev_year_smooth` | Always the mean of the normal days among the same weekday 50–54 weeks earlier (±2 weeks, up to 5 values). |

- A day is **not normal** if it is a public holiday (`holiday_*`), a special day (`special_*`) or a Kiel Week day (`kiwo`), or if the group has no turnover that day. Football and handball matches are **not** excluded.
- **One column for both runs, always safe:** a row may only use turnover from before its own forecast year.
  - Rows up to 2018-07-31: turnover up to 2017-07-31.
  - Kaggle test rows: turnover up to 2018-07-31.
  - This replaces the earlier two-column version (`prev_year_kaggle` / `prev_year_valid`).
  - Cost: in the final Kaggle model, the last validation day 2018-07-31 uses the week before instead of 2017-08-01, and the smoothed value loses its "after" weeks for the last ~2 weeks of the validation year.

**Reason:**
- **Events left out:** event days push monthly means up by as much as 25 % (cakes in December). Kiel Week raises June rolls by 12 % and croissants by 14 %. Event effects belong to the event flags of packages 2 and 3; leaving them in would count them twice. Moving holidays and closed days also make a single day 52 weeks back misleading.
- **Smoothed version:** a single day carries a lot of chance. Used directly as a forecast for the validation year, the smoothed value has a clearly lower MAPE for groups 1–5 than the single day: bread 25.0 → 19.7 %, confectionery 30.0 → 24.2 %. For seasonal bread it is worse (48.4 → 58.4 %), because its season starts on different days each year.
- **One column:** it can be used in both runs without mixing up columns, and it differs from the exact version in only a few rows.

**Alternatives considered:**
- Keep all days.
- Use the median instead of the mean.
- Also exclude matches.
- Two columns per cut-off.
- Smoothing windows of ±1 or ±4 weeks.

**Decided by:** Katharina Helzel: exclude events and which tags count; use the mean of the weeks before and after; one always-safe column; add a smoothed version over ±2 weeks. The agent chose the widening up to ±4 weeks for the single-day value.

## 2026-12-03: Calendar features (package 1); first year left out for now
**Canvas block:** 6, 7
**Decision:** Calendar features are saved as `0_DataPreparation/calendar_features.csv` (built in `0_DataPreparation/features/katharina-previous-year.ipynb`, Part 1), one row per day:

| Feature | Encoding |
|---|---|
| `wd_Mon` … `wd_Sun` | one-hot, 7 columns of 0/1 |
| `month_01` … `month_12` | one-hot, 12 columns of 0/1 |
| `doy_sin`, `doy_cos` | day of year as a point on a circle (sin/cos of 2π · day / 365.25) |
| `trend` | years since 2013-07-01 |

- All one-hot columns are kept. A linear regression drops one column per block in the model step.
- **First year left out (provisional):** the file starts on 2014-06-30. It is the first day whose day 52 weeks earlier has sales data. This drops 356 training days (2013-07-01 – 2014-06-29). Alternatives are listed in `issues/004-first-year-without-previous-year.md`.

**Reason:** The previous-year feature has no value in the first year. Leaving that year out is the simplest choice until the options can be compared on the validation year.

**Alternatives considered:** fill with a typical value; empty value plus flag; two models (see issue 004).

**Decided by:** Katharina Helzel (leave out first year, add calendar features). The agent chose the encodings (one-hot, sin/cos, trend), which the user can change.

## 2026-12-03: Weather features (package 5): rainy_day (≥ 2 mm), mean temperature, cloud cover
**Canvas block:** 6, 7
**Decision:** The model gets three weather features, saved as `0_DataPreparation/weather_features.csv`. The file has one row per day, 2013-07-01 – 2019-07-30. It is built in `0_DataPreparation/features/katharina-weather.ipynb`, Part 3, from `dwd_weather_filled.csv`.

| Feature | Encoding |
|---|---|
| `rainy_day` | 1 if DWD rain `Niederschlag_mm` ≥ 2 mm, else 0 (28 % of training days, 22 % of test days) |
| `temp_mean` | DWD mean temperature `Temperatur_dwd`, °C, unchanged |
| `cloud_cover` | DWD cloud cover `Bewoelkung_dwd`, eighths 0–8, unchanged |

- **Not used:** sunshine, humidity, wind, gusts, air pressure.
- **No scaling in this file.** Any scaling is fitted on training data only, in the model step.

**Reason:** In the training years (2013-07 – 2017-07), weather changes turnover by only a few percent beyond month and weekday (Part 2).
- **Cut-off for `rainy_day`:** of the cut-offs compared (0.1, 1, 2, 5 mm), ≥ 2 mm showed a clear drop in the most groups. Rainy days sell less than comparable days: bread −2.8 %, croissants −2.4 %, cakes −5.0 %; mean of groups 1–5 −2.0 %.
- **Temperature:** it has the strongest raw link (rho 0.65 croissants, 0.59 rolls). Mean, max and min behave almost identically, so only the mean is used.
- **Cloud cover:** clear days sell slightly more rolls and croissants within the same month (adjusted rho −0.08).

**Alternatives considered:**
- Rain amount in mm.
- Cut-offs 0.1, 1 or 5 mm.
- Maximum temperature.
- Sunshine instead of cloud cover.

**Decided by:** Katharina Helzel (cut-off and feature list); the agent chose the mean temperature over max/min, which the user can change.

## 2026-12-01: Weather features come only from DWD; course weather not used in the model
**Canvas block:** 5, 7
**Decision:** All weather features are taken from the filled DWD data (`0_DataPreparation/dwd_weather_filled.csv`). The weather columns of the course file `wetter.csv` (`Temperatur`, `Bewoelkung`, `Windgeschwindigkeit`, `Wettercode`) are not used in the model. **Fallback:** if the Kaggle rules do not allow external data, the course file is used instead.
**Reason:**
- DWD has no gaps in 2013-07-01 – 2019-07-30. The course file has none of its weather on 13 test days, mostly several in a row.
- DWD has clear units (course wind looks like km/h although documented as m/s) and more variables (rain in mm, sunshine, max/min temperature).
- Both describe the same place (temperature correlation 0.987).
- Using both for the same quantity would say the same thing twice (collinearity).

**Alternatives considered:** Course file only; course file with gaps filled from DWD; both sources side by side.
**Open:** whether Kaggle allows external data. The team should use the same weather source in all notebooks.
**Decided by:** Katharina Helzel

## 2026-12-01: DWD gaps filled from the best-matching neighbouring station
**Canvas block:** 7
**Decision:** Gaps in the DWD Kiel-Holtenau data (2013-07-01 – 2019-07-30) are filled with the value the best-matching neighbouring DWD station measured on the same day. "Best" means the highest correlation with Kiel-Holtenau in the training years (2013-07 – 2018-07):

| Column | Filled from | Correction | Correlation | Days filled |
|---|---|---|---|---|
| `Sonnenschein_h` | Dörnick (06163) | – | 0.974 | 87 |
| `Wind_mittel` | Dörnick | – | 0.871 | 23 |
| `Wind_boe_max` | Dörnick | – | 0.922 | 21 |
| `Luftfeuchte` | Dörnick | – | 0.961 | 38 |
| `Luftdruck` | Dörnick | – | 0.999 | 26 |
| `Bewoelkung_dwd` | Schönhagen (05930) | −0.5 eighths, kept within 0–8 | 0.851 | 36 |

- Temperature and rain have no gaps; snow depth is not filled and not used.
- The result is saved as `0_DataPreparation/dwd_weather_filled.csv`, with a column `gefuellt` naming the filled columns per day (124 days have at least one filled value). `dwd_weather.csv` stays unchanged.
- Made in `0_DataPreparation/features/katharina-weather.ipynb`.

**Reason:** These stations had values on all gap days and the closest match per variable. The Leuchtturm Kiel lighthouse is windier, at +4.4 m/s. Schönhagen reports on average 0.49 eighths more cloud than Kiel, hence the −0.5 correction. Dörnick's offsets are small (at most 0.6 in the variable's unit), so none is corrected.
**Alternatives considered:** Leuchtturm Kiel for sunshine (correlation 0.977, but +0.5 h offset); offset correction for every variable; Open-Meteo reanalysis.
**Decided by:** Katharina Helzel

## 2026-12-01: Missing weather not filled with the previous day's value; fill from neighbouring DWD stations
**Canvas block:** 7
**Decision:** Missing weather values are **not** filled with the previous day's value. This replaces the forward-fill rule of 2026-11-23. Instead, gaps are to be filled with real measurements from neighbouring DWD stations, e.g. Schönhagen (Ostseebad, 30 km) or Dörnick (28 km). Which station fills which column is decided after checking how closely each station tracks Kiel-Holtenau in the training years (`0_DataPreparation/features/katharina-weather.ipynb`).
**Reason:** The gaps usually come as several days in a row, mostly in the test year. Examples: 6 days without any course weather (2018-09-15 – 09-20); cloud cover missing for up to 11 days (2017-10-30 – 11-09); DWD sunshine missing for 87 days (2019-05-05 – 07-30). Forward fill would repeat the same weather for days or weeks. The course file and DWD Kiel-Holtenau are mostly missing on the same days, so they can hardly fill each other (except temperature, where DWD has no gaps).
**Alternatives considered:** Forward fill (previous day's value); Open-Meteo reanalysis (modelled, not measured; kept as fallback); dropping columns with gaps.
**Open:** whether Kaggle allows external data (DWD) at all.
**Decided by:** Katharina Helzel

## 2026-12-01: Holiday features (package 2): one flag per tag, 1 May closed, 2016-05-01 out of training
**Canvas block:** 6, 7
**Decision:** Holiday features are built by `0_DataPreparation/thore_holiday_features.py` (explained in `0_DataPreparation/features/thore_holiday_features.ipynb`, checked by `checks/test_holiday_features.py`):
- One 0/1 flag per holiday / special day on which the bakery is open (`hol_*`), one flag for the calendar day before each holiday / special day (`daybefore_*`), run-up flags 2 and 3 days before a holiday (`dtnh_2`, `dtnh_3`), `bridge_day` and `after_closed_day`. No grouped version.
- Closed holidays (Neujahr, Karfreitag, Maifeiertag, 1st and 2nd Christmas Day, Reformationstag) get no same-day flag, because they have no sales rows; their effect is in the `daybefore_*` flags.
- **Maifeiertag counts as closed**, because the bakery is closed on 1 May in the period we predict.
- **2016-05-01** (Sunday; the only 1 May with sales, 5 rows) is removed from the training data as a one-off special case (`drop_special_training_days`). Training has 9,329 rows instead of 9,334. The raw data stays untouched.
- If a day already has a `hol_*` flag, the `daybefore_*` flag of the next holiday is not created, because both would be 1 on exactly the same days every year (perfect collinearity). Removed: `daybefore_neujahr` (= `hol_silvester`), `daybefore_weihnachten_1` (= `hol_heiligabend`), `daybefore_ostermontag` (= `hol_ostersonntag`), `daybefore_pfingstmontag` (= `hol_pfingstsonntag`), and `daybefore_weihnachten_2` (25 Dec is closed).
**Reason:** The holiday effects are large and come back every year (exploration `thore-holidays.ipynb`), so one flag per holiday is worth the small number of examples (about 5 per flag). Flags that are always 1 together cannot be separated by a linear regression.
**Alternatives considered:** Grouped flags (any open holiday, any day before); "last open day before a closure" as one shared column (dropped: it is exactly the sum of existing flags); keeping 2016-05-01 without a flag.
**Decided by:** Thore Pingpank

## 2026-11-30: Goal is the Kaggle competition – forecast a whole year ahead
**Canvas block:** 1, 4, 6
**Decision:** The project's goal is the course Kaggle competition: forecast daily turnover per product group for 2018-08-01 – 2019-07-31 without any turnover from that year. Consequences:
- **Known in advance** (replaces 2026-11-17): turnover only up to a cut-off date. That is 2018-07-31 for Kaggle; in validation it is the last training day. No "yesterday" or "last week" lags. Calendar, events and measured weather of the forecast day stay allowed.
- **Baselines** (replaces the last-week rule of 2026-11-17 and 2026-11-23): (1) previous-year rule, the same weekday 52 weeks earlier, or 104 weeks if that is after the cut-off, going back further in steps of one week if there is no value; (2) linear regression. Success criterion unchanged: beat both on MAPE, overall and in every group.
- **Validation:** one whole year ahead. Train 2013-07-01 – 2017-07-31, validate 2017-08-01 – 2018-07-31.
- The next-day forecast for the branch manager is out of scope.

**Reason:** The course handbook states that the competition scores "a whole year ahead without that year's sales". The next-day setting would use inputs that do not exist for the test year.
**Alternatives considered:** Keep the next-day forecast; plan both side by side.
**Decided by:** Katharina Helzel (2026-11-30, via analysis plan). Kaggle rules text not yet checked.

## 2026-11-30: Feature work split into 5 packages
**Canvas block:** 7
**Decision:** The features to be coded are split into five packages, each with one owner:

| # | Package | Content | Owner |
|---|---------|---------|-------|
| 1 | Previous-year baseline | Check whether a baseline from the previous year (e.g. turnover of the same period last year) can be fed into the model as a feature | Katharina Helzel |
| 2 | Public holidays | Public holidays, including bridge days and the days before holidays | Thore Pingpank |
| 3 | Medium-term events (several days) | Events lasting more than one day, e.g. school holidays, Kiel Week, Christmas market | Anne Eilrich |
| 4 | Short-term events | Shorter events, e.g. football matches, Bootshafensommer, World Cup / European Championship, cruise ship calls | Lennard Goronzy |
| 5 | Weather | Weather features (course weather file and DWD data) | Katharina Helzel |

Which exact features each package produces, and whether they pass the known-in-advance rule (2026-11-17), is decided per package.
**Reason:** Splitting by topic lets the team work in parallel without overlapping; each package matches a group of effects seen in the data exploration.
**Alternatives considered:** —
**Decided by:** Team 11

## 2026-11-24: DWD weather data added as an additional source
**Canvas block:** 5
**Decision:** Daily observations of the DWD station Kiel-Holtenau (02564) are downloaded by `0_DataPreparation/dwd_weather.ipynb` and saved as `0_DataPreparation/dwd_weather.csv` (2012-01-01 – 2019-08-01, joined on `Datum`). The course file `wetter.csv` stays as it is. Which DWD columns become features, and how "rain" is defined, is not decided yet (see canvas, Open questions).
**Reason:** A comparison showed that a missing `Wettercode` does not mean clear or dry weather: DWD measured rain on 23 % of those days. DWD measures rain amount and sunshine directly, is quality-controlled and has no gaps in rain and temperature for training and test.
**Alternatives considered:** Keep only the course weather file; reanalysis data (e.g. Open-Meteo / ERA5) instead of station measurements.
**Decided by:** Thore Pingpank

## 2026-11-24: Wettercode used as rain flag for exploring hypothesis 1 only
**Canvas block:** 2, 7
**Decision:** In `1_DatasetCharacteristics/exploratory_analyses/katharina-warm.ipynb`, a day counts as rainy if `Wettercode` is 50–99 (WMO precipitation codes); a missing code counts as dry. This is an exception for exploration; the modelling decision "Wettercode not used" (2026-11-23) stays unchanged.
**Reason:** Hypothesis 1 needs "dry"; only `Wettercode` records precipitation.
**Alternatives considered:** Cloud cover as stand-in; temperature only.
**Decided by:** Katharina Helzel
## 2026-11-23: "Rain" in data exploration = Wettercode 60–69
**Canvas block:** 7
**Decision:** Even though `Wettercode` is not used in training, when it is used for data exploration, a "rainy day" is defined narrowly as `Wettercode` 60–69 (rain at the time of observation). All other codes count as "no rain"; days without a code are kept as a separate group "code missing".
**Reason:** A narrow definition is conservative: it only counts days that clearly had rain, not drizzle, showers, snow or rain in the past hour.
**Alternatives considered:** Broad definition (codes 20–27, 29 and 50–99: any precipitation now or in the past hour).
**Decided by:** Thore Pingpank

## 2026-11-23: Checks for block 8
**Canvas block:** 8
**Decision:** All four proposed check groups are kept: raw data, join, time & leakage, content & baseline (details in CANVAS block 8).
**Reason:** Each protects a fact found in profiling or a rule from block 6.
**Alternatives considered:** A subset of the groups.
**Decided by:** Team 11

## 2026-11-23: Last-week rule falls back further when last week has no value
**Canvas block:** 4
**Decision:** If the same weekday one week earlier has no turnover (closed day, missing group-4 row), the rule uses the same weekday 2 weeks earlier, and so on back until a value exists.
**Reason:** Uses only the past and gives a baseline value for every day the model is evaluated on, so both are compared on the same days.
**Alternatives considered:** Drop those days from the baseline comparison.
**Decided by:** Team 11

## 2026-11-23: 31 December peaks kept, with a New Year's Eve feature
**Canvas block:** 7
**Decision:** The group-5 peaks on 31 Dec (1,432–1,879, 5–7× median) stay in the data; a "New Year's Eve" feature (known in advance) will be added.
**Reason:** Real values that recur every year; removing them would guarantee a bad forecast for 31 Dec.
**Alternatives considered:** Keep without a feature; remove from training.
**Decided by:** Team 11

## 2026-11-23: Missing weather filled with the previous day's value
**Canvas block:** 7
**Decision:** Days without a weather row (3 in the sales period, 13 in the test period) and missing `Bewoelkung` (10 days in 2017) are filled with the last known value (forward fill).
**Reason:** Uses only past information (no leakage) and works in the test period, where every day must be forecast.
**Alternatives considered:** Monthly mean from training; dropping rows (impossible in the test period).
**Decided by:** Team 11

## 2026-11-23: Wettercode not used
**Canvas block:** 7
**Decision:** The column `Wettercode` is not used as a feature.
**Reason:** Missing on 669 days and not at random (missing days are warmer and less cloudy); team prefers the simpler weather variables (temperature, cloud cover, wind).
**Alternatives considered:** Missing as own category "no notable weather" with grouped codes; own category with all 41 codes.
**Decided by:** Team 11

## 2026-11-23: Left join with sales as the base; no rows added
**Canvas block:** 7
**Decision:** Weather and Kiel Week are left-joined to the sales file on `Datum`. Consequences: the 38 closed days, the 53 missing group-4 days and group-6 days outside its season stay absent (no zeros added); group 6 is only forecast on days it is on sale; `KielerWoche` missing after the join is set to 0.
**Reason:** We do not know whether missing rows mean 0 € or missing records; MAPE cannot be computed for 0; the manager knows closed days and whether seasonal bread is offered in advance. The Kiel Week file lists only Kiel Week days (documentation).
**Alternatives considered:** Fill missing days/groups with 0; forecast group 6 all year.
**Decided by:** Team 11

<!--
## YYYY-MM-DD: <short title>
**Canvas block:** <number>
**Decision:** <what was decided>
**Reason:** <why>
**Alternatives considered:** <what else, and why not>
**Decided by:** <names>
-->

## 2026-11-17: Known in advance – turnover up to today, measured weather as forecast stand-in
**Canvas block:** 6
**Decision:** Forecasts for t+1 may use turnover up to and including day t, calendar and Kiel Week of t+1, and measured weather of t+1 as a stand-in for the weather forecast.
**Reason:** At closing time today's turnover is known; a next-day weather forecast is close to the measured weather, and no forecast data is available.
**Alternatives considered:** Turnover only up to yesterday; no weather for t+1.
**Decided by:** Team 11

## 2026-11-17: Success = beat both baselines on MAPE, overall and per group
**Canvas block:** 4
**Decision:** Metric MAPE per group; baselines are the naive "same weekday last week" rule and linear regression; the model is recommended only if it beats both overall and in every group (group 6 with caveat). Over- and under-forecasting count equally.
**Reason:** MAPE is the course metric; current practice is unknown, so the naive rule stands in for it.
**Alternatives considered:** Only one baseline; fixed MAPE target; only overall improvement; asymmetric error costs.
**Decided by:** Team 11

## 2026-11-17: Audiences – branch manager and course
**Canvas block:** 3
**Decision:** Branch manager gets a simple table per group and a presentation; technical readers get notebooks and README.
**Reason:** Covers the decision-maker and the technical reader.
**Alternatives considered:** Course audience only.
**Decided by:** Team 11

## 2026-11-17: Seasonal bread (group 6) included, flagged as uncertain
**Canvas block:** 2
**Decision:** Group 6 is forecast but reported separately with a caveat.
**Reason:** The course asks for all six groups; only 5 seasons of data (corrected 2026-11-23 from "4" after profiling).
**Alternatives considered:** Exclude group 6.
**Decided by:** Team 11

## 2026-11-17: Forecast target is turnover in € per product group
**Canvas block:** 1
**Decision:** The forecast gives the expected turnover (€) per product group for the next day, as a guide for baking quantities.
**Reason:** The data only contains turnover in €; there are no prices or quantities, and the course evaluates turnover with MAPE.
**Alternatives considered:** Number of pieces – not possible without prices or quantity data.
**Decided by:** Team 11

## 2026-11-17: Forecast needed the evening before, by the branch manager
**Canvas block:** 1
**Decision:** The branch manager makes the baking plan daily at closing time for the next day; forecast horizon is 1 day.
**Reason:** Bakers start before the shop opens, so the plan must exist the evening before.
**Alternatives considered:** Same-morning planning by the bakery team; weekly plan (horizon up to 7 days).
**Decided by:** Team 11

## 2026-11-17: Scope is baking only; staffing parked
**Canvas block:** 1
**Decision:** The canvas covers the baking decision only. Staffing moved to Open questions.
**Reason:** One decision per canvas keeps success criteria clear; the team's question is about baking.
**Alternatives considered:** Baking + staffing in one canvas.
**Decided by:** Team 11
