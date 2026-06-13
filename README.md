# datafun-05-sql

[![Workflow Guide](https://img.shields.io/badge/Pro--Guide-pro--analytics--02-green)](https://denisecase.github.io/pro-analytics-02/workflow-b-apply-example-project/)
[![Python 3.14](https://img.shields.io/badge/python-3.14%2B-blue?logo=python)](./pyproject.toml)
[![MIT](https://img.shields.io/badge/license-see%20LICENSE-yellow.svg)](./LICENSE)

> Professional Python project: relational data and SQL analytics.

## What This Project Does

This project demonstrates how to build automated data pipelines using SQL and Python.
Raw CSV data is loaded into a relational database (DuckDB or SQLite),
queried using SQL scripts, and visualized using matplotlib.

Two pipelines are included:

- **Retail example** — store and sales data across three locations (provided)
- **Dynon flight data** — real avionics data from a Dynon EFB (custom project)

## Project Structure

- **data/raw/** - raw CSV input files
- **artifacts/** - generated database files and charts
- **docs/** - project documentation
- **sql/duckdb/** - SQL query files
- **src/datafun/** - Python pipeline scripts

## Setup

```shell
git clone https://github.com/j-carne/datafun-05-sql
cd datafun-05-sql
uv sync --extra dev --extra docs --upgrade
uvx pre-commit install
```

## How to Run

```shell
# Retail example (DuckDB)
uv run python -m datafun.app_retail_duckdb_case

# Retail example (SQLite)
uv run python -m datafun.app_retail_sqlite_case

# Dynon flight data pipeline (custom)
uv run python -m datafun.app_dynon_duckdb_jcarne
```

A successful run ends with:

```shell
========================
Executed successfully!
========================
```

## Retail Pipeline Results

Sales data across three store locations in Minnesota.

| Category | Sales | Total Revenue | Avg Sale |
|----------|-------|---------------|----------|
| Outdoors | 9     | $3,200.00     | $355.56  |
| Clothing | 10    | $1,375.00     | $137.50  |
| Food     | 11    | $652.00       | $59.27   |

Outdoors drives the most revenue despite having the fewest transactions —
higher average sale value per unit compared to Clothing and Food.

| Store | City | Region | Revenue |
|-------|------|--------|---------|
| Central Plaza | Mankato | South | $1,868 |
| North Market  | Duluth  | North | $1,834 |
| Lakeside Shop | Ely     | North | $1,525 |

## Dynon Flight Data Pipeline (Custom Project)

Real avionics data recorded from a Dynon EFB during flight.
14,131 samples at 0.5-second intervals covering approximately 118 minutes of flight time.

### Altitude Distribution

| Altitude Band | Time (approx) |
|---------------|---------------|
| 2,000–4,000 ft | 9 min        |
| 4,000–6,000 ft | 79 min       |
| Above 6,000 ft | 29 min       |

### Max CHT by Cylinder (°F)

All four cylinders remained well under the 400°F warning threshold — healthy and balanced engine.

| Cylinder | Max CHT |
|----------|---------|
| CHT 1    | 359.6°F |
| CHT 2    | 357.8°F |
| CHT 3    | 350.6°F |
| CHT 4    | 347.0°F |

![Max CHT by Cylinder](artifacts/duckdb/cht_max_by_cylinder.png)

## Key Takeaways

- SQL is well suited for filtering, grouping, and joining structured data before it hits Python
- DuckDB integrates cleanly with pandas DataFrames, making CSV ingestion straightforward
- Keeping SQL in separate files keeps the pipeline readable and easy to modify
- The `try/finally` pattern ensures database connections close cleanly even on errors

## Documentation

```shell
uv run python -m zensical build
```

## Notes

- `data/raw/dynon_data.csv` is kept local and not pushed to GitHub
- Fuel flow data shows 0.0 due to a known sensor issue on the aircraft
- Logs are written to `project.log` in the root directory
