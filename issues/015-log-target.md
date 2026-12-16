# Card 10: Log target

**Labels:** experiment, ready-for-agent
**Status:** done 2026-12-16. Both pass the team rule: 10a 18.27 % (card 3: 18.62 %), 10b 17.14 % (card 11: 17.78 %); which base counts is open (team). Result: `experiments/LOG.md` (2026-12-16, card 10).

## Hypothesis
MAPE measures relative errors, but a linear regression on turnover in € minimises absolute errors, so it pays most attention to big days. Training on `log(Umsatz)` makes the model care about percentages, which should lower MAPE, mainly on small days and in small groups.

## Change
Train the current best model on `log(Umsatz)` and transform the predictions back with `exp`. Last year's turnover (`prev_year_input`) enters as `log(prev_year_input)`, so that the model learns a ratio to last year instead of a fixed € amount. Everything else unchanged (same rows, other inputs, one linear regression per group).

**Base model (2026-12-16, before any result):** whether card 11 (card 3 without trend) becomes the new best model is not decided by the team yet. So the log target is run on **both**:
- **10a:** card 3 (18.62 %) with log target, compared with card 3;
- **10b:** card 11 (17.78 %) with log target, compared with card 11.

**Variant choice (2026-12-16, before any result):** last year's turnover also on the log scale (recommended by the agent, accepted by Team 11). Back-transformation with plain `exp` (no bias correction).

## Decision rule
Team rule (since 2026-12-14): adopt a variant if its overall validation MAPE is **at least 0.1 points lower** than its own base and **no group 1–5 is worse by more than 1 point**. Group 6 cannot veto. Otherwise reject. Also report whether the model now forecasts too high or too low on average. Which base the team continues with is decided together with card 11.

## Checks
- **Must stay green:** all of `uv run pytest checks`.
- **New:**
  - predictions after back-transforming are > 0 and in € (not log scale): their median per group lies within the range of the training turnover (from the raw sales file);
  - the log input equals `log` of last year's turnover and is finite in all used rows;
  - same 1,841 validation rows; forecasts ignore validation-year turnover (leakage);
  - recorded MAPE reproduces; Kaggle file plausible.

## Blocked by
Cards 3–9 (issues 008–014) decided, and card 11 (issue 021) run.
