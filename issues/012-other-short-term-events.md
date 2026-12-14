# Card 7: + other short-term events (package 4)

**Labels:** experiment, ready-for-agent
**Status:** done 2026-12-14, rejected; no short-term event flags in the model (`DECISIONS.md` 2026-12-14, confirmed by Thore Pingpank); see `experiments/LOG.md`

## Hypothesis
Expected: **no gain.** The exploration found no trustworthy effect for home games, tournaments, cruise ship calls or Bootshafensommer; their large raw differences were mostly season (`1_DatasetCharacteristics/exploratory_analyses/Lennard-short_term_events.ipynb`, placebo checks). This card answers the canvas open question "which short-term event features go into the model" with the validation MAPE.

## Change
Add the remaining short-term event flags from `0_DataPreparation/short_term_events.py`: `match_holstein`, `match_thw`, `bootshafensommer`, `football_tournament`, `football_germany_group`, `handball_tournament`, `handball_germany_group`, `cruise_call`, `cruise_call_multi`, `kiellauf`, `kieler_umschlag`, `election_sunday`, `dst_start` and `dst_end`. Everything else as in the current best.

## Decision rule
Adopt if overall validation MAPE is **at least 0.5 points lower** than the current best and **no group 1–5 is worse by more than 1 point**. Group 6 cannot veto. Otherwise reject. Record the outcome in `DECISIONS.md` and close the open question in `CANVAS.md`.

## Checks
- **Must stay green:** all of `uv run pytest checks` (incl. `test_short_term_events.py`: no collinear flags, no use of turnover).

## Blocked by
011 (card 6).
