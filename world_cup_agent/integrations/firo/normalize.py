from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from world_cup_agent.integrations.firo.schema import (
    INJURY_FIELDS,
    MATCH_FEATURE_FIELDS,
    MATCH_FIELDS,
    ODDS_SNAPSHOT_FIELDS,
    RESULT_FIELDS,
    SOURCE_METADATA_FIELDS,
)


FIRO_SOURCE = "firo"
RAW_FILE_REQUESTS = {
    "firo_sports_lottery_list.json": ("firo_sports_lottery_list", "/firo/sports-lottery/list"),
    "firo_sports_lottery_all_list.json": ("firo_sports_lottery_all_list", "/firo/sports-lottery/all-list"),
    "firo_sports_lottery_odds.json": ("firo_sports_lottery_odds", "/firo/sports-lottery/odds"),
    "firo_football_info.json": ("firo_football_info", "/firo/sports-lottery/football-info"),
    "firo_text_match_results.json": ("firo_text_match_results", "/firo/text/match-results"),
}


def normalize_firo_raw(raw_dir: str | Path, output_dir: str | Path) -> dict[str, Any]:
    raw_path = Path(raw_dir)
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    payloads = _load_payloads(raw_path)
    context = _build_context(raw_path, payloads)
    matches = normalize_matches(payloads, context)
    odds_snapshots = normalize_odds_snapshots(payloads, context)
    match_features = normalize_match_features(payloads, context)
    injuries = normalize_injuries(payloads, context)
    results = normalize_results(payloads, context)
    source_metadata = normalize_source_metadata(raw_path)

    outputs = {
        "matches.csv": (MATCH_FIELDS, matches),
        "odds_snapshots.csv": (ODDS_SNAPSHOT_FIELDS, odds_snapshots),
        "match_features.csv": (MATCH_FEATURE_FIELDS, match_features),
        "injuries.csv": (INJURY_FIELDS, injuries),
        "results.csv": (RESULT_FIELDS, results),
        "source_metadata.csv": (SOURCE_METADATA_FIELDS, source_metadata),
    }

    paths: dict[str, str] = {}
    counts: dict[str, int] = {}
    for filename, (fieldnames, rows) in outputs.items():
        target = output_path / filename
        _write_csv(target, fieldnames, rows)
        paths[filename] = str(target)
        counts[filename] = len(rows)

    return {"paths": paths, "counts": counts}


def normalize_firo_sample_batch(raw_dir: str | Path, output_dir: str | Path) -> dict[str, Any]:
    """Normalize a limited historical sample directory with many raw files.

    This keeps the Version 3.1 fixed-file flow intact while supporting files
    such as all_list_YYYY-MM-DD.json, odds_MATCHID.json, and results_DATE.json.
    """

    raw_path = Path(raw_dir)
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    batch_payloads = _load_batch_payloads(raw_path)
    matches = normalize_batch_matches(batch_payloads)
    odds_snapshots = normalize_batch_odds_snapshots(batch_payloads)
    match_features = normalize_batch_match_features(batch_payloads)
    injuries = normalize_batch_injuries(batch_payloads)
    results = normalize_batch_results(batch_payloads)
    source_metadata = normalize_batch_source_metadata(raw_path)

    outputs = {
        "matches.csv": (MATCH_FIELDS, matches),
        "odds_snapshots.csv": (ODDS_SNAPSHOT_FIELDS, odds_snapshots),
        "match_features.csv": (MATCH_FEATURE_FIELDS, match_features),
        "injuries.csv": (INJURY_FIELDS, injuries),
        "results.csv": (RESULT_FIELDS, results),
        "source_metadata.csv": (SOURCE_METADATA_FIELDS, source_metadata),
    }

    paths: dict[str, str] = {}
    counts: dict[str, int] = {}
    for filename, (fieldnames, rows) in outputs.items():
        target = output_path / filename
        _write_csv(target, fieldnames, rows)
        paths[filename] = str(target)
        counts[filename] = len(rows)

    return {"paths": paths, "counts": counts}


