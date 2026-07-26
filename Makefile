PYTHON ?= python3
PROJECT_ID ?= marketplace-growth-aman-2026
LOCATION ?= US

.PHONY: setup extract validate create-datasets load-raw dbt-parse dbt-build

setup:
	$(PYTHON) -m venv .venv
	.venv/bin/pip install -r requirements.txt

extract:
	$(PYTHON) scripts/extract_source_data.py --source-dir data/source --output-dir data/raw

validate:
	$(PYTHON) scripts/validate_source_data.py --data-dir data/raw

create-datasets:
	$(PYTHON) scripts/create_bigquery_datasets.py --project-id $(PROJECT_ID) --location $(LOCATION)

load-raw:
	$(PYTHON) scripts/load_raw_to_bigquery.py --project-id $(PROJECT_ID) --data-dir data/raw --location $(LOCATION)

dbt-parse:
	cd dbt && ../.venv/bin/dbt parse --profiles-dir .

dbt-build:
	cd dbt && ../.venv/bin/dbt build --profiles-dir .
