# Analysis Plan — Bakery Sales Prediction

*Synthesized from the Project Canvas, Decisions Log, and Glossary after team confirmation of checkpoints and split boundaries.*

## Decision and questions

- **Business & competition goal:** Each late afternoon (day $t-1$), predict next-day daily turnover (`Umsatz`) for each of the six product groups (`Warengruppe` 1–6) at the Kiel branch, while satisfying the held-out 1-year Kaggle evaluation window where recent sales values are unavailable.
- **Core questions:** Which calendar, seasonal, event (`KielerWoche`), holiday, and weather signals beyond the `Weekday` (Monday–Sunday) explain daily `Umsatz`, how cleanly do they generalize across product groups without leakage, and how much do they improve forecast accuracy over a naive baseline?

## Hypotheses

1. **Weather vs. summer confounding:** Across the full year warm days coincide with higher `Umsatz`, but within the same month temperature, `Bewoelkung`, and `Windgeschwindigkeit` add only small daily adjustments once seasonality is modeled; meanwhile, missing `Wettercode` flags calm, drier days (`MNAR`) with higher turnover. **Decision rule:** Keep weather variables and missingness indicators only if train-fitted cross-group checks and Phase E linear/neural validation improve `MAPE` over calendar-only baselines; otherwise keep seasonality and `Wettercode` regime/missingness lean.
2. **Kiel Week festival lift:** Across normal June baselines, `KielerWoche` raises daily `Umsatz` markedly — especially midweek through Saturday and in Croissants and Rolls — while edge days immediately before and after the festival may shift slightly. **Decision rule:** Retain binary `KielerWoche` (and test pre/post transition flags); drop edge flags if validation `MAPE` does not improve or fluctuates noisily across the 5 festivals.
3. **Seasonality and product-group specialization:** Seasonal amplitude differs sharply by `Warengruppe` (Rolls and Croissants surge in summer; Bread and Cakes stay steadier; Confectionery peaks around February; Seasonal bread runs strictly Oct–Jan). **Decision rule:** Include explicit month/season encodings, `Seasonal bread` active-window handling, and `Weekday × Warengruppe` / `Season × Warengruppe` interactions rather than pooling a single seasonal curve across all six categories.
4. **Statutory holidays, pre-holiday rush, and New Year's Eve:** Open public holidays, the day before a `Closed day` or public holiday, bridge days, school vacations, and December 24 / December 31 shift bakery demand substantially relative to an ordinary `Weekday`. **Decision rule:** Keep calendar-known holiday/pre-holiday indicators when training-set lift is clear and stable across years; keep encodings parsimonious for rare single-day events (`n <= 5`) to prevent overfitting in Phase E/F.

## Target and unit

- **Target:** Daily monetary turnover `Umsatz` per product group (continuous, non-negative; revenue proxy rather than piece counts or unsold waste).
- **Unit (row):** One open bakery sales day × one product category (`Datum`, `Warengruppe`), keyed uniquely by `id`.
- **Prediction moment:** Evaluated in two aligned ways: operationally late afternoon of day $t-1$ (for day $t$ baking quantities), and under the competition constraint 1 full year ahead with zero sales lags.

## Data and known in advance

- **Sources and merge (see Decisions Log):** Three read-only source tables left-joined from sales on `Datum`, retaining all `9,334` open-day product records (`1,819` open days across `1,857` calendar days, `2013-07-01` to `2018-07-31`), zero-filling `KielerWoche` to `0`/`1`, and preserving `Closed day` (`38` days) and off-season `Warengruppe 6` absence explicitly when computing time-series rolling metrics.
- **Known-in-advance boundary (`Block 6`):**
  - **Allowed lag-free inputs (known $\ge 1$ year ahead):** Calendar date decompositions (`Weekday` ordered Monday–Sunday, month, season, weekend, cyclical day-of-year, payday window), Schleswig-Holstein statutory public holidays (`including Oct 31 starting 2017`), day-before/after holiday flags, Christmas Eve / New Year's Eve / Mother's Day, verified Schleswig-Holstein school vacations, `KielerWoche` (plus boundary days), categorical one-hot/interaction terms with `Warengruppe`, and weather attributes (`Temperatur`, `Bewoelkung`, `Windgeschwindigkeit`, grouped `Wettercode` regimes, missingness indicators) with any medians/bins fitted **strictly on training rows**.
  - **Competition vs. live caveats:** For the course benchmark, observed `wetter.csv` values (13 test days missing weather rows and requiring train-fitted imputation) are treated as valid inputs; for real bakery operations next-day baking must substitute **weather forecasts**. Recent sales lags (`t-1`, `t-7`) are excluded from Phase C/D/E competition models because the test year contains no sales history.

