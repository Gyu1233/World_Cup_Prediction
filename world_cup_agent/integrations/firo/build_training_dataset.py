from __future__ import annotations

import argparse

from world_cup_agent.integrations.firo.training_dataset import build_firo_training_dataset


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Build Firo historical training matches from normalized CSV files.")
    parser.add_argument("--input-dir", required=True, help="Directory containing normalized Firo CSV files.")
    parser.add_argument("--output", required=True, help="Output CSV path for historical training matches.")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    result = build_firo_training_dataset(args.input_dir, args.output)
    counts = result["counts"]

    print("Firo training dataset build complete.")
    print(f"matches input rows: {counts['matches_input_rows']}")
    print(f"results input rows: {counts['results_input_rows']}")
    print(f"odds input rows: {counts['odds_input_rows']}")
    print(f"output training rows: {counts['output_training_rows']}")
    print(f"skipped missing result rows: {counts['skipped_missing_result']}")
    print(f"skipped missing match_id rows: {counts['skipped_missing_match_id']}")
    print(f"output: {result['paths']['output']}")


if __name__ == "__main__":
    main()
