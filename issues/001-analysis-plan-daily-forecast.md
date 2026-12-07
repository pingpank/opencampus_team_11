# Analysis plan: Kaggle forecast of daily turnover per product group, one year ahead

**Labels:** analysis-plan
**Status:** open. Checkpoints 1, 2, 4 and 5 were confirmed on 2026-11-30. Checkpoints 3 and 6 and the Kaggle rules are still open.
**Written:** 2026-11-30, from the canvas and the decision log. Switched to the Kaggle goal on the same day (decision log, 2026-11-30).

## Decision and questions
The team's goal is the course's Kaggle competition. We forecast the daily turnover of each product group for a whole year, 2018-08-01 – 2019-07-31, without knowing any turnover from that year. The course handbook calls this "a simplified variant" of the realistic task, which would be a forecast for the next day. The next-day forecast for the branch manager is no longer part of this plan.

## Target and unit
- **Target:** turnover (€) of one product group on one day of the test year.
- **Unit (one row):** one date and one product group, identified by `id` (date as YYMMDD followed by the product group number). There is one forecast per ID in the course's test file.
- **Moment of the forecast:** once, with data up to and including 2018-07-31. The horizon is 1 to 365 days.
- **Product group 6** (seasonal bread) is forecast only in its season and reported separately as uncertain.

## Data and known in advance
**Sources**
- The course sales file (meteolytix GmbH, via opencampus.sh), 2013-07-01 – 2018-07-31.
- The course weather file and the Kiel Week file, both of which also cover the test year.
- DWD daily weather from station Kiel-Holtenau.
- The team's event calendar: holidays, special days, school holidays, home games, and further events added per feature package.
- Whether Kaggle allows external data (DWD, events) is not checked yet; see Open questions.

**Joins and data decisions** (decision log, entries from 2026-11-23 onwards)
- The sales file is the base; everything else is left-joined on the date.
- No days and no zeros are added. Closed days and missing group-4 days stay absent.
- A missing Kiel Week value after the join means 0.
- Missing weather is filled with the previous day's value.
- `Wettercode` is not used as a model input.
- The New Year's Eve peaks are kept and get their own feature.

**Leakage boundary** (decision log 2026-11-30; replaces 2026-11-17)
- **The cut-off:** the last day whose turnover may be used.
  - For the Kaggle forecast it is 2018-07-31.
  - In validation it is the last training day.
- **Allowed:**
  - turnover up to the cut-off;
  - calendar, holidays, events and Kiel Week of the forecast day;
  - measured weather of the forecast day (the course provides it for the test year).
- **Not allowed:**
  - any turnover after the cut-off, so no "yesterday" or "last week" lags inside the forecast year;
  - aggregates that reach past the cut-off.
- **Previous-year feature (package 1):** it may only use turnover up to the cut-off. A fixed 364-day lag fails on the last day of the year (2019-07-31 − 364 days = 2018-08-01, which is inside the test year). The lag must reach back at least 365 days, or always take the value from the last year before the cut-off.
- **Effects learned from the data** (scaling, mean turnover per event, …) are fitted on training data only.

**Features:** five packages, each with one owner (decision log 2026-11-30). Canvas block 6 records for each feature whether it is known in advance.

## Split and evaluation
- **Validation:** the same setting as Kaggle, a whole year ahead.
  - Train on 2013-07-01 – 2017-07-31.
  - Validate on 2017-08-01 – 2018-07-31, with turnover only up to 2017-07-31 as input.
- **Final model:** after model choice and tuning, it is trained again on all data up to 2018-07-31 for the Kaggle submission.
- **Tuning** uses the validation year only.
- **Kaggle leaderboard:** it is not used to choose models. Choosing on it would be tuning on the test data.
- **Submissions per day and final-submission selection:** follow the Kaggle rules (still open).

