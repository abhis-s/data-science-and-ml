# Surya Nannuri | Week 7 dropout test

[Run the notebook](surya-dropout.ipynb) · [Experiment card](../../issues/surya-network-dropout.md)

Surya Nannuri tested 20% dropout after the first hidden layer. The two versions used identical starting weights and batch orders within each pair. The three seeds were 17, 42 and 83. Training ended on July 31, 2017 (7,493 records) and validation covered August 2017 through July 2018 (1,841 records).

One 64-row diagnostic and six full fits. Each network uses 29 calendar and product inputs, 32 and 16 ReLU neurons and a linear output. Adam learning rate 0.003, batch size 128, fixed 30 epochs, squared loss on standardised log revenue. Scores are computed on the original revenue scale using final weights. The local rerun matched all Card 6 scores and the training and validation loss curves for all three seeds.

| Product | Card 6 MAPE | Dropout MAPE | Change in points |
|---|---:|---:|---:|
| Overall | 20.25% | 19.74% | -0.52 |
| Bread | 19.02% | 19.02% | +0.00 |
| Rolls | 17.69% | 14.16% | -3.53 |
| Croissants | 18.88% | 19.45% | +0.57 |
| Confectionery | 24.46% | 24.98% | +0.52 |
| Cakes | 17.10% | 16.22% | -0.89 |
| Seasonal bread | 46.42% | 50.72% | +4.30 |

Negative changes mean fewer errors. Differences are calculated before rounding. The reference improved less on rolls but held up better on seasonal bread.

Require a reduction of at least 0.5 percentage points in average MAPE that also exceeds the larger sample standard deviation between starts. No product may worsen by more than two points on average. This individual decision rule combines the course spread check with earlier team limits.

**Forecast verdict — reject the change.** Keep Card 6 without dropout as the reference. The 0.52-point average gain is smaller than the variation between starts. Seasonal bread exceeds the two-point limit.

**Finding verdict — accept the observed trade-off.** Rolls improved and seasonal bread worsened in all three pairs. This is evidence from one validation year with 56 seasonal bread records. It does not show that dropout always harms this product.

## Reproduce the comparison
Use the project Python environment. The notebook reads the public course sales CSV online unless you have cached it as `scratch/sales.csv` in the project root. Run all cells in order. The model and inputs are defined here independently of the other experiment folders. The shared date split, holiday rules and scoring functions are reused.

The notebook writes [per-run scores and timings](scores.csv), [loss history](loss-history.csv) and [run settings](run.json). These are historical validation results. No competition file is needed to reproduce them.
