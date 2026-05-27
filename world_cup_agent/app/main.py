from __future__ import annotations

import argparse

from world_cup_agent.app.config import load_config
from world_cup_agent.backtest.engine import run_backtest
from world_cup_agent.backtest.report import write_backtest_outputs


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="运行世界杯投注回测决策引擎。")
    parser.add_argument("--config", required=True, help="配置文件路径，支持 YAML 或 JSON。")
    parser.add_argument(
        "--model",
        required=False,
        help="可选：Version 2 训练好的模型文件。提供后将用模型生成概率，跳过 predictions.csv。",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()
    config = load_config(args.config)
    result = run_backtest(config, model_path=args.model)
    output_paths = write_backtest_outputs(result, config["outputs"]["dir"])

    print("回测完成。")
    print(f"下注明细: {output_paths['bets_csv']}")
    print(f"预测与决策明细: {output_paths['decisions_csv']}")
    print(f"汇总 JSON: {output_paths['summary_json']}")
    print(f"Markdown 回测报告: {output_paths['summary_md']}")


if __name__ == "__main__":
    main()
