from __future__ import annotations


ENTITY_KEYWORDS = {
    "odds": (
        "odds",
        "bookmaker",
        "bookmakers",
        "market",
        "markets",
        "price",
        "decimal",
        "line",
        "handicap",
        "over",
        "under",
        "home_odds",
        "draw_odds",
        "away_odds",
        "h2h",
        "1x2",
        "moneyline",
        "spread",
        "total",
    ),
    "result": (
        "goals",
        "score",
        "final_score",
        "fulltime",
        "halftime",
        "winner",
        "result",
        "home_goals",
        "away_goals",
    ),
    "lineup": ("lineup", "lineups", "starting_xi", "substitutes", "formation"),
    "injury": ("injury", "injuries", "sidelined", "reason", "doubtful", "unavailable"),
    "news": ("news", "title", "article", "source", "published_at", "url", "summary"),
    "standing": (
        "standings",
        "rank",
        "points",
        "wins",
        "draws",
        "losses",
        "goals_for",
        "goals_against",
        "goal_difference",
    ),
    "player": ("player", "players", "squad", "player_id", "firstname", "lastname", "age", "position", "number"),
    "team": ("team", "teams", "home_team", "away_team", "home", "away", "team_id", "home_id", "away_id", "name", "logo", "country"),
    "match": (
        "fixture",
        "fixtures",
        "match",
        "matches",
        "game",
        "games",
        "event",
        "events",
        "id",
        "match_id",
        "fixture_id",
        "game_id",
        "date",
        "time",
        "kickoff",
        "commence_time",
        "start_time",
        "status",
    ),
}

POST_MATCH_KEYWORDS = (
    "goals",
    "score",
    "final_score",
    "result",
    "winner",
    "fulltime",
    "halftime",
    "stats_after_match",
)

PRE_MATCH_KEYWORDS = (
    "kickoff",
    "commence_time",
    "scheduled",
    "team",
    "league",
    "season",
    "venue",
    "home_odds",
    "draw_odds",
    "away_odds",
)

AMBIGUOUS_KEYWORDS = ("odds", "status", "stats", "updated_at", "current", "live")


def classify_field(path: str, observed_types: set[str] | None = None) -> dict[str, str]:
    normalized = path.lower().replace("[]", "")
    entity = infer_entity(normalized)
    timing = infer_timing(normalized)
    return {
        "inferred_entity": entity,
        "inferred_timing": timing,
        "model_usage": infer_model_usage(normalized, entity, timing, observed_types or set()),
        "notes": "Initial rule-based classification; verify before using in models.",
    }


def infer_entity(path: str) -> str:
    for entity, keywords in ENTITY_KEYWORDS.items():
        if any(keyword in path for keyword in keywords):
            return entity
    return "unknown"


def infer_timing(path: str) -> str:
    if any(keyword in path for keyword in POST_MATCH_KEYWORDS):
        return "post_match"
    if any(keyword in path for keyword in AMBIGUOUS_KEYWORDS):
        return "ambiguous"
    if any(keyword in path for keyword in PRE_MATCH_KEYWORDS):
        return "pre_match"
    return "ambiguous"


def infer_model_usage(path: str, entity: str, timing: str, observed_types: set[str]) -> str:
    leaf = path.split(".")[-1].replace("[]", "")
    if timing == "post_match":
        return "label_only" if entity == "result" else "evaluation_only"
    if leaf in {"id", "match_id", "fixture_id", "game_id", "team_id", "home_id", "away_id", "player_id"}:
        return "join_key"
    if entity == "odds":
        return "market_probability"
    if entity in {"match", "team", "standing"} and timing == "pre_match":
        return "feature_candidate"
    if entity in {"news", "injury", "lineup"}:
        return "feature_candidate" if timing != "post_match" else "exclude_until_verified"
    if entity == "unknown" or "object" in observed_types or "array" in observed_types:
        return "exclude_until_verified"
    return "metadata"
