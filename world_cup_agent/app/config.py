from __future__ import annotations

import json
from pathlib import Path
from typing import Any


DEFAULT_CONFIG: dict[str, Any] = {
    "bankroll": {"initial": 10000.0},
    "betting": {
        "min_edge": 0.02,
        "min_odds": 1.5,
        "min_confidence": 0.4,
        "kelly_fraction": 0.25,
        "max_stake_pct_per_bet": 0.03,
    },
    "outputs": {"dir": "reports/backtest_v1"},
}


def load_config(path: str | Path) -> dict[str, Any]:
    config_path = Path(path).resolve()
    raw = config_path.read_text(encoding="utf-8")

    if config_path.suffix.lower() in {".yaml", ".yml"}:
        try:
            import yaml
        except ImportError:
            loaded = _load_simple_yaml(raw)
        else:
            loaded = yaml.safe_load(raw) or {}
    else:
        loaded = json.loads(raw)

    config = _deep_merge(DEFAULT_CONFIG, loaded)
    config["_config_path"] = str(config_path)
    config["_config_dir"] = str(config_path.parent)
    _resolve_config_paths(config, config_path.parent)
    return config


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    merged = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def _resolve_config_paths(config: dict[str, Any], config_dir: Path) -> None:
    inputs = config.get("inputs")
    if isinstance(inputs, dict):
        for key, value in list(inputs.items()):
            if not isinstance(value, str):
                continue
            path = Path(value)
            if path.is_absolute():
                inputs[key] = str(path)
                continue

            cwd_path = Path.cwd() / path
            inputs[key] = str(cwd_path if cwd_path.exists() else config_dir / path)

    outputs = config.get("outputs")
    if isinstance(outputs, dict):
        for key, value in list(outputs.items()):
            if not isinstance(value, str):
                continue
            path = Path(value)
            outputs[key] = str(path if path.is_absolute() else Path.cwd() / path)


def _load_simple_yaml(raw: str) -> dict[str, Any]:
    """Parse the small YAML subset used by example configs.

    This keeps Version 1 runnable in a clean Python environment. Projects that
    need anchors or complex quoting should install PyYAML and the loader above
    will use it automatically.
    """

    lines: list[tuple[int, str, int]] = []
    for line_number, raw_line in enumerate(raw.splitlines(), start=1):
        line = raw_line.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        if "\t" in raw_line:
            raise ValueError(f"Tabs are not supported in simple YAML at line {line_number}")

        lines.append((len(line) - len(line.lstrip(" ")), line.strip(), line_number))

    parsed, next_index = _parse_yaml_block(lines, 0, 0)
    if next_index != len(lines):
        raise ValueError(f"Could not parse YAML near line {lines[next_index][2]}")
    if not isinstance(parsed, dict):
        raise ValueError("Top-level YAML value must be a mapping")
    return parsed


def _parse_yaml_block(lines: list[tuple[int, str, int]], index: int, indent: int) -> tuple[Any, int]:
    if index >= len(lines):
        return {}, index

    current_indent, content, _ = lines[index]
    if current_indent < indent:
        return {}, index
    if content.startswith("- "):
        return _parse_yaml_list(lines, index, current_indent)
    return _parse_yaml_mapping(lines, index, current_indent)


def _parse_yaml_mapping(lines: list[tuple[int, str, int]], index: int, indent: int) -> tuple[dict[str, Any], int]:
    mapping: dict[str, Any] = {}
    while index < len(lines):
        current_indent, content, line_number = lines[index]
        if current_indent < indent:
            break
        if current_indent > indent:
            raise ValueError(f"Invalid indentation at line {line_number}")
        if content.startswith("- "):
            break
        if ":" not in content:
            raise ValueError(f"Invalid YAML line {line_number}: {content!r}")

        key, value = content.split(":", 1)
        key = key.strip()
        value = value.strip()
        index += 1
        if value:
            mapping[key] = _parse_simple_yaml_scalar(value)
        elif index < len(lines) and lines[index][0] > current_indent:
            mapping[key], index = _parse_yaml_block(lines, index, lines[index][0])
        else:
            mapping[key] = {}
    return mapping, index


def _parse_yaml_list(lines: list[tuple[int, str, int]], index: int, indent: int) -> tuple[list[Any], int]:
    values = []
    while index < len(lines):
        current_indent, content, line_number = lines[index]
        if current_indent < indent:
            break
        if current_indent > indent:
            raise ValueError(f"Invalid indentation at line {line_number}")
        if not content.startswith("- "):
            break

        item = content[2:].strip()
        index += 1
        if not item:
            if index < len(lines) and lines[index][0] > current_indent:
                parsed, index = _parse_yaml_block(lines, index, lines[index][0])
                values.append(parsed)
            else:
                values.append(None)
        elif ":" in item:
            key, value = item.split(":", 1)
            item_mapping: dict[str, Any] = {
                key.strip(): _parse_simple_yaml_scalar(value.strip()) if value.strip() else {}
            }
            if index < len(lines) and lines[index][0] > current_indent:
                child, index = _parse_yaml_mapping(lines, index, lines[index][0])
                item_mapping.update(child)
            values.append(item_mapping)
        else:
            values.append(_parse_simple_yaml_scalar(item))
    return values, index


def _parse_simple_yaml_scalar(value: str) -> Any:
    lowered = value.lower()
    if lowered in {"true", "false"}:
        return lowered == "true"
    if lowered in {"null", "none"}:
        return None
    if value == "{}":
        return {}
    if value == "[]":
        return []
    if (value.startswith('"') and value.endswith('"')) or (value.startswith("'") and value.endswith("'")):
        return value[1:-1]
    try:
        if "." in value:
            return float(value)
        return int(value)
    except ValueError:
        return value
