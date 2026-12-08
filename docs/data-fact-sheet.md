# Data Fact Sheet

Technical inventory of the three raw bakery datasets (`umsatzdaten_gekuerzt.csv`, `wetter.csv`, `kiwo.csv`), their left join, missingness patterns, and data checks. Generated from `/explore-data` profiling on `2026-12-08`.

**Source:** [opencampus-sh/intro-to-data-science-and-ml/data/bakery](https://github.com/opencampus-sh/intro-to-data-science-and-ml/blob/main/data/bakery/README.md) (read-only remote CSVs).

---

## 1. Source Tables (Shape, Grain, Keys, Coverage)

| Table | Rows | Cols | Grain (1 row =) | Candidate Key (Unique?) | Date Range | Unique Dates |
|---|---:|---:|---|---|---|---|
| `umsatzdaten_gekuerzt.csv` | `9,334` | `4` | One open day × one sold product group | `id` (unique), `(Datum, Warengruppe)` (`0` dupes) | `2013-07-01` – `2018-07-31` | `1,819` |
| `wetter.csv` | `2,601` | `5` | One calendar day in Kiel | `Datum` (unique) | `2012-01-01` – `2019-08-01` | `2,601` |
| `kiwo.csv` | `72` | `2` | One Kiel Week festival day | `Datum` (unique) | `2012-06-16` – `2019-06-30` | `72` |

### Calendar Coverage & Structural Gaps
- **Closed days:** Out of `1,857` calendar days between `2013-07-01` and `2018-07-31`, `1,819` have sales and **`38` calendar days have zero sales rows** (mostly public holidays such as Dec 25/26, Jan 1, Good Friday, and May 1).
- **Edge years:** `2013` begins mid-year (`2013-07-01`) and `2018` ends mid-year (`2018-07-31`), so **July appears in 6 calendar years (`183` open days)** while most other months appear in 5.
- **Held-out Kaggle test year:** `2018-08-01` to `2019-07-31` (absent from `umsatzdaten_gekuerzt.csv`; note the dataset README documents `13` dates in this window without rows in `wetter.csv`).

---

## 2. Product Groups (`Warengruppe`) in `umsatzdaten_gekuerzt.csv`

| Code | Product Group | Open-Day Rows | Min `Umsatz` | Median `Umsatz` | Mean `Umsatz` | Max `Umsatz` | Total `Umsatz` | Structural Notes |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| `1` | Bread (`Brot`) | `1,819` | `23.11` | `120.05` | `122.14` | `416.79` | `222,177.22` | Present on all `1,819` open days |
| `2` | Rolls (`Brötchen`) | `1,819` | `175.00` | `370.83` | `402.50` | `1,203.43` | `732,143.70` | Largest turnover share |
| `3` | Croissants (`Croissant`) | `1,819` | `37.74` | `142.81` | `163.34` | `565.94` | `297,117.13` | Present on all `1,819` open days |
| `4` | Confectionery (`Konditorei`) | `1,766` | `27.43` | `79.99` | `87.95` | `430.50` | `155,326.84` | Absent on `53` open days |
| `5` | Cakes (`Kuchen`) | `1,819` | `121.49` | `265.96` | `276.80` | `1,879.46` | `503,491.03` | Highest single-day max (`1,879.46`) |
| `6` | Seasonal bread (`Saisonbrot`) | `292` | `7.05` | `62.91` | `66.92` | `172.87` | `19,539.66` | Sold **Oct–Jan only** (`13` Oct, `140` Nov, `133` Dec, `6` Jan days) |

---

## 3. Left-Join & Missing-Value Audit

Joining `sales` $\xrightarrow{\text{left}}$ `weather` $\xrightarrow{\text{left}}$ `kiwo` on `Datum` yields **`9,334` rows and `9` columns** (`0` dropped or duplicated sales rows):

- **Weather match rate:** `9,318` / `9,334` rows matched (`99.83%`); `16` rows (`3` open days: `2016-12-11`, `2017-10-04`, `2017-10-05`) have no row in `wetter.csv`.
- **Kiel Week match rate:** `45` of `72` rows in `kiwo.csv` fall inside `2013-07-01` – `2018-07-31` (`5` festivals: `2014–2018`, `9` days each; June `2013` precedes the sales start date). All `45` days match `sales` (`223` rows: `45` each for groups `1, 2, 3, 5` and `43` for group `4`). Remaining `9,111` rows are filled with `KielerWoche = 0`.

### Missing Values in Merged Table (`9,334` Rows)

| Column | Raw Table Nulls | Merged Nulls | Share Missing | Mean `Umsatz` (Missing vs. Present) | Interpretation |
|---|---:|---:|---:|---|---|
| `id`, `Datum`, `Warengruppe`, `Umsatz`, `KielerWoche` | `0` | `0` | `0.00%` | — | Complete after `KielerWoche` zero-fill |
| `Temperatur` | `0` | `16` | `0.17%` | `187.01` vs. `206.78` | Only the `3` unrecorded weather dates |
| `Windgeschwindigkeit` | `0` | `16` | `0.17%` | `187.01` vs. `206.78` | Only the `3` unrecorded weather dates |
| `Bewoelkung` | `10` | `70` | `0.75%` | `164.29` vs. `207.07` | Small gap; slightly lower sales when missing |
| `Wettercode` | `669` | `2,325` | `24.91%` | **`226.00` vs. `200.36`** | **Likely MNAR:** missing code typically reflects calm/dry weather with higher sales |

---

## 4. Automated Checks

Verified in [checks/test_data_load.py](../checks/test_data_load.py) and [checks/test_data_merge.py](../checks/test_data_merge.py) via `uv run pytest checks -v`:
- Sales schema, `9,334` rows, unique `id`, groups `1–6`, and `Umsatz >= 0`.
- Unique `Datum` on `wetter.csv` and `kiwo.csv`, exact `9,334`-row preservation after left join, unique `(Datum, Warengruppe)`, binary `KielerWoche ∈ {0, 1}`, all `45` in-range Kiel Week dates (`223` rows) matched, and `38` calendar gaps confirmed.
