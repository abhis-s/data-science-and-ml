# Model Definition and Evaluation (`3_Model/`)

Phase E linear regression experiments (`issues/02`–`05`) built atop [0_DataPreparation/features.py](../0_DataPreparation/features.py) and evaluated on the identical `1,841` held-out validation rows (`2017-08-01`–`2018-07-31`) next to our accepted [Card 1](../2_BaselineModel/card-1-baseline.ipynb) baseline (`22.04%` validation MAPE). See [DECISIONS.md](../DECISIONS.md), [CANVAS.md](../CANVAS.md), and [experiments/LOG.md](../experiments/LOG.md).

## Week 7 neural network experiments

[Card 6](card-6-team-network/week-7.ipynb) · [Surya’s dropout test](card-NN-surya-regularisation/README.md)

| Product | Card 6 MAPE | Dropout MAPE | Change in points |
|---|---:|---:|---:|
| Overall | 20.25% | 19.74% | -0.52 |
| Bread | 19.02% | 19.02% | +0.00 |
| Rolls | 17.69% | 14.16% | -3.53 |
| Croissants | 18.88% | 19.45% | +0.57 |
| Confectionery | 24.46% | 24.98% | +0.52 |
| Cakes | 17.10% | 16.22% | -0.89 |
| Seasonal bread | 46.42% | 50.72% | +4.30 |

Mean validation MAPE fell from 20.25% to 19.74%. The standard deviations were 0.60 and 1.27 percentage points. Overall error fell in two of three runs. Rolls improved by 3.53 points while seasonal bread worsened by 4.30 points. Surya recommends retaining Card 6. The team decision is pending.

## Shared Pipeline & Notebooks

- [linear_pipeline.py](linear_pipeline.py) — train-only `statsmodels` OLS fitting (`strict=True`), `drop_first=True` full-rank design matrix construction, non-negative prediction export, and segment evaluation.
- [card-2-linear-core.ipynb](card-2-linear-core.ipynb) — Core OLS main effects (`31.86%` MAPE; **Forecast rejected**).
- [card-3-linear-interactions.ipynb](card-3-linear-interactions.ipynb) — Adds `Weekday × Warengruppe`, `Season × Warengruppe`, and cyclical `(doy_sin, doy_cos)` (`23.82%` MAPE, **`-8.04` pp vs. Card 2**; **best Phase E linear model**, still behind Card 1).
- [card-4-linear-holidays.ipynb](card-4-linear-holidays.ipynb) — Adds verified SH holiday, New Year's Eve, and school-break flags atop Card 3 (`24.60%` MAPE; lowers `MAE` to `38.47` and helps `Cakes` & `Croissants`, **Forecast rejected** due to shared Dec 31 & holiday-adjacent spikes on `Confectionery` and `Seasonal bread`).
- [card-5-linear-weather.ipynb](card-5-linear-weather.ipynb) — Adds train-imputed `weather_regime` (`missing Wettercode`), `Bewoelkung`, and `Windgeschwindigkeit` cleanly atop Card 3 (`23.86%` MAPE, keeping continuous `Temperatur` instead of redundant `temper_bin`; **Forecast rejected**).

## Validation Results by Product Group (`n = 1,841`, `357` open days)

| Model | Overall MAPE | Med APE | MAE | Bread (`1`) | Rolls (`2`) | Croissants (`3`) | Confectionery (`4`) | Cakes (`5`) | Seasonal bread (`6`) | Verdict (`Forecast`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **Card 1** (`Baseline`) | **`22.04%`** | **`16.92%`** | **`37.38`** | `19.91%` | `18.87%` | `21.03%` | `25.66%` | `19.68%` | `54.31%` | **Adopted benchmark** |
| **Card 2** (`Core OLS`) | `31.86%` | `23.05%` | `48.64` | `37.39%` | `28.57%` | `25.02%` | `45.74%` | `18.96%` | `55.00%` | Rejected (`+9.82` pp vs C1) |
| **Card 3** (`+Interactions`) | **`23.82%`** | `18.29%` | `39.20` | `23.28%` | `20.37%` | `20.88%` | `30.66%` | `19.82%` | `49.93%` | Rejected vs C1 (`Best OLS`) |
| **Card 4** (`C3 + Holidays`) | `24.60%` | `18.28%` | `38.47` | `24.82%` | `19.01%` | `19.43%` | `35.41%` | **`18.76%`** | `60.15%` | Rejected (`+0.78` pp vs C3) |
| **Card 5** (`C3 + Weather`) | `23.86%` | `19.02%` | `39.21` | `23.45%` | `20.35%` | `20.53%` | `31.25%` | `19.80%` | **`49.02%`** | Rejected (`+0.04` pp vs C3) |

## Reproducibility & Hand-Off (`Technical Reader`)

- **Reproduce end-to-end:** Ensure Kaggle CSVs (`test.csv`, `sample_submission.csv`) are unpacked in gitignored `scratch/kaggle/`, then run:
  ```bash
  uv sync
  for nb in 3_Model/card-*.ipynb; do uv run jupyter nbconvert --to notebook --execute --inplace "$nb"; done
  uv run pytest checks -v
  ```
- **Known weaknesses & Week 7–9 next steps:** Squared-error OLS (`MSE`) minimizes turnover gaps (currency unstated, not pieces or waste) and weights large `Rolls`/`Cakes` over small `Confectionery`/`Seasonal bread`, while un-interacted holiday jumps (`is_new_years_eve = +397.7`) distort low-revenue products and multi-year trend absence biases `Rolls` (`~+40`/day) and `Cakes` (`~+21`/day) upward. Next phases should test `log(Umsatz)`, regularization, trend/regime features, product×holiday terms, and neural networks optimizing MAE/MAPE.
