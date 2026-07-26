#!/usr/bin/env python3
"""Extract the two approved Olist archives without modifying source files."""

from __future__ import annotations

import argparse
import json
import zipfile
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = REPOSITORY_ROOT / "config" / "source_manifest.json"
EXPECTED_ARCHIVES = {
    "Brazilian E-Commerce Public Dataset.zip",
    "Marketing Funnel by Olist.zip",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    expected_files = {source["file"] for source in manifest["sources"]}

    missing_archives = sorted(
        name for name in EXPECTED_ARCHIVES if not (args.source_dir / name).is_file()
    )
    if missing_archives:
        raise SystemExit(f"Missing source archives: {', '.join(missing_archives)}")

    extracted: set[str] = set()
    for archive_name in sorted(EXPECTED_ARCHIVES):
        archive_path = args.source_dir / archive_name
        with zipfile.ZipFile(archive_path) as archive:
            for member in archive.infolist():
                filename = Path(member.filename).name
                if not filename or filename not in expected_files:
                    continue
                if member.is_dir() or Path(member.filename).is_absolute():
                    raise SystemExit(f"Unsafe archive member: {member.filename}")
                destination = args.output_dir / filename
                with archive.open(member) as source, destination.open("wb") as target:
                    target.write(source.read())
                extracted.add(filename)
                print(f"Extracted {filename}")

    missing_files = sorted(expected_files - extracted)
    if missing_files:
        raise SystemExit(f"Expected CSV files not found: {', '.join(missing_files)}")
    print(f"Extraction complete: {len(extracted)} CSV files")


if __name__ == "__main__":
    main()
