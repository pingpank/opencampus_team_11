# Glossary

One entry per term, variable or code the project uses. Keep the canonical name, the meaning, the unit and anything that is easy to get wrong.

| Term | Meaning | Unit / values | Notes |
|---|---|---|---|
| Umsatz (turnover) | Turnover of one product group in the branch on one day | € (float) | Not pieces; on sold-out days it understates demand. Target of the forecast. |
| Warengruppe (product group) | Product category | 1 Bread, 2 Rolls, 3 Croissant, 4 Confectionery, 5 Cake, 6 Seasonal bread | Group 6 only sold late Oct – early Jan (5 seasons in data). |
| id | Row key of the sales file | YYMMDD·10 + Warengruppe (e.g. 1307011) | Redundant with Datum + Warengruppe; not a feature. |
| Bewoelkung | Mean cloud cover | octas, 0 = clear … 8 = overcast | Observed, not forecast. |
| Temperatur | Mean daily temperature in Kiel | °C | Observed, not forecast. |
| Windgeschwindigkeit | Mean wind speed | m/s | Observed, not forecast. |
| Wettercode | WMO present-weather code | 00–99 (41 distinct values in data) | Missing on 669 days, most likely "no notable weather"; not missing at random. |
| KielerWoche | Kiel Week day flag | 1 = Kiel Week day, 0 = not (set after merge) | 9 days per year; known well in advance. |
| Season (group 6) | Period in which seasonal bread is sold | late Oct – early Jan | Start varies by ~10 days between years. |
| Datum | Calendar day of the sale | date, 2013-07-01 – 2018-07-31 | 38 days without any sales (holidays, likely closed). |
| MAPE | Mean Absolute Percentage Error: average of \|forecast − actual\| / actual | % | Course metric; computed per product group. Over- and under-forecasting count equally. |
| Cut-off | Last day whose turnover may be used as input | date | Kaggle: 2018-07-31; validation: 2017-07-31. Nothing after it, no lags inside the forecast year (DECISIONS 2026-11-30). |
| Previous-year rule | Naive baseline for the one-year-ahead forecast: turnover of the same group on the same weekday 52 weeks earlier; 104 weeks if that lies after the cut-off; further back in 1-week steps if no value | € | Replaces the last-week rule as baseline (2026-11-30). |
| Naive baseline ("last-week rule", no longer used as baseline) | Forecast for t+1 = turnover of the same group on the same weekday one week earlier (t+1−7) | € | Stand-in for the unknown current practice. If that day has no value, go back further in steps of one week. |
| Known in advance | Information available at closing time of day t | – | See canvas block 6; everything else is leakage. |
| hol_\<name\> | Holiday / special-day flag (e.g. `hol_silvester`) | 1 = that day, 0 = not | Only for days the bakery is open; built by `0_DataPreparation/thore_holiday_features.py`. |
| daybefore_\<name\> (day before a holiday) | Calendar day before a holiday or special day (e.g. `daybefore_karfreitag` = Thursday before Easter) | 1 / 0 | Before a closed holiday this is the last open day (people stock up). Not created where it would always equal a `hol_*` flag (e.g. 31 Dec), see EVENTS.md. |
| Bridge day (`bridge_day`) | Working day squeezed between a holiday and the weekend: Friday after a Thursday holiday, Monday before a Tuesday holiday; also 27–29 Dec | 1 / 0 | Many people take the day off. |
| after_closed_day | First open day after the bakery was closed for a holiday (e.g. 2 Jan, 27 Dec) | 1 / 0 | Restocking after the closure. |
| dtnh_2, dtnh_3 | "Days to next holiday": the next holiday or special day is 2 / 3 days away | 1 / 0 | 1 day away is covered by `daybefore_*`. |
| rainy_day | Weather feature: DWD rain (`Niederschlag_mm`, measured 06–06 UTC) of the day is at least 2 mm | 1 / 0 | 28 % of training days. Built in `0_DataPreparation/features/katharina-weather.ipynb` (DECISIONS 2026-12-03). |
| temp_mean | Weather feature: DWD daily mean temperature at Kiel-Holtenau | °C | Not the course `Temperatur` (that one averages ~2 °C higher). |
| cloud_cover | Weather feature: DWD daily mean cloud cover; 36 gap days filled from Schönhagen − 0.5 | eighths, 0 = clear … 8 = overcast | Not integer (daily mean). |
| wd_\<Mon…Sun\> | Calendar feature: weekday as one-hot columns (one column per weekday, exactly one is 1) | 1 / 0 | Ordered Monday to Sunday. Built in `0_DataPreparation/features/katharina-previous-year.ipynb` (DECISIONS 2026-12-03). |
| month_\<01…12\> | Calendar feature: month as one-hot columns | 1 / 0 | Linear regression: drop one column per block in the model step. |
| doy_sin, doy_cos | Calendar feature: day of the year as a point on a circle, so 31 Dec and 1 Jan lie next to each other | −1 … 1 | Always used as a pair. |
| trend | Calendar feature: years since 2013-07-01 | years (float) | Lets a model follow the slow change in turnover level (e.g. rolls −15 % from 2013/14 to 2016/17). |
| Previous-year feature (lag) | Turnover of the same group on the same weekday 52 weeks (364 days) earlier, used as model input | € | No value before 2014-06-30 (issue 004). Must not reach past the cut-off. Event days are replaced (DECISIONS 2026-12-03). |
| prev_year | Previous-year feature, single day: same group and weekday 52 weeks earlier; if that was not a normal day, the mean of the normal days ±1 week (up to ±4 weeks) | € | Only uses turnover from before the row's own forecast year (≤ 2017-07-31 for rows up to 2018-07-31, ≤ 2018-07-31 for test rows), so it is safe in both the validation and the Kaggle run. |
| prev_year_smooth | Previous-year feature, smoothed: mean of the normal days among the same weekday 50–54 weeks earlier | € | Same cut-off rule as `prev_year`. Better guide than the single day for groups 1–5, worse for seasonal bread (DECISIONS 2026-12-03). |
| Normal day (previous-year feature) | A day on which the group has turnover and which is not a public holiday, special day or Kiel Week day | – | If the day 52 weeks back is not normal, the mean of the normal days ±1 week is used (up to ±4 weeks). |
| Forecast horizon | How far ahead the forecast is made | 1 day | Made at closing time for the next day. |
