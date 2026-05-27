from __future__ import annotations

import argparse
import csv
import inspect
import json
from pathlib import Path
from typing import Any

from world_cup_agent.app.config import load_config
from world_cup_agent.data.normalize import OUTCOMES
from world_cup_agent.data_quality.audit import audit_historical_rows
from world_cup_agent.data_quality.report import write_data_quality_report, write_quality_comparison
from world_cup_agent.data_quality.scoring import filter_by_quality
from world_cup_agent.models.model_registry import save_model
from world_cup_agent.models.trained_probability_model import TrainedProbabilityModel
from world_cup_agent.training.calibration import ProbabilityCalibrator
from world_cup_agent.training.dataset import (
    class_distribution,
    labels,
    load_historical_matches,
    missing_value_stats,
    time_split,
)
from world_cup_agent.training.evaluate import evaluate_probabilities
from world_cup_agent.training.feature_importance import (
    logistic_regression_feature_importance,
    write_feature_importance,
)
from world_cup_agent.training.features import rows_to_matrix


def train_from_config(config: dict[str, Any]) -> dict[str, Any]:
    outputs = config.get("outputs", {})
    rows = load_historical_matches(config["inputs"]["historical_matches"])

    audit_result = None
    data_quality_paths: dict[str, str] = {}
    data_quality_config = config.get("data_quality", {})
    if data_quality_config.get("enabled", False):
        audit_result = audit_historical_rows(rows, data_quality_config)
        data_quality_paths = write_data_quality_report(
            audit_result,
            outputs.get("reports_dir", "artifacts/reports"),
        )
        _raise_if_training_blocked(audit_result, data_quality_paths)

        if data_quality_config.get("compare_full_vs_high_quality", False):
            min_score = float(data_quality_config.get("min_quality_score", 80))
            high_quality_rows = filter_by_quality(
                rows,
                audit_result["match_quality_scores"],
                min_score=min_score,
                exclude_critical=bool(data_quality_config.get("exclude_critical", True)),
                issues=audit_result["issues"],
            )
            comparison = {
                "all_data": _train_core(rows, config)["report"],
                "high_quality_data": _train_core(high_quality_rows, config)["report"],
            }
            data_quality_paths.update(
                write_quality_comparison(comparison, outputs.get("reports_dir", "artifacts/reports"))
            )

        if data_quality_config.get("filter_training_data", False):
            min_score = float(data_quality_config.get("min_quality_score", 80))
            rows = filter_by_quality(
                rows,
                audit_result["match_quality_scores"],
                min_score=min_score,
                exclude_critical=bool(data_quality_config.get("exclude_critical", True)),
                issues=audit_result["issues"],
            )

    trained = _train_core(rows, config)
    train_model = trained["model"]
    report = trained["report"]
    if audit_result is not None:
        report["data_quality"] = audit_result["summary"]

    model_path = save_model(train_model, outputs.get("model_path", "artifacts/models/version2_baseline.joblib"))
    report_paths = _write_training_reports(
        report=report,
        feature_importance_rows=logistic_regression_feature_importance(train_model),
        reports_dir=outputs.get("reports_dir", "artifacts/reports"),
    )
    report["paths"] = {"model": model_path, **report_paths, **data_quality_paths}
    return report


