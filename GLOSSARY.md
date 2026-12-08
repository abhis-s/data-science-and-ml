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
