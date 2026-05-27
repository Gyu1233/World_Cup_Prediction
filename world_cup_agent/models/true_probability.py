from __future__ import annotations

from world_cup_agent.data.normalize import OUTCOMES, validate_probability_row


def get_match_probabilities(row: dict[str, str]) -> dict[str, float]:
    """Return validated 1X2 model probabilities without confidence adjustments."""

    probabilities = validate_probability_row(row)
    return {outcome: probabilities[outcome] for outcome in OUTCOMES}
