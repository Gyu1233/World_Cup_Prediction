from __future__ import annotations

import csv
import tempfile
import unittest
from pathlib import Path

from world_cup_agent.integrations.firo.training_dataset import (
    assemble_training_rows,
    build_firo_training_dataset,
)


class FiroTrainingDatasetTest(unittest.TestCase):
    def test_builds_training_row_from_normalized_firo_inputs(self) -> None:
        result = assemble_training_rows(
            matches=[_match("firo_1")],
            results=[_result("firo_1", home_goals="2", away_goals="1")],
            match_features=[_features("firo_1")],
            odds_snapshots=_odds_for_match("firo_1"),
        )

        rows = result["rows"]

        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["match_id"], "firo_1")
        self.assertEqual(rows[0]["home_goals"], "2")
        self.assertEqual(rows[0]["away_recent_points_per_match"], "1.400000")
        self.assertEqual(rows[0]["home_standing_points"], "30")
        self.assertEqual(rows[0]["away_standing_rank"], "10")
        self.assertEqual(rows[0]["home_odds_open"], "2.10")
        self.assertEqual(rows[0]["home_odds_close"], "1.90")
        self.assertAlmostEqual(
            sum(
                float(rows[0][field])
                for field in ("home_implied_prob_open", "draw_implied_prob_open", "away_implied_prob_open")
            ),
            1.0,
        )
        self.assertEqual(rows[0]["standing_points_diff"], "10")
        self.assertEqual(rows[0]["standing_rank_diff"], "7")
        self.assertEqual(rows[0]["injury_score_diff"], "-0.1")
        self.assertEqual(rows[0]["match_month"], "6")
        self.assertEqual(rows[0]["match_day_of_week"], "0")

    def test_results_fields_do_not_enter_output(self) -> None:
        result = assemble_training_rows(
            matches=[_match("firo_1")],
            results=[{**_result("firo_1"), "result": "home_win", "final_status": "2"}],
            match_features=[],
            odds_snapshots=[],
        )

        row = result["rows"][0]

        self.assertNotIn("result", row)
        self.assertNotIn("final_status", row)

    def test_open_odds_use_earliest_observed_at(self) -> None:
        result = assemble_training_rows(
            matches=[_match("firo_1")],
            results=[_result("firo_1")],
            match_features=[],
            odds_snapshots=_odds_for_match("firo_1"),
        )

        row = result["rows"][0]

        self.assertEqual(row["home_odds_open"], "2.10")
        self.assertEqual(row["draw_odds_open"], "3.20")
        self.assertEqual(row["away_odds_open"], "3.80")

    def test_close_odds_use_latest_observed_at(self) -> None:
        result = assemble_training_rows(
            matches=[_match("firo_1")],
            results=[_result("firo_1")],
            match_features=[],
            odds_snapshots=_odds_for_match("firo_1"),
        )

        row = result["rows"][0]

        self.assertEqual(row["home_odds_close"], "1.90")
        self.assertEqual(row["draw_odds_close"], "3.40")
        self.assertEqual(row["away_odds_close"], "4.10")

    def test_missing_odds_leave_derived_market_fields_empty_but_keep_row(self) -> None:
        result = assemble_training_rows(
            matches=[_match("firo_1")],
            results=[_result("firo_1")],
            match_features=[_features("firo_1")],
            odds_snapshots=[],
        )

        row = result["rows"][0]

        self.assertEqual(row["match_id"], "firo_1")
        self.assertEqual(row["home_implied_prob_open"], "")
        self.assertEqual(row["draw_implied_prob_open"], "")
        self.assertEqual(row["away_implied_prob_open"], "")
        self.assertEqual(row["odds_overround_open"], "")
        self.assertEqual(row["odds_payout_rate_open"], "")

    def test_match_without_result_is_skipped(self) -> None:
        result = assemble_training_rows(
            matches=[_match("firo_1"), _match("firo_2")],
            results=[_result("firo_1")],
            match_features=[],
            odds_snapshots=[],
        )

        self.assertEqual([row["match_id"] for row in result["rows"]], ["firo_1"])
        self.assertEqual(result["skipped_missing_result"], 1)

    def test_build_firo_training_dataset_writes_csv_and_counts_inputs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            base = Path(tmp_dir)
            input_dir = base / "normalized" / "firo"
            output = base / "processed" / "firo_historical_matches.csv"
            input_dir.mkdir(parents=True)
            _write_csv(input_dir / "matches.csv", [_match("firo_1"), _match("")])
            _write_csv(input_dir / "results.csv", [_result("firo_1")])
            _write_csv(input_dir / "match_features.csv", [_features("firo_1")])
            _write_csv(input_dir / "odds_snapshots.csv", _odds_for_match("firo_1"))

            result = build_firo_training_dataset(input_dir, output)
            written_rows = _read_csv(output)

            self.assertEqual(result["counts"]["matches_input_rows"], 2)
            self.assertEqual(result["counts"]["results_input_rows"], 1)
            self.assertEqual(result["counts"]["odds_input_rows"], 7)
            self.assertEqual(result["counts"]["output_training_rows"], 1)
            self.assertEqual(result["counts"]["skipped_missing_match_id"], 1)
            self.assertEqual(written_rows[0]["match_id"], "firo_1")


