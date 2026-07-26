#!/usr/bin/env python3
"""Create governed BigQuery datasets for the analytics product."""

from __future__ import annotations

import argparse

from google.cloud import bigquery


DATASETS = {
    "marketplace_growth_raw": "Unmodified source tables and ingestion audit log",
    "marketplace_growth_staging": "Typed and standardized source models",
    "marketplace_growth_core": "Reusable conformed facts and dimensions",
    "marketplace_growth_marts": "Leadership-ready analytics and KPI marts",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-id", required=True)
    parser.add_argument("--location", default="US")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    client = bigquery.Client(project=args.project_id)
    for dataset_name, description in DATASETS.items():
        dataset = bigquery.Dataset(f"{args.project_id}.{dataset_name}")
        dataset.location = args.location
        dataset.description = description
        client.create_dataset(dataset, exists_ok=True)
        print(f"Ready: {dataset.full_dataset_id}")


if __name__ == "__main__":
    main()
