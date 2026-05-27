from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

from world_cup_agent.app.config import load_config


SKLEARN_AVAILABLE = importlib.util.find_spec("sklearn") is not None


@unittest.skipUnless(SKLEARN_AVAILABLE, "scikit-learn is not installed")
class ModelTrainingTest(unittest.TestCase):
    def test_training_produces_model_and_valid_probabilities(self) -> None:
        from world_cup_agent.models.model_registry import load_model
        from world_cup_agent.training.train import train_from_config

        with tempfile.TemporaryDirectory() as tmp_dir:
            config = load_config("examples/training_config.yaml")
            config["outputs"]["model_path"] = str(Path(tmp_dir) / "model.joblib")
            config["outputs"]["reports_dir"] = str(Path(tmp_dir) / "reports")

            report = train_from_config(config)
            model = load_model(report["paths"]["model"])
            probabilities = model.predict_proba(
                {
                    "neutral_site": "0",
                    "home_elo": "2000",
                    "away_elo": "1800",
                    "home_fifa_rank": "3",
                    "away_fifa_rank": "25",
                    "home_team_value": "800",
                    "away_team_value": "250",
                    "home_recent_points_per_match": "2.1",
                    "away_recent_points_per_match": "1.3",
                    "home_recent_goals_for": "2.0",
                    "away_recent_goals_for": "1.0",
                    "home_recent_goals_against": "0.8",
                    "away_recent_goals_against": "1.3",
                    "home_recent_xg": "1.9",
                    "away_recent_xg": "1.0",
                    "home_recent_xga": "0.8",
                    "away_recent_xga": "1.3",
                    "home_rest_days": "6",
                    "away_rest_days": "5",
                    "home_injury_score": "0.1",
                    "away_injury_score": "0.3",
                    "home_lineup_strength": "0.9",
                    "away_lineup_strength": "0.7",
                }
            )

            self.assertEqual(set(probabilities), {"home_win", "draw", "away_win"})
            self.assertAlmostEqual(sum(probabilities.values()), 1.0)
            self.assertEqual(report["calibrator_fitted_match_ids"], ["H011", "H012", "H013", "H014", "H015", "H016"])


if __name__ == "__main__":
    unittest.main()
