from __future__ import annotations

from collections import defaultdict
from typing import Any

from world_cup_agent.data_quality.rules import SEVERITY_PENALTY


def score_matches(rows: list[dict[str, Any]], issues: list[dict[str, Any]]) -> dict[str, float]:
    return score_matches_with_sources(rows, issues)


def score_matches_with_sources(
    rows: list[dict[str, Any]],
    issues: list[dict[str, Any]],
    source_scores: dict[str, float] | None = None,
    source_score_weight: float = 0.0,
) -> dict[str, float]:
    scores = {row["match_id"]: 100.0 for row in rows if row.get("match_id")}
    penalties: dict[str, float] = defaultdict(float)

    for issue in issues:
        match_id = issue.get("match_id")
        if not match_id:
            continue
        penalties[str(match_id)] += SEVERITY_PENALTY.get(str(issue["severity"]), 5)

    for match_id, penalty in penalties.items():
        scores[match_id] = max(0.0, 100.0 - penalty)

    if source_scores and source_score_weight > 0:
        for match_id, source_score in source_scores.items():
            if match_id in scores:
                source_penalty = (1.0 - source_score) * 100.0 * source_score_weight
                scores[match_id] = max(0.0, scores[match_id] - source_penalty)
    return scores


def attach_quality_scores(
    rows: list[dict[str, Any]],
    scores: dict[str, float],
) -> list[dict[str, Any]]:
    enriched = []
    for row in rows:
        copy = dict(row)
        copy["data_quality_score"] = scores.get(row.get("match_id", ""), 0.0)
        enriched.append(copy)
    return enriched


def filter_by_quality(
    rows: list[dict[str, Any]],
    scores: dict[str, float],
    min_score: float,
    exclude_critical: bool = True,
    issues: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    critical_match_ids = set()
    if exclude_critical and issues:
        critical_match_ids = {
            str(issue["match_id"])
            for issue in issues
            if issue.get("match_id") and issue.get("severity") == "critical"
        }

    return [
        row
        for row in rows
        if scores.get(row.get("match_id", ""), 0.0) >= min_score
        and row.get("match_id") not in critical_match_ids
    ]
