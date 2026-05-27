from __future__ import annotations

import math
from typing import Any

from world_cup_agent.integrations.firo.features import build_firo_feature_row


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

FIRO_NATIVE_BASE_FEATURE_NAMES = (
    "home_implied_prob_open",
    "draw_implied_prob_open",
    "away_implied_prob_open",
    "odds_overround_open",
    "odds_payout_rate_open",
    "home_recent_points_per_match",
    "away_recent_points_per_match",
    "recent_points_diff",
    "home_standing_points",
    "away_standing_points",
    "standing_points_diff",
    "home_standing_rank",
    "away_standing_rank",
    "standing_rank_diff",
    "home_injury_score",
    "away_injury_score",
    "injury_score_diff",
    "match_month",
    "match_day_of_week",
)

FIRO_NATIVE_CLOSING_MARKET_FEATURE_NAMES = (
    "home_odds_change",
    "draw_odds_change",
    "away_odds_change",
    "home_odds_change_pct",
    "draw_odds_change_pct",
    "away_odds_change_pct",
)

FIRO_NATIVE_FEATURE_NAMES = FIRO_NATIVE_BASE_FEATURE_NAMES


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


def build_firo_native_feature_row(
    row: dict[str, Any],
    include_closing_market_features: bool = False,
) -> dict[str, float | None]:
    derived = build_firo_feature_row(row)
    features: dict[str, float | None] = {
        "home_recent_points_per_match": _to_float_or_none(row.get("home_recent_points_per_match")),
        "away_recent_points_per_match": _to_float_or_none(row.get("away_recent_points_per_match")),
        "home_standing_points": _to_float_or_none(row.get("home_standing_points")),
        "away_standing_points": _to_float_or_none(row.get("away_standing_points")),
        "home_standing_rank": _to_float_or_none(row.get("home_standing_rank")),
        "away_standing_rank": _to_float_or_none(row.get("away_standing_rank")),
        "home_injury_score": _to_float_or_none(row.get("home_injury_score")),
        "away_injury_score": _to_float_or_none(row.get("away_injury_score")),
    }
    for feature in FIRO_NATIVE_BASE_FEATURE_NAMES:
        if feature not in features:
            features[feature] = derived.get(feature)

    if include_closing_market_features:
        for feature in FIRO_NATIVE_CLOSING_MARKET_FEATURE_NAMES:
            features[feature] = derived.get(feature)

    return features


def feature_names(
    include_market_features: bool = False,
    feature_set: str = "default",
    include_closing_market_features: bool = False,
) -> list[str]:
    if feature_set == "firo_native":
        names = list(FIRO_NATIVE_FEATURE_NAMES)
        if include_closing_market_features:
            names.extend(FIRO_NATIVE_CLOSING_MARKET_FEATURE_NAMES)
        return names
    if feature_set != "default":
        raise ValueError(f"Unknown feature_set {feature_set!r}")

    names = list(DEFAULT_FEATURE_NAMES)
    if include_market_features:
        names.extend(MARKET_FEATURES)
    return names


def rows_to_matrix(
    rows: list[dict[str, Any]],
    include_market_features: bool = False,
    feature_set: str = "default",
    include_closing_market_features: bool = False,
) -> tuple[list[list[float | None]], list[str]]:
    names = feature_names(
        include_market_features=include_market_features,
        feature_set=feature_set,
        include_closing_market_features=include_closing_market_features,
    )
    matrix = []
    for row in rows:
        if feature_set == "firo_native":
            features = build_firo_native_feature_row(
                row,
                include_closing_market_features=include_closing_market_features,
            )
        else:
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
