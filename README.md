# CRM Lifecycle ETL Pipeline

## Project Overview

This project builds an ETL pipeline to clean CRM data, calculate lead scores, classify customer lifecycle stages and assign leads to the correct business teams.

## Technologies Used

- Python
- Pandas
- SQLite
- SQL
- Pytest

## Project Structure

```text
crm_lifecycle_etl/
├── data/
│   └── raw/
├── docs/
│   ├── DATA_DICTIONARY.md
│   ├── lifecycle_design.md
│   └── decisions.md
├── src/
│   ├── pipeline.py
│   └── run_analytics.py
├── tests/
│   └── test_pipeline.py
├── sql/
│   └── analytics.sql
├── output/
│   ├── queues/
│   ├── rejects.csv
│   ├── crm_warehouse.db
│   └── analytics_results.txt
├── inspect_data.py
├── ASSIGNMENT.md
└── README.md
```

## Installation

Activate the virtual environment:

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install pandas pytest
```

## Run Pipeline

```bash
python src/pipeline.py
```

## Run Tests

```bash
pytest -v
```

## Run Analytics

```bash
python src/run_analytics.py
```

## Outputs

The pipeline generates:

- SQLite CRM warehouse
- Team-wise CSV work queues
- Rejected records with reasons
- Analytics results in `analytics_results.txt`

## Analytics

SQL queries are available in `sql/analytics.sql`.

Analytics results are also saved in `output/analytics_results.txt`.

## Reference Date

2026-11-16