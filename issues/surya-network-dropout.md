# Surya Nannuri | Does 20% dropout improve Card 6?

[Notebook](../3_Model/card-NN-surya-regularisation/surya-dropout.ipynb) · [Run details](../3_Model/card-NN-surya-regularisation/README.md)

## One change
Surya Nannuri tested 20% dropout after the first hidden layer. The two versions used identical starting weights and batch orders within each pair. The three seeds were 17, 42 and 83. Training ended on July 31, 2017 (7,493 records) and validation covered August 2017 through July 2018 (1,841 records).

## Decision rule
Require a reduction of at least 0.5 percentage points in average MAPE that also exceeds the larger sample standard deviation between starts. No product may worsen by more than two points on average. This individual decision rule combines the course spread check with earlier team limits.

## Evidence
Mean validation MAPE fell from 20.25% to 19.74%. The standard deviations were 0.60 and 1.27 percentage points. Overall error fell in two of three runs. Rolls improved by 3.53 points while seasonal bread worsened by 4.30 points.

**Forecast verdict — reject the change.** Keep Card 6 without dropout as the reference. The 0.52-point average gain is smaller than the variation between starts. Seasonal bread exceeds the two-point limit.

**Finding verdict — accept the observed trade-off.** Rolls improved and seasonal bread worsened in all three pairs. This is evidence from one validation year with 56 seasonal bread records. It does not show that dropout always harms this product.

These are individual verdicts for the team meeting. No team adoption decision has been recorded.
