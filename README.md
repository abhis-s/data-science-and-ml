# Sales Forecasting for a Bakery Branch

## Description

This project focuses on sales forecasting for a bakery branch, utilizing historical sales data spanning from July 1, 2013, to July 31, 2018, to inform inventory and staffing decisions. We aim to predict future sales for six specific product categories: Bread, Rolls, Croissants, Confectionery, Cakes, and Seasonal Bread. Our methodology integrates statistical and machine learning techniques, beginning with a baseline linear regression model to identify fundamental trends, and progressing to a sophisticated neural network designed to discern more nuanced patterns and enhance forecast precision. The initiative encompasses data preparation, crafting bar charts with confidence intervals for visualization, and fine-tuning models to assess their performance on test data from August 1, 2018, to July 31, 2019, using the Mean Absolute Percentage Error (MAPE) metric for each product category.

### Task Type

Regression

### Results Summary

Card 6 is the proposed reference for tuning. Its mean validation MAPE across three runs is 20.25%. The product breakdown appears below. Final model selection is pending.

## For the operations manager

Bakery turnover goes strongly with product category, the Monday-to-Sunday shopping rhythm, and summer peaks — with weekend behavior flipping across items (`Rolls` and `Confectionery` rise on Sundays while `Bread` falls) and daily weather going with much smaller swings once season is accounted for. Grouping historical sales by product, weekday, and month (**Card 1**, **`22.0%`** validation error) outperforms our best linear regression model (**Card 3** with product-weekday and seasonal interactions, **`23.8%`**), whereas linear regression without those product interactions drops behind sharply (**`31.9%`**). Because these numbers measure past turnover (`Umsatz`, currency unstated — not baked pieces or unsold waste) at one Kiel branch, tend to over-predict declining `Roll` and `Cake` volumes from earlier years, assume weather forecasts would replace observed weather in daily use, and have not yet been tested against your `same-weekday-last-week` rule, **we recommend keeping Card 1 (`22.0%`) as our standing lag-free benchmark** while upcoming models test trend adjustments and proportional scaling.

| Model | Validation MAPE (`2017-08`–`2018-07`, `n=1,841`) | Verdict |
|---|---:|---|
| **Card 1** (`Warengruppe × Weekday × month` baseline) | **`22.04%`** | **Standing benchmark (`Forecast: adopted`)** |
| **Card 2** (`Core OLS linear regression`) | `31.86%` | `Forecast: rejected` / `Finding: accepted` |
| **Card 3** (`Best linear model: + Weekday & Season interactions`) | **`23.82%`** | `Forecast: rejected vs. Card 1` (**Best OLS**) |

### Week 7 comparison for team review

[Card 6](3_Model/card-6-team-network/week-7.ipynb) reduced average percentage error by **1.79 percentage points** versus the usual forecast on the same 1,841 historical records. The network column averages three runs. Lower is better.

| Product | Card 1 usual average | Card 3 linear | Card 6 network |
|---|---:|---:|---:|
| **All products** | **22.04%** | **23.82%** | **20.25%** |
| Bread | 19.91% | 23.28% | 19.02% |
| Rolls | 18.87% | 20.37% | 17.69% |
| Croissants | 21.03% | 20.88% | 18.88% |
| Confectionery | 25.66% | 30.66% | 24.46% |
| Cakes | 19.68% | 19.82% | 17.10% |
| Seasonal bread | 54.31% | 49.93% | 46.42% |

Keep reviewing seasonal bread manually. It had only 56 validation records and the largest percentage error. The model predicts daily revenue. Batch sizes also require prices and stock information. This is a candidate for team review and has yet to be scored on Kaggle.

### Individual regularisation result for review

[Surya’s dropout experiment](3_Model/card-NN-surya-regularisation/README.md) lowered average error from 20.25% to 19.74%, but the gain was smaller than run-to-run variation. Seasonal bread error increased from 46.42% to 50.72%. Keep Card 6 as the comparison point for the team meeting.

## Documentation

