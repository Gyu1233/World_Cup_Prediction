from __future__ import annotations

import unittest

from world_cup_agent.training.dataset import add_result_label, missing_value_stats, time_split


class TrainingDatasetTest(unittest.TestCase):
    def test_result_label_generation(self) -> None:
        self.assertEqual(add_result_label({"home_goals": "2", "away_goals": "1"})["result_label"], "home_win")
        self.assertEqual(add_result_label({"home_goals": "1", "away_goals": "1"})["result_label"], "draw")
        self.assertEqual(add_result_label({"home_goals": "0", "away_goals": "2"})["result_label"], "away_win")

    def test_time_split_has_no_leakage(self) -> None:
        rows = [
            {"match_id": "A", "match_date": "2021-12-31"},
            {"match_id": "B", "match_date": "2022-01-01"},
            {"match_id": "C", "match_date": "2024-01-01"},
        ]

        splits = time_split(
            rows,
            train_until="2021-12-31",
            validation_until="2023-12-31",
            test_after="2024-01-01",
        )

        self.assertEqual([row["match_id"] for row in splits["train"]], ["A"])
        self.assertEqual([row["match_id"] for row in splits["validation"]], ["B"])
        self.assertEqual([row["match_id"] for row in splits["test"]], ["C"])

    def test_missing_value_stats_reports_missing_features(self) -> None:
        stats = missing_value_stats(
            [
                {
                    "neutral_site": "0",
                    "home_elo": "",
                    "away_elo": "1800",
                    "home_fifa_rank": "10",
                    "away_fifa_rank": "20",
                }
            ]
        )

        self.assertIn("elo_diff", stats)
        self.assertEqual(stats["elo_diff"]["missing_count"], 1)


if __name__ == "__main__":
    unittest.main()
