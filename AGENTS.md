# Project constitution

This file tells coding agents (Claude Code, Codex, Cursor, …) what this project is about and which rules apply. It is read at the start of every agent session. The course infrastructure below is filled in. Your team adds the rest in week 3: `/setup-ds-project` adds a section that points to your canvas, glossary and decision log, and `/grill-question` fills the canvas.

## Team

Team 11: Thore Pingpank, Anne Eilrich, Lennard Goronzy, Katharina Helzel.
[Responsibilities to be added, e.g. data preparation, baseline model, neural network, presentation.]

## Data

- Sales, weather and Kiel Week data: see the [dataset documentation](https://github.com/opencampus-sh/intro-to-data-science-and-ml/blob/main/data/bakery/README.md). Load the files from `https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/`.
- Additional data sources:
  - DWD daily weather, station Kiel-Holtenau (02564), from <https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/daily/kl/historical/> (CC BY 4.0). Downloaded by `0_DataPreparation/dwd_weather.ipynb` into `0_DataPreparation/dwd_weather.csv` (2012-01-01 – 2019-08-01; columns e.g. `Niederschlag_mm`, `Sonnenschein_h`, `Bewoelkung_dwd`, `Temperatur_dwd`, `Temperatur_max`), see `docs/data-fact-sheet.md` section 5.
- **Competition rules** (course competition on Kaggle, closes 2026-01-08):
  - **Product groups** (`Warengruppe`): 1 Bread (Brot), 2 Rolls (Brötchen), 3 Croissants, 4 Confectionery (Konditorei), 5 Cakes (Kuchen), 6 Seasonal bread (Saisonbrot).
  - **Training data:** 2013-07-01 – 2018-07-31. **Test period:** 2018-08-01 – 2019-07-30 (held back by the course, no turnover known; never use it for training or tuning).
  - **External data** (e.g. DWD weather, events) is allowed (confirmed by the team, 2026-12-07).
  - **Metric:** MAPE (mean absolute percentage error, lower is better) = 100 % / n · Σ |(yᵢ − ŷᵢ) / yᵢ|.
  - **Submission format:** one prediction per `id` of the test file, see `sample_submission.csv` (repository root, 1,830 rows). CSV with header `id,Umsatz`; `id` = date as YYMMDD followed by the product group (e.g. `1808011` = 2018-08-01, group 1). The test ids skip closed days, and group 6 appears only 2018-11-01 – 2018-12-28. Name our files `submission*.csv`; `checks/test_submission.py` checks them against the sample (`uv run pytest checks`).
- Event calendar: `0_DataPreparation/events.csv` (columns `Datum`, `tag`; one row per event day), tags documented in `0_DataPreparation/EVENTS.md`. Started from the Kiel Week file (tag `kiwo`).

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
- Tracker: local files under `issues/` (labels `analysis-plan`, `experiment`, `ready-for-agent`; see `issues/README.md`)
- Data: loaded from `https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/` (main file `umsatzdaten_gekuerzt.csv`). Raw data is read-only.
