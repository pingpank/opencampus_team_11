# Missing days in product group 4 (Confectionery)

**Labels:** analysis-plan

## What we found

On 53 days, other product groups have sales but group 4 (Confectionery) has no row (see `docs/data-fact-sheet.md`, section on group 4 gaps).

- All gaps lie between 2013-07-12 and 2016-07-26 (2013: 16, 2014: 23, 2015: 10, 2016: 4); none after July 2016.
- Most fall in December (16) and July (11); spread over all weekdays.
- 32 gaps are single days. 21 days form 8 runs of 2–5 consecutive calendar days. The longest is 2013-07-27 – 2013-07-31 (5 days). Several are around Christmas and New Year 2013/2014: 2013-12-13/14, 2013-12-30/31, 2014-12-18–20, 2014-12-23/24, 2014-12-29–31. The rest are 2014-07-30/31 and 2014-08-08/09.

## Why it matters

We do not know whether a missing row means **zero sales** (nothing sold that day) or a **missing record** (sales happened but were not recorded). The two readings lead to different training data and therefore different forecasts for group 4.

## Open question for the team

How should we treat these 53 days?

- [ ] Option A: fill with 0 (assume no confectionery was sold)
- [ ] Option B: leave out of training (treat as unknown)
- [ ] Option C: other (e.g. ask the course team / dataset maintainers)

## Done when

- The team has decided and recorded the choice in `DECISIONS.md`.
- A check in `checks/` confirms the chosen handling (e.g. no group-4 gaps remain, or the gap days are excluded as intended).
