from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

from world_cup_agent.data.database import read_csv_rows
from world_cup_agent.integrations.firo.features import (
    FIRO_DERIVED_FEATURE_FIELDS,
    build_firo_feature_row,
    format_feature_value,
)


OUTPUT_FIELDS = [
    "match_id",
    "match_date",
    "competition",
    "season",
    "home_team",
    "away_team",
    "neutral_site",
    "home_goals",
    "away_goals",
    "home_elo",
    "away_elo",
    "home_fifa_rank",
    "away_fifa_rank",
    "home_team_value",
    "away_team_value",
    "home_recent_points_per_match",
    "away_recent_points_per_match",
    "home_recent_goals_for",
    "away_recent_goals_for",
    "home_recent_goals_against",
    "away_recent_goals_against",
    "home_recent_xg",
    "away_recent_xg",
    "home_recent_xga",
    "away_recent_xga",
    "home_rest_days",
    "away_rest_days",
    "home_injury_score",
    "away_injury_score",
    "home_standing_points",
    "away_standing_points",
    "home_standing_rank",
    "away_standing_rank",
    "home_lineup_strength",
    "away_lineup_strength",
    "home_odds_open",
    "draw_odds_open",
    "away_odds_open",
    "home_odds_close",
    "draw_odds_close",
    "away_odds_close",
    *FIRO_DERIVED_FEATURE_FIELDS,
]

FIRO_FEATURE_FIELDS = [
    "home_recent_points_per_match",
    "away_recent_points_per_match",
    "home_recent_goals_for",
    "away_recent_goals_for",
    "home_recent_goals_against",
    "away_recent_goals_against",
    "home_injury_score",
    "away_injury_score",
    "home_standing_points",
    "away_standing_points",
    "home_standing_rank",
    "away_standing_rank",
    "home_lineup_strength",
    "away_lineup_strength",
]

OUTCOME_TO_ODDS_PREFIX = {
    "home_win": "home_odds",
    "draw": "draw_odds",
    "away_win": "away_odds",
}


def build_firo_training_dataset(input_dir: str | Path, output: str | Path) -> dict[str, Any]:
    input_path = Path(input_dir)
    matches = read_csv_rows(input_path / "matches.csv")
    match_features = read_csv_rows(input_path / "match_features.csv")
    odds_snapshots = read_csv_rows(input_path / "odds_snapshots.csv")
    results = read_csv_rows(input_path / "results.csv")

    build_result = assemble_training_rows(
        matches=matches,
        match_features=match_features,
        odds_snapshots=odds_snapshots,
        results=results,
    )

    output_path = Path(output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    write_training_rows(output_path, build_result["rows"])

    return {
        "paths": {"output": str(output_path)},
        "counts": {
            "matches_input_rows": len(matches),
            "results_input_rows": len(results),
            "odds_input_rows": len(odds_snapshots),
            "output_training_rows": len(build_result["rows"]),
            "skipped_missing_result": build_result["skipped_missing_result"],
            "skipped_missing_match_id": build_result["skipped_missing_match_id"],
        },
    }


def assemble_training_rows(
    matches: list[dict[str, str]],
    match_features: list[dict[str, str]],
    odds_snapshots: list[dict[str, str]],
    results: list[dict[str, str]],
) -> dict[str, Any]:
    feature_by_match_id = _index_first_by_match_id(match_features)
    result_by_match_id = _index_results_with_scores(results)
    odds_by_match_id = _odds_open_close_by_match_id(odds_snapshots)

    rows = []
    skipped_missing_match_id = 0
    skipped_missing_result = 0

    for match in matches:
        match_id = _clean(match.get("match_id"))
        if not match_id:
            skipped_missing_match_id += 1
            continue

        result = result_by_match_id.get(match_id)
        if result is None:
            skipped_missing_result += 1
            continue

        row = _empty_output_row()
        row.update(
            {
                "match_id": match_id,
                "match_date": _first_present(match.get("match_date"), result.get("match_date")),
                "competition": _clean(match.get("competition")),
                "season": _first_present(match.get("season"), _season_from_date(result.get("match_date"))),
                "home_team": _first_present(match.get("home_team"), result.get("home_team")),
                "away_team": _first_present(match.get("away_team"), result.get("away_team")),
                "neutral_site": _first_present(match.get("neutral_site"), "0"),
                "home_goals": _clean(result.get("home_goals")),
                "away_goals": _clean(result.get("away_goals")),
            }
        )

        feature_row = feature_by_match_id.get(match_id, {})
        for field in FIRO_FEATURE_FIELDS:
            row[field] = _clean(feature_row.get(field))

        row.update(odds_by_match_id.get(match_id, {}))
        for field, value in build_firo_feature_row(row).items():
            row[field] = format_feature_value(value)
        rows.append(row)

    return {
        "rows": rows,
        "skipped_missing_match_id": skipped_missing_match_id,
        "skipped_missing_result": skipped_missing_result,
    }


def write_training_rows(path: str | Path, rows: list[dict[str, str]]) -> None:
    output_path = Path(path)
    with output_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=OUTPUT_FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def _index_first_by_match_id(rows: list[dict[str, str]]) -> dict[str, dict[str, str]]:
    indexed: dict[str, dict[str, str]] = {}
    for row in rows:
        match_id = _clean(row.get("match_id"))
        if match_id and match_id not in indexed:
            indexed[match_id] = row
    return indexed


def _index_results_with_scores(rows: list[dict[str, str]]) -> dict[str, dict[str, str]]:
    indexed: dict[str, dict[str, str]] = {}
    for row in rows:
        match_id = _clean(row.get("match_id"))
        if not match_id or not _clean(row.get("home_goals")) or not _clean(row.get("away_goals")):
            continue
        if match_id not in indexed:
            indexed[match_id] = row
    return indexed


def _odds_open_close_by_match_id(rows: list[dict[str, str]]) -> dict[str, dict[str, str]]:
    grouped: dict[tuple[str, str], list[dict[str, str]]] = {}
    for row in rows:
        if _clean(row.get("market_type")) != "1x2":
            continue
        match_id = _clean(row.get("match_id"))
        outcome = _clean(row.get("outcome"))
        if not match_id or outcome not in OUTCOME_TO_ODDS_PREFIX:
            continue
        grouped.setdefault((match_id, outcome), []).append(row)

    odds_by_match_id: dict[str, dict[str, str]] = {}
    for (match_id, outcome), outcome_rows in grouped.items():
        sorted_rows = sorted(outcome_rows, key=lambda row: _clean(row.get("observed_at")))
        prefix = OUTCOME_TO_ODDS_PREFIX[outcome]
        match_odds = odds_by_match_id.setdefault(match_id, {})
        match_odds[f"{prefix}_open"] = _clean(sorted_rows[0].get("decimal_odds"))
        match_odds[f"{prefix}_close"] = _clean(sorted_rows[-1].get("decimal_odds"))
    return odds_by_match_id


def _empty_output_row() -> dict[str, str]:
    return {field: "" for field in OUTPUT_FIELDS}


def _first_present(*values: Any) -> str:
    for value in values:
        cleaned = _clean(value)
        if cleaned:
            return cleaned
    return ""


def _season_from_date(value: Any) -> str:
    text = _clean(value)
    return text[:4] if len(text) >= 4 else ""


def _clean(value: Any) -> str:
    return "" if value is None else str(value).strip()
