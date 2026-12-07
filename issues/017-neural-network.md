# Card 12: Neural network (MLP)

**Labels:** experiment, ready-for-agent
**Status:** open

## Hypothesis
A small feed-forward network (MLP) on the same features can learn interactions much like the tree model, and the course asks for one. With ~9,000 rows, we expect it to match the best model rather than clearly beat it.

## Change
Replace the current best model with an MLP on the same features and target (inputs scaled on training rows only). Everything below is fixed **before** the first run (team, 2026-12-07):

- **Compute budget:** at most **20 configurations × 3 seeds** (60 runs), CPU only, about 1 hour in total. Stop when the budget is spent and report the best result within it.
- **Search space:**
  - 1–3 hidden layers of 16–128 units;
  - learning rate 1e-4 – 1e-2, on a log scale;
  - dropout 0–0.3.
- **Method:** random search over the space.
- **Early stopping** on validation loss, patience 20 epochs.
- **Selection:** by overall validation MAPE, averaged over the 3 seeds.
- **Tracking:** every run (date, card, commit, configuration, seed, loss per epoch, MAPE per group, runtime) goes into `experiments/nn_runs.csv`. Only runs that change a decision are summarised in `experiments/LOG.md`.

## Decision rule
Adopt if the **mean over 3 seeds** beats the current best by more than the spread between seeds, overall MAPE is **at least 0.5 points lower**, and **no group 1–5 is worse by more than 1 point**. Group 6 cannot veto. Otherwise reject, and report the best MLP result for the course write-up anyway.

## Checks
- **Must stay green:** all of `uv run pytest checks`.
- **New:**
  - all seeds are set and logged;
  - rerunning one configuration with the same seed gives the same MAPE;
  - the scaler is fitted on training rows only;
  - `nn_runs.csv` has one row per run (at most 60).

## Blocked by
015 (card 10).
