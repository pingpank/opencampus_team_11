# Experiment cards: draft for team review

**Status:** approved by the team on 2026-12-07 and published as `issues/006-…` to `issues/018-…` (card 1 = issue 006, card 13 = issue 018; renumbered 2026-12-16, see below); see block 9 of `CANVAS.md` and `DECISIONS.md` 2026-12-07. This file is kept as the record of the review; the issue files are the version to work from. Team answers: question 1 resolved (module renamed to `thore_holiday_features.py`), question 2 keep the chained order, question 3 keep the rule, question 4 budget as proposed, question 5 try both regression versions (card 1). **Added later:** card 11 (card 3 without trend, 2026-12-16, issue 021). The cards after it moved up by one: gradient boosting 11 → 12, neural network 12 → 13, final submission 13 → 14 (issue files unchanged: 016, 017, 018).
**Based on:** analysis plan `issues/001-analysis-plan-daily-forecast.md`, `CANVAS.md`, `DECISIONS.md` (up to the team decisions of 2026-12-07).

## What this is

The analysis plan is broken into small experiments ("cards"). Card 1 builds the whole pipeline once, end to end, with the baselines. Every later card changes **one thing** (one feature package, one model, …) so we can see what that one change does to the validation MAPE.

## State of the project this draft builds on (2026-12-07)

- **All checkpoints are settled** (3 features, 4 time order, 6 metrics; `DECISIONS.md` 2026-12-07). Card 1 builds these checks itself. The baseline MAPEs it writes to `experiments/LOG.md` become the reference value for the "reproducible baseline" check.
- **External data is allowed** on Kaggle, so the DWD and event cards don't have to wait.
- **Package 4 (short-term events) is done.** The exploration (`1_DatasetCharacteristics/exploratory_analyses/Lennard-short_term_events.ipynb`) found that only the **gift days** reliably move sales: confectionery is up on Valentine's Day (+82 %), Mother's Day (+41 %) and Black Friday (+29 %), in every training year. Home games, cruise ships, tournaments and Bootshafensommer showed no effect we can trust. These are therefore two separate cards (6 and 7).
- **Package 3 (medium-term events):** the Kiel Week flag (`kiwo`) is ready. There are no school-holiday tags in `events.csv` yet (only `summer-holidays.csv`). Kiel Week gets its own card now; school holidays wait for Anne.
- ⚠️ **Checks are currently broken.** `holiday_features.py` was renamed to `thore-holiday_features.py`. Python cannot import a file whose name contains a hyphen, so `uv run pytest checks` stops with `ModuleNotFoundError: No module named 'holiday_features'` (in `checks/test_holiday_features.py`). Lennard's notebook imports the module the same way. Card 1 cannot go green until this is fixed (see question 1).

## Default decision rule (proposal)

Adopt a card if the overall MAPE on the validation year (2017-08-01 – 2018-07-31) drops by **at least 0.5 points** and **no group 1–5 gets worse by more than 1 point**. Group 6 is reported but cannot veto a card. Model and baselines are always scored on the same rows, with turnover only up to 2017-07-31 as input.

## Cards

