from __future__ import annotations


def raw_edge(model_probability: float, market_probability: float) -> float:
    return model_probability - market_probability


def adjusted_edge(model_probability: float, market_probability: float, confidence_factor: float) -> float:
    return raw_edge(model_probability, market_probability) * confidence_factor
