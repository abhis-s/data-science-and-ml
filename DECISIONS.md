# Decisions

Newest first. One entry per decision taken at a stop point.

## 2026-12-08: Calendar-day handling for closed holidays and Seasonal bread
**Canvas block:** 5, 7
**Decision:** Keep the `38` zero-sale calendar days and the Feb–Sep off-season for `Warengruppe 6` (Seasonal bread) explicit when computing calendar-day time series, and keep open-day averages clearly labeled when comparing sales intensity.
**Reason:** `umsatzdaten_gekuerzt.csv` omits rows on closed holidays and outside Oct–Jan for Seasonal bread; naive `rolling()` or `pct_change()` over raw rows would mix across gaps.
**Alternatives considered:** Filling all absent rows globally with `0` before exploring — rejected because `Warengruppe 6` is genuinely not sold in summer while `Warengruppe 4` is missing on only `53` open days.
**Decided by:** Abhishek Sagar (documented from data profiling; confirm with Mudit Joshi & Surya Nannuri)

## 2026-12-08: Left-join merge and missing-value policy
**Canvas block:** 5, 7
**Decision:** Left-join `umsatzdaten_gekuerzt.csv` with `wetter.csv` and `kiwo.csv` on `Datum`, retaining all `9,334` sales rows; fill missing `KielerWoche` with `0` (`int`), and preserve missing weather values (`Bewoelkung`, `Temperatur`, `Windgeschwindigkeit`, `Wettercode`) as `NaN` during exploration.
**Reason:** Every sales row must be preserved (`9,334` rows), `kiwo.csv` only lists active festival days, and `Wettercode` missingness (`24.9%`) appears informative (mean turnover `226.00` when missing vs `200.36` when present).
**Alternatives considered:** Inner join (would drop `3` sales days with missing weather rows) or dropping `Wettercode` immediately (would discard a non-random signal).
**Decided by:** Abhishek Sagar (for team review)

## 2026-12-08: Dual-horizon project framing (next-day operations vs. 1-year Kaggle)
**Canvas block:** 1, 4, 6
**Decision:** Frame the bakery decision as a late-afternoon day $t-1$ forecast of daily turnover (`Umsatz`) per product group (replacing a same-weekday-last-week fallback), while explicitly enforcing the lag-free 1-year-ahead Kaggle test constraint (`2018-08-01` to `2019-07-31`) for competition features and evaluation.
**Reason:** Keeps business storytelling and `Known in advance` leakage boundaries aligned across both operational decisions and the course Kaggle benchmark.
**Alternatives considered:** Using sales lags everywhere (fails on the 1-year Kaggle test set) or ignoring the operational decision timing (leaves `Known in advance` ambiguous).
**Decided by:** Abhishek Sagar (for team review)
