# Card 3: Linear Regression + Calendar & Product-Group Interactions

**Labels:** `experiment`, `ready-for-agent`  
**Phase:** E (Week 6)

## Hypothesis

Adding `Weekday × Warengruppe` and `Season × Warengruppe` interaction terms (plus cyclical `(doy_sin, doy_cos)` and Oct–Jan `Seasonal bread` awareness from `abhishek-calendar-interactions.ipynb`) allows Sunday to raise Confectionery/Rolls while lowering Bread, unlocking accuracy beyond main-effect OLS and testing whether linear regression beats Card 1.

## Change

Adds calendar and product-group interaction encodings on top of Card 2's OLS pipeline in `3_Model/card-3-linear-interactions.ipynb` (`build_calendar_interaction_features`).

## Decision rule

- **Forecast:** Adopt if overall validation MAPE improves over the best prior card (`Card 1` or `Card 2`) by at least **`0.5` percentage points** and no `Warengruppe` worsens by more than **`2.0` points**.
- **Finding:** Record `/review-results` verdict in `experiments/LOG.md` and `DECISIONS.md`.

## Checks

- All prior checks remain green; verify test-year `1,830` prediction matrix covers every interaction level seen/encoded cleanly without `NaN`s or validation leakage.

## Blocked by

- [02-linear-regression-core.md](02-linear-regression-core.md) (`Card 2`)
