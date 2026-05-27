from __future__ import annotations

import unittest

from world_cup_agent.data_quality.audit import audit_historical_rows


class TimestampCheckTest(unittest.TestCase):
    def test_future_timestamp_creates_high_issue(self) -> None:
        result = audit_historical_rows(
            [
                {
                    "match_id": "T001",
                    "match_date": "2024-01-01",
                    "kickoff_time": "2024-01-01T20:00:00",
                    "home_elo": "1900",
                    "home_elo_timestamp": "2024-01-01T21:00:00",
                }
            ],
            {"required_fields": "match_id,match_date", "timestamp_fields": {"home_elo": "home_elo_timestamp"}},
        )

        issues = [issue for issue in result["issues"] if issue["check"] == "timestamp"]
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0]["severity"], "high")
        self.assertEqual(result["timestamp_check_summary"]["future_timestamp_count"], 1)

    def test_required_missing_timestamp_creates_warning(self) -> None:
        result = audit_historical_rows(
            [{"match_id": "T002", "match_date": "2024-01-01", "home_elo": "1900"}],
            {
                "required_fields": "match_id,match_date",
                "require_timestamps": True,
                "timestamp_fields": {"home_elo": "home_elo_timestamp"},
            },
        )

        issues = [issue for issue in result["issues"] if issue["check"] == "timestamp"]
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0]["severity"], "warning")
        self.assertEqual(result["timestamp_check_summary"]["missing_required_timestamp_count"], 1)


if __name__ == "__main__":
    unittest.main()
