from __future__ import annotations

import unittest

from world_cup_agent.data_quality.audit import audit_historical_rows


class LeakageCheckTest(unittest.TestCase):
    def test_post_match_field_configured_as_feature_is_critical(self) -> None:
        result = audit_historical_rows(
            [{"match_id": "A", "match_date": "2020-01-01", "home_team": "A", "away_team": "B"}],
            {
                "required_fields": "match_id,match_date,home_team,away_team",
                "feature_fields": "home_elo,home_goals",
            },
        )

        leakage_issues = [issue for issue in result["issues"] if issue["check"] == "leakage"]
        self.assertEqual(len(leakage_issues), 1)
        self.assertEqual(leakage_issues[0]["severity"], "critical")
        self.assertEqual(leakage_issues[0]["field"], "home_goals")


if __name__ == "__main__":
    unittest.main()
