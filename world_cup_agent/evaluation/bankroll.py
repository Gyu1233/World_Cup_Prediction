from __future__ import annotations


def settle_bet(stake: float, decimal_odds: float, won: bool) -> float:
    if stake < 0:
        raise ValueError("stake must be non-negative")
    return stake * (decimal_odds - 1.0) if won else -stake


def max_drawdown(equity_curve: list[float]) -> float:
    if not equity_curve:
        return 0.0

    peak = equity_curve[0]
    worst = 0.0
    for equity in equity_curve:
        peak = max(peak, equity)
        if peak > 0:
            worst = max(worst, (peak - equity) / peak)
    return worst
