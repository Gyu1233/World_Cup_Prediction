from __future__ import annotations

import argparse
from collections import Counter
from datetime import date, datetime, time
from typing import Any

from world_cup_agent.app.config import load_config
from world_cup_agent.data.database import read_csv_rows
from world_cup_agent.data_quality.report import write_data_quality_report
from world_cup_agent.data_quality.rules import (
    DEFAULT_TIMESTAMP_FIELDS,
    KEY_FIELDS,
    NUMERIC_RANGES,
    OPTIONAL_MARKET_FIELDS,
    POST_MATCH_FIELDS,
    PRE_MATCH_FEATURES,
    SOURCE_FIELDS,
    TIMESTAMP_FEATURE_FIELDS,
)
from world_cup_agent.data_quality.scoring import score_matches_with_sources


def audit_historical_rows(
    rows: list[dict[str, Any]],
    config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    audit_config = config or {}
    required_fields = _configured_fields(audit_config.get("required_fields"), KEY_FIELDS + PRE_MATCH_FEATURES)
    feature_fields = _configured_fields(audit_config.get("feature_fields"), PRE_MATCH_FEATURES)
    include_market_features = bool(audit_config.get("include_market_features", False))
    if include_market_features:
        feature_fields.extend(field for field in OPTIONAL_MARKET_FIELDS if field not in feature_fields)

    issues: list[dict[str, Any]] = []
    field_missing_stats = _field_missing_stats(rows, required_fields)
    issues.extend(_schema_issues(rows, required_fields))
    issues.extend(_duplicate_match_id_issues(rows))
    issues.extend(_row_completeness_issues(rows, required_fields))
    issues.extend(_date_issues(rows))
    issues.extend(_team_consistency_issues(rows))
    issues.extend(_numeric_range_issues(rows))
    issues.extend(_leakage_issues(feature_fields))
    timestamp_summary, timestamp_issues = _timestamp_issues(rows, audit_config)
    issues.extend(timestamp_issues)
    source_summary, source_scores = _source_reliability_summary(rows, audit_config)

    scores = score_matches_with_sources(
        rows,
        issues,
        source_scores=source_scores,
        source_score_weight=float(audit_config.get("source_score_weight", 0.0)),
    )
    min_score = float(audit_config.get("min_quality_score", 80))
    high_quality_count = sum(1 for score in scores.values() if score >= min_score)

    issues_by_severity = Counter(str(issue["severity"]) for issue in issues)
    critical_issues = [issue for issue in issues if issue["severity"] == "critical"]
    leakage_issues = [issue for issue in issues if issue["check"] == "leakage"]
    block_summary = _training_block_summary(issues, audit_config)
    result = {
        "summary": {
            "row_count": len(rows),
            "issue_count": len(issues),
            "issues_by_severity": {
                severity: issues_by_severity.get(severity, 0)
                for severity in ("critical", "high", "medium", "low", "warning")
            },
            "average_quality_score": sum(scores.values()) / len(scores) if scores else 0.0,
            "min_quality_score": min_score,
            "high_quality_count": high_quality_count,
            **block_summary,
        },
        "timestamp_check_summary": timestamp_summary,
        "source_reliability_summary": source_summary,
        "critical_issue_examples": critical_issues[:5],
        "leakage_issue_examples": leakage_issues[:5],
        "field_missing_stats": field_missing_stats,
        "match_quality_scores": scores,
        "source_reliability_scores": source_scores,
        "issues": issues,
    }
    return result


def audit_from_config(config: dict[str, Any], data_path: str | None = None) -> dict[str, Any]:
    rows = read_csv_rows(data_path or config["inputs"]["historical_matches"])
    data_quality_config = config.get("data_quality", {})
    audit_result = audit_historical_rows(rows, data_quality_config)
    reports_dir = config.get("outputs", {}).get("reports_dir", "artifacts/reports")
    paths = write_data_quality_report(audit_result, reports_dir)
    audit_result["paths"] = paths
    return audit_result


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="运行历史训练数据质量审计。")
    parser.add_argument("--config", required=True, help="数据质量配置文件路径，支持 YAML 或 JSON。")
    parser.add_argument("--data", required=False, help="可选：覆盖配置中的 historical_matches 路径。")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    config = load_config(args.config)
    audit_result = audit_from_config(config, data_path=args.data)
    print("数据质量审计完成。")
    print(f"审计报告 JSON: {audit_result['paths']['data_quality_report_json']}")
    print(f"审计报告 Markdown: {audit_result['paths']['data_quality_report_md']}")
    print(f"问题明细 CSV: {audit_result['paths']['data_quality_issues_csv']}")


def _configured_fields(value: Any, default: tuple[str, ...]) -> list[str]:
    if value in (None, ""):
        return list(dict.fromkeys(default))
    if isinstance(value, str):
        fields = [item.strip() for item in value.split(",") if item.strip()]
    else:
        fields = [str(item).strip() for item in value if str(item).strip()]
    return list(dict.fromkeys(fields))


