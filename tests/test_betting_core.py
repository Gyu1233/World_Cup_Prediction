from __future__ import annotations

import math
import unittest

from world_cup_agent.betting.decision import should_bet
from world_cup_agent.betting.edge import adjusted_edge, raw_edge
from world_cup_agent.betting.kelly import kelly_stake
from world_cup_agent.betting.market_probability import implied_probability, remove_vig_simple
from world_cup_agent.evaluation.bankroll import settle_bet
from world_cup_agent.evaluation.scoring import brier_score_one_match, log_loss_one_match


class BettingCoreTest(unittest.TestCase):
    def test_decimal_odds_to_implied_probability(self) -> None:
        self.assertEqual(implied_probability(2.5), 0.4)

    def test_remove_vig_simple_normalizes_probabilities(self) -> None:
        no_vig = remove_vig_simple({"home_win": 0.5, "draw": 0.3, "away_win": 0.25})

        self.assertTrue(math.isclose(sum(no_vig.values()), 1.0))
        self.assertTrue(math.isclose(no_vig["home_win"], 0.5 / 1.05))

    def test_edge_calculation(self) -> None:
        self.assertTrue(math.isclose(raw_edge(0.55, 0.50), 0.05))
        self.assertTrue(math.isclose(adjusted_edge(0.55, 0.50, 0.8), 0.04))

    def test_fractional_kelly_stake_with_cap_and_confidence(self) -> None:
        stake = kelly_stake(
            bankroll=1000,
            decimal_odds=2.2,
            model_probability=0.55,
            kelly_multiplier=0.25,
            max_stake_pct_per_bet=0.03,
            confidence_factor=0.8,
        )

        self.assertLessEqual(stake["stake"], 30)
        self.assertGreater(stake["stake"], 0)
        self.assertTrue(math.isclose(stake["fractional_kelly"], stake["kelly_fraction"] * 0.25 * 0.8))

    def test_negative_kelly_stake_is_zero(self) -> None:
        stake = kelly_stake(
            bankroll=1000,
            decimal_odds=1.5,
            model_probability=0.2,
            kelly_multiplier=0.25,
            max_stake_pct_per_bet=0.03,
        )

        self.assertEqual(stake["stake"], 0)
        self.assertEqual(stake["fractional_kelly"], 0)

    def test_bet_decision_rules(self) -> None:
        rules = {
            "min_edge": 0.02,
            "min_odds": 1.5,
            "min_confidence": 0.5,
        }

        self.assertTrue(
            should_bet(
                model_probability=0.55,
                market_probability=0.50,
                decimal_odds=2.0,
                confidence_factor=0.7,
                adjusted_edge_value=0.035,
                rules=rules,
            )
        )
        self.assertFalse(
            should_bet(
                model_probability=0.55,
                market_probability=0.50,
                decimal_odds=2.0,
                confidence_factor=0.7,
                adjusted_edge_value=0.01,
                rules=rules,
            )
        )

    def test_bankroll_settlement(self) -> None:
        self.assertEqual(settle_bet(stake=100, decimal_odds=2.5, won=True), 150)
        self.assertEqual(settle_bet(stake=100, decimal_odds=2.5, won=False), -100)

    def test_brier_score_and_log_loss(self) -> None:
        probabilities = {"home_win": 0.6, "draw": 0.25, "away_win": 0.15}

        self.assertTrue(
            math.isclose(
                brier_score_one_match(probabilities, "home_win"),
                (0.6 - 1) ** 2 + 0.25**2 + 0.15**2,
            )
        )
        self.assertTrue(math.isclose(log_loss_one_match(probabilities, "home_win"), -math.log(0.6)))


if __name__ == "__main__":
    unittest.main()
