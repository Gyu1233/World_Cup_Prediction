from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any


CSV_FIELD_LABELS = {
    "match_id": "比赛编号",
    "kickoff": "开赛时间",
    "home_team": "主队",
    "away_team": "客队",
    "outcome": "投注结果",
    "odds": "下注赔率",
    "closing_odds": "收盘赔率",
    "clv": "收盘线价值",
    "model_probability": "模型概率",
    "market_probability": "去水后市场概率",
    "confidence_factor": "置信因子",
    "raw_edge": "原始优势",
    "adjusted_edge": "调整后优势",
    "kelly_fraction": "完整凯利比例",
    "fractional_kelly": "分数凯利比例",
    "uncapped_stake": "未限额下注额",
    "stake": "最终下注额",
    "max_stake": "单注最大限额",
    "actual_result": "实际赛果",
    "won": "是否命中",
    "profit": "盈亏",
    "bankroll_before": "下注前本金",
    "bankroll_after": "结算后本金",
    "roi": "单注投资回报率",
    "implied_probability": "原始隐含概率",
    "overround": "博彩公司水位",
    "eligible": "是否符合下注规则",
    "decision": "投注决策",
    "selected_profit": "本场选中下注盈亏",
}

SUMMARY_FIELD_LABELS = {
    "initial_bankroll": "初始本金",
    "final_bankroll": "最终本金",
    "total_staked": "总下注额",
    "total_profit": "总盈亏",
    "roi": "投资回报率",
    "number_of_bets": "下注次数",
    "win_rate": "命中率",
    "average_clv": "平均收盘线价值",
    "brier_score": "Brier评分",
    "log_loss": "Log Loss",
    "max_drawdown": "最大回撤",
}

VALUE_LABELS = {
    "home_win": "主胜",
    "draw": "平局",
    "away_win": "客胜",
    "bet": "下注",
    "no_bet": "不下注",
    True: "是",
    False: "否",
}


def write_backtest_outputs(result: dict[str, Any], output_dir: str | Path) -> dict[str, str]:
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    bets_csv = output_path / "bets.csv"
    decisions_csv = output_path / "decisions.csv"
    summary_json = output_path / "summary.json"
    summary_md = output_path / "summary.md"

    _write_csv(bets_csv, result["bets"])
    _write_csv(decisions_csv, result["decisions"])
    summary_json.write_text(
        json.dumps(_translate_summary(result["summary"]), indent=2, ensure_ascii=False),
        encoding="utf-8-sig",
    )
    summary_md.write_text(_summary_markdown(result["summary"]), encoding="utf-8-sig")

    return {
        "bets_csv": str(bets_csv),
        "decisions_csv": str(decisions_csv),
        "summary_json": str(summary_json),
        "summary_md": str(summary_md),
    }


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8-sig")
        return

    fieldnames = list(rows[0].keys())
    translated_fieldnames = [CSV_FIELD_LABELS.get(field, field) for field in fieldnames]
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=translated_fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {
                    CSV_FIELD_LABELS.get(field, field): _translate_value(row.get(field))
                    for field in fieldnames
                }
            )


def _summary_markdown(summary: dict[str, Any]) -> str:
    average_clv = summary["average_clv"]
    average_clv_text = "N/A" if average_clv is None else f"{average_clv:.4%}"
    return "\n".join(
        [
            "# 回测报告",
            "",
            f"- 初始本金: {summary['initial_bankroll']:.2f}",
            f"- 最终本金: {summary['final_bankroll']:.2f}",
            f"- 总下注额: {summary['total_staked']:.2f}",
            f"- 总盈亏: {summary['total_profit']:.2f}",
            f"- 投资回报率: {summary['roi']:.4%}",
            f"- 下注次数: {summary['number_of_bets']}",
            f"- 命中率: {summary['win_rate']:.4%}",
            f"- 平均收盘线价值: {average_clv_text}",
            f"- Brier评分: {summary['brier_score']:.6f}",
            f"- Log Loss: {summary['log_loss']:.6f}",
            f"- 最大回撤: {summary['max_drawdown']:.4%}",
            "",
        ]
    )


def _translate_summary(summary: dict[str, Any]) -> dict[str, Any]:
    return {
        SUMMARY_FIELD_LABELS.get(field, field): _translate_value(value)
        for field, value in summary.items()
    }


def _translate_value(value: Any) -> Any:
    return VALUE_LABELS.get(value, value)
