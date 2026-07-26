#!/usr/bin/env python3
"""Load validated Olist CSV files to BigQuery and reconcile row counts."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from google.cloud import bigquery


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = REPOSITORY_ROOT / "config" / "source_manifest.json"
RAW_DATASET = "marketplace_growth_raw"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-id", required=True)
    parser.add_argument("--data-dir", type=Path, required=True)
    parser.add_argument("--location", default="US")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    client = bigquery.Client(project=args.project_id, location=args.location)
    loaded_at = datetime.now(timezone.utc)
    log_rows = []

    for source in manifest["sources"]:
        csv_path = args.data_dir / source["file"]
        if not csv_path.is_file():
            raise SystemExit(f"Missing validated source file: {csv_path}")
        table_id = f"{args.project_id}.{RAW_DATASET}.{source['table']}"
        job_config = bigquery.LoadJobConfig(
            source_format=bigquery.SourceFormat.CSV,
            skip_leading_rows=1,
            autodetect=True,
            write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
            allow_quoted_newlines=True,
        )
        with csv_path.open("rb") as csv_file:
            job = client.load_table_from_file(
                csv_file, table_id, job_config=job_config, location=args.location
            )
        job.result()
        table = client.get_table(table_id)
        actual_rows = table.num_rows
        if actual_rows != source["expected_rows"]:
            raise RuntimeError(
                f"{table_id}: expected {source['expected_rows']} rows, "
                f"loaded {actual_rows}"
            )
        log_rows.append(
            {
                "table_name": source["table"],
                "source_filename": source["file"],
                "loaded_at_utc": loaded_at.isoformat(),
                "row_count": actual_rows,
                "load_job_id": job.job_id,
            }
        )
        print(f"Loaded {table_id}: {actual_rows:,} rows")

    log_table = f"{args.project_id}.{RAW_DATASET}._ingestion_log"
    schema = [
        bigquery.SchemaField("table_name", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("source_filename", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("loaded_at_utc", "TIMESTAMP", mode="REQUIRED"),
        bigquery.SchemaField("row_count", "INTEGER", mode="REQUIRED"),
        bigquery.SchemaField("load_job_id", "STRING", mode="REQUIRED"),
    ]
    client.create_table(bigquery.Table(log_table, schema=schema), exists_ok=True)
    errors = client.insert_rows_json(log_table, log_rows)
    if errors:
        raise RuntimeError(f"Could not write ingestion log: {errors}")
    print("Raw load and reconciliation completed successfully")


if __name__ == "__main__":
    main()
