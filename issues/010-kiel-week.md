# Card 5: + Kiel Week (package 3)

**Labels:** experiment, ready-for-agent
**Status:** done, rejected against card 3 under the common rule (pending team review), see `experiments/LOG.md` 2026-12-14

## Hypothesis
During Kiel Week, rolls sell about a fifth more (hypothesis 2, `1_DatasetCharacteristics/exploratory_analyses/Lennard-KielWeek-more-rolls.ipynb`), and croissants more too. Because Kiel Week has only 9 days a year, the overall MAPE will hardly move; the effect shows on the Kiel Week days themselves.

## Change
Add the 0/1 flag `kiwo` (tag `kiwo` in `0_DataPreparation/events.csv`). Everything else as in the current best.

## Decision rule
Adopt if overall validation MAPE is **at least 0.5 points lower** than the current best and **no group 1–5 is worse by more than 1 point**. Group 6 cannot veto. Otherwise reject. (The team kept the common rule, 2026-12-07.) Also report the MAPE on the 9 Kiel Week days of 2018, so the team can see the effect even if the card is rejected.

## Checks
- **Must stay green:** all of `uv run pytest checks`.
- **New:** `kiwo` only 0/1 and exactly 45 days = 1 in the sales period (checkpoint 2, if not already covered by card 1).

## Blocked by
009 (card 4).
