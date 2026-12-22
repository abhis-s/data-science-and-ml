# Decisions

Newest first. One entry per decision taken at a stop point.

## 2026-12-22 | Individual recommendation for Week 7

**Owner of this experiment:** Surya Nannuri, regularisation. [Experiment card](issues/surya-network-dropout.md) · [Log](experiments/LOG.md)

**Forecast verdict — reject the change.** Keep Card 6 without dropout as the reference. The 0.52-point average gain is smaller than the variation between starts. Seasonal bread exceeds the two-point limit.

**Finding verdict — accept the observed trade-off.** Rolls improved and seasonal bread worsened in all three pairs. This is evidence from one validation year with 56 seasonal bread records. It does not show that dropout always harms this product.

**Team review pending.** Confirm ownership of the input and training-setting experiments. Compare all results before January 5 and record the joint decision separately.

## 2026-12-08: Accept Phase E OLS Findings (`Card 2`–`Card 5`) & Operations Memo (`/to-memo`)
**Canvas block:** 9, 10, 11
**Decision:** Record **`Finding: accepted`** and **`Forecast: rejected`** (vs. `Card 1` `22.04%` or `Card 3` `23.82%`) across all four Phase E linear regression cards (`Card 2` `31.86%`, `Card 3` `23.82%`, `Card 4` `24.60%`, `Card 5` `23.86%`), designate **`Card 3` (`3_Model/card-3-linear-interactions.ipynb`)** as the winning linear model of Week 6 while keeping **Card 1 (`22.04%`)** as the standing forecast benchmark, and publish the signed-off 3-sentence `"For the operations manager"` summary to `README.md` and `CANVAS.md` Block 11.
**Reason:** Both independent `/review-results` axes (`Validity` and `Question/Audience`) accepted the empirical findings: interactions cut linear error by `-8.04` pp (`Card 3`), squared-error additive holidays improve `MAE`/`Cakes`/`Croissants` while distorting low-revenue groups on `MAPE` (`Card 4`), and daily weather regimes add negligible linear lift beyond season (`Card 5`).
**Alternatives considered:** Adopting `Card 3` despite trailing `Card 1` by `+1.78` pp, or stacking `Card 5` onto rejected `Card 4` — rejected by written card rules.
**Decided by:** Abhishek Sagar (team driver sign-off + two-axis `/review-results` `accept`)

## 2026-12-08: Adopt Card 1 lag-free baseline benchmark (`finding: accepted`)
**Canvas block:** 4, 8, 9, 10
**Decision:** Adopt Card 1 (`2_BaselineModel/card-1-baseline.ipynb`, `(Warengruppe, Weekday, month)` training means) as the standing lag-free benchmark (`22.04%` validation MAPE, `16.92%` median APE, `37.38` MAE, `9/9` checks green, Kaggle public score `0.19990`), with both review axes (`Validity` and `Question/Audience`) accepted.
**Reason:** Establishes an end-to-end leak-free benchmark verified against Checkpoints 1–6 and Kaggle submission format, confirming the baseline captures seasonal shape while quantifying where linear models (Cards 2–5) must improve (`Rolls +39.05` / `Cakes +20.56` multi-year bias, `Seasonal bread` `54.31%` outlier sensitivity, and moving/major holidays).
**Alternatives considered:** Rejecting Card 1 due to `Rolls`/`Cakes` trend bias or keeping it provisional — rejected because a simple accepted baseline is required to judge Cards 2–5 cleanly on identical validation rows.
**Decided by:** Abhishek Sagar (team driver approval + two-axis `/review-results` `accept`)

## 2026-12-08: Product-group 2/2/2 reference split and full 6-group time-series EDA
**Canvas block:** 7
**Decision:** Record the `2/2/2` product-group team reference split as **Abhishek Sagar** (`1` Bread, `2` Rolls), **Mudit Joshi** (`3` Croissants, `5` Cakes), and **Surya Nannuri** (`4` Confectionery, `6` Seasonal bread), while analyzing all `6` groups across calendar-resampled time series in `1_DatasetCharacteristics/abhishek-time-series.ipynb` and summarizing them in `docs/trends-for-manager.md`.
**Reason:** Pairs everyday staples, sweet/weekend-heavy baked goods, and intermittent/seasonal categories cleanly by member while ensuring Week 4 catch-up finishes without blocking on individual member availability.
**Alternatives considered:** Analyzing only 2 groups now and leaving 4 blank — rejected by the team so the operations trend summary covers the whole bakery lineup before Phase D modeling.
**Decided by:** Abhishek Sagar (team driver approval)

