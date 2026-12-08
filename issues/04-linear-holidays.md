# Card 4: Linear Regression + Holidays, Pre-Holiday & School Breaks

**Labels:** `experiment`, `ready-for-agent`  
**Phase:** E (Week 6)

## Hypothesis

Adding verified Schleswig-Holstein statutory holiday, day-before/after holiday, New Year's Eve, and school vacation flags (`abhishek-holidays.ipynb`) cuts large forecast errors around Dec 31 (`Cakes 6.3x` in training) and holiday weeks.

## Change

Adds `build_holiday_features` indicators on top of the best Card 2/3 linear model in `3_Model/card-4-linear-holidays.ipynb`.

## Decision rule

- **Forecast:** Adopt if overall validation MAPE beats the best linear model so far by at least **`0.3` percentage points** (and beats `Card 1`) with no `Warengruppe` worsening by more than **`2.0` points**; otherwise reject Forecast while logging Findings.

## Checks

- All prior checks remain green; verify SH statutory holiday transition (`2017+` Oct 31) and full test-year coverage (`1,830` rows, `Umsatz >= 0`).

## Blocked by

- [03-linear-interactions.md](03-linear-interactions.md) (`Card 3`)
