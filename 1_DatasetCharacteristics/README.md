# Dataset Characteristics

Exploratory analysis notebooks testing pre-exploration hypotheses before model building. Each notebook loads the raw CSVs directly, validates the left join onto sales rows, checks assumptions in plain language, and summarizes what matters for modeling.

## Notebooks

- [mudit-weather.ipynb](mudit-weather.ipynb) — **Weather vs. daily sales (Mudit Joshi):** shows warm days sell roughly 50% more than frosty days across the whole year, but within the same month warmer vs. colder days sell nearly the same (summer confounding), and rain, cloud cover, and wind shift daily sales by only 1–3%; also flags `Wettercode` missingness.
- [abhishek-kiel-week.ipynb](abhishek-kiel-week.ipynb) — **Kiel Week festival lift (Abhishek Sagar):** compares the 45 Kiel Week festival days (`2014–2018`) against June non-festival days (`+22.4%`, or `+236.6` Umsatz/day on average, consistent across all five years from `+18.8%` to `+24.9%`), peaking Wed–Sat and in Rolls (`+30.4%`) and Croissants (`+35.3%`). Confounded with June summer seasonality (`Summer non-KiWo` is `1,305.89` vs. `Kiel Week` `1,291.22`), so models need both `KielerWoche` and calendar/season features.
- [abhishek-season.ipynb](abhishek-season.ipynb) — **Season & month patterns (Abhishek Sagar):** quantifies the `+41.9%` Summer-vs-Winter swing (`1,304.5` vs. `919.2` Umsatz per open day) and Jan-to-Aug spread (`846.6` to `1,435.0`, `+69.5%`), driven by Rolls and Croissants while Confectionery peaks in February and Seasonal bread (`Warengruppe == 6`) appears only Oct–Jan (`292` days). Also identifies 38 closed calendar days (12 in December) and a weekday shift where Sunday leads in Winter/Spring/Autumn while Saturday leads in Summer.

## Companion deliverables

- [CANVAS.md](../CANVAS.md) — Project framing, data checks, and Block 10 findings summary
- [docs/data-fact-sheet.md](../docs/data-fact-sheet.md) — Technical data inventory and quality checks
- [docs/fact-sheet-for-manager.md](../docs/fact-sheet-for-manager.md) — One-page plain-language summary for bakery operations
