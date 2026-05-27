from __future__ import annotations

from typing import Any

from world_cup_agent.betting.decision import evaluate_outcome
from world_cup_agent.betting.market_probability import market_probabilities
from world_cup_agent.data.database import index_by_match_id, read_csv_rows
from world_cup_agent.data.normalize import (
    OUTCOMES,
    normalize_decimal_odds,
    outcome_confidence,
    parse_kickoff,
)
from world_cup_agent.evaluation.bankroll import max_drawdown, settle_bet
from world_cup_agent.evaluation.clv import closing_line_value
from world_cup_agent.evaluation.scoring import brier_score, log_loss
from world_cup_agent.models.model_registry import load_model
from world_cup_agent.models.true_probability import get_match_probabilities


def run_backtest(config: dict[str, Any], model_path: str | None = None) -> dict[str, Any]:
    inputs = config["inputs"]
    matches = read_csv_rows(inputs["matches"])
    predictions = _load_or_generate_predictions(config, matches, model_path)
    odds = index_by_match_id(read_csv_rows(inputs["odds"]), "odds")
    results = index_by_match_id(read_csv_rows(inputs["results"]), "results")

    rules = config["betting"]
    initial_bankroll = float(config["bankroll"]["initial"])
    bankroll = initial_bankroll
    equity_curve = [bankroll]
    decision_rows: list[dict[str, Any]] = []
    bet_rows: list[dict[str, Any]] = []
    scoring_rows: list[tuple[dict[str, float], str]] = []

    for match in sorted(matches, key=lambda row: (parse_kickoff(row.get("kickoff")), row["match_id"])):
        match_id = match["match_id"]
        prediction_row = predictions[match_id]
        odds_row = odds[match_id]
        result_row = results[match_id]
        actual_outcome = result_row["result"]
        if actual_outcome not in OUTCOMES:
            raise ValueError(f"Unsupported result {actual_outcome!r} for match_id {match_id}")

        probabilities = get_match_probabilities(prediction_row)
        scoring_rows.append((probabilities, actual_outcome))

        odds_by_outcome = {
            outcome: normalize_decimal_odds(odds_row[f"{outcome}_odds"], f"{outcome}_odds")
            for outcome in OUTCOMES
        }
        market = market_probabilities(odds_by_outcome)

        candidates: list[dict[str, Any]] = []
        bankroll_before = bankroll
        for outcome in OUTCOMES:
            confidence = outcome_confidence(prediction_row, outcome)
            candidate = evaluate_outcome(
                bankroll=bankroll_before,
                outcome=outcome,
                model_probability=probabilities[outcome],
                market_probability=market[outcome]["market_probability"],
                decimal_odds=market[outcome]["odds"],
                confidence_factor=confidence,
                rules=rules,
            )
            candidate.update(
                {
                    "match_id": match_id,
                    "kickoff": match.get("kickoff", ""),
                    "home_team": match.get("home_team", ""),
                    "away_team": match.get("away_team", ""),
                    "implied_probability": market[outcome]["implied_probability"],
                    "overround": market[outcome]["overround"],
                    "actual_result": actual_outcome,
                }
            )
            candidates.append(candidate)

        eligible = [candidate for candidate in candidates if candidate["eligible"]]
        selected = max(eligible, key=lambda item: item["adjusted_edge"]) if eligible else None

        profit = 0.0
        if selected is not None:
            won = selected["outcome"] == actual_outcome
            profit = settle_bet(selected["stake"], selected["odds"], won)
            bankroll += profit

            closing_odds = _closing_odds_for_outcome(odds_row, selected["outcome"])
            bet_rows.append(
                {
                    "match_id": match_id,
                    "kickoff": match.get("kickoff", ""),
                    "home_team": match.get("home_team", ""),
                    "away_team": match.get("away_team", ""),
                    "outcome": selected["outcome"],
                    "odds": selected["odds"],
                    "closing_odds": closing_odds,
                    "clv": closing_line_value(selected["odds"], closing_odds),
                    "model_probability": selected["model_probability"],
                    "market_probability": selected["market_probability"],
                    "confidence_factor": selected["confidence_factor"],
                    "raw_edge": selected["raw_edge"],
                    "adjusted_edge": selected["adjusted_edge"],
                    "kelly_fraction": selected["kelly_fraction"],
                    "fractional_kelly": selected["fractional_kelly"],
                    "stake": selected["stake"],
                    "actual_result": actual_outcome,
                    "won": won,
                    "profit": profit,
                    "bankroll_before": bankroll_before,
                    "bankroll_after": bankroll,
                    "roi": profit / selected["stake"] if selected["stake"] else 0.0,
                }
            )

        for candidate in candidates:
            decision = "bet" if selected and candidate["outcome"] == selected["outcome"] else "no_bet"
            candidate.update(
                {
                    "decision": decision,
                    "selected_profit": profit if decision == "bet" else 0.0,
                    "bankroll_before": bankroll_before,
                    "bankroll_after": bankroll,
                }
            )
            decision_rows.append(candidate)

        equity_curve.append(bankroll)

    total_staked = sum(float(row["stake"]) for row in bet_rows)
    total_profit = sum(float(row["profit"]) for row in bet_rows)
    clv_values = [row["clv"] for row in bet_rows if row["clv"] is not None]
    wins = sum(1 for row in bet_rows if row["won"])

    summary = {
        "initial_bankroll": initial_bankroll,
        "final_bankroll": bankroll,
        "total_staked": total_staked,
        "total_profit": total_profit,
        "roi": total_profit / total_staked if total_staked else 0.0,
        "number_of_bets": len(bet_rows),
        "win_rate": wins / len(bet_rows) if bet_rows else 0.0,
        "average_clv": sum(clv_values) / len(clv_values) if clv_values else None,
        "brier_score": brier_score(scoring_rows),
        "log_loss": log_loss(scoring_rows),
        "max_drawdown": max_drawdown(equity_curve),
    }

    return {
        "summary": summary,
        "bets": bet_rows,
        "decisions": decision_rows,
        "equity_curve": equity_curve,
    }


def _closing_odds_for_outcome(odds_row: dict[str, str], outcome: str) -> float | None:
    value = odds_row.get(f"closing_{outcome}_odds")
    if value in (None, ""):
        return None
    return normalize_decimal_odds(value, f"closing_{outcome}_odds")


def _load_or_generate_predictions(
    config: dict[str, Any],
    matches: list[dict[str, str]],
    model_path: str | None,
) -> dict[str, dict[str, str]]:
    if model_path is None:
        return index_by_match_id(read_csv_rows(config["inputs"]["predictions"]), "predictions")

    model = load_model(model_path)
    confidence_factor = str(config.get("model_prediction", {}).get("confidence_factor", 1.0))
    prediction_rows = []
    for match in matches:
        probabilities = model.predict_proba(match)
        prediction_rows.append(
            {
                "match_id": match["match_id"],
                "home_win": str(probabilities["home_win"]),
                "draw": str(probabilities["draw"]),
                "away_win": str(probabilities["away_win"]),
                "confidence_factor": confidence_factor,
            }
        )
    return index_by_match_id(prediction_rows, "model_predictions")
