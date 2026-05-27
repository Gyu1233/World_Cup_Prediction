from __future__ import annotations

from datetime import datetime
from typing import Any


OUTCOMES = ("home_win", "draw", "away_win")


def as_float(value: Any, field_name: str) -> float:
    try:
        return float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field_name} must be numeric, got {value!r}") from exc


def normalize_probability(value: Any, field_name: str) -> float:
    probability = as_float(value, field_name)
    if probability < 0 or probability > 1:
        raise ValueError(f"{field_name} must be between 0 and 1, got {probability}")
    return probability


def normalize_decimal_odds(value: Any, field_name: str) -> float:
    odds = as_float(value, field_name)
    if odds <= 1:
        raise ValueError(f"{field_name} must be decimal odds greater than 1, got {odds}")
    return odds


def parse_kickoff(value: Any) -> datetime:
    if value in (None, ""):
        return datetime.min
    text = str(value).replace("Z", "+00:00")
    return datetime.fromisoformat(text)


def validate_probability_row(row: dict[str, Any]) -> dict[str, float]:
    probabilities = {
        outcome: normalize_probability(row[outcome], outcome)
        for outcome in OUTCOMES
    }
    total = sum(probabilities.values())
    if abs(total - 1.0) > 0.001:
        raise ValueError(f"1X2 probabilities must sum to 1, got {total:.6f}")
    return probabilities


def outcome_confidence(row: dict[str, Any], outcome: str) -> float:
    outcome_key = f"{outcome}_confidence"
    if outcome_key in row and row[outcome_key] != "":
        return normalize_probability(row[outcome_key], outcome_key)
    return normalize_probability(row.get("confidence_factor", 1.0), "confidence_factor")
