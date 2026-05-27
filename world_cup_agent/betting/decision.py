from __future__ import annotations

from typing import Any

from world_cup_agent.betting.edge import adjusted_edge, raw_edge
from world_cup_agent.betting.kelly import kelly_stake


def should_bet(
    model_probability: float,
    market_probability: float,
    decimal_odds: float,
    confidence_factor: float,
    adjusted_edge_value: float,
    rules: dict[str, Any],
) -> bool:
    return (
        adjusted_edge_value > float(rules["min_edge"])
        and model_probability > market_probability
        and decimal_odds > float(rules["min_odds"])
        and confidence_factor > float(rules["min_confidence"])
    )


def evaluate_outcome(
    bankroll: float,
    outcome: str,
    model_probability: float,
    market_probability: float,
    decimal_odds: float,
    confidence_factor: float,
    rules: dict[str, Any],
) -> dict[str, Any]:
    raw = raw_edge(model_probability, market_probability)
    adjusted = adjusted_edge(model_probability, market_probability, confidence_factor)
    stake_info = kelly_stake(
        bankroll=bankroll,
        decimal_odds=decimal_odds,
        model_probability=model_probability,
        kelly_multiplier=float(rules["kelly_fraction"]),
        max_stake_pct_per_bet=float(rules["max_stake_pct_per_bet"]),
        confidence_factor=confidence_factor,
    )
    eligible = should_bet(
        model_probability=model_probability,
        market_probability=market_probability,
        decimal_odds=decimal_odds,
        confidence_factor=confidence_factor,
        adjusted_edge_value=adjusted,
        rules=rules,
    ) and stake_info["stake"] > 0

    return {
        "outcome": outcome,
        "model_probability": model_probability,
        "market_probability": market_probability,
        "odds": decimal_odds,
        "confidence_factor": confidence_factor,
        "raw_edge": raw,
        "adjusted_edge": adjusted,
        "eligible": eligible,
        **stake_info,
    }
