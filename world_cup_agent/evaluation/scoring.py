from __future__ import annotations

import math

from world_cup_agent.data.normalize import OUTCOMES


def brier_score_one_match(probabilities: dict[str, float], actual_outcome: str) -> float:
    return sum(
        (probabilities[outcome] - (1.0 if outcome == actual_outcome else 0.0)) ** 2
        for outcome in OUTCOMES
    )


def brier_score(rows: list[tuple[dict[str, float], str]]) -> float:
    if not rows:
        return 0.0
    return sum(brier_score_one_match(probabilities, actual) for probabilities, actual in rows) / len(rows)


def log_loss_one_match(probabilities: dict[str, float], actual_outcome: str, eps: float = 1e-15) -> float:
    probability = min(max(probabilities[actual_outcome], eps), 1.0 - eps)
    return -math.log(probability)


def log_loss(rows: list[tuple[dict[str, float], str]]) -> float:
    if not rows:
        return 0.0
    return sum(log_loss_one_match(probabilities, actual) for probabilities, actual in rows) / len(rows)
