from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from world_cup_agent.integrations.firo.normalize import normalize_firo_raw


class FiroNormalizeTest(unittest.TestCase):
    def test_normalize_firo_raw_outputs_core_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            raw_dir = Path(tmp_dir) / "raw"
            output_dir = Path(tmp_dir) / "normalized"
            raw_dir.mkdir()
            _write_json(raw_dir / "firo_sports_lottery_list.json", _list_payload())
            _write_json(raw_dir / "firo_football_info.json", _football_info_payload(injuries=[]))
            _write_json(raw_dir / "firo_text_match_results.json", _results_payload())
            _write_metadata(raw_dir / "firo_sports_lottery_list.json.metadata.json", "firo_sports_lottery_list")

            result = normalize_firo_raw(raw_dir, output_dir)

            self.assertGreaterEqual(result["counts"]["matches.csv"], 1)
            self.assertTrue((output_dir / "matches.csv").exists())
            self.assertTrue((output_dir / "source_metadata.csv").exists())

    def test_had_odds_expands_to_three_1x2_outcomes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            raw_dir = Path(tmp_dir) / "raw"
            output_dir = Path(tmp_dir) / "normalized"
            raw_dir.mkdir()
            _write_json(raw_dir / "firo_sports_lottery_list.json", _list_payload())

            normalize_firo_raw(raw_dir, output_dir)
            odds_text = (output_dir / "odds_snapshots.csv").read_text(encoding="utf-8-sig")

            self.assertIn("1x2,HAD,home_win,1.8", odds_text)
            self.assertIn("1x2,HAD,draw,3.1", odds_text)
            self.assertIn("1x2,HAD,away_win,4.2", odds_text)

    def test_hhad_odds_keeps_handicap_line(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            raw_dir = Path(tmp_dir) / "raw"
            output_dir = Path(tmp_dir) / "normalized"
            raw_dir.mkdir()
            _write_json(raw_dir / "firo_sports_lottery_list.json", _list_payload())

            normalize_firo_raw(raw_dir, output_dir)
            odds_text = (output_dir / "odds_snapshots.csv").read_text(encoding="utf-8-sig")

            self.assertIn("handicap_1x2,HHAD,home_win,3.5,-1.00", odds_text)

    def test_football_info_without_injuries_does_not_crash(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            raw_dir = Path(tmp_dir) / "raw"
            output_dir = Path(tmp_dir) / "normalized"
            raw_dir.mkdir()
            _write_json(raw_dir / "firo_football_info.json", _football_info_payload(injuries=[]))

            result = normalize_firo_raw(raw_dir, output_dir)

            self.assertEqual(result["counts"]["injuries.csv"], 0)
            self.assertEqual(result["counts"]["match_features.csv"], 1)

    def test_injury_score_is_normalized_to_zero_one_range(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            raw_dir = Path(tmp_dir) / "raw"
            output_dir = Path(tmp_dir) / "normalized"
            raw_dir.mkdir()
            _write_json(
                raw_dir / "firo_football_info.json",
                _football_info_payload(
                    injuries=[
                        {"teamType": "home", "isInjured": "1"},
                        {"teamType": "home", "isInjured": "1"},
                        {"teamType": "away", "isInjured": "1"},
                    ]
                ),
            )

            normalize_firo_raw(raw_dir, output_dir)
            features_text = (output_dir / "match_features.csv").read_text(encoding="utf-8-sig")

            self.assertIn("0.181818,0.090909", features_text)

    def test_text_match_results_generates_result_label(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            raw_dir = Path(tmp_dir) / "raw"
            output_dir = Path(tmp_dir) / "normalized"
            raw_dir.mkdir()
            _write_json(raw_dir / "firo_text_match_results.json", _results_payload())

            normalize_firo_raw(raw_dir, output_dir)
            results_text = (output_dir / "results.csv").read_text(encoding="utf-8-sig")

            self.assertIn("home_win", results_text)

    def test_missing_raw_files_do_not_crash(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            raw_dir = Path(tmp_dir) / "raw"
            output_dir = Path(tmp_dir) / "normalized"
            raw_dir.mkdir()

            result = normalize_firo_raw(raw_dir, output_dir)

            self.assertEqual(result["counts"]["matches.csv"], 0)
            self.assertTrue((output_dir / "matches.csv").exists())


def _list_payload() -> dict:
    return {
        "code": 200,
        "data": [
            {
                "matchMain": {
                    "matchId": 1,
                    "matchDate": "2026-05-27",
                    "matchStartDate": "2026-05-28",
                    "matchTime": "03:00",
                    "leagueName": "Test League",
                    "homeTeamId": 10,
                    "homeTeamName": "Home",
                    "awayTeamId": 20,
                    "awayTeamName": "Away",
                    "matchStatus": "Selling",
                },
                "matchOddsList": [
                    {
                        "matchId": 1,
                        "poolCode": "HAD",
                        "homeOdds": 1.8,
                        "drawOdds": 3.1,
                        "awayOdds": 4.2,
                        "goalLine": "",
                        "updateTime": "2026-05-27T12:00:00",
                    },
                    {
                        "matchId": 1,
                        "poolCode": "HHAD",
                        "homeOdds": 3.5,
                        "drawOdds": 3.2,
                        "awayOdds": 1.9,
                        "goalLine": "-1.00",
                        "updateTime": "2026-05-27T12:00:00",
                    },
                ],
            }
        ],
    }


def _football_info_payload(injuries: list[dict]) -> dict:
    return {
        "code": 200,
        "data": {
            "matchId": 1,
            "feature": {
                "homeTeamHomeWins": 1,
                "homeTeamHomeDraws": 1,
                "homeTeamHomeLosses": 0,
                "awayTeamAwayWins": 0,
                "awayTeamAwayDraws": 1,
                "awayTeamAwayLosses": 1,
            },
            "tables": {"homeTeamHomePoints": "4", "awayTeamAwayPoints": "1"},
            "injuries": injuries,
        },
    }


def _results_payload() -> dict:
    return {
        "code": 200,
        "data": {
            "results": [
                {
                    "matchId": 1,
                    "matchDate": "2026-05-27",
                    "homeTeam": "Home",
                    "awayTeam": "Away",
                    "sectionsNo999": "2:1",
                    "matchResultStatus": "2",
                }
            ]
        },
    }


def _write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")


def _write_metadata(path: Path, request_name: str) -> None:
    path.write_text(
        json.dumps(
            {
                "provider": "firo",
                "request_name": request_name,
                "status_code": 200,
                "fetched_at": "2026-05-27T00:00:00+00:00",
                "content_type": "application/json",
                "raw_output_path": str(path).replace(".metadata.json", ""),
            }
        ),
        encoding="utf-8",
    )


if __name__ == "__main__":
    unittest.main()
