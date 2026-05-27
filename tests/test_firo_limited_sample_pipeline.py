from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from typing import Any

from world_cup_agent.integrations.firo.fetch_limited_sample import _prioritized_detail_match_ids, run_limited_sample
from world_cup_agent.integrations.firo.normalize import normalize_firo_sample_batch


class FiroLimitedSamplePipelineTest(unittest.TestCase):
    def test_existing_raw_files_are_reused_without_fetching(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            config = _config(tmp_dir)
            raw_dir = Path(config["raw_output_dir"])
            _seed_raw_files(raw_dir)
            calls: list[str] = []

            result = run_limited_sample(config, refresh=False, fetcher=_counting_fetcher(calls))

            self.assertEqual(calls, [])
            self.assertEqual(result["budget"]["completed_calls"], 0)
            self.assertEqual(result["dataset"]["counts"]["output_training_rows"], 1)

    def test_refresh_refetches_existing_raw_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            config = _config(tmp_dir)
            raw_dir = Path(config["raw_output_dir"])
            _seed_raw_files(raw_dir)
            calls: list[str] = []

            result = run_limited_sample(config, refresh=True, fetcher=_counting_fetcher(calls))

            self.assertEqual(result["budget"]["completed_calls"], 4)
            self.assertEqual(len(calls), 4)
            self.assertIn("firo_limited_odds", calls)
            self.assertEqual(result["dataset"]["counts"]["output_training_rows"], 1)

    def test_batch_raw_files_can_be_normalized(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            raw_dir = Path(tmp_dir) / "raw"
            normalized_dir = Path(tmp_dir) / "normalized"
            _seed_raw_files(raw_dir)

            result = normalize_firo_sample_batch(raw_dir, normalized_dir)

            self.assertEqual(result["counts"]["matches.csv"], 1)
            self.assertEqual(result["counts"]["results.csv"], 1)
            self.assertGreaterEqual(result["counts"]["odds_snapshots.csv"], 3)
            self.assertEqual(result["counts"]["match_features.csv"], 1)

    def test_budget_limit_prevents_extra_fetches(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            config = _config(tmp_dir)
            config["max_api_calls"] = 1
            calls: list[str] = []

            result = run_limited_sample(config, refresh=False, fetcher=_counting_fetcher(calls))

            self.assertEqual(result["budget"]["completed_calls"], 1)
            self.assertEqual(result["budget"]["skipped_due_to_budget"], 1)
            self.assertEqual(calls, ["firo_limited_all_list"])

    def test_training_split_diagnostics_use_training_config(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            config = _config(tmp_dir)
            training_config_path = Path(tmp_dir) / "limited_training_config.yaml"
            training_config_path.write_text(
                "\n".join(
                    [
                        "inputs:",
                        "  historical_matches: unused.csv",
                        "outputs:",
                        "  model_path: artifacts/models/test.joblib",
                        "  reports_dir: unused_reports",
                        "training:",
                        "  train_until: 2020-06-01",
                        "  validation_until: 2020-06-02",
                        "  test_after: 2020-06-03",
                        "model:",
                        "  type: multinomial_logistic_regression",
                        "  imputer_strategy: median",
                        "  include_market_features: false",
                        "  max_iter: 1000",
                        "  random_state: 42",
                        "calibration:",
                        "  method: sigmoid",
                        "data_quality:",
                        "  enabled: true",
                        "  min_quality_score: 80",
                        "  exclude_critical: true",
                        "  block_on_critical: false",
                        "  source_score_weight: 0.0",
                        "  filter_training_data: true",
                        "  required_fields:",
                        "    - match_id",
                        "    - match_date",
                        "    - home_team",
                        "    - away_team",
                        "    - home_goals",
                        "    - away_goals",
                    ]
                ),
                encoding="utf-8",
            )
            config["training_config"] = str(training_config_path)
            _seed_raw_files(Path(config["raw_output_dir"]))

            result = run_limited_sample(config, refresh=False, fetcher=_counting_fetcher([]))
            report_text = Path(result["report_path"]).read_text(encoding="utf-8-sig")

            self.assertIn('"train": 1', report_text)

    def test_detail_fetch_priority_prefers_validation_and_test_missing_details(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            raw_dir = Path(tmp_dir)
            (raw_dir / "odds_train_cached.json").write_text("{}", encoding="utf-8")
            (raw_dir / "football_info_train_cached.json").write_text("{}", encoding="utf-8")
            selected = _prioritized_detail_match_ids(
                ["train_cached", "train_missing", "validation_missing", "test_missing"],
                match_dates={
                    "train_cached": "2020-06-01",
                    "train_missing": "2020-06-01",
                    "validation_missing": "2020-06-02",
                    "test_missing": "2020-06-03",
                },
                raw_dir=raw_dir,
                training_config={"training": {"train_until": "2020-06-01"}},
                max_matches=4,
            )

            self.assertEqual(selected[:2], ["validation_missing", "test_missing"])
            self.assertEqual(selected[-1], "train_cached")


def _config(tmp_dir: str) -> dict[str, Any]:
    base = Path(tmp_dir)
    return {
        "provider": {"name": "firo", "base_url": "https://example.com", "auth": {"type": "none"}},
        "start_date": "2020-06-01",
        "end_date": "2020-06-01",
        "max_api_calls": 20,
        "max_matches": 1,
        "raw_output_dir": str(base / "raw"),
        "normalized_output_dir": str(base / "normalized"),
        "processed_output": str(base / "processed" / "firo_limited_historical_matches.csv"),
        "reports_dir": str(base / "reports"),
        "endpoints": {
            "match_list": {
                "name": "firo_limited_all_list",
                "method": "GET",
                "path": "/firo/sports-lottery/all-list",
                "date_param": "date",
            },
            "match_results": {
                "name": "firo_limited_match_results",
                "method": "GET",
                "path": "/firo/text/match-results",
                "start_date_param": "startDate",
                "end_date_param": "endDate",
            },
            "odds": {
                "name": "firo_limited_odds",
                "method": "GET",
                "path": "/firo/sports-lottery/odds",
                "match_id_param": "matchId",
            },
            "football_info": {
                "name": "firo_limited_football_info",
                "method": "GET",
                "path": "/firo/sports-lottery/football-info",
                "match_id_param": "matchId",
            },
        },
    }


def _counting_fetcher(calls: list[str]):
    def fetcher(provider: dict[str, Any], request_config: dict[str, Any]) -> dict[str, Any]:
        calls.append(str(request_config["name"]))
        output = Path(request_config["output"])
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(_payload_for(output.name), ensure_ascii=False), encoding="utf-8")
        metadata_path = output.with_suffix(output.suffix + ".metadata.json")
        metadata = {
            "provider": provider["name"],
            "request_name": request_config["name"],
            "method": request_config["method"],
            "url": f"https://example.com{request_config['path']}",
            "status_code": 200,
            "fetched_at": "2026-05-27T00:00:00+00:00",
            "elapsed_ms": 1,
            "content_type": "application/json",
            "raw_output_path": str(output),
            "metadata_output_path": str(metadata_path),
            "error": None,
        }
        metadata_path.write_text(json.dumps(metadata, ensure_ascii=False), encoding="utf-8-sig")
        return metadata

    return fetcher


def _seed_raw_files(raw_dir: Path) -> None:
    raw_dir.mkdir(parents=True, exist_ok=True)
    for filename in (
        "all_list_2020-06-01.json",
        "results_2020-06-01.json",
        "odds_1.json",
        "football_info_1.json",
    ):
        path = raw_dir / filename
        path.write_text(json.dumps(_payload_for(filename), ensure_ascii=False), encoding="utf-8")
        metadata_path = path.with_suffix(path.suffix + ".metadata.json")
        metadata_path.write_text(
            json.dumps(
                {
                    "provider": "firo",
                    "request_name": filename.removesuffix(".json"),
                    "method": "GET",
                    "url": f"https://example.com/{filename}",
                    "status_code": 200,
                    "fetched_at": "2026-05-27T00:00:00+00:00",
                    "content_type": "application/json",
                    "raw_output_path": str(path),
                    "metadata_output_path": str(metadata_path),
                    "error": None,
                },
                ensure_ascii=False,
            ),
            encoding="utf-8-sig",
        )


def _payload_for(filename: str) -> dict[str, Any]:
    if filename.startswith("all_list_"):
        return {
            "code": 200,
            "data": [
                {
                    "matchMain": {
                        "matchId": 1,
                        "matchDate": "2020-06-01",
                        "matchStartDate": "2020-06-01",
                        "matchTime": "12:00",
                        "leagueName": "Test League",
                        "homeTeamName": "Home",
                        "awayTeamName": "Away",
                    },
                    "matchOddsList": [
                        {
                            "poolCode": "HAD",
                            "homeOdds": 2.0,
                            "drawOdds": 3.2,
                            "awayOdds": 3.8,
                            "updateTime": "2020-05-31T10:00:00",
                        }
                    ],
                }
            ],
        }
    if filename.startswith("results_"):
        return {
            "code": 200,
            "data": {
                "results": [
                    {
                        "matchId": 1,
                        "matchDate": "2020-06-01",
                        "homeTeam": "Home",
                        "awayTeam": "Away",
                        "sectionsNo999": "2:1",
                        "matchResultStatus": "2",
                    }
                ]
            },
        }
    if filename.startswith("odds_"):
        return {
            "code": 200,
            "data": {
                "matchId": 1,
                "hadOddsList": [
                    {
                        "homeWinOdds": 2.2,
                        "drawOdds": 3.0,
                        "awayWinOdds": 3.6,
                        "updateDate": "2020-05-30",
                        "updateTime": "10:00:00",
                    }
                ],
            },
        }
    if filename.startswith("football_info_"):
        return {
            "code": 200,
            "data": {
                "matchId": 1,
                "feature": {
                    "homeTeamHomeWins": 2,
                    "homeTeamHomeDraws": 0,
                    "homeTeamHomeLosses": 0,
                    "awayTeamAwayWins": 0,
                    "awayTeamAwayDraws": 1,
                    "awayTeamAwayLosses": 1,
                },
                "tables": {},
                "injuries": [],
            },
        }
    return {"code": 200, "data": {}}


if __name__ == "__main__":
    unittest.main()
