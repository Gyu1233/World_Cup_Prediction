from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from world_cup_agent.api_discovery.budget import ApiCallBudget


class ApiCallBudgetTest(unittest.TestCase):
    def test_budget_stops_when_max_calls_reached(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            budget = ApiCallBudget(max_api_calls=1, reports_dir=tmp_dir)

            self.assertTrue(budget.require_budget("first", "/first", {}, "first.json"))
            budget.record_completed(
                "first",
                "/first",
                {},
                {
                    "raw_output_path": "first.json",
                    "metadata_output_path": "first.json.metadata.json",
                    "status_code": 200,
                    "fetched_at": "2026-05-27T00:00:00+00:00",
                    "error": None,
                },
            )

            self.assertFalse(budget.require_budget("second", "/second", {}, "second.json"))
            manifest = json.loads((Path(tmp_dir) / "api_call_manifest.json").read_text(encoding="utf-8-sig"))

            self.assertEqual(manifest["max_api_calls"], 1)
            self.assertEqual(manifest["completed_calls"], 1)
            self.assertEqual(manifest["skipped_due_to_budget"], 1)
            self.assertTrue(manifest["requests"][-1]["skipped_due_to_budget"])


if __name__ == "__main__":
    unittest.main()
