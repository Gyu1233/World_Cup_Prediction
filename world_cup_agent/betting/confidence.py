from __future__ import annotations


def validate_confidence_factor(confidence_factor: float) -> float:
    confidence = float(confidence_factor)
    if confidence < 0 or confidence > 1:
        raise ValueError(f"confidence_factor must be between 0 and 1, got {confidence}")
    return confidence
