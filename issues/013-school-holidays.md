# Card 8: + school holidays (package 3)

**Labels:** experiment
**Status:** done 2026-12-14 with Anne's school-vacation flags, rejected against card 3; see `experiments/LOG.md` 2026-12-14

## Hypothesis
During the Schleswig-Holstein school holidays, families travel and tourists arrive, which shifts demand over several weeks. The month features catch part of this, but the holidays move from year to year.

## Change
Add school-holiday features built from the `school_*` tags (package 3, Anne). Which encoding (one flag for any school holiday, or one per holiday type) is set by the package owner and recorded in `DECISIONS.md` before this card starts. Everything else as in the current best.

## Decision rule
Adopt if overall validation MAPE is **at least 0.5 points lower** than the current best and **no group 1–5 is worse by more than 1 point**. Group 6 cannot veto. Otherwise reject.

## Checks
- **Must stay green:** all of `uv run pytest checks`.
- **New:** the `school_*` tags are documented in `EVENTS.md` and cover training and test period (already checked by `test_events.py` once the tags exist); no empty feature values.

## Blocked by
- 012 (card 7).
- School-holiday tags in `0_DataPreparation/events.csv` (package 3, Anne). Today there is only `summer-holidays.csv`.
