from __future__ import annotations

import math
import unittest

from world_cup_agent.training.features import build_feature_row


class FeatureEngineeringTest(unittest.TestCase):
    def test_difference_features(self) -> None:
        features = build_feature_row(
            {
                "neutral_site": "1",
                "home_elo": "2000",
                "away_elo": "1800",
                "home_fifa_rank": "3",
                "away_fifa_rank": "20",
                "home_team_value": "900",
                "away_team_value": "300",
                "home_recent_points_per_match": "2.2",
                "away_recent_points_per_match": "1.4",
                "home_recent_xg": "1.8",
                "away_recent_xg": "1.1",
                "home_recent_xga": "0.8",
                "away_recent_xga": "1.3",
                "home_rest_days": "6",
                "away_rest_days": "4",
                "home_injury_score": "0.1",
                "away_injury_score": "0.3",
                "home_lineup_strength": "0.9",
                "away_lineup_strength": "0.7",
            }
        )

        self.assertEqual(features["neutral_site"], 1.0)
        self.assertEqual(features["elo_diff"], 200.0)
        self.assertEqual(features["fifa_rank_diff"], 17.0)
        self.assertTrue(math.isclose(features["team_value_log_diff"], math.log1p(900) - math.log1p(300)))
        self.assertAlmostEqual(features["recent_points_diff"], 0.8)
        self.assertEqual(features["rest_days_diff"], 2.0)
        self.assertTrue(math.isclose(features["injury_score_diff"], -0.2))


if __name__ == "__main__":
    unittest.main()
