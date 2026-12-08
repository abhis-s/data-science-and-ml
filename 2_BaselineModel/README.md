# Baseline Model (`Card 1`)

Standing lag-free benchmark (`issues/01-baseline-group-weekday-month.md`): predicts daily turnover (`Umsatz`) from historical `(Warengruppe, Weekday, month)` training means (`2013-07-01`–`2017-07-31`) evaluated on validation (`2017-08-01`–`2018-07-31`). Following the Week 6 course note, linear and neural models go in [3_Model/](../3_Model/).

- [baseline.py](baseline.py) — train-only lookup fitting (`fit_card1_baseline`), hierarchical prediction (`predict_card1`), and segment diagnostics (`compute_mape_report`).
- [card-1-baseline.ipynb](card-1-baseline.ipynb) — runnable end-to-end benchmark (`22.04%` overall validation MAPE; `1,830`-row submission written to `scratch/submissions/card1_baseline.csv`), limits, and reproducibility guide.
- [card1_validation_metrics.json](card1_validation_metrics.json) — canonical Checkpoints 5–6 validation metrics anchor (`uv run pytest checks -v`).
