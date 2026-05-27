from __future__ import annotations

import unittest

from world_cup_agent.training.calibration import ProbabilityCalibrator


class CalibrationTest(unittest.TestCase):
    def test_calibration_records_only_validation_ids(self) -> None:
        calibrator = ProbabilityCalibrator(method="none")
        calibrator.fit(
            raw_probabilities=[
                {"home_win": 0.5, "draw": 0.3, "away_win": 0.2},
                {"home_win": 0.2, "draw": 0.3, "away_win": 0.5},
            ],
            y_true=["home_win", "away_win"],
            match_ids=["V001", "V002"],
        )

        self.assertEqual(calibrator.fitted_match_ids, ["V001", "V002"])
        self.assertNotIn("T001", calibrator.fitted_match_ids)

    def test_calibrated_probabilities_sum_to_one(self) -> None:
        calibrator = ProbabilityCalibrator(method="none")
        probabilities = calibrator.transform_one({"home_win": 2.0, "draw": 1.0, "away_win": 1.0})

        self.assertAlmostEqual(sum(probabilities.values()), 1.0)


if __name__ == "__main__":
    unittest.main()
