from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from world_cup_agent.data.normalize import OUTCOMES
from world_cup_agent.training.features import build_feature_row, build_firo_native_feature_row


@dataclass
class TrainedProbabilityModel:
    pipeline: Any
    feature_names: list[str]
    include_market_features: bool = False
    feature_set: str = "default"
    include_closing_market_features: bool = False
    calibrator: Any = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def predict_proba(self, match_features: dict[str, Any]) -> dict[str, float]:
        if self.feature_set == "firo_native":
            feature_row = build_firo_native_feature_row(
                match_features,
                include_closing_market_features=self.include_closing_market_features,
            )
        else:
            feature_row = build_feature_row(
                match_features,
                include_market_features=self.include_market_features,
            )
        vector = [[feature_row.get(feature_name) for feature_name in self.feature_names]]
        raw_values = self.pipeline.predict_proba(vector)[0]
        classes = list(self.pipeline.named_steps["classifier"].classes_)
        raw_probabilities = {
            outcome: 0.0
            for outcome in OUTCOMES
        }
        for class_name, probability in zip(classes, raw_values):
            raw_probabilities[str(class_name)] = float(probability)

        if self.calibrator is None:
            return _normalize(raw_probabilities)
        return self.calibrator.transform_one(raw_probabilities)


def _normalize(probabilities: dict[str, float]) -> dict[str, float]:
    total = sum(probabilities.values())
    if total <= 0:
        return {outcome: 1.0 / len(OUTCOMES) for outcome in OUTCOMES}
    return {outcome: probabilities[outcome] / total for outcome in OUTCOMES}
