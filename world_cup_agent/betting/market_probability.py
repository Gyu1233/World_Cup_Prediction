from __future__ import annotations

from world_cup_agent.data.normalize import OUTCOMES, normalize_decimal_odds


def implied_probability(decimal_odds: float) -> float:
    odds = normalize_decimal_odds(decimal_odds, "decimal_odds")
    return 1.0 / odds


def overround(implied_probabilities: dict[str, float]) -> float:
    return sum(implied_probabilities.values())


def remove_vig_simple(implied_probabilities: dict[str, float]) -> dict[str, float]:
    margin = overround(implied_probabilities)
    if margin <= 0:
        raise ValueError("overround must be positive")
    return {outcome: probability / margin for outcome, probability in implied_probabilities.items()}


def market_probabilities(odds_by_outcome: dict[str, float]) -> dict[str, dict[str, float]]:
    implied = {
        outcome: implied_probability(odds_by_outcome[outcome])
        for outcome in OUTCOMES
    }
    margin = overround(implied)
    no_vig = remove_vig_simple(implied)
    return {
        outcome: {
            "odds": odds_by_outcome[outcome],
            "implied_probability": implied[outcome],
            "overround": margin,
            "market_probability": no_vig[outcome],
        }
        for outcome in OUTCOMES
    }