## Baseline and success
- **Metric:** MAPE per product group and overall. How exactly Kaggle computes its score is still open; see Open questions.
- **Baselines** (both must be computable for the whole forecast year):
  1. **Previous-year rule:** turnover of the same group on the same weekday 52 weeks earlier. If that day falls after the cut-off, use 104 weeks earlier. If it has no value, go back further in steps of one week.
  2. **Linear regression:** the course baseline model.
- **Good enough:** lower MAPE than both baselines on the validation year, overall **and** in every product group. Group 6 is judged only with a caveat.
- **Segments to report:** each of the six product groups.

## Checkpoints
Confirmed by the team on 2026-11-30, unless another date is given. Each check is compared against a source the pipeline does not compute itself.

| Checkpoint | Check | Compared against |
|---|---|---|
| 1 Load | Sales file has 9,334 rows | The raw file |
| 1 Load | Each date + product group occurs exactly once | Key definition |
| 1 Load | `id` = date (YYMMDD) · 10 + product group; product group only 1–6 | Course documentation |
| 1 Load | Turnover > 0 and never missing | Domain bounds (MAPE divides by turnover) |
| 1 Load | Dates from 2013-07-01 to 2018-07-31 | Course documentation |
| 2 Merge | Still 9,334 rows and date + group still unique after every join | Left-join rule |
| 2 Merge | Kiel Week flag only 0/1, exactly 45 Kiel Week days in the sales period | Course Kiel Week file |
| 2 Merge | Every event tag in the event calendar is documented in the tag table | Event documentation |
| 3 Features | Leakage test (confirmed 2026-12-07): replacing all turnover after the cut-off with nonsense values changes no feature of the forecast year | Features computed from the unchanged sales data |
| 4 Split | No date from 2018-08-01 onwards in training or validation | Course test period |
| 5 Predictions | Exactly one forecast per ID of the Kaggle test file | Kaggle test file |
| 5 Predictions | No missing forecasts | Kaggle test file |
| 5 Predictions | All forecasts > 0 and not far above the highest turnover seen for that group | Domain bounds |
| 5 Predictions | Product group 6 forecast only in its season | Data decision on group 6 |

**Not confirmed yet** (see Open questions):
- **Checkpoint 2:** "no missing weather after forward fill". It depends on the sunshine question. The course README requires a value for every test ID, including the 13 test-year days without a weather row.
- **Checkpoint 3 (features):** all checks except the leakage test (confirmed 2026-12-07).
- **Checkpoint 4:** the remaining split checks.
- **Checkpoint 6 (metrics):** all checks.

## Out of scope
- The next-day forecast for the branch manager. It is the realistic task, but not what Kaggle scores.
- Staffing.
- The number of pieces to bake (there are no prices).
- True demand on sold-out days.
- Other branches.
- Real weather forecasts. We use the measured weather the course provides.

## Open questions
| Question | Resolves |
|---|---|
| **Kaggle rules:** how the score is computed (MAPE over all rows or per group?), the submission format and sample file, which product groups and days are in the test file, submissions per day and selection of the final submission, whether external data (DWD, events) is allowed, the deadline. The agent cannot log in to Kaggle. The course handbook asks us to record these rules in the *Data* section of `AGENTS.md`. | Katharina / team (copy the text from Kaggle) |
| **Checkpoint 3 (features):** which further checks to keep (the leakage test is confirmed). The options are lag spot checks against the raw turnover; a previous-year feature that only uses turnover up to the cut-off; missing values only where documented. The agent recommends all of them. | Team |
| **Checkpoint 4 (split):** "latest training date before earliest validation date" and "sizes as defined" (4 training years, 1 validation year) | Team |
| **Checkpoint 6 (metrics):** the baseline MAPE reproduces the recorded value; model and baselines are scored on the same rows; MAPE per group and overall; MAPE reported on the validation year only | Team |
| **Sunshine in the test year:** missing for 88 test days. Drop it as a feature, or fill it from elsewhere. This also decides the weather check at checkpoint 2. | Team, before the first model with weather |