def _train_core(rows: list[dict[str, Any]], config: dict[str, Any]) -> dict[str, Any]:
    _require_sklearn()
    from sklearn.impute import SimpleImputer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler

    training_config = config["training"]
    model_config = config.get("model", {})
    calibration_config = config.get("calibration", {})

    include_market_features = bool(model_config.get("include_market_features", False))
    feature_set = str(model_config.get("feature_set", "default"))
    include_closing_market_features = bool(model_config.get("include_closing_market_features", False))
    splits = time_split(
        rows,
        train_until=str(training_config["train_until"]),
        validation_until=str(training_config["validation_until"]),
        test_after=str(training_config["test_after"]),
    )

    train_rows = splits["train"]
    validation_rows = splits["validation"]
    test_rows = splits["test"]
    _validate_splits(train_rows, validation_rows, test_rows)

    x_train, feature_names = rows_to_matrix(
        train_rows,
        include_market_features=include_market_features,
        feature_set=feature_set,
        include_closing_market_features=include_closing_market_features,
    )
    x_validation, _ = rows_to_matrix(
        validation_rows,
        include_market_features=include_market_features,
        feature_set=feature_set,
        include_closing_market_features=include_closing_market_features,
    )
    x_test, _ = rows_to_matrix(
        test_rows,
        include_market_features=include_market_features,
        feature_set=feature_set,
        include_closing_market_features=include_closing_market_features,
    )

    y_train = labels(train_rows)
    y_validation = labels(validation_rows)
    y_test = labels(test_rows)

    classifier_args = {
        "max_iter": int(model_config.get("max_iter", 1000)),
        "random_state": int(model_config.get("random_state", 42)),
    }
    if "multi_class" in inspect.signature(LogisticRegression).parameters:
        classifier_args["multi_class"] = "multinomial"

    pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy=str(model_config.get("imputer_strategy", "median")))),
            ("scaler", StandardScaler()),
            ("classifier", LogisticRegression(**classifier_args)),
        ]
    )
    pipeline.fit(x_train, y_train)

    raw_validation = _predict_probability_dicts(pipeline, x_validation)
    raw_test = _predict_probability_dicts(pipeline, x_test)
    raw_metrics = {
        "validation": evaluate_probabilities(y_validation, raw_validation),
        "test": evaluate_probabilities(y_test, raw_test),
    }

    calibrator = ProbabilityCalibrator(method=str(calibration_config.get("method", "sigmoid")))
    calibrator.fit(
        raw_validation,
        y_validation,
        match_ids=[row["match_id"] for row in validation_rows],
    )

    calibrated_validation = calibrator.transform(raw_validation)
    calibrated_test = calibrator.transform(raw_test)

    train_model = TrainedProbabilityModel(
        pipeline=pipeline,
        feature_names=feature_names,
        include_market_features=include_market_features,
        feature_set=feature_set,
        include_closing_market_features=include_closing_market_features,
        calibrator=calibrator,
        metadata={
            "version": str(model_config.get("version", "version2_baseline")),
            "model_type": "multinomial_logistic_regression",
            "calibration_method": calibrator.method,
            "feature_set": feature_set,
            "include_market_features": include_market_features,
            "include_closing_market_features": include_closing_market_features,
            "train_until": training_config["train_until"],
            "validation_until": training_config["validation_until"],
            "test_after": training_config["test_after"],
        },
    )

    report = {
        "model": train_model.metadata,
        "split_counts": {
            "train": len(train_rows),
            "validation": len(validation_rows),
            "test": len(test_rows),
        },
        "class_distribution": {
            "train": class_distribution(train_rows),
            "validation": class_distribution(validation_rows),
            "test": class_distribution(test_rows),
        },
        "missing_values": missing_value_stats(
            rows,
            include_market_features=include_market_features,
            feature_set=feature_set,
            include_closing_market_features=include_closing_market_features,
        ),
        "raw_metrics": {
            "train": evaluate_probabilities(y_train, _predict_probability_dicts(pipeline, x_train)),
            **raw_metrics,
        },
        "calibrated_metrics": {
            "validation": evaluate_probabilities(y_validation, calibrated_validation),
            "test": evaluate_probabilities(y_test, calibrated_test),
        },
        "calibrator_fitted_match_ids": calibrator.fitted_match_ids,
    }

    return {"model": train_model, "report": report}


def _raise_if_training_blocked(audit_result: dict[str, Any], paths: dict[str, str]) -> None:
    summary = audit_result["summary"]
    if not summary.get("blocked_training", False):
        return

    critical_count = summary.get("critical_issue_count", 0)
    leakage_count = summary.get("leakage_critical_issue_count", 0)
    report_path = paths.get("data_quality_report_md") or paths.get("data_quality_report_json") or "N/A"
    raise RuntimeError(
        "Data quality audit blocked training: "
        f"{critical_count} critical issue(s), "
        f"leakage critical issue(s): {leakage_count}. "
        f"Review report: {report_path}"
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="训练 Version 2 历史概率模型。")
    parser.add_argument("--config", required=True, help="训练配置文件路径，支持 YAML 或 JSON。")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    config = load_config(args.config)
    report = train_from_config(config)

    print("Version 2 训练完成。")
    print(f"模型文件: {report['paths']['model']}")
    print(f"训练报告 JSON: {report['paths']['training_report_json']}")
    print(f"训练报告 Markdown: {report['paths']['training_report_md']}")
    print(f"特征重要性 CSV: {report['paths']['feature_importance_csv']}")
    print(f"特征重要性 Markdown: {report['paths']['feature_importance_md']}")


