from __future__ import annotations

import csv
from pathlib import Path
from typing import Any


def logistic_regression_feature_importance(model: Any) -> list[dict[str, Any]]:
    classifier = model.pipeline.named_steps["classifier"]
    rows: list[dict[str, Any]] = []
    for class_index, class_name in enumerate(classifier.classes_):
        coefficients = classifier.coef_[class_index]
        for feature_name, coefficient in zip(model.feature_names, coefficients):
            rows.append(
                {
                    "class": class_name,
                    "feature": feature_name,
                    "coefficient": float(coefficient),
                    "direction": "positive" if coefficient >= 0 else "negative",
                    "abs_coefficient": abs(float(coefficient)),
                }
            )
    return sorted(rows, key=lambda row: (row["class"], -row["abs_coefficient"]))


def write_feature_importance(rows: list[dict[str, Any]], output_dir: str | Path) -> dict[str, str]:
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    csv_path = output_path / "feature_importance.csv"
    md_path = output_path / "feature_importance.md"

    with csv_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["class", "feature", "coefficient", "direction", "abs_coefficient"],
        )
        writer.writeheader()
        writer.writerows(rows)

    md_path.write_text(_feature_importance_markdown(rows), encoding="utf-8-sig")
    return {"feature_importance_csv": str(csv_path), "feature_importance_md": str(md_path)}


def _feature_importance_markdown(rows: list[dict[str, Any]], top_n: int = 8) -> str:
    lines = ["# 特征重要性报告", ""]
    classes = []
    for row in rows:
        if row["class"] not in classes:
            classes.append(row["class"])

    for class_name in classes:
        class_rows = [row for row in rows if row["class"] == class_name]
        positive = sorted(
            [row for row in class_rows if row["coefficient"] >= 0],
            key=lambda row: row["coefficient"],
            reverse=True,
        )[:top_n]
        negative = sorted(
            [row for row in class_rows if row["coefficient"] < 0],
            key=lambda row: row["coefficient"],
        )[:top_n]

        lines.extend([f"## {class_name}", "", "### 正向特征", ""])
        for row in positive:
            lines.append(f"- {row['feature']}: {row['coefficient']:.6f}")
        lines.extend(["", "### 负向特征", ""])
        for row in negative:
            lines.append(f"- {row['feature']}: {row['coefficient']:.6f}")
        lines.append("")

    return "\n".join(lines)