## 2026-12-08: Lag-free Week 4 feature set and weather validity boundary
**Canvas block:** 6, 7
**Decision:** Build Phase C features (`0_DataPreparation/`) strictly from lag-free variables known at least 1 year in advance (holidays, school breaks, calendar/Kiel Week interactions, and train-fitted weather features), treating `wetter.csv` values as valid for training/validation/Kaggle competition runs while keeping sales lags (`t-1`, `t-7`) out of competition models. Cover all three remaining feature notebooks (`abhishek-holidays.ipynb`, `abhishek-calendar-interactions.ipynb`, `abhishek-weather-features.ipynb`) backed by `0_DataPreparation/features.py`.
**Reason:** The Kaggle test year (`2018-08-01`–`2019-07-31`) has no sales rows and has `13` dates with missing weather rows; keeping all feature transforms fitted strictly on training rows (`<= 2017-07-31`) prevents leakage while remaining valid for Kaggle. For live next-day bakery operations, day-$t$ observed weather is noted as a limit where weather forecasts must be substituted.
**Alternatives considered:** Including `t-1`/`t-7` sales lags — deferred outside the Kaggle modeling pipeline because test sales are unavailable.
**Decided by:** Abhishek Sagar (team driver approval)

## 2026-12-08: Chronological train / validation / test split
**Canvas block:** 4, 7, 8
**Decision:** Lock the historical split to **training `2013-07-01` – `2017-07-31`** (`7,493` open-day rows, `1,462` open days) and **validation `2017-08-01` – `2018-07-31`** (`1,841` open-day rows, `357` open days), keeping **`2018-08-01` – `2019-07-31`** (`365` calendar days) strictly for held-out Kaggle test evaluation. Confirm the 6-stage analysis checkpoints in `issues/plan-bakery-sales.md`.
**Reason:** Validates on the most recent full 12-month seasonal cycle matching the exact Aug–Jul span of the Kaggle test year without shuffling across time.
**Alternatives considered:** Random split (causes severe temporal/seasonal leakage) or shorter 6-month validation (misses half the annual product cycle, including either winter `Seasonal bread` or summer `KielerWoche` peak).
**Decided by:** Abhishek Sagar (team driver approval)

## 2026-12-08: Calendar-day handling for closed holidays and Seasonal bread
**Canvas block:** 5, 7
**Decision:** Keep the `38` zero-sale calendar days and the Feb–Sep off-season for `Warengruppe 6` (Seasonal bread) explicit when computing calendar-day time series, and keep open-day averages clearly labeled when comparing sales intensity.
**Reason:** `umsatzdaten_gekuerzt.csv` omits rows on closed holidays and outside Oct–Jan for Seasonal bread; naive `rolling()` or `pct_change()` over raw rows would mix across gaps.
**Alternatives considered:** Filling all absent rows globally with `0` before exploring — rejected because `Warengruppe 6` is genuinely not sold in summer while `Warengruppe 4` is missing on only `53` open days.
**Decided by:** Abhishek Sagar (documented from data profiling; confirm with Mudit Joshi & Surya Nannuri)

## 2026-12-08: Left-join merge and missing-value policy
**Canvas block:** 5, 7
**Decision:** Left-join `umsatzdaten_gekuerzt.csv` with `wetter.csv` and `kiwo.csv` on `Datum`, retaining all `9,334` sales rows; fill missing `KielerWoche` with `0` (`int`), and preserve missing weather values (`Bewoelkung`, `Temperatur`, `Windgeschwindigkeit`, `Wettercode`) as `NaN` during exploration.
**Reason:** Every sales row must be preserved (`9,334` rows), `kiwo.csv` only lists active festival days, and `Wettercode` missingness (`24.9%`) appears informative (mean turnover `226.00` when missing vs `200.36` when present).
**Alternatives considered:** Inner join (would drop `3` sales days with missing weather rows) or dropping `Wettercode` immediately (would discard a non-random signal).
**Decided by:** Abhishek Sagar (for team review)

## 2026-12-08: Dual-horizon project framing (next-day operations vs. 1-year Kaggle)
**Canvas block:** 1, 4, 6
**Decision:** Frame the bakery decision as a late-afternoon day $t-1$ forecast of daily turnover (`Umsatz`) per product group (replacing a same-weekday-last-week fallback), while explicitly enforcing the lag-free 1-year-ahead Kaggle test constraint (`2018-08-01` to `2019-07-31`) for competition features and evaluation.
**Reason:** Keeps business storytelling and `Known in advance` leakage boundaries aligned across both operational decisions and the course Kaggle benchmark.
**Alternatives considered:** Using sales lags everywhere (fails on the 1-year Kaggle test set) or ignoring the operational decision timing (leaves `Known in advance` ambiguous).
**Decided by:** Abhishek Sagar (for team review)
