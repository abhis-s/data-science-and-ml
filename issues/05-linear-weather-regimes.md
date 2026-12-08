# Card 5: Linear Regression + Weather Regimes & Missing-`Wettercode` Signal

**Labels:** `experiment`, `ready-for-agent`  
**Phase:** E (Week 6)

## Hypothesis

Adding train-imputed `weather_regime` categories (preserving `wettercode_missing` as an explicit MNAR signal) plus `Bewoelkung` / `Windgeschwindigkeit` / `temper_bin` from `abhishek-weather-features.ipynb` reduces residual within-month error without overfitting seasonal noise.

## Change

Adds `fit_weather_imputer` + `transform_weather_features` predictors (`weather_regime` including `regime_missing` == `wettercode_missing`, train-imputed `Bewoelkung`, and `Windgeschwindigkeit`; retaining continuous `Temperatur` from Card 2/3 rather than redundant `temper_bin`) cleanly on top of the best prior linear card (`Card 3`) in `3_Model/card-5-linear-weather.ipynb`.

## Decision rule

- **Forecast:** Adopt if overall validation MAPE improves over the best linear model so far by at least **`0.2` percentage points** with no `Warengruppe` worsening by more than **`2.0` points**; otherwise reject to keep the linear specification parsimonious.

## Checks

- All prior checks remain green; verify train-only weather imputation (`<= 2017-07-31`) leaves zero missing features on all `1,830` test rows (`13` missing weather dates covered).

## Blocked by

- [04-linear-holidays.md](04-linear-holidays.md) (`Card 4`)
