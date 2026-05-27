from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from world_cup_agent.api_discovery.field_classifier import classify_field
from world_cup_agent.api_discovery.profiler import profile_file


class ApiProfilerTest(unittest.TestCase):
    def test_json_profiler_scans_nested_dict_and_list(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            input_path = Path(tmp_dir) / "sample.json"
            output_prefix = Path(tmp_dir) / "profile"
            input_path.write_text(
                json.dumps(
                    {
                        "matches": [
                            {
                                "match_id": "M1",
                                "home_team": {"name": "Argentina"},
                                "odds": {"home_odds": 1.8},
                                "score": {"home_goals": 2, "away_goals": 0},
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )

            profile = profile_file(input_path, output_prefix)
            paths = {field["path"] for field in profile["fields"]}

            self.assertIn("matches[]", paths)
            self.assertIn("matches[].home_team.name", paths)
            self.assertIn("matches[].odds.home_odds", paths)
            self.assertTrue(Path(profile["paths"]["profile_json"]).exists())
            self.assertTrue(Path(profile["paths"]["profile_md"]).exists())

    def test_html_input_does_not_crash(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            input_path = Path(tmp_dir) / "sample.html"
            output_prefix = Path(tmp_dir) / "profile"
            input_path.write_text("<html>not json</html>", encoding="utf-8")

            profile = profile_file(input_path, output_prefix)

            self.assertFalse(profile["is_json"])
            self.assertEqual(profile["fields"], [])

    def test_classifier_recognizes_core_entities(self) -> None:
        self.assertEqual(classify_field("fixtures[].date")["inferred_entity"], "match")
        self.assertEqual(classify_field("teams[].name")["inferred_entity"], "team")
        self.assertEqual(classify_field("bookmakers[].markets[].price")["inferred_entity"], "odds")
        self.assertEqual(classify_field("score.fulltime.home_goals")["inferred_entity"], "result")

    def test_post_match_result_is_not_feature_candidate(self) -> None:
        classification = classify_field("matches[].score.fulltime.home_goals")

        self.assertEqual(classification["inferred_timing"], "post_match")
        self.assertNotEqual(classification["model_usage"], "feature_candidate")


if __name__ == "__main__":
    unittest.main()