## Split and evaluation

- **Chronological split (no random shuffling):**
  - **Training:** `2013-07-01` through `2017-07-31` (`7,493` open-day rows, `1,462` open days).
  - **Validation:** `2017-08-01` through `2018-07-31` (`1,841` open-day rows, `357` open days) — chosen because it spans one complete annual cycle matching the calendar structure of the test year.
  - **Test:** Held-out Kaggle year `2018-08-01` through `2019-07-31` (`365` calendar days).
- **Tuning and test hygiene:** Feature exploration, bin boundaries, and missing-value imputation parameters are inspected and fitted strictly on training data. Hyperparameters and model comparisons are evaluated on the validation year; the Kaggle test submission is treated strictly as held-out evaluation rather than tuning feedback.

## Baseline and success

- **Baseline (`Card 1`):** Lag-free historical mean `Umsatz` stratified by `(Warengruppe, Weekday, month)` fitted on the training period and evaluated on the validation year. *(Operations comparison baseline noted alongside: same-weekday-last-week `Umsatz`.)*
- **Metric & segments:** Primary score is **MAPE** overall across all validation rows, paired with **per-`Warengruppe` MAPE (`1`–`6`)** so small-turnover categories (`4` Confectionery, `6` Seasonal bread) cannot mask or distort staple-group errors (`1` Bread, `2` Rolls, `3` Croissants, `5` Cakes).
- **Success bar:** Clear overall and broad per-group validation MAPE reduction vs. `Card 1` under green automated checks, paired with interpretable drivers and honest uncertainty bounds for the operations manager.

## Checkpoints

Confirmed team checkpoints verified via automated checks before accepting any analysis or model result:

1. **Load:** Expected columns (`id`, `Datum`, `Warengruppe`, `Umsatz`), exact sales row count (`9,334`), unique `id`, valid product groups (`1–6`), `Umsatz >= 0`, and plausible weather bounds (`Temperatur` in `[-30, 45]` °C, `Windgeschwindigkeit >= 0`, `Bewoelkung` in `0–8` where present). *Source of truth: raw table schemas and dataset documentation.*
2. **Merge:** Left join preserves exact `9,334` sales rows, unique `Datum` keys in weather and Kiel Week tables, unique `(Datum, Warengruppe)`, binary `KielerWoche` in `{0, 1}`, all `45` in-range festival dates (`223` rows) matched, and `38` calendar closed days confirmed. *Source of truth: key definitions, festival schedule, and full calendar grid.*
3. **Features:** Every engineered feature respects the Block 6 lag-free boundary, statutory/school holiday outputs match external German calendar ground truth (including the 2017 Schleswig-Holstein Reformation Day transition), zero unexpected missing values remain across training, validation, and the 365-day test window (even across missing weather days), and imputer state is invariant to validation-set perturbations. *Source of truth: Block 6 rules, external calendar fixtures, and perturbed-validation invariance check.*
4. **Split:** Latest training `Datum` strictly precedes earliest validation `Datum`, which strictly precedes the test start (`2018-08-01`), zero overlapping dates exist, combined historical rows equal `9,334`, and all `6` product groups appear in both training and validation. *Source of truth: split policy in `DECISIONS.md` and Kaggle test start date.*
5. **Predictions *(Phase D onward)*:** Validation and Kaggle submission predictions match the exact target `id` sequence, contain zero missing or infinite values, and satisfy `Umsatz >= 0`. *Source of truth: validation index / Kaggle test submission template.*
6. **Metrics *(Phase D onward)*:** Overall and per-`Warengruppe` MAPE are computed strictly on held-out validation rows and reproduce the baseline values logged in the experiment log. *Source of truth: held-out validation actuals and baseline records.*

## Out of scope

- Real-time intraday sales, item-level unit counts, retail pricing, and unsold waste / stockout logs (not present in source tables).
- Causal inference (observational estimates describe associations, not causal treatment effects).
- Multi-branch generalization beyond this single Kiel branch, or sales-lag models (`t-1`, `t-7`) for the 1-year Kaggle competition window.

## Open questions

- **Kaggle test file & competition rules:** Team to download the competition test file locally (kept out of public Git) and record exact test `id` counts and rules at the start of Phase D (Driver / Team).
- **Teammate Git sync:** Confirm Mudit Joshi and Surya Nannuri have `git config pull.rebase false` enabled and pull local commits once pushed (Team).
- **EduHub author cleanup:** Remove withdrawn member Christian Hase from `project/2256` on EduHub before final course submission (Abhishek / Christian).