def _predict_probability_dicts(pipeline: Any, matrix: list[list[float | None]]) -> list[dict[str, float]]:
    probabilities = pipeline.predict_proba(matrix)
    classes = list(pipeline.named_steps["classifier"].classes_)
    rows = []
    for values in probabilities:
        probability_row = {outcome: 0.0 for outcome in OUTCOMES}
        for class_name, probability in zip(classes, values):
            probability_row[str(class_name)] = float(probability)
        total = sum(probability_row.values())
        rows.append({outcome: probability_row[outcome] / total for outcome in OUTCOMES})
    return rows


def _validate_splits(
    train_rows: list[dict[str, Any]],
    validation_rows: list[dict[str, Any]],
    test_rows: list[dict[str, Any]],
) -> None:
    if not train_rows:
        raise ValueError("Training split is empty.")
    if not validation_rows:
        raise ValueError("Validation split is empty. Calibration needs validation data.")
    if not test_rows:
        raise ValueError("Test split is empty.")


def _write_training_reports(
    report: dict[str, Any],
    feature_importance_rows: list[dict[str, Any]],
    reports_dir: str,
) -> dict[str, str]:
    reports_path = Path(reports_dir)
    reports_path.mkdir(parents=True, exist_ok=True)
    json_path = reports_path / "training_report.json"
    md_path = reports_path / "training_report.md"
    missing_csv_path = reports_path / "missing_values.csv"

    json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8-sig")
    md_path.write_text(_training_report_markdown(report), encoding="utf-8-sig")
    _write_missing_values_csv(report["missing_values"], missing_csv_path)
    feature_paths = write_feature_importance(feature_importance_rows, reports_path)

    return {
        "training_report_json": str(json_path),
        "training_report_md": str(md_path),
        "missing_values_csv": str(missing_csv_path),
        **feature_paths,
    }


def _write_missing_values_csv(missing_values: dict[str, dict[str, float]], path: Path) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["feature", "missing_count", "missing_rate"])
        writer.writeheader()
        for feature, stats in missing_values.items():
            writer.writerow({"feature": feature, **stats})


def _training_report_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Version 2 训练评估报告",
        "",
        "## 数据切分",
        "",
        f"- 训练集: {report['split_counts']['train']}",
        f"- 验证集: {report['split_counts']['validation']}",
        f"- 测试集: {report['split_counts']['test']}",
        "",
        "## 校准前后指标",
        "",
    ]
    for split in ("validation", "test"):
        raw = report["raw_metrics"][split]
        calibrated = report["calibrated_metrics"][split]
        lines.extend(
            [
                f"### {split}",
                "",
                f"- 校准前 accuracy: {raw['accuracy']:.4f}",
                f"- 校准前 log loss: {raw['log_loss']:.6f}",
                f"- 校准前 brier score: {raw['brier_score']:.6f}",
                f"- 校准后 accuracy: {calibrated['accuracy']:.4f}",
                f"- 校准后 log loss: {calibrated['log_loss']:.6f}",
                f"- 校准后 brier score: {calibrated['brier_score']:.6f}",
                "",
            ]
        )
    lines.extend(
        [
            "## 说明",
            "",
            "- 主模型默认不使用赔率特征，避免污染后续 edge 计算。",
            "- 校准器只在验证集上 fit，测试集只用于最终评估。",
            "- 缺失值由 sklearn Pipeline 内的 SimpleImputer 按配置策略填充。",
            "",
        ]
    )
    return "\n".join(lines)


def _require_sklearn() -> None:
    try:
        import sklearn  # noqa: F401
    except ImportError as exc:
        raise RuntimeError(
            "Version 2 training requires scikit-learn. Install dependencies with "
            "`python -m pip install -r requirements.txt`."
        ) from exc


if __name__ == "__main__":
    main()
