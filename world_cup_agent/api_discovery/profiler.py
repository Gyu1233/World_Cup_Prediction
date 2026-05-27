from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any

from world_cup_agent.api_discovery.field_classifier import classify_field
from world_cup_agent.api_discovery.report import write_profile_report


def profile_file(input_path: str | Path, output_prefix: str | Path, max_examples: int = 5) -> dict[str, Any]:
    input_file = Path(input_path)
    raw = input_file.read_bytes()
    metadata = _load_metadata(input_file)
    try:
        payload = json.loads(raw.decode("utf-8-sig"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        profile = {
            "provider": metadata.get("provider", "unknown") if metadata else "unknown",
            "input_file": str(input_file),
            "metadata": metadata,
            "is_json": False,
            "top_level_shape": "non_json",
            "notes": f"Input is not valid JSON: {exc}",
            "fields": [],
            "entity_summary": {},
            "timing_summary": {},
            "potential_model_features": [],
            "label_only_fields": [],
            "ambiguous_fields": [],
        }
        profile["paths"] = write_profile_report(profile, output_prefix)
        return profile

    inventory: dict[str, dict[str, Any]] = {}
    _walk_json(payload, "$", inventory, max_examples=max_examples)
    fields = []
    for path, stats in sorted(inventory.items()):
        classification = classify_field(path, set(stats["observed_types"]))
        fields.append(
            {
                "path": path,
                "observed_types": sorted(stats["observed_types"]),
                "occurrence_count": stats["occurrence_count"],
                "missing_or_null_count": stats["missing_or_null_count"],
                "example_values": stats["example_values"],
                **classification,
            }
        )

    entity_summary = Counter(field["inferred_entity"] for field in fields)
    timing_summary = Counter(field["inferred_timing"] for field in fields)
    profile = {
        "provider": metadata.get("provider", "unknown") if metadata else "unknown",
        "input_file": str(input_file),
        "metadata": metadata,
        "is_json": True,
        "top_level_shape": _json_type(payload),
        "fields": fields,
        "entity_summary": dict(entity_summary),
        "timing_summary": dict(timing_summary),
        "potential_model_features": [field for field in fields if field["model_usage"] == "feature_candidate"],
        "label_only_fields": [field for field in fields if field["model_usage"] == "label_only"],
        "ambiguous_fields": [field for field in fields if field["inferred_timing"] == "ambiguous"],
    }
    profile["paths"] = write_profile_report(profile, output_prefix)
    return profile


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Profile a raw API JSON/HTML sample.")
    parser.add_argument("--input", required=True, help="Raw API response path.")
    parser.add_argument("--output", required=True, help="Output prefix without extension.")
    parser.add_argument("--max-examples", type=int, default=5, help="Max example values per field.")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    profile = profile_file(args.input, args.output, max_examples=args.max_examples)
    print("API profile complete.")
    print(f"JSON report: {profile['paths']['profile_json']}")
    print(f"Markdown report: {profile['paths']['profile_md']}")


def _walk_json(value: Any, path: str, inventory: dict[str, dict[str, Any]], max_examples: int) -> None:
    _record_value(path, value, inventory, max_examples)
    if isinstance(value, dict):
        for key, item in value.items():
            child_path = f"{path}.{key}" if path != "$" else str(key)
            _walk_json(item, child_path, inventory, max_examples)
    elif isinstance(value, list):
        for item in value:
            child_path = f"{path}[]"
            _walk_json(item, child_path, inventory, max_examples)


def _record_value(path: str, value: Any, inventory: dict[str, dict[str, Any]], max_examples: int) -> None:
    stats = inventory.setdefault(
        path,
        {
            "observed_types": set(),
            "occurrence_count": 0,
            "missing_or_null_count": 0,
            "example_values": [],
        },
    )
    stats["observed_types"].add(_json_type(value))
    stats["occurrence_count"] += 1
    if value is None:
        stats["missing_or_null_count"] += 1
    elif not isinstance(value, (dict, list)) and len(stats["example_values"]) < max_examples:
        stats["example_values"].append(value)


def _json_type(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int) and not isinstance(value, bool):
        return "integer"
    if isinstance(value, float):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    return type(value).__name__


def _load_metadata(input_file: Path) -> dict[str, Any] | None:
    metadata_path = input_file.with_suffix(input_file.suffix + ".metadata.json")
    if not metadata_path.exists():
        return None
    try:
        return json.loads(metadata_path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError:
        return None


if __name__ == "__main__":
    main()
