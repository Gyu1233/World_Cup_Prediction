from __future__ import annotations

import unittest

from world_cup_agent.data_quality.audit import audit_historical_rows


class DataQualityAuditTest(unittest.TestCase):
    def test_completeness_and_range_issues(self) -> None:
        rows = [
            {
                "match_id": "A",
                "match_date": "2020-01-01",
                "competition": "Friendly",
                "season": "2020",
                "home_team": "Home",
                "away_team": "Away",
                "neutral_site": "0",
                "home_goals": "2",
                "away_goals": "1",
                "home_elo": "",
                "away_elo": "1800",
                "home_fifa_rank": "300",
                "away_fifa_rank": "20",
            }
        ]

        result = audit_historical_rows(rows)

        self.assertEqual(result["field_missing_stats"]["home_elo"]["missing_count"], 1)
        self.assertTrue(any(issue["check"] == "completeness" for issue in result["issues"]))
        self.assertTrue(any(issue["check"] == "numeric" for issue in result["issues"]))
        self.assertLess(result["match_quality_scores"]["A"], 100)

    def test_duplicate_match_id_is_critical(self) -> None:
        rows = [
            {"match_id": "DUP", "match_date": "2020-01-01", "home_team": "A", "away_team": "B"},
            {"match_id": "DUP", "match_date": "2020-01-02", "home_team": "C", "away_team": "D"},
        ]

        result = audit_historical_rows(rows, {"required_fields": "match_id,match_date,home_team,away_team"})

        self.assertTrue(
            any(issue["check"] == "duplicate_match_id" and issue["severity"] == "critical" for issue in result["issues"])
        )


if __name__ == "__main__":
    unittest.main()
