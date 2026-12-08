# Experiment log

One entry per run that counts. Never delete entries; mark superseded ones.

## 2026-12-08: Card 1 End-to-End Lag-Free Baseline (`Warengruppe × Weekday × month` Mean)
**Change vs. previous best:** Initial end-to-end benchmark (`None` prior model); lag-free stratified mean fitted on `2013-07-01`–`2017-07-31` (`2_BaselineModel/baseline.py`, `2_BaselineModel/card-1-baseline.ipynb`).
**Data / features:** Raw sales `umsatzdaten_gekuerzt.csv` (`7,493` training rows, `1,841` validation rows; `Warengruppe`, `Weekday` Mon–Sun, `month` with hierarchical fallback); Kaggle output `scratch/submissions/card1_baseline.csv` (`1,830` rows, range `55.21–705.18`).
**Config / seed(s):** Deterministic lookup mean (`TRAIN_END=2017-07-31`, `strict=True`, no stochastic seed).
**Validation result:** **`22.04%` MAPE** (`Median APE = 16.92%`, `MAE = 37.38`) across `1,841` validation rows (standing baseline).
**By segment:** `1` Bread **`19.91%`** (`med 16.32%`, `MAE 24.30`, `bias -4.70`, `n=357`) · `2` Rolls **`18.87%`** (`med 16.53%`, `MAE 63.40`, `bias +39.05`, `n=357`) · `3` Croissants **`21.03%`** (`med 17.00%`, `MAE 31.78`, `bias +2.60`, `n=357`) · `4` Confectionery **`25.66%`** (`med 18.93%`, `MAE 21.01`, `bias +1.62`, `n=357`) · `5` Cakes **`19.68%`** (`med 15.29%`, `MAE 48.77`, `bias +20.56`, `n=357`) · `6` Seasonal bread **`54.31%`** (`med 26.54%`, `MAE 22.27`, `bias +2.19`, `n=56`).
**Limits / Notes:** (1) `Umsatz` tracks daily money taken (currency unstated), not unit piece counts or unsold waste; (2) no year/trend term causes systematic over-prediction in `Rolls` (`+39.05`/day) and `Cakes` (`+20.56`/day) across `2017–18` (perishable-waste risk); (3) `Seasonal bread` `54.31%` MAPE vs. `26.54%` median APE & `22.27` MAE is inflated by low-turnover outliers (`2017-11-14` `7.05` vs `57.07` = `709.36%` APE); (4) lag-free benchmark is **not yet compared** against operations' lagged `same-weekday-last-week` rule.
**Checks:** All passing (`uv run pytest checks -v`: `9 passed`, Checkpoints 1–6 green after red-before-green Checkpoints 5 & 6).
**Kaggle public score:** `0.19990` (`19.99%` public leaderboard MAPE across Kaggle's public test slice; model selection stays anchored to `2017-08-01`–`2018-07-31` validation MAPE).
**Verdict:** `Forecast`: **adopted** as standing lag-free baseline (`22.04%` validation MAPE) | `Finding`: **accepted** (Axis 1 Validity: `accept`; Axis 2 Question/Audience: `accept`).
**Commit:** Phase D baseline commit (`2_BaselineModel/card-1-baseline.ipynb`)

<!--
## YYYY-MM-DD: <card id> <short title>
**Change vs. previous best:** <one line>
**Data / features:** <version or commit>
**Config / seed(s):** <...>
**Validation result:** <metric overall> (baseline: <metric>)
**By segment:** <metric per relevant group>
**Checks:** all passing / <which failed>
**Verdict:** adopted / rejected / inconclusive, with reason
**Commit:** <sha>
-->
