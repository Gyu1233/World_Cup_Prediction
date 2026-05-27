from __future__ import annotations

import math
from collections import Counter
from typing import Any

from world_cup_agent.data.normalize import OUTCOMES


def evaluate_probabilities(y_true: list[str], probabilities: list[dict[str, float]]) -> dict[str, Any]:
    if not y_true:
        return {
            "accuracy": 0.0,
            "log_loss": 0.0,
            "brier_score": 0.0,
            "class_distribution": {outcome: 0 for outcome in OUTCOMES},
            "calibration_summary": [],
        }

    correct = 0
    total_log_loss = 0.0
    total_brier = 0.0
    for actual, probability_row in zip(y_true, probabilities):
        predicted = max(OUTCOMES, key=lambda outcome: probability_row[outcome])
        if predicted == actual:
            correct += 1
        actual_probability = min(max(probability_row[actual], 1e-15), 1.0 - 1e-15)
        total_log_loss += -math.log(actual_probability)
        total_brier += sum(
            (probability_row[outcome] - (1.0 if outcome == actual else 0.0)) ** 2
            for outcome in OUTCOMES
        )

    counts = Counter(y_true)
    return {
        "accuracy": correct / len(y_true),
        "log_loss": total_log_loss / len(y_true),
        "brier_score": total_brier / len(y_true),
        "class_distribution": {outcome: counts.get(outcome, 0) for outcome in OUTCOMES},
        "calibration_summary": calibration_summary(y_true, probabilities),
    }


def calibration_summary(
    y_true: list[str],
    probabilities: list[dict[str, float]],
    bins: int = 5,
) -> list[dict[str, float]]:
    if not y_true:
        return []

    bucket_rows: list[list[tuple[float, bool]]] = [[] for _ in range(bins)]
    for actual, probability_row in zip(y_true, probabilities):
        predicted = max(OUTCOMES, key=lambda outcome: probability_row[outcome])
        confidence = probability_row[predicted]
        bucket_index = min(bins - 1, int(confidence * bins))
        bucket_rows[bucket_index].append((confidence, predicted == actual))

    summary = []
    for index, bucket in enumerate(bucket_rows):
        if not bucket:
            continue
        summary.append(
            {
                "bin_start": index / bins,
                "bin_end": (index + 1) / bins,
                "count": len(bucket),
                "average_confidence": sum(item[0] for item in bucket) / len(bucket),
                "accuracy": sum(1 for item in bucket if item[1]) / len(bucket),
            }
        )
    return summary