def _field_missing_stats(rows: list[dict[str, Any]], fields: list[str]) -> dict[str, dict[str, float]]:
    total = len(rows)
    stats = {}
    for field in fields:
        missing_count = sum(1 for row in rows if _is_missing(row.get(field)))
        stats[field] = {
            "missing_count": missing_count,
            "missing_rate": missing_count / total if total else 0.0,
        }
    return stats


def _schema_issues(rows: list[dict[str, Any]], required_fields: list[str]) -> list[dict[str, Any]]:
    available_fields = set()
    for row in rows:
        available_fields.update(row.keys())

    return [
        _issue("", field, "schema", "critical", f"Required field is missing from dataset: {field}")
        for field in required_fields
        if field not in available_fields
    ]


def _duplicate_match_id_issues(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    counts = Counter(row.get("match_id", "") for row in rows)
    return [
        _issue(match_id, "match_id", "duplicate_match_id", "critical", f"Duplicate match_id: {match_id}")
        for match_id, count in counts.items()
        if match_id and count > 1
    ]


def _row_completeness_issues(rows: list[dict[str, Any]], required_fields: list[str]) -> list[dict[str, Any]]:
    issues = []
    for row in rows:
        match_id = row.get("match_id", "")
        missing_fields = [field for field in required_fields if _is_missing(row.get(field))]
        for field in missing_fields:
            severity = "critical" if field in KEY_FIELDS else "medium"
            issues.append(_issue(match_id, field, "completeness", severity, f"Missing required field: {field}"))
    return issues


def _date_issues(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    issues = []
    for row in rows:
        match_id = row.get("match_id", "")
        raw_date = row.get("match_date")
        try:
            match_date = date.fromisoformat(str(raw_date)[:10])
        except (TypeError, ValueError):
            issues.append(
                _issue(
                    match_id,
                    "match_date",
                    "timestamp",
                    "critical",
                    "match_date is not a valid date",
                    "Fix match_date to ISO format YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS.",
                )
            )
            continue

        season = row.get("season")
        if not _is_missing(season):
            try:
                season_year = int(float(str(season)))
            except ValueError:
                issues.append(_issue(match_id, "season", "timestamp", "medium", "season is not numeric"))
            else:
                if abs(season_year - match_date.year) > 1:
                    issues.append(
                        _issue(match_id, "season", "timestamp", "low", "season is far from match_date year")
                    )
    return issues


def _team_consistency_issues(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    issues = []
    for row in rows:
        match_id = row.get("match_id", "")
        if not _is_missing(row.get("home_team")) and row.get("home_team") == row.get("away_team"):
            issues.append(_issue(match_id, "home_team", "team_consistency", "critical", "home_team equals away_team"))
    return issues


def _numeric_range_issues(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    issues = []
    for row in rows:
        match_id = row.get("match_id", "")
        for field, bounds in NUMERIC_RANGES.items():
            if field not in row or _is_missing(row.get(field)):
                continue
            try:
                value = float(row[field])
            except (TypeError, ValueError):
                issues.append(_issue(match_id, field, "numeric", "high", f"{field} is not numeric"))
                continue

            lower, upper = bounds
            if value < lower or value > upper:
                issues.append(
                    _issue(match_id, field, "numeric", "high", f"{field}={value} is outside [{lower}, {upper}]")
                )
    return issues


def _leakage_issues(feature_fields: list[str]) -> list[dict[str, Any]]:
    issues = []
    post_match_set = set(POST_MATCH_FIELDS)
    for field in feature_fields:
        if field in post_match_set:
            issues.append(
                _issue(
                    "",
                    field,
                    "leakage",
                    "critical",
                    f"Post-match field configured as pre-match feature: {field}",
                    "Remove this field from feature_fields or explicitly allow leakage override for experiments only.",
                )
            )
    return issues


def _timestamp_issues(rows: list[dict[str, Any]], config: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    timestamp_fields = _timestamp_field_mapping(config.get("timestamp_fields"))
    require_timestamps = bool(config.get("require_timestamps", False))
    issues: list[dict[str, Any]] = []
    checked_count = 0
    missing_required_count = 0
    future_count = 0
    invalid_count = 0

    for row in rows:
        match_id = row.get("match_id", "")
        reference = _match_reference_datetime(row)
        if reference is None:
            continue

        for feature_group, timestamp_field in timestamp_fields.items():
            feature_present = _feature_group_present(row, feature_group)
            timestamp_value = row.get(timestamp_field)
            if _is_missing(timestamp_value):
                if require_timestamps and feature_present:
                    missing_required_count += 1
                    issues.append(
                        _issue(
                            match_id,
                            timestamp_field,
                            "timestamp",
                            "warning",
                            f"Timestamp is required but missing for {feature_group}",
                            f"Add {timestamp_field} with the pre-match collection time.",
                        )
                    )
                continue

            parsed_timestamp = _parse_datetime(timestamp_value)
            if parsed_timestamp is None:
                invalid_count += 1
                issues.append(
                    _issue(
                        match_id,
                        timestamp_field,
                        "timestamp",
                        "high",
                        f"{timestamp_field} is not a valid ISO timestamp",
                        "Fix timestamp to ISO date or datetime format.",
                    )
                )
                continue

            checked_count += 1
            if parsed_timestamp > reference:
                future_count += 1
                issues.append(
                    _issue(
                        match_id,
                        timestamp_field,
                        "timestamp",
                        "high",
                        f"{timestamp_field} is later than match reference time",
                        "Use only snapshots collected before kickoff/match_date.",
                    )
                )

    summary = {
        "configured_timestamp_fields": timestamp_fields,
        "checked_timestamp_count": checked_count,
        "future_timestamp_count": future_count,
        "missing_required_timestamp_count": missing_required_count,
        "invalid_timestamp_count": invalid_count,
    }
    return summary, issues


def _source_reliability_summary(rows: list[dict[str, Any]], config: dict[str, Any]) -> tuple[dict[str, Any], dict[str, float]]:
    reliability_config = config.get("source_reliability", {}) or {}
    reliability_map = {
        str(source).strip().lower(): float(score)
        for source, score in reliability_config.items()
    }
    default_reliability = float(config.get("default_source_reliability", 0.6))

    scores: dict[str, float] = {}
    all_source_scores = []
    unknown_source_count = 0
    rows_with_source = 0
    for row in rows:
        match_id = row.get("match_id", "")
        source_values = [
            str(row[field]).strip().lower()
            for field in SOURCE_FIELDS
            if field in row and not _is_missing(row.get(field))
        ]
        if not source_values:
            continue

        rows_with_source += 1
        row_scores = []
        for source in source_values:
            score = reliability_map.get(source, default_reliability)
            if source not in reliability_map:
                unknown_source_count += 1
            row_scores.append(score)
            all_source_scores.append(score)
        scores[match_id] = sum(row_scores) / len(row_scores)

    summary = {
        "rows_with_source": rows_with_source,
        "unknown_source_count": unknown_source_count,
        "average_source_reliability": sum(all_source_scores) / len(all_source_scores) if all_source_scores else None,
        "source_score_weight": float(config.get("source_score_weight", 0.0)),
    }
    return summary, scores


def _training_block_summary(issues: list[dict[str, Any]], config: dict[str, Any]) -> dict[str, Any]:
    critical_issues = [issue for issue in issues if issue["severity"] == "critical"]
    leakage_critical_issues = [
        issue for issue in critical_issues if issue["check"] == "leakage"
    ]
    block_on_critical = bool(config.get("block_on_critical", False))
    allow_leakage_override = bool(config.get("allow_leakage_override", False))
    non_leakage_critical_count = len(critical_issues) - len(leakage_critical_issues)
    blocked = block_on_critical and (
        non_leakage_critical_count > 0
        or (len(leakage_critical_issues) > 0 and not allow_leakage_override)
    )
    warnings = []
    if len(leakage_critical_issues) > 0 and allow_leakage_override:
        warnings.append("Leakage critical issues were overridden by allow_leakage_override=true.")

    return {
        "blocked_training": blocked,
        "can_train_overall": not blocked,
        "critical_issue_count": len(critical_issues),
        "leakage_critical_issue_count": len(leakage_critical_issues),
        "data_quality_warnings": warnings,
    }


def _timestamp_field_mapping(value: Any) -> dict[str, str]:
    if isinstance(value, dict):
        return {str(key): str(field) for key, field in value.items()}
    return dict(DEFAULT_TIMESTAMP_FIELDS)


def _feature_group_present(row: dict[str, Any], feature_group: str) -> bool:
    feature_fields = TIMESTAMP_FEATURE_FIELDS.get(feature_group, ())
    if not feature_fields:
        return False
    return any(field in row and not _is_missing(row.get(field)) for field in feature_fields)


def _match_reference_datetime(row: dict[str, Any]) -> datetime | None:
    value = row.get("kickoff_time")
    if _is_missing(value):
        value = row.get("match_date")
    return _parse_datetime(value)


def _parse_datetime(value: Any) -> datetime | None:
    if _is_missing(value):
        return None
    text = str(value).strip().replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        try:
            return datetime.combine(date.fromisoformat(text[:10]), time.min)
        except ValueError:
            return None
    if isinstance(parsed, datetime):
        return parsed.replace(tzinfo=None)
    return parsed


def _issue(
    match_id: str,
    field: str,
    check: str,
    severity: str,
    message: str,
    suggested_action: str = "Review and correct the source data.",
) -> dict[str, Any]:
    return {
        "match_id": match_id,
        "field": field,
        "check": check,
        "issue_type": check,
        "severity": severity,
        "message": message,
        "suggested_action": suggested_action,
    }


def _is_missing(value: Any) -> bool:
    return value is None or str(value).strip() == ""


if __name__ == "__main__":
    main()
