# Event calendar

`events.csv` (in this folder) collects special days that may affect bakery sales. It covers the whole project period: the training data (from 2013-07-01) **and** the test period of the course contest (2018-08-01 – 2019-07-31).

## Format

One row per day **and** event, in long format:

| Column  | Meaning                                                     |
|---------|-------------------------------------------------------------|
| `Datum` | Date as `YYYY-MM-DD` (same name and format as in the course files, so it joins directly) |
| `tag`   | Short lowercase name of the event; must be listed in the table below |

- A day with two events gets two rows (for example `2019-06-22,kiwo` and `2019-06-22,something_else`).
- Only days *with* an event are listed. A day that is not in the file has no event.
- Rows are sorted by date; the order of rows does not matter for analysis.
- No dummy coding here. Turning tags into model features (for example a 0/1 column per tag, or flags for the days *before* an event) happens later, in the feature step.

## Tags

| Tag    | Event | Days marked | Source | Open in sales period | Added |
|--------|-------|-------------|--------|----------------------|-------|
| `kiwo` | Kieler Woche (Kiel Week), the sailing festival in June | Every festival day, 9 days per year, 2012–2019 (72 rows) | Course file [`kiwo.csv`](https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/kiwo.csv), all rows with `KielerWoche = 1` | 100% (45/45) | 2026-11-24, Thore Pingpank |
| `holiday_neujahr` | Neujahr (New Year's Day), 1 Jan | 1 day per year, 2012–2019 | See *Holidays and special days* below | 0% (0/5) | 2026-11-24, Thore Pingpank |
| `holiday_karfreitag` | Karfreitag (Good Friday), Easter Sunday − 2 days | 1 day per year, 2012–2019 | See *Holidays and special days* below | 0% (0/5) | 2026-11-24, Thore Pingpank |
| `holiday_ostermontag` | Ostermontag (Easter Monday), Easter Sunday + 1 day | 1 day per year, 2012–2019 | See *Holidays and special days* below | 100% (5/5) | 2026-11-24, Thore Pingpank |
| `holiday_maifeiertag` | Tag der Arbeit (Labour Day), 1 May | 1 day per year, 2012–2019 | See *Holidays and special days* below | 20% (1/5) | 2026-11-24, Thore Pingpank |
| `holiday_himmelfahrt` | Christi Himmelfahrt (Ascension Day), Easter Sunday + 39 days | 1 day per year, 2012–2019 | See *Holidays and special days* below | 100% (5/5) | 2026-11-24, Thore Pingpank |
| `holiday_pfingstmontag` | Pfingstmontag (Whit Monday), Easter Sunday + 50 days | 1 day per year, 2012–2019 | See *Holidays and special days* below | 80% (4/5) | 2026-11-24, Thore Pingpank |
| `holiday_einheit` | Tag der Deutschen Einheit (German Unity Day), 3 Oct | 1 day per year, 2012–2019 | See *Holidays and special days* below | 100% (5/5) | 2026-11-24, Thore Pingpank |
| `holiday_reformationstag` | Reformationstag (Reformation Day), 31 Oct | 2017 (one-off nationwide holiday) and every year from 2018 (new SH holiday); not 2012–2016 | See *Holidays and special days* below | 0% (0/1) | 2026-11-24, Thore Pingpank |
| `holiday_weihnachten_1` | 1. Weihnachtstag (Christmas Day), 25 Dec | 1 day per year, 2012–2019 | See *Holidays and special days* below | 0% (0/5) | 2026-11-24, Thore Pingpank |
| `holiday_weihnachten_2` | 2. Weihnachtstag (Boxing Day), 26 Dec | 1 day per year, 2012–2019 | See *Holidays and special days* below | 0% (0/5) | 2026-11-24, Thore Pingpank |
| `special_heiligabend` | Heiligabend (Christmas Eve), 24 Dec; not a public holiday | 1 day per year, 2012–2019 | See *Holidays and special days* below | 100% (5/5) | 2026-11-24, Thore Pingpank |
| `special_silvester` | Silvester (New Year's Eve), 31 Dec; not a public holiday | 1 day per year, 2012–2019 | See *Holidays and special days* below | 100% (5/5) | 2026-11-24, Thore Pingpank |
| `special_ostersonntag` | Ostersonntag (Easter Sunday); not a public holiday in SH | 1 day per year, 2012–2019 | See *Holidays and special days* below | 100% (5/5) | 2026-11-24, Thore Pingpank |
| `special_pfingstsonntag` | Pfingstsonntag (Whit Sunday), Easter Sunday + 49 days; not a public holiday in SH | 1 day per year, 2012–2019 | See *Holidays and special days* below | 100% (5/5) | 2026-11-24, Thore Pingpank |
| `match_holstein` | Competitive home game of Holstein Kiel (football) in Kiel | Every home match day, 2013-07-01 – 2019-07-31 (117 days) | See *Home games in Kiel* below | 97% (95/98) | 2026-11-24, Thore Pingpank |
| `match_thw` | Competitive home game of THW Kiel (handball) in Kiel | Every home match day, 2013-07-01 – 2019-07-31 (156 days) | See *Home games in Kiel* below | 98% (128/131) | 2026-11-24, Thore Pingpank |
| `bootshafensommer` | Kieler Bootshafensommer, free music festival at the Bootshafen (city centre) | Friday and Saturday of 6 consecutive weekends in Jul/Aug, 2013–2019 (12 days per year, 84 rows) | See *Short-term events* below | 100% (64/64) | 2026-12-01, Lennard Goronzy |
| `football_tournament` | Men's football World Cup / European Championship | Every day from first to last match day: WC 2014, Euro 2016, WC 2018 (95 rows) | See *Short-term events* below | 99% (94/95) | 2026-12-01, Lennard Goronzy |
| `football_germany_group` | Group-stage match of Germany at that tournament | 3 days per tournament (9 rows); knockout games not included | See *Short-term events* below | 100% (9/9) | 2026-12-01, Lennard Goronzy |
| `handball_tournament` | Men's handball World / European Championship (January) | Every day from first to last match day, 2014–2019 (104 rows) | See *Short-term events* below | 100% (86/86) | 2026-12-01, Lennard Goronzy |
| `handball_germany_group` | Preliminary-round match of Germany at that tournament | 3–5 days per tournament, 2015–2019 (21 rows); main round and knockout games not included | See *Short-term events* below | 100% (16/16) | 2026-12-01, Lennard Goronzy |
| `cruise_call` | At least one cruise ship calls at Kiel (day of arrival) | Every call day 2013–2019 (644 rows; season mostly April–October) | See *Short-term events* below; call list in `cruise_calls_kiel.csv` | 99% (446/452) | 2026-12-07, Lennard Goronzy |
| `cruise_call_multi` | Two or more cruise ships call at Kiel on the same day | 233 rows, 2013–2019; always also tagged `cruise_call` | as `cruise_call` | 99% (165/167) | 2026-12-07, Lennard Goronzy |
| `kiellauf` | Kiel.Lauf, city run (6 km, 10 km, half marathon, kids' runs), start and finish at Rathausplatz (city centre) | Race day only, a Sunday in September, 2013–2019 (7 rows) | See *Short-term events* below | 100% (5/5) | 2026-12-07, Lennard Goronzy |
| `kieler_umschlag` | Kieler Umschlag, traditional fair in the city centre (with a shopping Sunday) | Thursday to Sunday, ending on the 1st Sunday of March, 2013–2019 (28 rows) | See *Short-term events* below | 100% (20/20) | 2026-12-07, Lennard Goronzy |
| `mothers_day` | Muttertag (Mother's Day) | 2nd Sunday of May, 2013–2019 (7 rows) | Calendar rule | 100% (5/5) | 2026-12-07, Lennard Goronzy |
| `valentines_day` | Valentinstag (Valentine's Day) | 14 Feb, 2013–2019 (7 rows) | Calendar rule | 100% (5/5) | 2026-12-07, Lennard Goronzy |
| `election_sunday` | Election day: Bundestag, European Parliament, Landtag SH, Kommunalwahl SH, Kiel mayor | 8 Sundays 2013–2019 | See *Short-term events* below | 100% (6/6) | 2026-12-07, Lennard Goronzy |
| `dst_start` | Start of summer time (clocks forward, one hour less) | Last Sunday of March, 2013–2019 (7 rows) | Calendar rule (EU summer time) | 100% (5/5) | 2026-12-07, Lennard Goronzy |
| `dst_end` | End of summer time (clocks back, one hour more) | Last Sunday of October, 2013–2019 (7 rows) | Calendar rule (EU summer time) | 100% (5/5) | 2026-12-07, Lennard Goronzy |
| `black_friday` | Black Friday (retail discount day) | Friday after the 4th Thursday of November, 2013–2019 (7 rows) | Calendar rule | 100% (5/5) | 2026-12-07, Lennard Goronzy |

### Holidays and special days (`holiday_*`, `special_*`)

- All statutory public holidays in Schleswig-Holstein, 2012-01-01 to 2019-12-31: 75 days (9 per year, 10 in 2017–2019).
- Each holiday has its own tag, all starting with `holiday_`. That keeps the detail (Christmas may matter differently from Ascension Day). One "any holiday" flag can be built later with `tag.str.startswith("holiday_")`.
- `special_*`: days that are not statutory holidays but may change sales strongly: Christmas Eve, New Year's Eve, Easter Sunday and Whit Sunday (2012–2019, 32 days). Kept apart from `holiday_*` so an "any public holiday" flag stays clean.
- **Open in sales period:** share of tagged days inside the sales period (2013-07-01 – 2018-07-31) that have at least one row in `umsatzdaten_gekuerzt.csv`. A day without any row is taken as "bakery closed". Computed 2026-11-24.
- **As model features:** `thore_holiday_features.py` (in this folder) turns these tags into 0/1 columns (`hol_*`, `daybefore_*`, `dtnh_2`, `dtnh_3`, `bridge_day`, `after_closed_day`); explained in `features/thore_holiday_features.ipynb`, decisions in DECISIONS.md 2026-12-01. Maifeiertag counts as closed. Where holidays sit next to each other, a "day before" flag that would always fall on the same day as a holiday flag is not created:

  | Day | Kept | Removed | Why |
  |---|---|---|---|
  | 31 Dec | `hol_silvester` | `daybefore_neujahr` | same day every year |
  | 24 Dec | `hol_heiligabend` | `daybefore_weihnachten_1` | same day every year |
  | 25 Dec | – | `daybefore_weihnachten_2` | 25 Dec is closed, no sales rows |
  | Easter Sunday | `hol_ostersonntag` | `daybefore_ostermontag` | same day every year |
  | Whit Sunday | `hol_pfingstsonntag` | `daybefore_pfingstmontag` | same day every year |
- How the dates were made: fixed dates plus the Easter dates computed with `dateutil.easter`. The `holiday_*` dates were cross-checked against the [Nager.Date public holiday API](https://date.nager.at/api/v3/PublicHolidays/2019/DE) (entries valid for all of Germany or for `DE-SH`, years 2012–2019). Both lists match exactly.

### Home games in Kiel (`match_*`)

- One row per day on which the club played a competitive match **in Kiel**, 2013-07-01 – 2019-07-31 (seasons 2013/14–2018/19). Friendlies are not included.
- **`match_holstein`** (football, Holstein-Stadion), 117 days:
  - League home games, 3. Liga 2013/14–2016/17 and 2. Bundesliga 2017/18–2018/19: [OpenLigaDB](https://api.openligadb.de/getmatchdata/bl2/2018) (`bl3`, `bl2`).
  - DFB-Pokal home games (2014-08-17, 2015-08-08, 2017-08-11, 2018-10-31, 2019-02-06): German Wikipedia, articles *DFB-Pokal 2014/15* … *2018/19*.
  - Promotion/relegation play-off home games (2015-05-29 vs 1860 München, 2018-05-21 vs VfL Wolfsburg): German Wikipedia, *2. Fußball-Bundesliga 2014/15* and *Fußball-Bundesliga 2017/18*.
  - Not included: the Schleswig-Holstein state cup (SHFV-Pokal).
- **`match_thw`** (handball, Sparkassen-Arena), 156 days:
  - Bundesliga home games 2013/14–2015/16: OpenLigaDB (`hbl`). From 2016/17: [Sportschau team schedule](https://www.sportschau.de/live-und-ergebnisse/verein/te3576/thw-kiel/vs2017-2018/spielplan-team). Both sources agree on all 9 home games of the first half of 2016/17, where they overlap.
  - Champions League home games: German Wikipedia (*EHF Champions League 2013/14* … *2015/16*, venue Kiel) and Sportschau (2016/17, 2017/18). For knockout ties, only the leg played in Kiel counts. The Final Four in Cologne does not count.
  - EHF-Pokal 2018/19: home games plus the finals tournament that THW hosted in Kiel (2019-05-17 and 2019-05-18). Sources: German Wikipedia *EHF-Pokal 2018/19*, Sportschau.
  - DHB-Pokal: only games played in Kiel (2013-12-11, 2014-10-21, 2014-12-17, 2015-12-16, 2018-10-17, 2018-11-27). Excluded: first-round tournaments held elsewhere and the Final Four in Hamburg, even when THW was listed as the home team.
- On 10 days both clubs played at home.
- **Known in advance?** Fixtures are announced weeks to months ahead, and kick-off times are fixed a few weeks ahead. That is enough for a next-day forecast (DECISIONS.md, 2026-11-17). Kick-off times differ (for example 13:00 on Saturday or 20:15 on a weekday) and are not stored here; they can be looked up in the sources above.
- Built and cross-checked 2026-11-24. The per-season counts fit the league sizes: 17–19 home league games per season, plus cup and European games.

### Short-term events (`bootshafensommer`, `football_*`, `handball_*`)

Feature package 4 (owner Lennard Goronzy). Turned into model features by `short_term_events.py`, explained in `../1_DatasetCharacteristics/exploratory_analyses/Lennard-short_term_events.ipynb`.

- **`bootshafensommer`**: every edition ran on 6 consecutive weekends, Friday and Saturday (15–22/23 h), starting on a Friday and ending on a Saturday. Edition dates: 2013 (5th) 26 Jul – 31 Aug, 2014 25 Jul – 30 Aug, 2015 24 Jul – 29 Aug, 2016 22 Jul – 27 Aug, 2017 21 Jul – 26 Aug, 2018 (10th) 20 Jul – 25 Aug, 2019 (11th) 19 Jul – 24 Aug. Sources: festivalticker.de archive (2013, 2016, 2019), festivalhopper.de (2014, 2015), kiellokal.de (2017), kielerleben.de "Zehn Jahre Kieler Bootshafensommer" (2018), Kiel-Marketing press releases (2019, Kiel Sailing City article of 2016-08-10 for the 2016 weekend 12/13 Aug). For 2013 one listing says 25 Jul – 30 Aug; 25 Jul 2013 was a Thursday, so the Friday–Saturday dates 26 Jul – 31 Aug were taken. Known in advance: the programme is published in spring.
- **`football_tournament`, `football_germany_group`**: dates from English Wikipedia (*2014 FIFA World Cup*, *UEFA Euro 2016*, *2018 FIFA World Cup* and their Germany group pages G, C, F). Germany group games: 2014-06-16, -21, -26; 2016-06-12, -16, -21; 2018-06-17, -23, -27. No men's football tournament falls in the test period. Euro 2012 lies before the sales period and is not included.
- **`handball_tournament`, `handball_germany_group`**: dates from English Wikipedia (*20xx European/World Men's Handball Championship*), Germany's 2015 and 2017 preliminary rounds from German Wikipedia (*Handball-Weltmeisterschaft der Männer 2015/2017*); all Germany results cross-checked against the group tables. Germany did not take part in Euro 2014 (tournament days kept, no Germany games). The 2019 World Championship (10–27 Jan, co-hosted by Germany) lies in the test period.
- **Known in advance?** Tournament dates are fixed years ahead; group-stage / preliminary-round fixtures are fixed at the draw, about half a year ahead. Germany's later games (main round, knockout) depend on results and are **not** included (would be leakage for a forecast a year ahead, DECISIONS.md 2026-11-30). Results and attendance are never used.
- **`cruise_call`, `cruise_call_multi`**: from the yearly Kiel call lists of [kreuzfahrtschiffehamburg.de](https://kreuzfahrtschiffehamburg.de/kiel-2013/) (`/kiel-2013/` … `/kiel-2019/`), downloaded and parsed by `features/cruise_calls.ipynb` into `cruise_calls_kiel.csv` (one row per call: arrival date and time, departure, ship, berth; 963 calls on 644 days). A call counts on its arrival day. The lists hold about 95 % of the official Port of Kiel totals (2013–2019: 125, 120, 124, 137, 138, 157, 162 vs. 128, 127, 133, 147, 143, 169, 174), so a few calls are missing. Errors on the pages (time `08.00`, ship names split in two, weekday column shifted, month counts off by one) are repaired in the notebook. All berths are kept (79 % Ostseekai, city centre). Most calls fall on Saturdays (353 of 963).
- **Cruise calls known in advance?** Calls are booked a year or more ahead. The 2019 list is dated 27.07.2018, i.e. it is the schedule known before the test year. Lists for earlier years were last updated during or after the season, so training may already reflect a few late changes – acceptable for describing the past.
- **`kiellauf`**: race day of the Kiel.Lauf (held since 1988, usually the 2nd Sunday of September). Dates: 2013-09-08 (26th edition), 2014-09-14, 2015-09-13, 2016-09-11, 2017-09-10, 2018-09-09 (31st), 2019-09-08 (32nd). Sources: KLV Kiel report and davengo results (2013), runinternational.eu calendars (2014, 2016), laufpix.de calendar (2015, 2017, 2019), Runner's World report (2018), davengo event page (2019). 2014 and 2015 rest on one calendar listing each, but fit the 2nd-Sunday pattern. Only the race Sunday is tagged. **Known in advance:** the date is published many months ahead (registration opens in spring). Only 4 race days fall in the exploration's training split (2013–2016), so any effect estimate is very uncertain.
- **`kieler_umschlag`**: dates confirmed for 2013 (28 Feb – 3 Mar, kiel-journal.de, kirmes-index.de), 2014 (27 Feb – 2 Mar, kirmes-index.de), 2015 (26 Feb – 1 Mar, kielisreal.de), 2018 (1 – 4 Mar, kiel.de "Volles Programm zum 44. Kieler Umschlag") and 2019 (28 Feb – 3 Mar, Kiel-Marketing press page); 2025 and 2026 follow the same rule. All run Thursday to Sunday, ending on the 1st Sunday of March. **2016 (3 – 6 Mar) and 2017 (2 – 5 Mar) are derived from this rule**, no source found. The Sunday is a shopping Sunday (shops open 13–18 h). Known in advance: a fixed traditional date.
- **`mothers_day`, `valentines_day`, `dst_start`, `dst_end`, `black_friday`**: computed from calendar rules, so known years ahead. `dst_start` falls on Easter Sunday in 2013 and 2016 (these days are special days of the holiday package, so the exploration does not use them as event days). Black Friday grew in Germany only from about 2015, so early years may show a weaker effect.
- **`election_sunday`**: Kommunalwahl SH 2013-05-26 and 2018-05-06, Bundestag 2013-09-22 and 2017-09-24, Kiel mayor election 2014-03-23 (Ulf Kämpfer elected in the first round, no run-off; Wikipedia, kiel.de *Kieler Zahlen – Wahlen*), European Parliament 2014-05-25 and 2019-05-26, Landtag SH 2017-05-07. Election dates are set months ahead.
- **Looked for but not added (2026-12-07):** *shopping Sundays* in Kiel – only current dates are online, no list for 2013–2019 (the Umschlag Sunday is covered by `kieler_umschlag`); *CSD Kiel parade* – dates found only for some years (2016-07-30, 2017-07-08, 2018-07-07), none for 2014/2015, and two sources disagree on 2019.
- Overlap: 27 of the 95 football tournament days are Kiel Week days.

## How to add an event

1. Add a row to the table above: tag name, what the event is, which days count, where the dates come from (link), date and your name.
2. Append the dates to `events.csv` as `Datum,tag` rows (one row per day). Cover the training period *and* the test period.
3. Only add events whose dates are **known in advance** (see DECISIONS.md, 2026-11-17). Example: a public holiday or a planned festival is fine; "a day with unusually high sales" is not.
