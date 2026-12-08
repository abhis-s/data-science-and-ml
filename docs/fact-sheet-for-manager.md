# Data Fact Sheet for the Bakery Operations Manager

**Prepared by:** Abhishek Sagar, Mudit Joshi, and Surya Nannuri (`2026-12-08`)  
**Short answer:** **Calendar season and Kiel Week drive far larger swings in bakery turnover than daily weather does — and those drivers affect product groups very differently.**

---

## 1. What Data This Covers

- **Historical period:** **5 full years + 1 month** of daily branch turnover (`2013-07-01` to `2018-07-31`), covering **`1,819` open days** (`9,334` product-group records) across one Kiel bakery branch.
- **Six product groups:** Bread (`1`), Rolls (`2`), Croissants (`3`), Confectionery (`4`), Cakes (`5`), and Seasonal bread (`6`).
- **What is missing (and why it matters):**
  - **Closed holidays (`38` calendar days):** Mainly Dec 25–26, Jan 1, Good Friday, and May 1 have zero sales rows and must stay separate from open-day averages.
  - **Product-specific availability:** Seasonal bread (`6`) is sold **only from October to January** (`292` days), and Confectionery (`4`) has no recorded sales on `53` open days.
  - **Weather gaps:** Only `3` open sales days lack weather records completely, while `Wettercode` (rain/snow codes) is blank on **`24.9%`** of records — mostly on calmer, higher-sales days (`226` vs. `200` average turnover per group), so blank does not mean "unknown".

---

## 2. First Answers to Our Three Hypotheses

### 1. Season & Month: Summer sells 42% more per day than winter, led by Rolls and Croissants
- **Finding:** Open-day turnover rises from **`847` in January** to **`1,435` in August** (**`+69.5%`**), repeating reliably in every observed year (`2013–2018`).
- **Product difference:** **Croissants** and **Rolls** surge in July–August, **Confectionery** peaks in **February** (`124` vs. `88` average), **Seasonal bread** peaks in **December** (`80` over `133` days), and **Bread** / **Cakes** change much less across the year.
- **Weekday pattern (Monday–Sunday):** Weekends outperform weekdays in every season, though **Saturday** leads in Summer while **Sunday** leads in Winter, Spring, and Autumn.

### 2. Kiel Week: Daily sales jump 22% over normal June days every single year
- **Finding:** Across all five Kiel Week festivals in the sales record (`2014–2018`, `45` festival days), daily turnover averages **`1,291`**, compared with **`1,055` on other June days** (**`+22.4%`**, consistent at `+18.8%` to `+24.9%` in all 5 years).
- **Not just extra weekends:** Even on matching June weekdays, Wednesday through Saturday sales rise roughly **`19%` to `22%`**.
- **Product difference:** **Croissants (`+35%`)** and **Rolls (`+30%`)** carry most of the surge, whereas **Bread (`+5%`)** barely changes.

### 3. Weather: Temperature looks big only because warm days happen in summer
- **Finding ([mudit-weather.ipynb](../1_DatasetCharacteristics/mudit-weather.ipynb)):** Warm days sell roughly **50% more** than frosty days across the whole year, **but within the same month, warmer vs. colder days sell nearly the same**.
- **Rain, clouds, and wind:** Only **1–3%** differences in daily sales once season is accounted for.

---

## 3. Uncertainty & Limits to Keep in Mind

- **Turnover is not piece counts:** `Umsatz` records daily money taken (currency unstated), not units baked, unit prices, or unsold leftovers / sold-out unmet demand.
- **Small number of annual cycles:** Results rest on **5 annual cycles** (`5` Kiel Weeks, `5–6` observations per calendar month) at **one branch**, so unusual holiday weeks still carry wide year-to-year spread.
- **Associations, not causes:** Higher sales during summer or Kiel Week go with higher customer footfall rather than proving what caused an individual purchase; for next-day baking, only **weather forecasts** (not observed weather) would be known the evening before.
