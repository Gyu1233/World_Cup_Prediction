from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from world_cup_agent.data.normalize import OUTCOMES


@dataclass
class ProbabilityCalibrator:
    method: str = "sigmoid"
    classes: tuple[str, ...] = OUTCOMES
    fitted_match_ids: list[str] = field(default_factory=list)
    calibrators: dict[str, Any] = field(default_factory=dict)

    def fit(
        self,
        raw_probabilities: list[dict[str, float]],
        y_true: list[str],
        match_ids: list[str] | None = None,
    ) -> "ProbabilityCalibrator":
        self.fitted_match_ids = list(match_ids or [])
        if self.method == "none":
            return self

        _require_sklearn()
        if self.method == "sigmoid":
            self._fit_sigmoid(raw_probabilities, y_true)
        elif self.method == "isotonic":
            self._fit_isotonic(raw_probabilities, y_true)
        else:
            raise ValueError(f"Unsupported calibration method: {self.method}")
        return self

    def transform(self, raw_probabilities: list[dict[str, float]]) -> list[dict[str, float]]:
        return [self.transform_one(row) for row in raw_probabilities]

    def transform_one(self, raw_probability: dict[str, float]) -> dict[str, float]:
        if self.method == "none" or not self.calibrators:
            return _normalize(raw_probability)

        calibrated = {}
        for outcome in self.classes:
            model = self.calibrators[outcome]
            x_value = [[_clip_probability(raw_probability[outcome])]]
            if self.method == "sigmoid":
                calibrated[outcome] = float(model.predict_proba(x_value)[0][1])
            else:
                calibrated[outcome] = float(model.predict([x_value[0][0]])[0])
        return _normalize(calibrated)

    def _fit_sigmoid(self, raw_probabilities: list[dict[str, float]], y_true: list[str]) -> None:
        from sklearn.linear_model import LogisticRegression

        self.calibrators = {}
        for outcome in self.classes:
            x_values = [[_clip_probability(row[outcome])] for row in raw_probabilities]
            y_values = [1 if label == outcome else 0 for label in y_true]
            if len(set(y_values)) < 2:
                self.calibrators[outcome] = _ConstantBinaryProbability(sum(y_values) / len(y_values))
            else:
                model = LogisticRegression(solver="lbfgs")
                model.fit(x_values, y_values)
                self.calibrators[outcome] = model

    def _fit_isotonic(self, raw_probabilities: list[dict[str, float]], y_true: list[str]) -> None:
        from sklearn.isotonic import IsotonicRegression

        self.calibrators = {}
        for outcome in self.classes:
            x_values = [_clip_probability(row[outcome]) for row in raw_probabilities]
            y_values = [1 if label == outcome else 0 for label in y_true]
            if len(set(y_values)) < 2:
                self.calibrators[outcome] = _ConstantRegression(sum(y_values) / len(y_values))
            else:
                model = IsotonicRegression(out_of_bounds="clip")
                model.fit(x_values, y_values)
                self.calibrators[outcome] = model


class _ConstantBinaryProbability:
    def __init__(self, probability: float):
        self.probability = probability

    def predict_proba(self, rows: list[list[float]]) -> list[list[float]]:
        return [[1.0 - self.probability, self.probability] for _ in rows]


class _ConstantRegression:
    def __init__(self, value: float):
        self.value = value

    def predict(self, rows: list[float]) -> list[float]:
        return [self.value for _ in rows]


def _normalize(probabilities: dict[str, float]) -> dict[str, float]:
    clipped = {outcome: max(0.0, float(probabilities.get(outcome, 0.0))) for outcome in OUTCOMES}
    total = sum(clipped.values())
    if total <= 0:
        return {outcome: 1.0 / len(OUTCOMES) for outcome in OUTCOMES}
    return {outcome: clipped[outcome] / total for outcome in OUTCOMES}


def _clip_probability(probability: float) -> float:
    return min(max(float(probability), 1e-6), 1.0 - 1e-6)


def _require_sklearn() -> None:
    try:
        import sklearn  # noqa: F401
    except ImportError as exc:
        raise RuntimeError(
            "Version 2 training requires scikit-learn. Install dependencies with "
            "`python -m pip install -r requirements.txt`."
        ) from exc
