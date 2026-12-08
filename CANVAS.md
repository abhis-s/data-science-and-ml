# Agentic Data Science Canvas

**Project:** Bakery Sales Prediction
**Team:** Abhishek Sagar (driver), Mudit Joshi, Surya Nannuri
**Version:** 2026-12-08

> Owners: 👤 human decides · 🤖 agent drafts, human approves.
> Keep each block short. Details go in linked files; decisions go in `DECISIONS.md`.

---

## Problem

### 1. Decision 👤
- **Primary business decision:** Each late afternoon (day $t-1$, after closing), the bakery operations manager decides how much of each of the six product groups (`Warengruppe` 1–6) to bake for day $t$ at the Kiel branch. Today's baseline rule without a model is assumed to be **same weekday last week**.
- **Course competition constraint:** Predict daily turnover (`Umsatz`) for the held-out Kaggle test year (`2018-08-01` to `2019-07-31`), where recent sales lags are not available.

### 2. Questions 👤
- **Core question:** What drives daily bakery turnover per product group besides the weekday (Monday–Sunday), and how accurately can we forecast each group?
- **Week 3 hypotheses:**
  1. **Weather** (`1_DatasetCharacteristics/mudit-weather.ipynb`): Does daily weather drive sales, or is warmth confounded by summer?
  2. **Kiel Week** (`1_DatasetCharacteristics/abhishek-kiel-week.ipynb`): Does Kiel Week lift sales compared with normal June days and matching weekdays?
  3. **Season / Month** (`1_DatasetCharacteristics/abhishek-season.ipynb`): How strongly do months and seasons separate the six product groups?
- **What the data cannot answer:** Units/pieces sold or unsold waste (only monetary `Umsatz` is recorded, without prices or stockouts); causal effects (observational data); multi-branch differences (one Kiel branch); and real-world weather forecast error (only observed weather is recorded).

### 3. Audiences 👤
- **Decision-maker:** Bakery operations manager — needs plain-language answers first, action-titled charts with uncertainty, and clear limits (`docs/fact-sheet-for-manager.md`, final slides).
- **Technical reader:** Course instructors and handing-over data team — needs reproducible `uv` notebooks, automated `pytest` checks in `checks/`, and logged choices (`DECISIONS.md`, `experiments/LOG.md`, `README.md`).

### 4. Success 👤
- **Primary metric:** Mean Absolute Percentage Error (**MAPE**) overall and per product group (`1–6`).
- **Baselines to beat:** Same-weekday-last-week for next-day operations; lag-free `Warengruppe × Weekday × month` average (`Card 1`) for the validation year (`2017-08-01`–`2018-07-31`) and Kaggle benchmark.
- **Error trade-offs:** Under-predicting high-demand days causes stockouts; over-predicting perishables (Rolls, Croissants, Cakes) creates waste; small-turnover groups (`4` Confectionery, `6` Seasonal bread) amplify MAPE sensitivity.
- **Analysis plan:** [issues/plan-bakery-sales.md](issues/plan-bakery-sales.md).

---

## Data and method

### 5. Data 🤖
- Three remote read-only CSVs from `intro-to-data-science-and-ml/data/bakery/`, left-joined on `Datum` from sales (`9,334` rows):
  - **Sales (`umsatzdaten_gekuerzt.csv`):** `9,334` rows across `1,819` open days (`2013-07-01`–`2018-07-31`, `38` closed calendar days; `Warengruppe 4` absent on `53` open days; `Warengruppe 6` sold `292` days Oct–Jan only).
  - **Weather (`wetter.csv`):** `2,601` rows (`2012-01-01`–`2019-08-01`); `3` sales days unrecorded in weather; `Wettercode` missing on `24.9%` of merged rows (higher mean sales when missing, likely MNAR for calm weather).
  - **Kiel Week (`kiwo.csv`):** `72` rows (`2012`–`2019`); `45` days (`5` festivals, `2014`–`2018`) fall in the sales range and match `223` sales rows.
- Full technical profile: [docs/data-fact-sheet.md](docs/data-fact-sheet.md) · Manager summary: [docs/fact-sheet-for-manager.md](docs/fact-sheet-for-manager.md).