def _match(match_id: str) -> dict[str, str]:
    return {
        "match_id": match_id,
        "match_date": "2020-06-01",
        "competition": "Test League",
        "season": "2020",
        "home_team": "Home",
        "away_team": "Away",
        "neutral_site": "0",
    }


def _result(match_id: str, home_goals: str = "1", away_goals: str = "0") -> dict[str, str]:
    return {
        "match_id": match_id,
        "match_date": "2020-06-01",
        "home_team": "Home",
        "away_team": "Away",
        "home_goals": home_goals,
        "away_goals": away_goals,
        "result": "home_win",
        "final_status": "2",
    }


def _features(match_id: str) -> dict[str, str]:
    return {
        "match_id": match_id,
        "home_recent_points_per_match": "2.000000",
        "away_recent_points_per_match": "1.400000",
        "home_recent_goals_for": "1.8",
        "away_recent_goals_for": "1.1",
        "home_recent_goals_against": "0.9",
        "away_recent_goals_against": "1.2",
        "home_injury_score": "0.10",
        "away_injury_score": "0.20",
        "home_standing_points": "30",
        "away_standing_points": "20",
        "home_standing_rank": "3",
        "away_standing_rank": "10",
        "home_lineup_strength": "0.90",
        "away_lineup_strength": "0.80",
    }


def _odds_for_match(match_id: str) -> list[dict[str, str]]:
    return [
        _odds(match_id, "home_win", "2.10", "2020-05-30T10:00:00"),
        _odds(match_id, "home_win", "1.90", "2020-05-31T10:00:00"),
        _odds(match_id, "draw", "3.40", "2020-05-31T10:00:00"),
        _odds(match_id, "draw", "3.20", "2020-05-30T10:00:00"),
        _odds(match_id, "away_win", "4.10", "2020-05-31T10:00:00"),
        _odds(match_id, "away_win", "3.80", "2020-05-30T10:00:00"),
        _odds(match_id, "home_win", "9.99", "2020-05-29T10:00:00", market_type="handicap_1x2"),
    ]


def _odds(
    match_id: str,
    outcome: str,
    decimal_odds: str,
    observed_at: str,
    market_type: str = "1x2",
) -> dict[str, str]:
    return {
        "match_id": match_id,
        "market_type": market_type,
        "outcome": outcome,
        "decimal_odds": decimal_odds,
        "observed_at": observed_at,
    }


def _write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    fieldnames = sorted({field for row in rows for field in row})
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


if __name__ == "__main__":
    unittest.main()
