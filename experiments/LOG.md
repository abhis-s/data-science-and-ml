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
**Commit:** `4f218d5` (Card 1 implementation, checks, verdict & Kaggle score)

## 2026-12-08: Card 2 Core Linear Regression (`OLS` main effects)
**Change vs. previous best:** Replaced `Card 1` lookup cells with additive `statsmodels` OLS regression (`3_Model/card-2-linear-core.ipynb`, `3_Model/linear_pipeline.py`: `Warengruppe`, `Weekday` Mon–Sun, `month`, `KielerWoche`, train-imputed `Temperatur`, `25` params).
**Data / features:** Merged training rows (`7,493` rows, `<= 2017-07-31`) -> `1,841` validation rows; zero interaction terms; Kaggle CSV `scratch/submissions/card2_linear_core.csv` (`1,830` rows).
**Config / seed(s):** Deterministic OLS (`drop_first=True`, `matrix_rank=25/25`, `R²_train=0.7366`, `Adj R²=0.7358`, `0` clipped validation negatives).
**Validation result:** **`31.86%` MAPE** (`Median APE = 23.05%`, `MAE = 48.64`) vs. `Card 1` **`22.04%` MAPE** (**`+9.82` pp worse**).
**By segment:** `1` Bread `37.39%` (`+17.48` pp, `bias -4.72`) · `2` Rolls `28.57%` (`+9.70` pp, `bias +40.64`) · `3` Croissants `25.02%` (`+3.99` pp, `bias +3.48`) · `4` Confectionery `45.74%` (`+20.09` pp, `bias +1.29`) · `5` Cakes `18.96%` (`-0.71` pp, `bias +20.25`) · `6` Seasonal bread `55.00%` (`+0.69` pp, `bias -1.49`).
**Limits / Notes:** Additive weekday & summer bumps distort inverse-weekend products (`Bread`, `Confectionery`), proving main-effect OLS without interactions is misspecified (`95%` day-clustered validation CI `[30.38%, 33.28%]`). Associational evidence from one Kiel branch only; `Umsatz` is revenue (currency unstated, not pieces or waste); `MSE` weighting favors high-volume groups; missing trend leaves `+40.6`/`+20.3` Rolls/Cakes bias; `Temperatur` uses `wetter.csv` (real operations need forecasts).
**Checks:** All passing (`uv run pytest checks -v`: `14 passed`, Checkpoints 1–6 green).
**Kaggle public score:** `0.32300` (`32.30%` public leaderboard MAPE).
**Verdict:** `Forecast`: **rejected** (misses `<= 21.54%` rule vs Card 1) | `Finding`: **accepted** (Axis 1 Validity `accept` & Axis 2 Question/Audience `accept`; team sign-off).
**Commit:** Phase E OLS milestone (`3_Model/linear_pipeline.py`, current commit)

## 2026-12-08: Card 3 Linear Regression + Weekday & Season × Warengruppe Interactions
**Change vs. previous best:** Added `Weekday × Warengruppe`, `Season × Warengruppe` (omitting zero `Spring`/`Summer` columns for `Seasonal bread`), and cyclical `(doy_sin, doy_cos)` (`3_Model/card-3-linear-interactions.ipynb`, `70` params).
**Data / features:** Phase C calendar interaction module (`build_calendar_interaction_features`), fitted strictly on `<= 2017-07-31`; Kaggle CSV `scratch/submissions/card3_linear_interactions.csv` (`1,830` rows).
**Config / seed(s):** Deterministic OLS (`matrix_rank=70/70`, `R²_train=0.8155`, `Adj R²=0.8137`, `0` clipped validation negatives).
**Validation result:** **`23.82%` MAPE** (`Median APE = 18.29%`, `MAE = 39.20`) — **`-8.04` pp vs. Card 2 (`31.86%`)**, but **`+1.78` pp vs. Card 1 (`22.04%`)** (best linear model in Phase E).
**By segment:** `1` Bread `23.28%` (`+3.37` vs C1, `bias -4.57`) · `2` Rolls `20.37%` (`+1.49` vs C1, `bias +39.97`) · `3` Croissants `20.88%` (`-0.15` vs C1, `bias +2.99`) · `4` Confectionery `30.66%` (`+5.01` vs C1, `bias +1.88`) · `5` Cakes `19.82%` (`+0.14` vs C1, `bias +20.72`) · `6` Seasonal bread `49.93%` (`-4.38` vs C1, `bias -1.45`).
**Limits / Notes:** Captures Sunday inversion (`wd_Sunday = -60.0` Bread vs `wd_Sunday_x_wg_2 = +234.2` Rolls, `+174.2` net vs Mon; `95%` day-clustered CI `[22.59%, 25.12%]`), yet trails `Card 1` (`+1.78` pp) because 4-season interactions + shared `month`/`KielerWoche` + `MSE` underfit Feb Confectionery and weight `Rolls`/`Cakes` (trend bias `+40.0`/`+20.7`). Associational evidence from one Kiel branch only; `Umsatz` is turnover (currency unstated), not pieces/waste; `Temperatur` needs forecasts in live baking.
**Checks:** All passing (`uv run pytest checks -v`: `14 passed`).
**Kaggle public score:** `0.22152` (`22.15%` public leaderboard MAPE).
**Verdict:** `Forecast`: **rejected vs. Card 1** (`+1.78` pp behind `Card 1`, best OLS model vs. Card 2) | `Finding`: **accepted** (Axis 1 Validity `accept` & Axis 2 Question/Audience `accept`; team sign-off).
**Commit:** Phase E OLS milestone (`3_Model/linear_pipeline.py`, current commit)

