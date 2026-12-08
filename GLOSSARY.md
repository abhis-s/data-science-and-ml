# Glossary

One entry per term, variable or code the project uses. Keep the canonical name, the meaning, the unit and anything that is easy to get wrong.

| Term | Meaning | Unit / values | Notes |
|---|---|---|---|
| `id` | Row identifier (`YYMMDD` + `Warengruppe`) | 7-digit integer (e.g. `1307011`) | Unique key in `umsatzdaten_gekuerzt.csv` and Kaggle submissions |
| `Datum` | Calendar date | `YYYY-MM-DD` | Join key across sales, weather, and Kiel Week |
| `Warengruppe` | Product category code | `1` Bread, `2` Rolls, `3` Croissants, `4` Confectionery, `5` Cakes, `6` Seasonal bread | Group `6` sold Oct–Jan only (`292` days); Group `4` absent on `53` open days |
| `Umsatz` | Daily turnover per product group | Monetary turnover (currency unstated; `7.05`–`1,879.46`) | Forecast target; revenue proxy, not unit count or unsold waste |
| `Bewoelkung` | Mean daily cloud cover | Octas (`0` clear – `8` overcast; `NaN` on `10` weather rows) | Observed daily mean |
| `Temperatur` | Mean daily air temperature | °C (`wetter.csv`) | Observed daily mean |
| `Windgeschwindigkeit` | Mean daily wind speed | m/s (`wetter.csv`) | Observed daily mean |
| `Wettercode` | WMO present weather code | Integer code `00–99` (`NaN` on `669` weather rows / `24.9%` of merged rows) | Missingness correlates with higher mean sales (`226.00` vs `200.36`, likely no notable rain/snow) |
| `KielerWoche` | Kiel Week festival indicator | `1` festival day (`9` days/year in June), `0` otherwise | Unmatched dates after left join are filled with `0`; `5` festivals (`45` days) fall in sales period (`2014–2018`) |
| `Closed day` | Calendar date with no sales rows | `38` days between `2013-07-01` and `2018-07-31` | Mostly public holidays (e.g. Dec 25/26, Jan 1, Good Friday, May 1); resample to calendar days before lag/rolling ops |
| `Weekday` | Day of week | Ordered `Monday` to `Sunday` | Never order weekdays alphabetically (`AGENTS.md`) |
| `MAPE` | Mean Absolute Percentage Error | Percentage (`%`) | Primary evaluation metric overall and per product group |
| `Validation split` | Held-out model selection year | `2017-08-01` to `2018-07-31` (`1,841` rows, `357` open days) | Exact Aug–Jul seasonal twin preceding the `2018-08-01`–`2019-07-31` Kaggle test year |
| `Public holiday` | Schleswig-Holstein statutory holiday | Binary (`0`/`1`), derived flags for day before/after & bridge days | Includes `Oct 31` Reformation Day from `2017` onward (500th anniversary `2017`, permanent SH law `2018+`) |
| `School holiday` | Schleswig-Holstein official school break | Binary (`0`/`1`) from official SH `Schulferien` calendars (`2013–2019`) | Excludes single-day weekday holidays already tagged separately; captures family vacation traffic shifts |
| `Weather regime` | Grouped WMO present weather category | `missing`, `clear_or_clouds`, `mist_haze`, `fog`, `rain`, `snow_sleet`, `thunderstorm` | Reduces `41` sparse `Wettercode` values into interpretable categories while keeping `missing` explicit |
