from __future__ import annotations

import argparse

from world_cup_agent.integrations.firo.normalize import normalize_firo_raw, normalize_firo_sample_batch


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Normalize FiroApi raw JSON into internal CSV schemas.")
    parser.add_argument("--raw-dir", required=True, help="Directory containing Firo raw JSON files.")
    parser.add_argument("--output-dir", required=True, help="Directory for normalized CSV outputs.")
    parser.add_argument(
        "--batch-sample",
        action="store_true",
        help="Normalize limited-sample batch files such as all_list_DATE.json and odds_MATCHID.json.",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()
    result = (
        normalize_firo_sample_batch(args.raw_dir, args.output_dir)
        if args.batch_sample
        else normalize_firo_raw(args.raw_dir, args.output_dir)
    )
    print("Firo normalization complete.")
    for filename, path in result["paths"].items():
        print(f"- {filename}: {result['counts'][filename]} rows -> {path}")


if __name__ == "__main__":
    main()
