from __future__ import annotations

from world_cup_agent.training.features import BASE_NUMERIC_FEATURES, MARKET_FEATURES


KEY_FIELDS = (
    "match_id",
    "match_date",
    "competition",
    "season",
    "home_team",
    "away_team",
    "neutral_site",
    "home_goals",
    "away_goals",
)

PRE_MATCH_FEATURES = (
    "neutral_site",
    *BASE_NUMERIC_FEATURES,
)

OPTIONAL_MARKET_FIELDS = (
    *MARKET_FEATURES,
    "home_odds_close",
    "draw_odds_close",
    "away_odds_close",
)

POST_MATCH_FIELDS = (
    "home_goals",
    "away_goals",
    "result_label",
    "result",
    "score",
    "home_shots",
    "away_shots",
    "home_possession",
    "away_possession",
    "home_xg_final",
    "away_xg_final",
)

NUMERIC_RANGES = {
    "home_goals": (0, 30),
    "away_goals": (0, 30),
    "home_elo": (800, 2600),
    "away_elo": (800, 2600),
    "home_fifa_rank": (1, 250),
    "away_fifa_rank": (1, 250),
    "home_team_value": (0, 5000),
    "away_team_value": (0, 5000),
    "home_recent_points_per_match": (0, 3),
    "away_recent_points_per_match": (0, 3),
    "home_recent_goals_for": (0, 10),
    "away_recent_goals_for": (0, 10),
    "home_recent_goals_against": (0, 10),
    "away_recent_goals_against": (0, 10),
    "home_recent_xg": (0, 10),
    "away_recent_xg": (0, 10),
    "home_recent_xga": (0, 10),
    "away_recent_xga": (0, 10),
    "home_rest_days": (0, 60),
    "away_rest_days": (0, 60),
    "home_injury_score": (0, 1),
    "away_injury_score": (0, 1),
    "home_lineup_strength": (0, 1),
    "away_lineup_strength": (0, 1),
    "home_odds_open": (1.01, 1000),
    "draw_odds_open": (1.01, 1000),
    "away_odds_open": (1.01, 1000),
    "home_odds_close": (1.01, 1000),
    "draw_odds_close": (1.01, 1000),
    "away_odds_close": (1.01, 1000),
}

SEVERITY_PENALTY = {
    "critical": 40,
    "high": 25,
    "medium": 10,
    "low": 5,
    "warning": 5,
}

DEFAULT_TIMESTAMP_FIELDS = {
    "home_elo": "home_elo_timestamp",
    "away_elo": "away_elo_timestamp",
    "odds": "odds_timestamp",
    "lineup": "lineup_timestamp",
    "injury": "injury_timestamp",
    "news": "news_timestamp",
}

TIMESTAMP_FEATURE_FIELDS = {
    "home_elo": ("home_elo",),
    "away_elo": ("away_elo",),
    "odds": ("home_odds_open", "draw_odds_open", "away_odds_open"),
    "lineup": ("home_lineup_strength", "away_lineup_strength"),
    "injury": ("home_injury_score", "away_injury_score"),
    "news": (),
}

SOURCE_FIELDS = (
    "source",
    "source_name",
    "odds_source",
    "lineup_source",
    "injury_source",
    "news_source",
)
