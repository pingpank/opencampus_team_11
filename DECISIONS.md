# Decisions

Newest first. One entry per decision taken at a stop point.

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
**Decision:** Cruise calls are taken from the yearly Kiel call lists of kreuzfahrtschiffehamburg.de (2013–2019), parsed by `0_DataPreparation/cruise_calls.ipynb` into `cruise_calls_kiel.csv` (963 calls on 644 days). Two new tags / features: `cruise_call` (at least one ship, counted on the arrival day) and `cruise_call_multi` (two or more ships). All berths are kept. This replaces "cruise ship calls parked" of 2026-12-01.
**Reason:** The lists give date, ship and berth per call. The 2019 list is dated 27.07.2018, so it is the schedule known before the test year (known in advance). They cover about 95 % of the official totals.
**Alternatives considered:** Number of ships as a count feature; only city-centre berths (Ostseekai, Norwegenkai) – not chosen because the branch location is unknown; can be tested later from the CSV.
**Decided by:** Lennard Goronzy

## 2026-12-01: Short-term event features (package 4): tags, Germany group games only, cruise ships parked
**Canvas block:** 6, 7
**Decision:** Short-term event features are built by `0_DataPreparation/short_term_events.py` (explored in `Lennard-short_term_events.ipynb`, checked by `checks/test_short_term_events.py`):
- New tags in `events.csv`: `bootshafensommer`, `football_tournament` (WC 2014, Euro 2016, WC 2018), `football_germany_group`, `handball_tournament` (men's WC/Euro, January 2014–2019), `handball_germany_group`. Together with the existing `match_holstein` and `match_thw` they become one 0/1 column each, same day only.
- Germany's games count only in the **group stage / preliminary round** (fixed at the draw, about half a year ahead). Main-round and knockout games are left out, because whether Germany plays them depends on results – not known a year ahead.
- The football flags are kept although there is no football tournament in the test year: they can absorb a tournament effect in the training summers instead of the model carrying it into summer 2019 (control for a confounder).
- **Cruise ship calls parked:** no day-by-day list for 2013–2019 was found (only season totals); added to Open questions in CANVAS.md.
**Reason:** Only dates known in advance may be used (2026-11-30). One flag per event keeps the effects separate; the exploration decides on use (see Open questions).
**Alternatives considered:** All Germany games incl. knockout (leakage); every tournament day only; a cruise-season flag as stand-in (mostly the same as the month).
**Decided by:** Lennard Goronzy

## 2026-12-01: Holiday features (package 2): one flag per tag, 1 May closed, 2016-05-01 out of training
**Canvas block:** 6, 7
**Decision:** Holiday features are built by `0_DataPreparation/holiday_features.py` (explained in `holiday_features.ipynb`, checked by `checks/test_holiday_features.py`):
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
**Decision:** In `1_DatasetCharacteristics/katharina-warm.ipynb`, a day counts as rainy if `Wettercode` is 50–99 (WMO precipitation codes); a missing code counts as dry. This is an exception for exploration; the modelling decision "Wettercode not used" (2026-11-23) stays unchanged.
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
