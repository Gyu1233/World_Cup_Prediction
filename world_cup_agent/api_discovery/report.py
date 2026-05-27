from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def write_profile_report(profile: dict[str, Any], output_prefix: str | Path) -> dict[str, str]:
    prefix = Path(output_prefix)
    prefix.parent.mkdir(parents=True, exist_ok=True)
    json_path = prefix.with_suffix(".json")
    md_path = prefix.with_suffix(".md")
    json_path.write_text(json.dumps(profile, indent=2, ensure_ascii=False), encoding="utf-8-sig")
    md_path.write_text(profile_markdown(profile), encoding="utf-8-sig")
    return {"profile_json": str(json_path), "profile_md": str(md_path)}


def profile_markdown(profile: dict[str, Any]) -> str:
    lines = [
        f"# API Profile: {profile.get('provider', 'unknown')}",
        "",
        f"- Input file: {profile.get('input_file')}",
        f"- Is JSON: {profile.get('is_json')}",
        f"- Top-level JSON shape: {profile.get('top_level_shape')}",
        "",
    ]
    metadata = profile.get("metadata")
    if metadata:
        lines.extend(["## Endpoint Metadata", ""])
        for key in ("provider", "request_name", "method", "url", "status_code", "fetched_at", "elapsed_ms", "content_type"):
            lines.append(f"- {key}: {metadata.get(key)}")
        lines.append("")

    if not profile.get("is_json"):
        lines.extend(["## Non-JSON Input", "", profile.get("notes", "Input could not be parsed as JSON."), ""])
        return "\n".join(lines)

    lines.extend(["## Entity Summary", ""])
    for entity, count in profile.get("entity_summary", {}).items():
        lines.append(f"- {entity}: {count}")
    lines.extend(["", "## Timing Summary", ""])
    for timing, count in profile.get("timing_summary", {}).items():
        lines.append(f"- {timing}: {count}")

    lines.extend(["", "## Potential Model Features", ""])
    _append_field_list(lines, profile.get("potential_model_features", []))
    lines.extend(["", "## Label-only Fields", ""])
    _append_field_list(lines, profile.get("label_only_fields", []))
    lines.extend(["", "## Ambiguous Fields Needing Manual Review", ""])
    _append_field_list(lines, profile.get("ambiguous_fields", []))

    lines.extend(["", "## Field Inventory", ""])
    lines.append("| path | types | count | nulls | entity | timing | usage | examples |")
    lines.append("| --- | --- | ---: | ---: | --- | --- | --- | --- |")
    for field in profile.get("fields", []):
        examples = ", ".join(repr(value) for value in field.get("example_values", [])[:3])
        lines.append(
            f"| {field['path']} | {', '.join(field['observed_types'])} | "
            f"{field['occurrence_count']} | {field['missing_or_null_count']} | "
            f"{field['inferred_entity']} | {field['inferred_timing']} | "
            f"{field['model_usage']} | {examples} |"
        )

    lines.extend(["", "## Suggested Internal Entities", ""])
    suggested = {
        "Match": ["external_match_id", "competition_id", "season", "kickoff_time", "home_team_id", "away_team_id", "status"],
        "Team": ["external_team_id", "name", "country", "logo_url"],
        "OddsSnapshot": ["external_match_id", "bookmaker", "market_type", "outcome", "decimal_odds", "line", "observed_at", "is_live"],
        "Result": ["external_match_id", "home_goals", "away_goals", "result_label", "final_status"],
        "SourceMetadata": ["provider", "endpoint", "fetched_at", "raw_payload_path", "source_reliability"],
    }
    for entity, fields in suggested.items():
        lines.extend([f"### {entity}", ""])
        for field in fields:
            lines.append(f"- {field}")
        lines.append("")
    return "\n".join(lines)


def _append_field_list(lines: list[str], fields: list[dict[str, Any]]) -> None:
    if not fields:
        lines.append("- None")
        return
    for field in fields[:25]:
        lines.append(f"- {field['path']} ({field['inferred_entity']}, {field['inferred_timing']})")
