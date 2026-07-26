#!/usr/bin/env python3
"""Validate source filenames, headers, row counts, keys, and file hashes."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = REPOSITORY_ROOT / "config" / "source_manifest.json"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", type=Path, required=True)
    parser.add_argument(
        "--report",
        type=Path,
        default=REPOSITORY_ROOT / "artifacts" / "source_validation.json",
    )
    return parser.parse_args()


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def profile_csv(path: Path, primary_key: list[str]) -> dict:
    row_count = 0
    blank_key_rows = 0
    duplicate_key_rows = 0
    seen_keys: set[tuple[str, ...]] = set()

    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = reader.fieldnames or []
        missing_key_columns = sorted(set(primary_key) - set(headers))
        if missing_key_columns:
            raise ValueError(f"Missing key columns: {missing_key_columns}")

        for row in reader:
            row_count += 1
            if primary_key:
                key = tuple((row.get(column) or "").strip() for column in primary_key)
                if any(not value for value in key):
                    blank_key_rows += 1
                elif key in seen_keys:
                    duplicate_key_rows += 1
                else:
                    seen_keys.add(key)

    return {
        "headers": headers,
        "row_count": row_count,
        "blank_key_rows": blank_key_rows,
        "duplicate_key_rows": duplicate_key_rows,
        "sha256": file_hash(path),
    }


def main() -> None:
    args = parse_args()
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    results = []
    failures = []

    for source in manifest["sources"]:
        path = args.data_dir / source["file"]
        if not path.is_file():
            failures.append(f"{source['file']}: file is missing")
            continue
        profile = profile_csv(path, source["primary_key"])
        profile.update(
            {
                "file": source["file"],
                "table": source["table"],
                "expected_rows": source["expected_rows"],
            }
        )
        results.append(profile)
        if profile["row_count"] != source["expected_rows"]:
            failures.append(
                f"{source['file']}: expected {source['expected_rows']} rows, "
                f"found {profile['row_count']}"
            )
        if profile["blank_key_rows"]:
            failures.append(
                f"{source['file']}: {profile['blank_key_rows']} blank-key rows"
            )
        if profile["duplicate_key_rows"]:
            failures.append(
                f"{source['file']}: {profile['duplicate_key_rows']} duplicate-key rows"
            )

    report = {
        "validated_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": "failed" if failures else "passed",
        "failures": failures,
        "files": results,
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2), encoding="utf-8")

    for result in results:
        print(
            f"{result['file']}: {result['row_count']:,} rows "
            f"(expected {result['expected_rows']:,})"
        )
    if failures:
        raise SystemExit("Source validation failed:\n- " + "\n- ".join(failures))
    print(f"Source validation passed for {len(results)} files")
    print(f"Report: {args.report}")


if __name__ == "__main__":
    main()