def normalize_batch_matches(batch_payloads: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows_by_match: dict[str, dict[str, Any]] = {}
    for item in batch_payloads:
        filename = item["path"].name
        if not (filename.startswith("all_list_") or filename.startswith("list_")):
            continue
        for raw_item in _data_list(item["payload"]):
            match_main = raw_item.get("matchMain") or {}
            row = _match_row(match_main, item["source"])
            if row["external_match_id"]:
                rows_by_match[row["external_match_id"]] = row
    return list(rows_by_match.values())


def normalize_batch_odds_snapshots(batch_payloads: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for item in batch_payloads:
        filename = item["path"].name
        payload = item["payload"]
        source = item["source"]
        if filename.startswith("all_list_") or filename.startswith("list_"):
            for raw_item in _data_list(payload):
                match_main = raw_item.get("matchMain") or {}
                external_match_id = _string(match_main.get("matchId"))
                for odds in raw_item.get("matchOddsList") or []:
                    rows.extend(_expand_1x2_odds(external_match_id, odds, source, is_live="1"))
        elif filename.startswith("odds_"):
            odds_data = _data_dict(payload)
            external_match_id = _string(odds_data.get("matchId")) or _match_id_from_filename(filename, "odds_")
            for odds in odds_data.get("hadOddsList") or []:
                rows.extend(_expand_history_odds(external_match_id, odds, "HAD", "1x2", source))
            for odds in odds_data.get("hhadOddsList") or []:
                rows.extend(_expand_history_odds(external_match_id, odds, "HHAD", "handicap_1x2", source))
    return rows


def normalize_batch_match_features(batch_payloads: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for item in batch_payloads:
        filename = item["path"].name
        if not filename.startswith("football_info_"):
            continue
        data = _data_dict(item["payload"])
        if not data:
            continue
        rows.append(_match_feature_row(data, item["source"], _match_id_from_filename(filename, "football_info_")))
    return rows


def normalize_batch_injuries(batch_payloads: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for item in batch_payloads:
        filename = item["path"].name
        if not filename.startswith("football_info_"):
            continue
        data = _data_dict(item["payload"])
        external_match_id = _string(data.get("matchId")) or _match_id_from_filename(filename, "football_info_")
        for injury in data.get("injuries") or []:
            rows.append(
                {
                    "match_id": _internal_match_id(external_match_id),
                    "external_match_id": external_match_id,
                    "team_side": injury.get("teamType") or "unknown",
                    "team_id": "",
                    "player_name": injury.get("playerName", ""),
                    "position": injury.get("position", ""),
                    "jersey_number": injury.get("jerseyNumber", ""),
                    "is_injured": _string(injury.get("isInjured")),
                    "is_suspended": _string(injury.get("isSuspended")),
                    "reason": injury.get("reason", ""),
                    **_source_columns(item["source"]),
                }
            )
    return rows


def normalize_batch_results(batch_payloads: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for item in batch_payloads:
        filename = item["path"].name
        if not filename.startswith("results_"):
            continue
        data = _data_dict(item["payload"])
        for result in data.get("results") or []:
            home_goals, away_goals = _parse_score(result.get("sectionsNo999") or result.get("sectionsNo1"))
            external_match_id = _string(result.get("matchId"))
            rows.append(
                {
                    "external_match_id": external_match_id,
                    "match_id": _internal_match_id(external_match_id),
                    "match_date": result.get("matchDate", ""),
                    "home_team": result.get("homeTeam") or result.get("allHomeTeam", ""),
                    "away_team": result.get("awayTeam") or result.get("allAwayTeam", ""),
                    "home_goals": "" if home_goals is None else home_goals,
                    "away_goals": "" if away_goals is None else away_goals,
                    "result": _result_label(home_goals, away_goals),
                    "final_status": result.get("matchResultStatus", ""),
                    **_source_columns(item["source"]),
                }
            )
    return rows


def normalize_batch_source_metadata(raw_dir: str | Path) -> list[dict[str, Any]]:
    rows = []
    for metadata_path in sorted(Path(raw_dir).glob("*.metadata.json")):
        metadata = _load_json(metadata_path) or {}
        rows.append(
            {
                "source": metadata.get("provider", FIRO_SOURCE),
                "provider": metadata.get("provider", FIRO_SOURCE),
                "endpoint": _endpoint_from_metadata(metadata),
                "request_name": metadata.get("request_name", metadata_path.name.replace(".metadata.json", "")),
                "status_code": metadata.get("status_code", ""),
                "fetched_at": metadata.get("fetched_at", ""),
                "content_type": metadata.get("content_type", ""),
                "raw_output_path": metadata.get("raw_output_path", str(metadata_path).replace(".metadata.json", "")),
                "profile_report_path": "",
            }
        )
    return rows


def normalize_matches(payloads: dict[str, dict[str, Any]], context: dict[str, Any]) -> list[dict[str, Any]]:
    rows_by_match: dict[str, dict[str, Any]] = {}
    for filename in ("firo_sports_lottery_list.json", "firo_sports_lottery_all_list.json"):
        payload = payloads.get(filename)
        for item in _data_list(payload):
            match_main = item.get("matchMain") or {}
            row = _match_row(match_main, context.get(filename, {}))
            if row["external_match_id"]:
                rows_by_match[row["external_match_id"]] = row

    football_payload = payloads.get("firo_football_info.json")
    football_data = _data_dict(football_payload)
    football_match_id = _string(football_data.get("matchId"))
    if football_match_id and football_match_id not in rows_by_match:
        source = context.get("firo_football_info.json", {})
        rows_by_match[football_match_id] = {
            "external_match_id": football_match_id,
            "match_id": _internal_match_id(football_match_id),
            "match_date": "",
            "kickoff_time": "",
            "competition": "",
            "season": "",
            "home_team": "",
            "away_team": "",
            "home_team_id": "",
            "away_team_id": "",
            "neutral_site": "0",
            "status": "",
            **_source_columns(source),
        }

    return list(rows_by_match.values())


def normalize_odds_snapshots(payloads: dict[str, dict[str, Any]], context: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for filename in ("firo_sports_lottery_list.json", "firo_sports_lottery_all_list.json"):
        source = context.get(filename, {})
        for item in _data_list(payloads.get(filename)):
            match_main = item.get("matchMain") or {}
            external_match_id = _string(match_main.get("matchId"))
            for odds in item.get("matchOddsList") or []:
                rows.extend(_expand_1x2_odds(external_match_id, odds, source, is_live="1"))

    odds_payload = payloads.get("firo_sports_lottery_odds.json")
    odds_data = _data_dict(odds_payload)
    source = context.get("firo_sports_lottery_odds.json", {})
    external_match_id = _string(odds_data.get("matchId"))
    for odds in odds_data.get("hadOddsList") or []:
        rows.extend(_expand_history_odds(external_match_id, odds, "HAD", "1x2", source))
    for odds in odds_data.get("hhadOddsList") or []:
        rows.extend(_expand_history_odds(external_match_id, odds, "HHAD", "handicap_1x2", source))
    return rows


def normalize_match_features(payloads: dict[str, dict[str, Any]], context: dict[str, Any]) -> list[dict[str, Any]]:
    data = _data_dict(payloads.get("firo_football_info.json"))
    if not data:
        return []

    external_match_id = _string(data.get("matchId"))
    feature = data.get("feature") or {}
    tables = data.get("tables") or {}
    injuries = data.get("injuries") or []
    source = context.get("firo_football_info.json", {})
    home_injuries = sum(1 for item in injuries if item.get("teamType") == "home" and _truthy(item.get("isInjured")))
    away_injuries = sum(1 for item in injuries if item.get("teamType") == "away" and _truthy(item.get("isInjured")))

    # A simple, transparent pre-match proxy: injury_score is normalized
    # against an 11-player starting side and capped to the [0, 1] quality range.
    # It is intentionally not mixed with post-match result fields.
    return [
        {
            "match_id": _internal_match_id(external_match_id),
            "external_match_id": external_match_id,
            "home_team_id": "",
            "away_team_id": "",
            "home_recent_points_per_match": _points_per_match(
                feature.get("homeTeamHomeWins"),
                feature.get("homeTeamHomeDraws"),
                feature.get("homeTeamHomeLosses"),
            ),
            "away_recent_points_per_match": _points_per_match(
                feature.get("awayTeamAwayWins"),
                feature.get("awayTeamAwayDraws"),
                feature.get("awayTeamAwayLosses"),
            ),
            "home_recent_goals_for": "",
            "away_recent_goals_for": "",
            "home_recent_goals_against": "",
            "away_recent_goals_against": "",
            "home_injury_score": _injury_score(home_injuries),
            "away_injury_score": _injury_score(away_injuries),
            "home_lineup_strength": "",
            "away_lineup_strength": "",
            "home_standing_points": _string(tables.get("homeTeamHomePoints")),
            "away_standing_points": _string(tables.get("awayTeamAwayPoints")),
            "home_standing_rank": _string(tables.get("homeTeamHomeRank")),
            "away_standing_rank": _string(tables.get("awayTeamAwayRank")),
            **_source_columns(source),
        }
    ]


def normalize_injuries(payloads: dict[str, dict[str, Any]], context: dict[str, Any]) -> list[dict[str, Any]]:
    data = _data_dict(payloads.get("firo_football_info.json"))
    external_match_id = _string(data.get("matchId"))
    source = context.get("firo_football_info.json", {})
    rows = []
    for injury in data.get("injuries") or []:
        rows.append(
            {
                "match_id": _internal_match_id(external_match_id),
                "external_match_id": external_match_id,
                "team_side": injury.get("teamType") or "unknown",
                "team_id": "",
                "player_name": injury.get("playerName", ""),
                "position": injury.get("position", ""),
                "jersey_number": injury.get("jerseyNumber", ""),
                "is_injured": _string(injury.get("isInjured")),
                "is_suspended": _string(injury.get("isSuspended")),
                "reason": injury.get("reason", ""),
                **_source_columns(source),
            }
        )
    return rows


def normalize_results(payloads: dict[str, dict[str, Any]], context: dict[str, Any]) -> list[dict[str, Any]]:
    data = _data_dict(payloads.get("firo_text_match_results.json"))
    source = context.get("firo_text_match_results.json", {})
    rows = []
    for result in data.get("results") or []:
        home_goals, away_goals = _parse_score(result.get("sectionsNo999") or result.get("sectionsNo1"))
        external_match_id = _string(result.get("matchId"))
        rows.append(
            {
                "external_match_id": external_match_id,
                "match_id": _internal_match_id(external_match_id),
                "match_date": result.get("matchDate", ""),
                "home_team": result.get("homeTeam") or result.get("allHomeTeam", ""),
                "away_team": result.get("awayTeam") or result.get("allAwayTeam", ""),
                "home_goals": "" if home_goals is None else home_goals,
                "away_goals": "" if away_goals is None else away_goals,
                "result": _result_label(home_goals, away_goals),
                "final_status": result.get("matchResultStatus", ""),
                **_source_columns(source),
            }
        )
    return rows


def normalize_source_metadata(raw_dir: str | Path) -> list[dict[str, Any]]:
    rows = []
    raw_path = Path(raw_dir)
    for filename, (request_name, endpoint) in RAW_FILE_REQUESTS.items():
        metadata_path = raw_path / f"{filename}.metadata.json"
        if not metadata_path.exists():
            continue
        metadata = _load_json(metadata_path) or {}
        profile_path = Path("artifacts/reports") / f"api_profile_{request_name}.md"
        rows.append(
            {
                "source": FIRO_SOURCE,
                "provider": metadata.get("provider", FIRO_SOURCE),
                "endpoint": endpoint,
                "request_name": metadata.get("request_name", request_name),
                "status_code": metadata.get("status_code", ""),
                "fetched_at": metadata.get("fetched_at", ""),
                "content_type": metadata.get("content_type", ""),
                "raw_output_path": metadata.get("raw_output_path", str(raw_path / filename)),
                "profile_report_path": str(profile_path),
            }
        )
    return rows


def _load_payloads(raw_dir: Path) -> dict[str, dict[str, Any]]:
    payloads = {}
    for filename in RAW_FILE_REQUESTS:
        path = raw_dir / filename
        payload = _load_json(path)
        if isinstance(payload, dict):
            payloads[filename] = payload
    return payloads


def _load_batch_payloads(raw_dir: Path) -> list[dict[str, Any]]:
    payloads = []
    patterns = ("all_list_*.json", "list_*.json", "odds_*.json", "football_info_*.json", "results_*.json")
    for pattern in patterns:
        for path in sorted(raw_dir.glob(pattern)):
            if path.name.endswith(".metadata.json"):
                continue
            payload = _load_json(path)
            if isinstance(payload, dict):
                payloads.append({"path": path, "payload": payload, "source": _batch_context(path)})
    return payloads


def _batch_context(path: Path) -> dict[str, str]:
    metadata = _load_json(path.with_suffix(path.suffix + ".metadata.json")) or {}
    return {
        "source": metadata.get("provider", FIRO_SOURCE),
        "source_endpoint": _endpoint_from_metadata(metadata),
        "fetched_at": metadata.get("fetched_at", ""),
        "raw_payload_path": metadata.get("raw_output_path", str(path)),
        "request_name": metadata.get("request_name", path.stem),
    }


def _endpoint_from_metadata(metadata: dict[str, Any]) -> str:
    url = _string(metadata.get("url"))
    if not url:
        return ""
    try:
        from urllib.parse import urlparse

        return urlparse(url).path
    except ValueError:
        return url


def _build_context(raw_dir: Path, payloads: dict[str, dict[str, Any]]) -> dict[str, dict[str, str]]:
    context = {}
    for filename in payloads:
        request_name, endpoint = RAW_FILE_REQUESTS[filename]
        metadata = _load_json(raw_dir / f"{filename}.metadata.json") or {}
        context[filename] = {
            "source": FIRO_SOURCE,
            "source_endpoint": endpoint,
            "fetched_at": metadata.get("fetched_at", ""),
            "raw_payload_path": metadata.get("raw_output_path", str(raw_dir / filename)),
            "request_name": request_name,
        }
    return context


def _match_row(match_main: dict[str, Any], source: dict[str, str]) -> dict[str, Any]:
    external_match_id = _string(match_main.get("matchId"))
    match_date = _string(match_main.get("matchDate"))
    kickoff_time = _kickoff_time(match_main)
    return {
        "external_match_id": external_match_id,
        "match_id": _internal_match_id(external_match_id),
        "match_date": match_date,
        "kickoff_time": kickoff_time,
        "competition": match_main.get("leagueName") or match_main.get("leagueShort", ""),
        "season": match_date[:4] if match_date else "",
        "home_team": match_main.get("homeTeamName", ""),
        "away_team": match_main.get("awayTeamName", ""),
        "home_team_id": _string(match_main.get("homeTeamId")),
        "away_team_id": _string(match_main.get("awayTeamId")),
        "neutral_site": "0",
        "status": match_main.get("matchStatus", ""),
        **_source_columns(source),
    }


def _match_feature_row(data: dict[str, Any], source: dict[str, str], fallback_external_match_id: str = "") -> dict[str, Any]:
    external_match_id = _string(data.get("matchId")) or fallback_external_match_id
    feature = data.get("feature") or {}
    tables = data.get("tables") or {}
    injuries = data.get("injuries") or []
    home_injuries = sum(1 for item in injuries if item.get("teamType") == "home" and _truthy(item.get("isInjured")))
    away_injuries = sum(1 for item in injuries if item.get("teamType") == "away" and _truthy(item.get("isInjured")))
    return {
        "match_id": _internal_match_id(external_match_id),
        "external_match_id": external_match_id,
        "home_team_id": "",
        "away_team_id": "",
        "home_recent_points_per_match": _points_per_match(
            feature.get("homeTeamHomeWins"),
            feature.get("homeTeamHomeDraws"),
            feature.get("homeTeamHomeLosses"),
        ),
        "away_recent_points_per_match": _points_per_match(
            feature.get("awayTeamAwayWins"),
            feature.get("awayTeamAwayDraws"),
            feature.get("awayTeamAwayLosses"),
        ),
        "home_recent_goals_for": "",
        "away_recent_goals_for": "",
        "home_recent_goals_against": "",
        "away_recent_goals_against": "",
        "home_injury_score": _injury_score(home_injuries),
        "away_injury_score": _injury_score(away_injuries),
        "home_lineup_strength": "",
        "away_lineup_strength": "",
        "home_standing_points": _string(tables.get("homeTeamHomePoints")),
        "away_standing_points": _string(tables.get("awayTeamAwayPoints")),
        "home_standing_rank": _string(tables.get("homeTeamHomeRank")),
        "away_standing_rank": _string(tables.get("awayTeamAwayRank")),
        **_source_columns(source),
    }


def _expand_1x2_odds(external_match_id: str, odds: dict[str, Any], source: dict[str, str], is_live: str) -> list[dict[str, Any]]:
    pool_code = odds.get("poolCode", "")
    market_type = _market_type(pool_code)
    return _odds_rows(
        external_match_id=external_match_id,
        pool_code=pool_code,
        market_type=market_type,
        line=odds.get("goalLine", ""),
        observed_at=odds.get("updateTime", ""),
        values={
            "home_win": odds.get("homeOdds"),
            "draw": odds.get("drawOdds"),
            "away_win": odds.get("awayOdds"),
        },
        source=source,
        is_live=is_live,
    )


def _expand_history_odds(
    external_match_id: str,
    odds: dict[str, Any],
    pool_code: str,
    market_type: str,
    source: dict[str, str],
) -> list[dict[str, Any]]:
    update_date = odds.get("updateDate", "")
    update_time = odds.get("updateTime", "")
    observed_at = f"{update_date}T{update_time}" if update_date and update_time else update_time or update_date
    return _odds_rows(
        external_match_id=external_match_id,
        pool_code=pool_code,
        market_type=market_type,
        line=odds.get("goalLine", ""),
        observed_at=observed_at,
        values={
            "home_win": odds.get("homeWinOdds"),
            "draw": odds.get("drawOdds"),
            "away_win": odds.get("awayWinOdds"),
        },
        source=source,
        is_live="0",
    )


def _odds_rows(
    external_match_id: str,
    pool_code: str,
    market_type: str,
    line: Any,
    observed_at: str,
    values: dict[str, Any],
    source: dict[str, str],
    is_live: str,
) -> list[dict[str, Any]]:
    rows = []
    for outcome, decimal_odds in values.items():
        if _to_float(decimal_odds) is None:
            continue
        rows.append(
            {
                "external_match_id": external_match_id,
                "match_id": _internal_match_id(external_match_id),
                "bookmaker": "firo",
                "market_type": market_type,
                "pool_code": pool_code,
                "outcome": outcome,
                "decimal_odds": decimal_odds,
                "line": line,
                "observed_at": observed_at,
                "is_live": is_live,
                **_source_columns(source),
            }
        )
    return rows


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def _load_json(path: Path) -> Any:
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError:
        return None


def _data_list(payload: dict[str, Any] | None) -> list[dict[str, Any]]:
    data = payload.get("data") if isinstance(payload, dict) else None
    return data if isinstance(data, list) else []


def _data_dict(payload: dict[str, Any] | None) -> dict[str, Any]:
    data = payload.get("data") if isinstance(payload, dict) else None
    return data if isinstance(data, dict) else {}


def _source_columns(source: dict[str, str]) -> dict[str, str]:
    return {
        "source": source.get("source", FIRO_SOURCE),
        "source_endpoint": source.get("source_endpoint", ""),
        "fetched_at": source.get("fetched_at", ""),
        "raw_payload_path": source.get("raw_payload_path", ""),
    }


def _kickoff_time(match_main: dict[str, Any]) -> str:
    date_value = match_main.get("matchStartDate") or match_main.get("matchDate") or ""
    time_value = match_main.get("matchTime") or ""
    if date_value and time_value:
        return f"{date_value}T{time_value}:00" if len(str(time_value)) == 5 else f"{date_value}T{time_value}"
    return _string(date_value)


def _market_type(pool_code: str) -> str:
    if pool_code == "HAD":
        return "1x2"
    if pool_code == "HHAD":
        return "handicap_1x2"
    return pool_code or "unknown"


def _points_per_match(wins: Any, draws: Any, losses: Any) -> str:
    win_value = _to_float(wins)
    draw_value = _to_float(draws)
    loss_value = _to_float(losses)
    if win_value is None or draw_value is None or loss_value is None:
        return ""
    total = win_value + draw_value + loss_value
    if total <= 0:
        return ""
    return f"{((win_value * 3) + draw_value) / total:.6f}"


def _injury_score(injured_count: int) -> str:
    return f"{min(max(injured_count, 0) / 11, 1.0):.6f}"


def _parse_score(value: Any) -> tuple[int | None, int | None]:
    # Firo text results expose final scores as compact strings such as
    # sectionsNo999="2:1". In observed payloads the order is home:away.
    # Keep this parsing isolated so post-match fields never leak into
    # match_features.csv.
    if not value or ":" not in str(value):
        return None, None
    left, right = str(value).split(":", 1)
    try:
        return int(left), int(right)
    except ValueError:
        return None, None


def _result_label(home_goals: int | None, away_goals: int | None) -> str:
    if home_goals is None or away_goals is None:
        return ""
    if home_goals > away_goals:
        return "home_win"
    if home_goals == away_goals:
        return "draw"
    return "away_win"


def _internal_match_id(external_match_id: str) -> str:
    return f"firo_{external_match_id}" if external_match_id else ""


def _match_id_from_filename(filename: str, prefix: str) -> str:
    stem = Path(filename).stem
    return stem.removeprefix(prefix)


def _string(value: Any) -> str:
    return "" if value is None else str(value)


def _to_float(value: Any) -> float | None:
    if value in (None, ""):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _truthy(value: Any) -> bool:
    return value is True or str(value).lower() in {"true", "1", "yes"}
