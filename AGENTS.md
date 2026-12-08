# Project constitution

This file tells coding agents (Claude Code, Codex, Cursor, …) what this project is about and which rules apply. It is read at the start of every agent session. The course infrastructure below is filled in. Your team adds the rest in week 3: `/setup-ds-project` adds a section that points to your canvas, glossary and decision log, and `/grill-question` fills the canvas.

## Team

- **Abhishek Sagar** (driver)
- **Mudit Joshi**
- **Surya Nannuri**

## Data

- Sales, weather and Kiel Week data: see the [dataset documentation](https://github.com/opencampus-sh/intro-to-data-science-and-ml/blob/main/data/bakery/README.md). Load the files from `https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/`.
- **Kaggle competition (`bakery-sales-prediction-winter-2026-27`):**
  - Competition page: `https://www.kaggle.com/competitions/bakery-sales-prediction-winter-2026-27`
  - Test files (`scratch/kaggle/`, gitignored): `test.csv` and `sample_submission.csv` (`1,830` rows covering `355` open dates from `2018-08-01` to `2019-07-30`).
  - Evaluation metric: **MAPE** (Mean Absolute Percentage Error).
  - Submission format: CSV with exact columns `id,Umsatz` matching `sample_submission.csv`'s `1,830` ordered `id`s (`YYMMDD` + `Warengruppe` `1–6`: `1` Bread, `2` Rolls, `3` Croissants, `4` Confectionery [`354` rows], `5` Cakes, `6` Seasonal bread [`56` Oct–Jan rows]; lag-free features only).
- **Additional data sources (`0_DataPreparation/features.py`):**
  - Statutory Schleswig-Holstein public holidays (`2012–2019`, including Reformation Day Oct 31 starting `2017`) -> `is_public_holiday`, `is_day_before_holiday`, `is_day_after_holiday`, `is_bridge_day`.
  - Official Schleswig-Holstein school vacations (`2013–2019`, Kalenderpedia) -> `is_school_holiday`.

## Conventions

- Environment: managed with **uv**. Install with `uv sync`; add packages only with `uv add <package>` (never `pip install`), and commit `pyproject.toml` and `uv.lock`.
- Work in Jupyter notebooks in the folder of the respective project step (`0_DataPreparation`, `1_DatasetCharacteristics`, `2_BaselineModel`, `3_Model`). Notebooks must run from top to bottom without errors.
- Every notebook starts with a short markdown cell explaining its purpose; important steps are explained in plain language.
- Weekdays are ordered Monday to Sunday, never alphabetically.
- [Further team conventions, e.g. naming of files and variables]

## How the agent should work

- Explain what you do in plain language and name the concept behind it. Many team members are not programmers.
- State your plan before you change code, and point out what we should check in the results.
- Never invent results: run the code and report what it actually returns.
- Questions about the decision, the audiences, what counts as success, what is known in advance, how to split the data and which checks to run are the team’s to decide. If the canvas or the decision log does not settle them yet, ask; do not decide them yourself.
- Only work inside this repository. Ask before deleting files, installing software outside the project environment or pushing to GitHub.
- Never write passwords, API keys or personal data into files.

## Agentic data science

- Canvas: `CANVAS.md` (read before any analysis work; update when something is decided)
- Glossary: `GLOSSARY.md`; decisions: `DECISIONS.md`
- Checks: `checks/`, run with `uv run pytest checks`; experiment log: `experiments/LOG.md`
- Tracker: local files under `issues/`
- Data: remote CSVs from `https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/`. Raw data is read-only.
