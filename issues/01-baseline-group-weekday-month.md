# Card 1: End-to-End Lag-Free Baseline (`Warengruppe × Weekday × month` Mean)

**Labels:** `experiment`, `ready-for-agent`  
**Owner:** Abhishek Sagar (Phase D baseline)

## Hypothesis

A lag-free lookup table of historical mean `Umsatz` per `(Warengruppe, Weekday, month)` fitted strictly on the training period (`2013-07-01`–`2017-07-31`, with hierarchical fallback to `(Warengruppe, month)` and `(Warengruppe)`) captures the three dominant predictors seen in Phase B–C (`product category level`, `Monday–Sunday profile`, and `seasonality`) with zero data leakage, giving a reproducible end-to-end validation benchmark and Kaggle submission pipeline.

## Change

First working end-to-end modeling pipeline (`None` before it):
- Implements `2_BaselineModel/baseline.py` and `2_BaselineModel/card-1-baseline.ipynb`.
- Evaluates overall and per-`Warengruppe` (`1–6`) validation MAPE on `2017-08-01`–`2018-07-31` (`1,841` rows).
- Adds Checkpoints 5 & 6 automated tests (`checks/test_predictions_and_metrics.py`).
- Exports a verified `1,830`-row Kaggle prediction CSV to `scratch/submissions/card1_baseline.csv`.

## Decision rule

Adopt as the team's standing benchmark (`Card 1`) if all automated checks (`Load`, `Merge`, `Features`, `Split`, `Predictions`, `Metrics`) pass, the `1,830`-row Kaggle submission matches `sample_submission.csv` IDs with `0` missing or negative values, and `/review-results` recommends `accept` (`finding: accepted`).

## Checks

- Existing checks in `checks/test_data_load.py`, `checks/test_data_merge.py`, and `checks/test_features_and_split.py` must stay green.
- New checks added before implementation (`checks/test_predictions_and_metrics.py`, **red before green**):
  - Kaggle submission `scratch/submissions/card1_baseline.csv` has columns `["id", "Umsatz"]`, exact `1,830` ordered IDs matching `scratch/kaggle/sample_submission.csv`, zero `NaN`/`inf`, and `Umsatz >= 0`.
  - Validation predictions use training rows `<= 2017-07-31` only (invariant when validation `Umsatz` is perturbed), reproduce independent hand-computed training cell means, and match recorded validation overall and per-group MAPE (`±0.05` pp).

## Blocked by

None (can start immediately).