### 6. Known in advance 👤
- **Confirmed lag-free modeling scope (for both 1-year Kaggle and Phase C/D/E):** Strictly features known at least 1 year ahead — calendar decompositions (`Weekday` Mon–Sun, month, season, weekend, cyclical day-of-year, payday window), Schleswig-Holstein statutory public holidays (including Oct 31 from `2017` onward), pre-/post-holiday & bridge days, Dec 24 / Dec 31 / Mother's Day, verified SH school vacations, `KielerWoche` (+ edge days), categorical/interaction features with `Warengruppe`, and `wetter.csv` weather features/regimes fitted strictly on training (`2013-07-01`–`2017-07-31`).
- **Operational vs. Kaggle distinction:** `wetter.csv` values (`13` missing Kaggle test days imputed from training) are accepted for the competition benchmark; for live day-ahead baking ($t-1$ afternoon), the bakery must substitute **weather forecasts** for observed weather. Recent sales lags (`t-1`, `t-7`) are excluded from competition models because the test year contains no sales rows. See [issues/plan-bakery-sales.md](issues/plan-bakery-sales.md).

### 7. Data decisions 👤
- Left-join `sales -> weather -> kiwo` on `Datum`, retaining all `9,334` sales rows, fill unmatched `KielerWoche` with `0` (`int`), and preserve `38` closed holidays and Oct–Jan `Warengruppe 6` availability explicitly when resampling calendar time series.
- **Chronological split:** Training `2013-07-01`–`2017-07-31` (`7,493` rows, `1,462` open days); validation `2017-08-01`–`2018-07-31` (`1,841` rows, `357` open days); weather medians/bins fitted on training rows only.
- **Time-series group allocation (`2/2/2` reference split, all `6` analyzed now):** Abhishek (`1` Bread, `2` Rolls), Mudit (`3` Croissants, `5` Cakes), Surya (`4` Confectionery, `6` Seasonal bread). Full log: [DECISIONS.md](DECISIONS.md) · Plan: [issues/plan-bakery-sales.md](issues/plan-bakery-sales.md).

### 8. Checks 🤖
- Confirmed 6-stage checkpoints in [issues/plan-bakery-sales.md](issues/plan-bakery-sales.md) (`Load`, `Merge`, `Features`, `Split`, `Predictions`, `Metrics`), executed via `uv run pytest checks`:
  - [checks/test_data_load.py](checks/test_data_load.py): raw sales schema, `9,334` rows, unique `id`, groups `1–6`, `Umsatz >= 0`.
  - [checks/test_data_merge.py](checks/test_data_merge.py): left-join preserves `9,334` rows, unique `(Datum, Warengruppe)`, `KielerWoche ∈ {0, 1}`, all `45` in-range Kiel Week days matched, `38` calendar gaps confirmed.
  - [checks/test_features_and_split.py](checks/test_features_and_split.py): weather plausibility bounds, verified SH holiday/school-break fixtures, zero missing engineered values across train/val/365-day test window, train-only imputer leakage invariance, and disjoint chronological split.

---

## Evidence and action

### 9. Experiments 🤖
<!-- Experiment cards and their status; best result so far vs. baseline. Link experiments/LOG.md. -->

### 10. Findings 🤖
- **Weather (`1_DatasetCharacteristics/mudit-weather.ipynb`):** Warm days sell ~50% more than frosty days across the year, but that link is largely **summer confounding**; within the same month, temperature shifts sales little and rain/clouds/wind move sales by only 1–3%.
- **Kiel Week (`1_DatasetCharacteristics/abhishek-kiel-week.ipynb`):** Across all `5` festivals (`2014–2018`, `45` days), Kiel Week lifts daily turnover by **`+22.4%`** over normal June days (`1,291` vs. `1,055`; `+18.8%` to `+24.9%` every year), with midweek–Saturday gains (`+18.8%` to `+22.1%`) led by **Croissants (`+35.3%`)** and **Rolls (`+30.4%`)** vs. Bread (`+5.2%`).
- **Season & Month (`1_DatasetCharacteristics/abhishek-season.ipynb`):** Open-day turnover averages **`+41.9%`** higher in Summer (`1,304.5`) than Winter (`919.2`), peaking in **August (`1,435.0`, `+69.5%` above January `846.6`)** every year; Croissants & Rolls drive summer peaks, Confectionery peaks in February (`124.2`), and Seasonal bread sells Oct–Jan only (peaking at `80.2` in Dec).

### 11. Recommendation 👤
<!-- What the decision-maker should do, under which conditions. Signed off by the team. -->

---

## Open questions
- **Kaggle test download & rules:** Download competition test file locally (keep out of public Git) and document test `id` counts/rules in `AGENTS.md` when starting Phase D (Abhishek / Team).
- **Teammate Git sync:** Confirm Mudit Joshi and Surya Nannuri have `git config pull.rebase false` enabled before pulling local commits once pushed (Team).
- **EduHub author cleanup:** Have Christian Hase click *Leave project* on `project/2256` before final submission (Abhishek / Christian).

## Decision log
See [DECISIONS.md](DECISIONS.md).
