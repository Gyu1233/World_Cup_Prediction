from __future__ import annotations


def kelly_fraction(decimal_odds: float, model_probability: float) -> float:
    b = decimal_odds - 1.0
    p = model_probability
    q = 1.0 - p
    if b <= 0:
        raise ValueError(f"decimal_odds must be greater than 1, got {decimal_odds}")
    return (b * p - q) / b


def fractional_kelly_fraction(
    decimal_odds: float,
    model_probability: float,
    kelly_multiplier: float,
    confidence_factor: float = 1.0,
) -> float:
    full_kelly = kelly_fraction(decimal_odds, model_probability)
    if full_kelly <= 0:
        return 0.0
    return kelly_multiplier * confidence_factor * full_kelly


def kelly_stake(
    bankroll: float,
    decimal_odds: float,
    model_probability: float,
    kelly_multiplier: float,
    max_stake_pct_per_bet: float,
    confidence_factor: float = 1.0,
) -> dict[str, float]:
    fraction = fractional_kelly_fraction(
        decimal_odds=decimal_odds,
        model_probability=model_probability,
        kelly_multiplier=kelly_multiplier,
        confidence_factor=confidence_factor,
    )
    uncapped_stake = bankroll * fraction
    max_stake = bankroll * max_stake_pct_per_bet
    stake = min(uncapped_stake, max_stake)
    return {
        "kelly_fraction": kelly_fraction(decimal_odds, model_probability),
        "fractional_kelly": fraction,
        "uncapped_stake": uncapped_stake,
        "stake": max(0.0, stake),
        "max_stake": max_stake,
    }
