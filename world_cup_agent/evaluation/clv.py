from __future__ import annotations


def closing_line_value(bet_odds: float, closing_odds: float | None) -> float | None:
    if closing_odds is None:
        return None
    if closing_odds <= 1:
        raise ValueError(f"closing_odds must be greater than 1, got {closing_odds}")
    return bet_odds / closing_odds - 1.0
