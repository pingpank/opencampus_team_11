# Card 11: card 3 without the trend line

**Labels:** experiment, ready-for-agent
**Status:** done 2026-12-16. Passes the team rule: 17.78 % vs card 3 18.62 % (−0.84, every group better); adoption pending acceptance. Result: `experiments/LOG.md` (2026-12-16, card 11).

## Hypothesis
Turnover fell during the training years (mainly a step down in 2015/16) but did not keep falling in the validation year. The input `trend` (years since 2013-07-01) is one straight line fitted over 2014-06-30 – 2017-07-31, so it extends this decline into the validation year and pulls the forecast down. Card 3 forecasts too low on average (bias −4.5 % overall, croissants −10.1 %; `experiments/LOG.md`, card 9). Without `trend`, the level comes from last year's turnover (`prev_year_input`), which already carries the most recent level, so the forecast should be less biased and the MAPE lower.

Background: an error analysis of card 2 on the validation year (model too low for most of the year, trend line pointing the wrong way; not in the repo), card 9 (`DECISIONS.md` 2026-12-14: "a different trend description … would be a new card").

## Change
Compare on the current best model, **card 3** (weekday, day-of-year wave, trend, previous year `mixed`, holiday flags; 18.62 %):
- **Card 3** (reference): as is.
- **Card 11:** the same model with the column `trend` removed. Everything else unchanged (same training rows 2014-06-30 – 2017-07-31, same validation year, one linear regression per group).

**Variant choice (Team 11, 2026-12-16, before any result):** drop the trend completely. Not run: freezing the trend at the cut-off, starting the trend in 2016, or dropping early training years.

**Expected gain:** small. A quick, non-binding calculation on the old card 2 (months) gave −0.11 points in 2017/18 without trend, but worse results in other years (rolling-origin calculation 2026-12-14, 2015/16: 28.57 → 29.56 %, 2016/17: 22.23 → 21.40 %; scripts not in the repo).

Owner: Team 11. Notebook `3_Model/card11_no_trend.ipynb`, code `lr_no_trend` in `2_BaselineModel/pipeline.py`, Kaggle file `3_Model/submission_card11_no_trend.csv`, values `experiments/card11_mape.csv`.

## Decision rule
Team rule (since 2026-12-14): adopt if overall validation MAPE is **at least 0.1 points lower** than card 3 (18.62 %) and **no group 1–5 is worse by more than 1 point**. Group 6 cannot veto, but its change is reported. Also report: bias per group (forecast too high / too low) and a week-bootstrap interval for the change.

## Checks
- **Must stay green:** all of `uv run pytest checks`.
- **New** (in `checks/test_pipeline.py`, red before the code exists):
  - inputs are exactly card 3's inputs without `trend`; adding `trend` back rebuilds card 3's forecasts exactly;
  - forecasts do not change when the `trend` column is scrambled (the model really ignores it);
  - same 1,841 validation rows as card 3; forecasts ignore validation-year turnover (leakage);
  - recorded MAPE reproduces; Kaggle file plausible.

## Blocked by
008 (card 3).
