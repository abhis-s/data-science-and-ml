# Product-Group Trends for the Bakery Operations Manager

**Prepared by:** Abhishek Sagar, Mudit Joshi, and Surya Nannuri (`2026-12-08`; full 6-group analysis executed in [abhishek-time-series.ipynb](../1_DatasetCharacteristics/abhishek-time-series.ipynb))  

## Short Summary: What All Six Product Groups Say Together

**Everyday roll and cake demand is roughly a fifth lower than in 2014 and now holds steady, while bread and croissants bounced back strongly in early 2018 — so staffing and dough mixes cannot assume all products follow one multi-year curve.**

- **Where the categories agree:** Across all five year-round groups (`1–5`), sales follow repeatable weekly and summer-winter cycles once closed holidays (`38` days) are kept out of rolling averages. Every major group also saw some drop between `2014` and `2016/2017` rather than rising year after year.
- **Where they diverge:** In the first half of `2018` vs. `2017`, **Bread (`+10%`)** and **Croissants (`+13%`)** grew back, whereas **Rolls (`+2%`)** and **Cakes (`+2%`)** stayed flat near their lower `2017` level and **Confectionery (`-7%`)** dipped. Meanwhile, **Seasonal bread (`6`)** sells strictly during an Oct–Jan winter campaign (`3,700–4,100` turnover per winter) and must be planned per winter season rather than year-round.

---

## 1. Bread & Rolls (`1`, `2` — Reference Pair: Abhishek)

### Rolls stabilized ~21% below 2014 levels, while Bread rebounded +10% in early 2018

![Rolls dropped 21% from 2014 to 2017 before leveling off; Bread rebounded +10% in H1 2018](assets/ts_abhishek_bread_rolls.png)

- **Rolls (`2`):** Average open-day turnover fell from **`463` in `2014` to `365` in `2017`** (`-21%`), then stayed flat in the first half of `2018` (`368`, `+2%` vs. early `2017`). Even so, Rolls has the steadiest day-to-day rhythm (`11%` typical day-to-day swing).
- **Bread (`1`):** After declining from `135` (`2014`) to `118` (`2017`), Bread recovered to **`129` in early `2018`** (`+10%` vs. early `2017`), though single days swing more (`26%` typical daily change, dipping sharply every Sunday).
- **Production planning takeaway:** **Base next season's roll batches on 2017–2018 demand rather than older 2014 levels, while giving slightly more headroom for recovering weekday bread demand.**

---

## 2. Croissants & Cakes (`3`, `5` — Reference Pair: Mudit)

### Croissants recovered +13% in early 2018; Cakes held flat apart from massive New Year's Eve spikes

![Croissants jumped back +12.6% in H1 2018 while Cakes held flat around 257–261 plus Silvester spikes](assets/ts_mudit_croissants_cakes.png)

- **Croissants (`3`):** Average daily turnover dropped from `188` (`2014`) to `149` (`2017`, `-21%`), then rebounded to **`166` in early `2018`** (`+13%` vs. early `2017`) alongside steep summer peaks above `280` on 4-week rolling averages.
- **Cakes (`5`):** Averaged `257` in `2017` (`-16%` vs. `2014`'s `306`) and leveled off at `261` in early `2018`, interrupted reliably each December 31 by **New Year's Eve sales above `1,700` on a single day** (`6.3x` normal days in training records).
- **Production planning takeaway:** **Scale croissant trays up for summer demand and the 2018 recovery, keep base cake baking near 2017 levels, and schedule dedicated extra cake/Berliner runs specifically for December 31.**

---

## 3. Confectionery & Seasonal Bread (`4`, `6` — Reference Pair: Surya)

### Confectionery softened -7% in early 2018, while Seasonal bread delivers ~3,700–4,100 each Oct–Jan window

![Confectionery held near 90 before softening -6.7% in H1 2018; Seasonal bread holds 3.7k–4.1k per Oct–Jan window](assets/ts_surya_confectionery_seasonal.png)

- **Confectionery (`4`):** Held steady around **`90` per open day from `2014` to `2017`** (with strong February peaks), before edging down to **`82` in early `2018`** (`-7%` vs. `87` in early `2017`); earlier years (`2013–2016`) also had `53` open days with zero recorded sales.
- **Seasonal bread (`6`):** Sold strictly from October to January (`52–66` active days per winter), keeping total winter revenue tight between **`3,730` and `4,130` per winter** (`62–73` per active day, highest in December).
- **Production planning takeaway:** **Keep confectionery trays conservative on weekdays (reserving volume for Sunday and February peaks), and concentrate seasonal bread production inside November–December when winter demand peaks rather than stretching batches across late January.**

---

## Uncertainty & What These Numbers Cannot Tell Us

- **Monetary turnover, not pieces or waste:** `Umsatz` tracks money taken across one Kiel branch, so lower roll revenue since `2014` could reflect lower prices, smaller customer counts, or sold-out afternoons rather than proving why customer habits shifted.
- **Partial years (`2013` and `2018`):** Because records begin `2013-07-01` and end `2018-07-31`, `2018` trends reflect only January–July compared against January–July `2017`, not a finished autumn/winter cycle.
- **Missing records vs. real pauses:** Closed holidays (`38` days) and off-season `Seasonal bread` (`Feb–Sep`) are real zeroes, whereas occasional missing `Confectionery` open days in `2013–2016` may reflect unlogged zero-sale days rather than closed doors.
