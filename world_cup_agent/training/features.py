from __future__ import annotations

import math
from typing import Any


BASE_NUMERIC_FEATURES = (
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
    "home_lineup_strength",
    "away_lineup_strength",
)

MARKET_FEATURES = (
    "home_odds_open",
    "draw_odds_open",
    "away_odds_open",
)

DIFF_FEATURES = (
    "elo_diff",
    "fifa_rank_diff",
    "team_value_log_diff",
    "recent_points_diff",
    "recent_xg_diff",
    "recent_xga_diff",
    "rest_days_diff",
    "injury_score_diff",
    "lineup_strength_diff",
)

DEFAULT_FEATURE_NAMES = (
    "neutral_site",
    *DIFF_FEATURES,
    "home_elo",
    "away_elo",
    "home_fifa_rank",
    "away_fifa_rank",
    "home_recent_points_per_match",
    "away_recent_points_per_match",
    "home_recent_xg",
    "away_recent_xg",
    "home_recent_xga",
    "away_recent_xga",
    "home_rest_days",
    "away_rest_days",
    "home_injury_score",
    "away_injury_score",
    "home_lineup_strength",
    "away_lineup_strength",
)


def build_feature_row(row: dict[str, Any], include_market_features: bool = False) -> dict[str, float | None]:
    home_team_value = _to_float_or_none(row.get("home_team_value"))
    away_team_value = _to_float_or_none(row.get("away_team_value"))
    features: dict[str, float | None] = {
        "neutral_site": _bool_to_float(row.get("neutral_site")),
        "elo_diff": _diff(row, "home_elo", "away_elo"),
        "fifa_rank_diff": _diff(row, "away_fifa_rank", "home_fifa_rank"),
        "team_value_log_diff": _log1p_diff(home_team_value, away_team_value),
        "recent_points_diff": _diff(row, "home_recent_points_per_match", "away_recent_points_per_match"),
        "recent_xg_diff": _diff(row, "home_recent_xg", "away_recent_xg"),
        "recent_xga_diff": _diff(row, "home_recent_xga", "away_recent_xga"),
        "rest_days_diff": _diff(row, "home_rest_days", "away_rest_days"),
        "injury_score_diff": _diff(row, "home_injury_score", "away_injury_score"),
        "lineup_strength_diff": _diff(row, "home_lineup_strength", "away_lineup_strength"),
    }

    for feature in DEFAULT_FEATURE_NAMES:
        if feature not in features:
            features[feature] = _to_float_or_none(row.get(feature))

    if include_market_features:
        for feature in MARKET_FEATURES:
            features[feature] = _to_float_or_none(row.get(feature))

    return features


def feature_names(include_market_features: bool = False) -> list[str]:
    names = list(DEFAULT_FEATURE_NAMES)
    if include_market_features:
        names.extend(MARKET_FEATURES)
    return names


def rows_to_matrix(
    rows: list[dict[str, Any]],
    include_market_features: bool = False,
) -> tuple[list[list[float | None]], list[str]]:
    names = feature_names(include_market_features)
    matrix = []
    for row in rows:
        features = build_feature_row(row, include_market_features=include_market_features)
        matrix.append([features[name] for name in names])
    return matrix, names


def _diff(row: dict[str, Any], left: str, right: str) -> float | None:
    left_value = _to_float_or_none(row.get(left))
    right_value = _to_float_or_none(row.get(right))
    if left_value is None or right_value is None:
        return None
    return left_value - right_value


def _log1p_diff(left: float | None, right: float | None) -> float | None:
    if left is None or right is None:
        return None
    if left < 0 or right < 0:
        return None
    return math.log1p(left) - math.log1p(right)


def _to_float_or_none(value: Any) -> float | None:
    if value in (None, ""):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _bool_to_float(value: Any) -> float | None:
    if value in (None, ""):
        return None
    if isinstance(value, bool):
        return 1.0 if value else 0.0
    text = str(value).strip().lower()
    if text in {"1", "true", "yes", "y"}:
        return 1.0
    if text in {"0", "false", "no", "n"}:
        return 0.0
    return None