| # | Title | Change vs. previous best | Decision rule | Blocked by |
|---|---|---|---|---|
| **1** | **End-to-end baseline** | Load, join and split the data. Add the confirmed checks: leakage test, cut-off check, missing values, time order, same rows, 7 MAPE values, validation year only. Score both baselines (previous-year rule; linear regression per group on weekday + month + trend), write their MAPEs to `LOG.md` as the reference, and write `submission.csv` | Done when all checks pass and the baselines are recorded | None (once the import is fixed) |
| **2** | + previous-year feature | `prev_year_smooth` vs. `prev_year` | Default. Also decides which column to keep | 1 |
| **3** | + holiday features (package 2) | `hol_*`, `daybefore_*`, `dtnh_*`, `bridge_day`, `after_closed_day` | Default, plus MAPE on holiday days alone | 2 |
| **4** | + weather (package 5) | `rainy_day`, `temp_mean`, `cloud_cover` (scaling fitted on training data only) | Default (or a lower bar of 0.3 points?) | 3 |
| **5** | + Kiel Week (package 3) | `kiwo` flag | Default, plus MAPE on Kiel Week days alone. Overall gains will be tiny (9 days a year), so judge it mainly on the Kiel Week days? | 4 |
| **6** | + gift days (package 4) | `valentines_day`, `mothers_day`, `black_friday` | Group 4 MAPE on these days improves, and overall MAPE is no worse | 5 |
| **7** | + other short-term events (package 4) | Home games, tournaments, cruise calls, Bootshafensommer, Kiel.Lauf, Kieler Umschlag, elections, clock changes | Expected: **reject**, based on the exploration. Adopt only under the default rule. Answers the canvas open question "which short-term features go into the model" | 6 |
| **8** | + school holidays (package 3) | `school_*` features | Default | 7, and Anne's school-holiday tags |
| **9** | First year without a previous year (issue 004) | Option A (leave out) vs. B (typical value) or D (two models) | Adopt B/D only under the default rule; otherwise keep A | 2 |
| **10** | Log target | Train on `log(Umsatz)` and transform predictions back (MAPE measures relative errors) | Default (0.1 points since 2026-12-14) | best of 3–9 and 11; run on card 3 and on card 11 until the team picks the best (2026-12-16) |
| **11** | Card 3 without trend (added 2026-12-16, `issues/021-no-trend.md`) | Remove the input `trend` from card 3; nothing else changes. Reason: turnover fell in the training years (step in 2015/16) but not in the validation year, and the straight trend line carries the decline forward | Default (0.1 points since 2026-12-14), also report bias per group. **Result:** 17.78 % vs card 3 18.62 %, every group better: passes; adoption pending team verdict | 3 |
| **12** | Gradient boosting | Same features, HistGradientBoosting instead of linear regression; fixed small tuning grid, tuned on the validation year only | Default. **Dropped 2026-12-15 by the team, not run** | 10 |
| **13** | Neural network (MLP) | Same features and target; 3 seeds per configuration, early stopping, fixed budget (question 4) | Mean over the seeds beats the best model by more than the spread between seeds, and meets the default rule | 10 |
| **14** | Final submission | Retrain the best model on all data up to 2018-07-31, write `submission.csv`, report MAPE per group and whether the model tends to forecast too high or too low | Must beat **both** baselines overall and in every group (canvas block 4; group 6 with a caveat) | best of 13 (card 12 dropped 2026-12-15) |

## Open questions for the team

1. **Holiday module import:** rename the file back to `holiday_features.py`? That restores the checks and Lennard's notebook. Or keep Thore's prefix with a name Python can import (e.g. `thore_holiday_features.py`) and adapt the imports? *Resolves: Thore.*
2. **Order:** chain the cards (3 → 4 → … → 8, so "previous best" is always clear), or run cards 3–8 in parallel against card 2 and add one combining card afterwards? Parallel suits four people better. *Resolves: team.*
3. **Decision rules:** do you agree with the default rule (−0.5 points overall, no group 1–5 worse by more than 1 point)? Should Kiel Week and gift days be judged mainly on their own event days? *Resolves: team.*
4. **Neural network budget and tuning (card 13; card 12 until 2026-12-16):**
   - At most 20 configurations × 3 seeds, CPU only, about 1 hour.
   - Search space: 1–3 hidden layers of 16–128 units, learning rate 1e-4 – 1e-2 (log scale), dropout 0–0.3.
   - Early stopping with patience 20.
   - Every run is logged to `experiments/nn_runs.csv`.

   OK? *Resolves: team.*
5. **Card 1 regression set-up:** one linear regression per group (proposal), or one model for all groups with the group as a feature? *Resolves: team.*
