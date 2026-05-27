from __future__ import annotations

import unittest

from world_cup_agent.data_quality.scoring import filter_by_quality, score_matches


class DataQualityScoringTest(unittest.TestCase):
    def test_score_matches_subtracts_severity_penalties(self) -> None:
        scores = score_matches(
            [{"match_id": "A"}, {"match_id": "B"}],
            [
                {"match_id": "A", "severity": "medium"},
                {"match_id": "A", "severity": "high"},
            ],
        )

        self.assertEqual(scores["A"], 65.0)
        self.assertEqual(scores["B"], 100.0)

    def test_filter_by_quality_excludes_low_score_and_critical(self) -> None:
        rows = [{"match_id": "A"}, {"match_id": "B"}, {"match_id": "C"}]
        filtered = filter_by_quality(
            rows,
            {"A": 100, "B": 70, "C": 95},
            min_score=80,
            exclude_critical=True,
            issues=[{"match_id": "C", "severity": "critical"}],
        )

        self.assertEqual([row["match_id"] for row in filtered], ["A"])


if __name__ == "__main__":
    unittest.main()
