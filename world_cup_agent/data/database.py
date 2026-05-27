from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable


def read_csv_rows(path: str | Path) -> list[dict[str, str]]:
    csv_path = Path(path)
    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def index_by_match_id(rows: Iterable[dict[str, str]], dataset_name: str) -> dict[str, dict[str, str]]:
    indexed: dict[str, dict[str, str]] = {}
    for row in rows:
        match_id = row.get("match_id")
        if not match_id:
            raise ValueError(f"{dataset_name} row is missing match_id")
        if match_id in indexed:
            raise ValueError(f"{dataset_name} has duplicate match_id {match_id!r}")
        indexed[match_id] = row
    return indexed
