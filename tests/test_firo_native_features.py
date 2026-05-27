from __future__ import annotations

import unittest

from world_cup_agent.integrations.firo.features import build_firo_feature_row
from world_cup_agent.training.features import (
    DEFAULT_FEATURE_NAMES,
    FIRO_NATIVE_BASE_FEATURE_NAMES,
    build_firo_native_feature_row,
    feature_names,
    rows_to_matrix,
)


class FiroNativeFeatureTest(unittest.TestCase):
    def test_open_odds_implied_probabilities_are_normalized(self) -> None:
        features = build_firo_feature_row(_row())

        self.assertAlmostEqual(
            features["home_implied_prob_open"]
            + features["draw_implied_prob_open"]
            + features["away_implied_prob_open"],
            1.0,
        )

    def test_overround_and_payout_rate_are_computed_from_open_odds(self) -> None:
        features = build_firo_feature_row(_row())
        expected_overround = (1 / 2.0) + (1 / 3.0) + (1 / 4.0)

        self.assertAlmostEqual(features["odds_overround_open"], expected_overround)
        self.assertAlmostEqual(features["odds_payout_rate_open"], 1 / expected_overround)

    def test_invalid_open_odds_leave_market_derivatives_empty(self) -> None:
        row = {**_row(), "away_odds_open": ""}
        features = build_firo_feature_row(row)

        self.assertIsNone(features["home_implied_prob_open"])
        self.assertIsNone(features["draw_implied_prob_open"])
        self.assertIsNone(features["away_implied_prob_open"])
        self.assertIsNone(features["odds_overround_open"])

    def test_odds_change_and_pct_change_are_computed(self) -> None:
        features = build_firo_feature_row(_row())

        self.assertAlmostEqual(features["home_odds_change"], -0.2)
        self.assertAlmostEqual(features["draw_odds_change"], 0.3)
        self.assertAlmostEqual(features["away_odds_change"], 0.4)
        self.assertAlmostEqual(features["home_odds_change_pct"], -0.1)
        self.assertAlmostEqual(features["draw_odds_change_pct"], 0.1)
        self.assertAlmostEqual(features["away_odds_change_pct"], 0.1)

    def test_rank_diff_direction_and_match_date_features(self) -> None:
        features = build_firo_feature_row(_row())

        self.assertEqual(features["standing_rank_diff"], 7.0)
        self.assertEqual(features["match_month"], 6.0)
        self.assertEqual(features["match_day_of_week"], 0.0)

    def test_result_and_final_status_do_not_enter_firo_native_feature_row(self) -> None:
        features = build_firo_native_feature_row({**_row(), "result": "home_win", "final_status": "2"})

        self.assertNotIn("result", features)
        self.assertNotIn("final_status", features)

    def test_default_feature_set_keeps_original_feature_names(self) -> None:
        self.assertEqual(feature_names(feature_set="default"), list(DEFAULT_FEATURE_NAMES))

    def test_firo_native_feature_set_uses_new_feature_names(self) -> None:
        matrix, names = rows_to_matrix([_row()], feature_set="firo_native")

        self.assertEqual(names, list(FIRO_NATIVE_BASE_FEATURE_NAMES))
        self.assertEqual(len(matrix[0]), len(FIRO_NATIVE_BASE_FEATURE_NAMES))
        self.assertIn("home_implied_prob_open", names)
        self.assertNotIn("home_elo", names)


def _row() -> dict[str, str]:
    return {
        "match_date": "2020-06-01",
        "home_odds_open": "2.0",
        "draw_odds_open": "3.0",
        "away_odds_open": "4.0",
        "home_odds_close": "1.8",
        "draw_odds_close": "3.3",
        "away_odds_close": "4.4",
        "home_recent_points_per_match": "2.1",
        "away_recent_points_per_match": "1.4",
        "home_recent_goals_for": "1.8",
        "away_recent_goals_for": "1.1",
        "home_recent_goals_against": "0.9",
        "away_recent_goals_against": "1.2",
        "home_standing_points": "30",
        "away_standing_points": "20",
        "home_standing_rank": "3",
        "away_standing_rank": "10",
        "home_injury_score": "0.1",
        "away_injury_score": "0.3",
    }


if __name__ == "__main__":
    unittest.main()
