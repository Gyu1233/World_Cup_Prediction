from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from world_cup_agent.app.config import load_config
from world_cup_agent.backtest.engine import run_backtest
from world_cup_agent.backtest.report import write_backtest_outputs


class BacktestEngineTest(unittest.TestCase):
    def test_example_backtest_runs_and_writes_outputs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            config = load_config("examples/config.yaml")
            config["outputs"]["dir"] = tmp_dir

            result = run_backtest(config)
            paths = write_backtest_outputs(result, config["outputs"]["dir"])

            self.assertGreaterEqual(result["summary"]["number_of_bets"], 1)
            self.assertIn("brier_score", result["summary"])
            self.assertIn("log_loss", result["summary"])
            self.assertTrue(Path(paths["bets_csv"]).exists())
            self.assertTrue(Path(paths["decisions_csv"]).exists())
            self.assertTrue(Path(paths["summary_json"]).exists())


if __name__ == "__main__":
    unittest.main()
