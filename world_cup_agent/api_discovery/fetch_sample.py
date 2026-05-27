from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from world_cup_agent.api_discovery.client import fetch_and_save, redact_value
from world_cup_agent.app.config import load_config


def fetch_samples(config: dict[str, Any], request_name: str | None = None) -> list[dict[str, Any]]:
    provider = config["provider"]
    requests = config.get("requests", [])
    if request_name:
        requests = [request for request in requests if request.get("name") == request_name]
        if not requests:
            raise ValueError(f"Request not found in config: {request_name}")

    metadata_rows = []
    for request_config in requests:
        metadata = fetch_and_save(provider, request_config)
        metadata_rows.append(metadata)

    reports_dir = Path(config.get("outputs", {}).get("reports_dir", "artifacts/reports"))
    reports_dir.mkdir(parents=True, exist_ok=True)
    metadata_path = reports_dir / f"api_discovery_{provider.get('name', 'provider')}_metadata.json"
    metadata_path.write_text(
        json.dumps(redact_value(metadata_rows, []), indent=2, ensure_ascii=False),
        encoding="utf-8-sig",
    )
    return metadata_rows


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Fetch safe raw API samples for discovery.")
    parser.add_argument("--config", required=True, help="API discovery config path.")
    parser.add_argument("--request", required=False, help="Optional request name to fetch.")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    config = load_config(args.config)
    try:
        metadata_rows = fetch_samples(config, request_name=args.request)
    except (RuntimeError, ValueError) as exc:
        print(f"API discovery fetch failed: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    print("API sample fetch complete.")
    for metadata in metadata_rows:
        status = metadata["status_code"] if metadata["status_code"] is not None else "error"
        print(f"- {metadata['request_name']}: {status} -> {metadata['raw_output_path']}")


if __name__ == "__main__":
    main()
