# Card 2: Core Linear Regression (`statsmodels` OLS)

**Labels:** `experiment`, `ready-for-agent`  
**Phase:** E (Week 6)

## Hypothesis

Fitting OLS linear regression with main-effect one-hot encodings (`Warengruppe`, `Weekday` Mon–Sun, `month`, `KielerWoche`, and train-imputed `Temperatur` without interaction terms) yields an interpretable additive baseline, though forcing one weekday profile across Bread, Rolls, and Confectionery may tie or lose to Card 1's stratified cell means.

## Change

Replaces Card 1's grouped lookup table with a `statsmodels` OLS regression (`3_Model/card-2-linear-core.ipynb`) fitted strictly on `2013-07-01`–`2017-07-31` and evaluated on the identical `1,841` validation rows.

## Decision rule

- **Forecast:** Adopt if overall validation MAPE beats `Card 1` by at least **`0.5` percentage points** and no `Warengruppe` (`1–6`) degrades by more than **`2.0` points**; otherwise reject Forecast.
- **Finding:** Separately record `/review-results` recommendation (`accept`, `redo`, or `drop`) and coefficients/limits in `experiments/LOG.md` and `DECISIONS.md`.

## Checks

- Existing Load, Merge, Features, Split, and Card 1 checks stay green.
- Card 2 checks: exact `1,841` validation row alignment, exact `1,830` Kaggle `id` match, `Umsatz >= 0`, `drop_first=True` full-rank design matrix (no NaNs across missing weather test days).

## Blocked by

- [01-baseline-group-weekday-month.md](01-baseline-group-weekday-month.md) (`Card 1`)
