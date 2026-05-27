from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any


def write_data_quality_report(audit_result: dict[str, Any], reports_dir: str | Path) -> dict[str, str]:
    output_path = Path(reports_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    json_path = output_path / "data_quality_report.json"
    md_path = output_path / "data_quality_report.md"
    issues_csv_path = output_path / "data_quality_issues.csv"

    json_path.write_text(json.dumps(audit_result, indent=2, ensure_ascii=False), encoding="utf-8-sig")
    md_path.write_text(_audit_markdown(audit_result), encoding="utf-8-sig")
    _write_issues_csv(audit_result["issues"], issues_csv_path)

    return {
        "data_quality_report_json": str(json_path),
        "data_quality_report_md": str(md_path),
        "data_quality_issues_csv": str(issues_csv_path),
    }


def write_quality_comparison(
    comparison: dict[str, Any],
    reports_dir: str | Path,
) -> dict[str, str]:
    output_path = Path(reports_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    csv_path = output_path / "training_quality_comparison.csv"
    md_path = output_path / "training_quality_comparison.md"

    with csv_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["dataset", "split", "rows", "accuracy", "log_loss", "brier_score"],
        )
        writer.writeheader()
        for dataset_name, report in comparison.items():
            for split in ("validation", "test"):
                metrics = report.get("calibrated_metrics", {}).get(split, {})
                writer.writerow(
                    {
                        "dataset": dataset_name,
                        "split": split,
                        "rows": report.get("split_counts", {}).get(split, 0),
                        "accuracy": metrics.get("accuracy", ""),
                        "log_loss": metrics.get("log_loss", ""),
                        "brier_score": metrics.get("brier_score", ""),
                    }
                )

    md_path.write_text(_comparison_markdown(comparison), encoding="utf-8-sig")
    return {
        "training_quality_comparison_csv": str(csv_path),
        "training_quality_comparison_md": str(md_path),
    }


def _write_issues_csv(issues: list[dict[str, Any]], path: Path) -> None:
    fieldnames = ["match_id", "field", "check", "issue_type", "severity", "message", "suggested_action"]
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for issue in issues:
            writer.writerow({field: issue.get(field, "") for field in fieldnames})


def _audit_markdown(audit_result: dict[str, Any]) -> str:
    summary = audit_result["summary"]
    lines = [
        "# 数据质量审计报告",
        "",
        "## 总览",
        "",
        f"- 比赛数量: {summary['row_count']}",
        f"- 问题数量: {summary['issue_count']}",
        f"- 平均数据质量分: {summary['average_quality_score']:.2f}",
        f"- 高质量比赛数量: {summary['high_quality_count']}",
        f"- 是否阻断训练: {'是' if summary.get('blocked_training') else '否'}",
        f"- 整体是否可训练: {'是' if summary.get('can_train_overall', True) else '否'}",
        "",
        "## 问题严重程度",
        "",
    ]
    for severity, count in summary["issues_by_severity"].items():
        lines.append(f"- {severity}: {count}")

    timestamp_summary = audit_result.get("timestamp_check_summary", {})
    lines.extend(["", "## 时间戳检查", ""])
    lines.append(f"- 已检查时间戳数量: {timestamp_summary.get('checked_timestamp_count', 0)}")
    lines.append(f"- 晚于比赛时间的时间戳: {timestamp_summary.get('future_timestamp_count', 0)}")
    lines.append(f"- 缺失的必需时间戳: {timestamp_summary.get('missing_required_timestamp_count', 0)}")
    lines.append(f"- 无法解析的时间戳: {timestamp_summary.get('invalid_timestamp_count', 0)}")

    source_summary = audit_result.get("source_reliability_summary", {})
    average_source_reliability = source_summary.get("average_source_reliability")
    average_source_text = "N/A" if average_source_reliability is None else f"{average_source_reliability:.3f}"
    lines.extend(["", "## 来源可靠性", ""])
    lines.append(f"- 有来源信息的比赛数量: {source_summary.get('rows_with_source', 0)}")
    lines.append(f"- 未知来源数量: {source_summary.get('unknown_source_count', 0)}")
    lines.append(f"- 平均来源可靠性: {average_source_text}")
    lines.append(f"- 来源评分权重: {source_summary.get('source_score_weight', 0.0)}")

    lines.extend(["", "## 缺失值最多的字段", ""])
    missing_items = sorted(
        audit_result["field_missing_stats"].items(),
        key=lambda item: item[1]["missing_count"],
        reverse=True,
    )
    for field, stats in missing_items[:12]:
        if stats["missing_count"] > 0:
            lines.append(f"- {field}: {stats['missing_count']} ({stats['missing_rate']:.2%})")

    lines.extend(["", "## Critical 问题示例", ""])
    for issue in audit_result.get("critical_issue_examples", []):
        lines.append(f"- {issue.get('match_id', '')} {issue.get('field', '')}: {issue.get('message', '')}")
    if not audit_result.get("critical_issue_examples"):
        lines.append("- 无")

    lines.extend(["", "## 泄漏问题示例", ""])
    for issue in audit_result.get("leakage_issue_examples", []):
        lines.append(f"- {issue.get('match_id', '')} {issue.get('field', '')}: {issue.get('message', '')}")
    if not audit_result.get("leakage_issue_examples"):
        lines.append("- 无")

    warnings = summary.get("data_quality_warnings", [])
    if warnings:
        lines.extend(["", "## 数据质量警告", ""])
        for warning in warnings:
            lines.append(f"- {warning}")

    lines.extend(["", "## 说明", ""])
    lines.append("- data_quality_score 从 100 分开始，按问题严重程度扣分。")
    lines.append("- critical 问题通常表示不能安全进入训练，例如主键缺失、日期无法解析、赛后字段被配置成特征。")
    lines.append("- high / medium 问题可以通过过滤阈值控制是否进入训练。")
    lines.append("")
    return "\n".join(lines)


def _comparison_markdown(comparison: dict[str, Any]) -> str:
    lines = ["# 全量数据 vs 高质量数据训练对比", ""]
    for dataset_name, report in comparison.items():
        lines.extend([f"## {dataset_name}", ""])
        split_counts = report.get("split_counts", {})
        lines.append(
            f"- 数据切分: train={split_counts.get('train', 0)}, "
            f"validation={split_counts.get('validation', 0)}, test={split_counts.get('test', 0)}"
        )
        for split in ("validation", "test"):
            metrics = report.get("calibrated_metrics", {}).get(split, {})
            if not metrics:
                continue
            lines.append(
                f"- {split}: accuracy={metrics['accuracy']:.4f}, "
                f"log_loss={metrics['log_loss']:.6f}, brier_score={metrics['brier_score']:.6f}"
            )
        lines.append("")
    return "\n".join(lines)
