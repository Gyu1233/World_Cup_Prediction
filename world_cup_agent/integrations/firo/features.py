from __future__ import annotations

from datetime import date
from typing import Any


FIRO_DERIVED_FEATURE_FIELDS = [
    "home_implied_prob_open",
    "draw_implied_prob_open",
    "away_implied_prob_open",
    "odds_overround_open",
    "odds_payout_rate_open",
    "home_odds_change",
    "draw_odds_change",
    "away_odds_change",
    "home_odds_change_pct",
    "draw_odds_change_pct",
    "away_odds_change_pct",
    "recent_points_diff",
    "recent_goals_for_diff",
    "recent_goals_against_diff",
    "standing_points_diff",
    "standing_rank_diff",
    "injury_score_diff",
    "match_month",
    "match_day_of_week",
]


def build_firo_feature_row(row: dict[str, Any]) -> dict[str, float | None]:
    features: dict[str, float | None] = {
        "home_implied_prob_open": None,
        "draw_implied_prob_open": None,
        "away_implied_prob_open": None,
        "odds_overround_open": None,
        "odds_payout_rate_open": None,
        "home_odds_change": _odds_change(row, "home_odds_open", "home_odds_close"),
        "draw_odds_change": _odds_change(row, "draw_odds_open", "draw_odds_close"),
        "away_odds_change": _odds_change(row, "away_odds_open", "away_odds_close"),
        "home_odds_change_pct": _odds_change_pct(row, "home_odds_open", "home_odds_close"),
        "draw_odds_change_pct": _odds_change_pct(row, "draw_odds_open", "draw_odds_close"),
        "away_odds_change_pct": _odds_change_pct(row, "away_odds_open", "away_odds_close"),
        "recent_points_diff": _diff(row, "home_recent_points_per_match", "away_recent_points_per_match"),
        "recent_goals_for_diff": _diff(row, "home_recent_goals_for", "away_recent_goals_for"),
        "recent_goals_against_diff": _diff(row, "home_recent_goals_against", "away_recent_goals_against"),
        "standing_points_diff": _diff(row, "home_standing_points", "away_standing_points"),
        "standing_rank_diff": _diff(row, "away_standing_rank", "home_standing_rank"),
        "injury_score_diff": _diff(row, "home_injury_score", "away_injury_score"),
        "match_month": None,
        "match_day_of_week": None,
    }

    open_market = _normalized_implied_probabilities(
        row.get("home_odds_open"),
        row.get("draw_odds_open"),
        row.get("away_odds_open"),
    )
    if open_market is not None:
        features.update(open_market)

    parsed_date = _parse_date(row.get("match_date"))
    if parsed_date is not None:
        features["match_month"] = float(parsed_date.month)
        features["match_day_of_week"] = float(parsed_date.weekday())

    return features


def format_feature_value(value: float | None) -> str:
    if value is None:
        return ""
    if float(value).is_integer():
        return str(int(value))
    return f"{value:.10f}".rstrip("0").rstrip(".")


def _normalized_implied_probabilities(
    home_odds: Any,
    draw_odds: Any,
    away_odds: Any,
) -> dict[str, float] | None:
    odds = [_valid_decimal_odds(home_odds), _valid_decimal_odds(draw_odds), _valid_decimal_odds(away_odds)]
    if any(value is None for value in odds):
        return None

    raw_home = 1.0 / float(odds[0])
    raw_draw = 1.0 / float(odds[1])
    raw_away = 1.0 / float(odds[2])
    overround = raw_home + raw_draw + raw_away
    if overround <= 0:
        return None

    return {
        "home_implied_prob_open": raw_home / overround,
        "draw_implied_prob_open": raw_draw / overround,
        "away_implied_prob_open": raw_away / overround,
        "odds_overround_open": overround,
        "odds_payout_rate_open": 1.0 / overround,
    }


def _odds_change(row: dict[str, Any], open_field: str, close_field: str) -> float | None:
    open_odds = _valid_decimal_odds(row.get(open_field))
    close_odds = _valid_decimal_odds(row.get(close_field))
    if open_odds is None or close_odds is None:
        return None
    return close_odds - open_odds


def _odds_change_pct(row: dict[str, Any], open_field: str, close_field: str) -> float | None:
    open_odds = _valid_decimal_odds(row.get(open_field))
    change = _odds_change(row, open_field, close_field)
    if open_odds is None or change is None:
        return None
    return change / open_odds


def _diff(row: dict[str, Any], left: str, right: str) -> float | None:
    left_value = _to_float_or_none(row.get(left))
    right_value = _to_float_or_none(row.get(right))
    if left_value is None or right_value is None:
        return None
    return left_value - right_value


def _valid_decimal_odds(value: Any) -> float | None:
    odds = _to_float_or_none(value)
    if odds is None or odds <= 1:
        return None
    return odds


def _to_float_or_none(value: Any) -> float | None:
    if value in (None, ""):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _parse_date(value: Any) -> date | None:
    if value in (None, ""):
        return None
    try:
        return date.fromisoformat(str(value)[:10])
    except ValueError:
        return None
