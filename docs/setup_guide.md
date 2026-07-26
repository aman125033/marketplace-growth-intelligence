# Setup and execution guide

## 1. Google Cloud prerequisites

Use Google Cloud project `marketplace-growth-aman-2026`.

1. Confirm billing is enabled.
2. Enable the BigQuery API.
3. Install the Google Cloud CLI.
4. Authenticate locally:

   ```bash
   gcloud auth login
   gcloud config set project marketplace-growth-aman-2026
   gcloud auth application-default login
   ```

Application Default Credentials are used by the Python and dbt clients. Never
commit downloaded keys or credential files.

## 2. Python environment

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 3. Source data

Download the two unchanged Olist ZIP files and place them in `data/source/`.
The repository ignores both archives and extracted CSVs.

```bash
python scripts/extract_source_data.py \
  --source-dir data/source \
  --output-dir data/raw

python scripts/validate_source_data.py --data-dir data/raw
```

Validation must pass before any cloud load. It checks filenames, headers, row counts,
and SHA-256 hashes for the local run.

## 4. BigQuery datasets and raw load

```bash
python scripts/create_bigquery_datasets.py \
  --project-id marketplace-growth-aman-2026 \
  --location US

python scripts/load_raw_to_bigquery.py \
  --project-id marketplace-growth-aman-2026 \
  --data-dir data/raw \
  --location US
```

The load replaces each raw table intentionally, then validates BigQuery row counts
against the source manifest. It also writes one ingestion record per table to
`marketplace_growth_raw._ingestion_log`.

## 5. dbt

The checked-in `dbt/profiles.yml` uses Application Default Credentials and environment
variables. From the repository root:

```bash
export GOOGLE_CLOUD_PROJECT=marketplace-growth-aman-2026
cd dbt
../.venv/bin/dbt debug --profiles-dir .
../.venv/bin/dbt build --profiles-dir .
../.venv/bin/dbt docs generate --profiles-dir .
../.venv/bin/dbt docs serve --profiles-dir .
```

## 6. First reconciliation gate

Do not begin dashboarding until:

- All 11 raw row counts match `config/source_manifest.json`.
- All dbt tests pass.
- The executive KPI mart reconciles to the charter baselines.
- The one negative lead-to-close interval is visible in the exceptions output.
- Late commerce-tail records remain flagged rather than deleted.
