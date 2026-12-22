# Surya Nannuri | Linear regression with Christmas proximity

Individual Week 6 experiment. See [the notebook](../3_Model/surya-linear-christmas-proximity.ipynb).

**Question.** Does a four-week countdown for product 6 add useful information to the basic linear model?

**One change.** Add bread_xmas to Card 2. Keep the date split, training-only weather fill, least squares and nonnegative prediction rule. Use the same 1,841 validation records. The countdown needs only date and product. Observed temperature inherited from Card 2 is a simulation assumption. Repeat on Card 3 as a separate sensitivity check.

**Decision rule.** Require at least 0.5 percentage points of overall MAPE improvement over the best linear model (Card 3) and over Card 1, with no product worsening by more than two points against either.

**Forecast verdict — reject.** Card 2 went from 31.864% to 31.688%. This trails both Card 3 (23.821%) and Card 1 (22.042%).

**Finding verdict — accept for this validation year.** Seasonal bread improved by 5.34 points versus Card 2. Adding the feature to Card 3 worsened that product by 0.17 points. Pending team review and private Kaggle export.
