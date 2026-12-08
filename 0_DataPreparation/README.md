# Data Preparation

Shared lag-free feature engineering pipeline and notebooks built inside `CANVAS.md` **Block 6** (`Known in advance` $\ge 1$ year ahead, no target sales lags) with all fitted statistics learned strictly on the training split (`2013-07-01` to `2017-07-31`).

## Shared Feature Pipeline

- [features.py](features.py) — canonical data loading, left join (`merge_bakery_tables`), chronological split (`split_by_date`), Schleswig-Holstein holiday/school-break features (`build_holiday_features`), Monday–Sunday calendar/interaction features (`build_calendar_interaction_features`), and train-only weather imputation & regime grouping (`fit_weather_imputer`, `transform_weather_features`).

## Feature Notebooks

- [abhishek-holidays.ipynb](abhishek-holidays.ipynb) — Schleswig-Holstein statutory public holidays (`Oct 31` starting `2017`), day-before/after holiday spikes, bridge days, Christmas Eve / New Year's Eve (`+175.4%`, `Cakes 6.3x`), Mother's Day, SH school breaks (`+10.1%`), and payday windows.
- [abhishek-calendar-interactions.ipynb](abhishek-calendar-interactions.ipynb) — Monday–Sunday one-hot encoding (`drop_first=True`), cyclical `(doy_sin, doy_cos)` wrap, Kiel Week pre/post edge windows, Oct–Jan `Seasonal bread` flag, and `Weekday × Warengruppe` interactions showing opposite weekend swings (`Confectionery 157`, `Rolls 133`, `Bread 60` on Sunday).
- [abhishek-weather-features.ipynb](abhishek-weather-features.ipynb) — Train-only monthly median imputation covering validation and all `13` missing Kaggle test-year dates with zero remaining `NaN`s, WMO `weather_regime` grouping (`missing Wettercode` `+2.2%` vs. `rain` `-1.6%` within month & weekday), and `Temperatur` / `Bewoelkung` bins.