1.  [**Data Import and Preparation**](0_DataPreparation/)
2.  [**Dataset Characteristics (Barcharts)**](1_DatasetCharacteristics/)
3.  [**Baseline Model**](2_BaselineModel/)
4.  [**Model Definition and Evaluation**](3_Model/)
5.  [**Presentation**](4_Presentation/README.md)

## Data

The sales, weather and Kiel Week data are documented in the [course resources repository](https://github.com/opencampus-sh/intro-to-data-science-and-ml/blob/main/data/bakery/README.md). Load them directly from there, e.g.:

```python
import pandas as pd

BASE_URL = "https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/"
sales = pd.read_csv(BASE_URL + "umsatzdaten_gekuerzt.csv")
```

### Additional data sources

Implemented in [0_DataPreparation/features.py](0_DataPreparation/features.py) strictly within `CANVAS.md` **Block 6** (`Known in advance`):
- **Schleswig-Holstein statutory public holidays (`2012–2019`):** German Easter calendar rules and statutory state rules (including Reformation Day on `Oct 31` starting `2017` for the 500th anniversary and permanently from `2018`) → `is_public_holiday`, `is_day_before_holiday`, `is_day_after_holiday`, `is_bridge_day`.
- **Schleswig-Holstein school vacations (`2013–2019`, Kalenderpedia):** official SH `Schulferien` dates → `is_school_holiday`.

### Split and checks

To evaluate lag-free models fairly under the 1-year Kaggle competition setup without temporal leakage, historical data (`9,334` rows across `1,819` open days, `2013-07-01`–`2018-07-31`) is split chronologically: **`2013-07-01`–`2017-07-31` for training (`7,493` rows, `1,462` open days)** and **`2017-08-01`–`2018-07-31` for validation (`1,841` rows, `357` open days)**, matching the full annual Aug–Jul cycle of the held-out `2018-08-01`–`2019-07-30` Kaggle test year (`1,830` open-day rows across `355` dates). All imputation medians, category encodings, and Card 1 lookup averages are fitted strictly on training rows (`fit_*` helpers raise an error if validation or test dates are supplied), while automated checks under [checks/](checks/) (`uv run pytest checks -v`) verify six pipeline checkpoints against independent sources of truth: raw schema and row counts (`Load`), `1:1` left-join preservation of `(Datum, Warengruppe)` and calendar coverage (`Merge`), external SH holiday fixtures, zero missing engineered values across test weather gaps, and validation-perturbation invariance (`Features`), chronological split boundaries (`Split`), Kaggle template `id` alignment (`Predictions`), and overall + per-group validation MAPE reproducibility against pinned benchmark values (`Metrics`).

## Setup

This repository uses [uv](https://docs.astral.sh/uv/). To reproduce the results, clone the repository and run `uv sync`; then select the Python interpreter from `.venv` as kernel for the notebooks. Add packages with `uv add <package>` so that `pyproject.toml` and `uv.lock` stay up to date for the whole team.

### Agent skills

The project uses the [agentic data science skills](https://github.com/steffen74/agentic-data-science) (`/setup-ds-project`, `/grill-question`, `/explore-data`, …).

- **Claude Code (CLI or VS Code extension):** nothing to install. When you open this folder for the first time, Claude Code asks whether you trust it: answer **yes**. The repository’s `.claude/settings.json` then loads the skills as a plugin and keeps them up to date with each new release. If the skills do not show up, check that VS Code is not in Restricted Mode and restart Claude Code.
- **GitHub Copilot, Codex, Cursor or another agent:** install the skills into this repository once with `npx skills@latest add steffen74/agentic-data-science` (needs [Node.js](https://nodejs.org/) 22.20 or newer) and commit them, so the whole team has them. If the installer asks which agents to install for, leave out Claude Code: it already gets the skills from the plugin. This makes a copy: run the command again when a new version is announced in the course room.


## Cover Image

[Replace `CoverImage/cover_image.png` with an image that represents your project.]

![Cover image](CoverImage/cover_image.png)
