from __future__ import annotations

from collections import Counter
from datetime import date
from typing import Any

from world_cup_agent.data.database import read_csv_rows
from world_cup_agent.data.normalize import OUTCOMES
from world_cup_agent.training.features import build_feature_row, build_firo_native_feature_row


def load_historical_matches(path: str) -> list[dict[str, Any]]:
    rows = read_csv_rows(path)
    return [add_result_label(row) for row in rows]


def add_result_label(row: dict[str, Any]) -> dict[str, Any]:
    home_goals = int(float(row["home_goals"]))
    away_goals = int(float(row["away_goals"]))
    if home_goals > away_goals:
        label = "home_win"
    elif home_goals == away_goals:
        label = "draw"
    else:
        label = "away_win"

    enriched = dict(row)
    enriched["result_label"] = label
    return enriched


def time_split(
    rows: list[dict[str, Any]],
    train_until: str,
    validation_until: str,
    test_after: str,
) -> dict[str, list[dict[str, Any]]]:
    train_end = _parse_date(train_until)
    validation_end = _parse_date(validation_until)
    test_start = _parse_date(test_after)

    sorted_rows = sorted(rows, key=lambda row: (_parse_date(row["match_date"]), row["match_id"]))
    train = []
    validation = []
    test = []

    for row in sorted_rows:
        match_date = _parse_date(row["match_date"])
        if match_date <= train_end:
            train.append(row)
        elif match_date <= validation_end:
            validation.append(row)
        elif match_date >= test_start:
            test.append(row)

    return {"train": train, "validation": validation, "test": test}


def class_distribution(rows: list[dict[str, Any]]) -> dict[str, int]:
    counts = Counter(row["result_label"] for row in rows)
    return {outcome: counts.get(outcome, 0) for outcome in OUTCOMES}


def missing_value_stats(
    rows: list[dict[str, Any]],
    include_market_features: bool = False,
    feature_set: str = "default",
    include_closing_market_features: bool = False,
) -> dict[str, dict[str, float]]:
    total = len(rows)
    if total == 0:
        return {}

    counts: Counter[str] = Counter()
    for row in rows:
        if feature_set == "firo_native":
            feature_row = build_firo_native_feature_row(
                row,
                include_closing_market_features=include_closing_market_features,
            )
        else:
            feature_row = build_feature_row(row, include_market_features=include_market_features)
        for feature_name, value in feature_row.items():
            if value is None:
                counts[feature_name] += 1

    return {
        feature_name: {
            "missing_count": count,
            "missing_rate": count / total,
        }
        for feature_name, count in sorted(counts.items())
    }


def labels(rows: list[dict[str, Any]]) -> list[str]:
    return [row["result_label"] for row in rows]


def _parse_date(value: str) -> date:
    return date.fromisoformat(str(value)[:10])