## 2026-12-08: Card 4 Linear Regression (Card 3) + Holidays, Silvester & School Breaks
**Change vs. previous best:** Added `build_holiday_features` (`9` flags: public holiday, day before/after, bridge day, Dec 24, Dec 31, Mother's Day, SH school holidays, payday window) onto `Card 3` (`3_Model/card-4-linear-holidays.ipynb`, `79` params).
**Data / features:** Verified SH statutory/school calendars (`2013–2019`); Kaggle CSV `scratch/submissions/card4_linear_holidays.csv` (`1,830` rows).
**Config / seed(s):** Deterministic OLS (`matrix_rank=79/79`, `R²_train=0.8481`, `Adj R²=0.8465`, `0` clipped validation negatives).
**Validation result:** **`24.60%` MAPE** (`Median APE = 18.28%`, `MAE = 38.47`) vs. `Card 3` **`23.82%`** (**`+0.78` pp worse MAPE** despite lowering `MAE` `-0.73` and beating `Card 1` on `Cakes` & `Croissants`).
**By segment:** `1` Bread `24.82%` (`+1.54` vs C3) · `2` Rolls `19.01%` (`-1.36` vs C3) · `3` Croissants `19.43%` (`-1.45` vs C3) · `4` Confectionery `35.41%` (`+4.75` vs C3) · `5` Cakes `18.76%` (`-1.06` vs C3) · `6` Seasonal bread `60.15%` (`+10.22` vs C3).
**Limits / Notes:** Un-interacted `is_new_years_eve = +397.69` (`Umsatz`, driven by Dec 31 `Cakes`, inflating `Confectionery` to `1,254%` APE on `2017-12-31`), while `is_day_after_holiday` (`+29.73`) and `is_school_holiday` (`+29.33`) hit `Seasonal bread` (`0` rows on Dec 31; `95%` day-clustered CI `[22.60%, 27.03%]`). Illustrates `MSE` vs `MAPE` scale mismatch; rare holidays (`n=4` calendar days) carry wide uncertainty; one-branch associational turnover (`currency unstated`), `+41.8`/`+22.5` Rolls/Cakes trend bias, and forecast-weather limit apply.
**Checks:** All passing (`uv run pytest checks -v`: `14 passed`).
**Kaggle public score:** `0.22962` (`22.96%` public leaderboard MAPE).
**Verdict:** `Forecast`: **rejected** (misses `<= 23.52%` bar vs `Card 3` and `Confectionery`/`Seasonal bread` exceed `+2.0` pp guard) | `Finding`: **accepted** (Axis 1 Validity `accept` & Axis 2 Question/Audience `accept`; team sign-off).
**Commit:** Phase E OLS milestone (`3_Model/linear_pipeline.py`, current commit)

## 2026-12-08: Card 5 Linear Regression (Card 3) + Weather Regimes & Missingness
**Change vs. previous best:** Stacked train-imputed `weather_regime` (`missing Wettercode`, `rain`, `mist_haze`, `fog`, `snow_sleet`, `thunderstorm`), `Bewoelkung`, and `Windgeschwindigkeit` cleanly atop **`Card 3`** (`23.82%`, skipping rejected `Card 4`; `3_Model/card-5-linear-weather.ipynb`, `78` params).
**Data / features:** Monthly weather medians fit strictly `<= 2017-07-31` (`13` Kaggle test weather gaps imputed with `0` NaNs); Kaggle CSV `scratch/submissions/card5_linear_weather.csv` (`1,830` rows).
**Config / seed(s):** Deterministic OLS (`matrix_rank=78/78`, `R²_train=0.8163`, `Adj R²=0.8144`, `0` clipped validation negatives).
**Validation result:** **`23.86%` MAPE** (`Median APE = 19.02%`, `MAE = 39.21`) vs. `Card 3` **`23.82%`** (**`+0.04` pp**).
**By segment:** `1` Bread `23.45%` (`+0.17` vs C3) · `2` Rolls `20.35%` (`-0.01` vs C3) · `3` Croissants `20.53%` (`-0.35` vs C3) · `4` Confectionery `31.25%` (`+0.58` vs C3) · `5` Cakes `19.80%` (`-0.02` vs C3) · `6` Seasonal bread `49.02%` (`-0.91` vs C3).
**Limits / Notes:** Confirms `mudit-weather.ipynb` & `abhishek-weather-features.ipynb`: daily weather adds negligible linear gain beyond seasonal/product-weekday interactions (`R²` `+0.0008`; `95%` day-clustered CI `[22.66%, 25.14%]`; kept continuous `Temperatur` rather than redundant `temper_bin`). Associational links from one Kiel branch only (`Umsatz`, currency unstated, not pieces/waste); pooling `2013–2017` keeps `+39.9`/`+20.6` Rolls/Cakes bias; live operations must use weather forecasts rather than observed `wetter.csv`.
**Checks:** All passing (`uv run pytest checks -v`: `14 passed`).
**Kaggle public score:** `0.22071` (`22.07%` public leaderboard MAPE).
**Verdict:** `Forecast`: **rejected** (misses `-0.2` pp bar vs `Card 3`; `Card 3` remains best Phase E linear model) | `Finding`: **accepted** (Axis 1 Validity `accept` & Axis 2 Question/Audience `accept`; team sign-off).
**Commit:** Phase E OLS milestone (`3_Model/linear_pipeline.py`, current commit)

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


## 2026-12-22 | Surya Nannuri · Week 6 Christmas countdown

[Individual card](../issues/surya-linear-christmas.md) · [Results](../3_Model/surya-linear-christmas-proximity.ipynb)

Card 2 plus one seasonal bread countdown input. Deterministic OLS, same 7,493 training and 1,841 validation rows as Cards 1–5. MAPE went from 31.864% to 31.688% overall and from 55.00% to 49.66% on seasonal bread. The corresponding change on Card 3 moved seasonal bread from 49.93% to 50.10%.

**Forecast — reject.** Still behind Card 3 and Card 1 overall. **Finding — accept for the validation year.** The effect depends on the starting model. Private Kaggle files were unavailable. Team review pending.

## 2026-12-22 | Card 6 shared network, local proposal from Surya Nannuri

[Experiment plan](../issues/06-team-network.md) · [Notebook](../3_Model/card-6-team-network/week-7.ipynb) · [Per-run results and settings](../3_Model/card-6-team-network/results.json) · [Loss histories](../3_Model/card-6-team-network/loss-history.csv)

Local base revision 6561994 with uncommitted Week 7 additions. The data identifier is the SHA-256 digest of the parsed sales table serialized as CSV. Use the same training cutoff and evaluation year as Cards 1–5. The reference reproduces the no-dropout architecture from Surya's earlier practice experiment. The same validation year was used before, so this is a reproducibility check on historical data.

**Checks.** Two three-step runs on the same 64 rows gave identical losses. Product IDs and recovered targets matched the sales rows. Initial scaled MSE was 1.0484 versus 0.9999 for a constant. A separate 120-step tiny-batch run cut loss from 1.1049 to 0.0090. Fixed Adam rate 0.003. No tuning sweep.

**Scores.** Three full 30-epoch runs returned 19.85%, 20.94% and 19.97% validation MAPE for seeds 17, 42 and 83. Mean 20.25%, sample SD 0.60 points. The 1.79-point improvement over Card 1 exceeds the proposed 0.5-point threshold and every group improved on average. Averaging the three revenue predictions before scoring gave 20.11% MAPE separately.

**Review.** Mean training loss continued to fall, while validation loss moved around a plateau. No sustained divergence. Seasonal bread remained uncertain. Recommend testing Card 6 as the team reference. No team decision or competition submission recorded.

**Proposed verdicts for team review.** Forecast — adopt as the validation reference for tuning. Finding — accept the historical improvement with the stated uncertainty. This simple reference uses standardised log revenue and a fixed 30 epochs for comparison with the earlier rehearsal. The course starter suggests standardised raw revenue and early stopping. Team approval and Kaggle scoring are still pending.

## 2026-12-22 | Surya Nannuri · Individual dropout test

[Experiment](../issues/surya-network-dropout.md) · [Scores](../3_Model/card-NN-surya-regularisation/scores.csv) · [Settings and data identifier](../3_Model/card-NN-surya-regularisation/run.json) · [Loss history](../3_Model/card-NN-surya-regularisation/loss-history.csv)

Local work based on fa672f4. Surya Nannuri tested 20% dropout after the first hidden layer. The two versions used identical starting weights and batch orders within each pair. The three seeds were 17, 42 and 83. Training ended on July 31, 2017 (7,493 records) and validation covered August 2017 through July 2018 (1,841 records).

One 64-row diagnostic and six full fits. Each network uses 29 calendar and product inputs, 32 and 16 ReLU neurons and a linear output. Adam learning rate 0.003, batch size 128, fixed 30 epochs, squared loss on standardised log revenue. Scores are computed on the original revenue scale using final weights. The local rerun matched all Card 6 scores and the training and validation loss curves for all three seeds.

Mean validation MAPE fell from 20.25% to 19.74%. The standard deviations were 0.60 and 1.27 percentage points. Overall error fell in two of three runs. Rolls improved by 3.53 points while seasonal bread worsened by 4.30 points.

**Forecast verdict — reject the change.** Keep Card 6 without dropout as the reference. The 0.52-point average gain is smaller than the variation between starts. Seasonal bread exceeds the two-point limit.

**Finding verdict — accept the observed trade-off.** Rolls improved and seasonal bread worsened in all three pairs. This is evidence from one validation year with 56 seasonal bread records. It does not show that dropout always harms this product.
