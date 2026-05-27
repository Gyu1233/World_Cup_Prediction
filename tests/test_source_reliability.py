from __future__ import annotations

import unittest

from world_cup_agent.data_quality.audit import audit_historical_rows


class SourceReliabilityTest(unittest.TestCase):
    def test_high_reliability_source_scores_higher_than_unknown_source(self) -> None:
        result = audit_historical_rows(
            [
                {"match_id": "S001", "match_date": "2024-01-01", "source": "official"},
                {"match_id": "S002", "match_date": "2024-01-02", "source": "mystery_blog"},
            ],
            {
                "required_fields": "match_id,match_date",
                "source_reliability": {"official": 1.0, "unknown": 0.6},
                "default_source_reliability": 0.6,
                "source_score_weight": 0.15,
            },
        )

        self.assertGreater(result["match_quality_scores"]["S001"], result["match_quality_scores"]["S002"])
        self.assertEqual(result["source_reliability_summary"]["rows_with_source"], 2)
        self.assertEqual(result["source_reliability_summary"]["unknown_source_count"], 1)


if __name__ == "__main__":
    unittest.main()
