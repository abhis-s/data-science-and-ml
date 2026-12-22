# Card 6 | Shared neural network for Week 7

Prepared locally by Surya Nannuri for team review. [Notebook](../3_Model/card-6-team-network/week-7.ipynb)

**Question.** Can a simple Keras model forecast daily revenue better than Card 1 on the same 1,841 validation records? Which products remain difficult?

**Fixed comparison.** Use the no-dropout reference from the earlier rehearsal. Four holiday flags plus product, weekday and month indicators give 29 inputs. Train on standardised log revenue with 32 and 16 ReLU units, a linear output, Adam at 0.003, mean squared error, batches of 128 and 30 epochs. Keep the final epoch for every seed. No search or early stopping in this reference run. Use the same epoch for a fair comparison with the previous dropout experiment.

**Runs.** Two repeatability checks, one tiny-batch check and three full runs (seeds 17, 42, 83). The three full runs are the only ones scored for comparison. Record the mean and sample standard deviation of MAPE across runs. Keep test outcomes unseen.

**Proposed decision rule.** Carry over the Week 6 rule for team discussion. Require at least 0.5 percentage points lower overall MAPE than Card 1 and at most 2 points worse for every product. Also compare the size of the gain with variation across seeds. Evaluate dropout separately against this common model.

**Next experiments.** Separate input selection, training settings and regularisation. Confirm owners and budgets with the team before tuning. No allocation or adoption is assumed here.
