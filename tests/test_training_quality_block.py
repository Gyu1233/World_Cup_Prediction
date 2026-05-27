from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from world_cup_agent.app.config import load_config
from world_cup_agent.training.train import train_from_config


class TrainingQualityBlockTest(unittest.TestCase):
    def test_leakage_critical_blocks_training_by_default(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            config = load_config("examples/training_config.yaml")
            config["outputs"]["model_path"] = str(Path(tmp_dir) / "model.joblib")
            config["outputs"]["reports_dir"] = str(Path(tmp_dir) / "reports")
            config["data_quality"]["feature_fields"] = "home_goals"
            config["data_quality"]["block_on_critical"] = True
            config["data_quality"]["allow_leakage_override"] = False

            with self.assertRaisesRegex(RuntimeError, "blocked training"):
                train_from_config(config)

    def test_leakage_override_allows_training(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            config = load_config("examples/training_config.yaml")
            config["outputs"]["model_path"] = str(Path(tmp_dir) / "model.joblib")
            config["outputs"]["reports_dir"] = str(Path(tmp_dir) / "reports")
            config["data_quality"]["feature_fields"] = "home_goals"
            config["data_quality"]["block_on_critical"] = True
            config["data_quality"]["allow_leakage_override"] = True
            config["data_quality"]["compare_full_vs_high_quality"] = False

            report = train_from_config(config)

            self.assertIn("data_quality", report)
            self.assertEqual(report["data_quality"]["leakage_critical_issue_count"], 1)
            self.assertTrue(report["data_quality"]["can_train_overall"])


if __name__ == "__main__":
    unittest.main()
