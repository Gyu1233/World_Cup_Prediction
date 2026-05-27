from __future__ import annotations

import argparse
import json
import os
from datetime import date, datetime, timezone, timedelta
from pathlib import Path
from typing import Any, Callable

from world_cup_agent.api_discovery.budget import ApiCallBudget
from world_cup_agent.api_discovery.client import fetch_and_save
from world_cup_agent.app.config import load_config
from world_cup_agent.data.database import read_csv_rows
from world_cup_agent.data_quality.audit import audit_historical_rows
from world_cup_agent.data_quality.report import write_data_quality_report
from world_cup_agent.integrations.firo.normalize import normalize_firo_sample_batch
from world_cup_agent.integrations.firo.training_dataset import build_firo_training_dataset
from world_cup_agent.training.dataset import add_result_label, class_distribution, missing_value_stats, time_split
from world_cup_agent.training.train import train_from_config


FetchFn = Callable[[dict[str, Any], dict[str, Any]], dict[str, Any]]


def run_limited_sample(config: dict[str, Any], refresh: bool = False, fetcher: FetchFn = fetch_and_save) -> dict[str, Any]:
    raw_dir = _path(config["raw_output_dir"])
    normalized_dir = _path(config["normalized_output_dir"])
    processed_output = _path(config["processed_output"])
    reports_dir = _path(config["reports_dir"])
    raw_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    budget = ApiCallBudget(int(config.get("max_api_calls", 300)), reports_dir)
    provider = config["provider"]
    endpoints = config["endpoints"]
    start_date = _parse_date(config["start_date"])
    end_date = _parse_date(config["end_date"])
    training_config = _load_limited_training_config(config)

    candidate_ids: list[str] = []
    result_ids: list[str] = []
    match_dates: dict[str, str] = {}
    for current_date in _date_range(start_date, end_date):
        day = current_date.isoformat()
        list_endpoint = endpoints["match_list"]
        list_filename = "all_list" if "all-list" in str(list_endpoint.get("path", "")) else "list"
        list_path = raw_dir / f"{list_filename}_{day}.json"
        _fetch_or_cache(
            provider=provider,
            endpoint=list_endpoint,
            request_name=str(list_endpoint.get("name", "firo_limited_match_list")),
            params={str(list_endpoint.get("date_param", "date")): day},
            raw_output_path=list_path,
            budget=budget,
            refresh=refresh,
            fetcher=fetcher,
        )
        list_payload = _load_json(list_path)
        day_candidate_ids = _match_ids_from_list_payload(list_payload)
        candidate_ids.extend(day_candidate_ids)
        for match_id in day_candidate_ids:
            match_dates.setdefault(match_id, day)

        results_endpoint = endpoints["match_results"]
        results_path = raw_dir / f"results_{day}.json"
        result_params = {
            str(results_endpoint.get("start_date_param", "startDate")): day,
            str(results_endpoint.get("end_date_param", "endDate")): day,
        }
        _fetch_or_cache(
            provider=provider,
            endpoint=results_endpoint,
            request_name=str(results_endpoint.get("name", "firo_limited_match_results")),
            params=result_params,
            raw_output_path=results_path,
            budget=budget,
            refresh=refresh,
            fetcher=fetcher,
        )
        results_payload = _load_json(results_path)
        day_result_ids = _match_ids_from_results_payload(results_payload)
        result_ids.extend(day_result_ids)
        for match_id in day_result_ids:
            match_dates.setdefault(match_id, day)

    unique_candidates = _dedupe([*candidate_ids, *result_ids])
    selected_match_ids = _prioritized_detail_match_ids(
        unique_candidates,
        match_dates=match_dates,
        raw_dir=raw_dir,
        training_config=training_config,
        max_matches=int(config.get("max_matches", 100)),
    )
    sampled_match_ids: list[str] = []
    if _has_missing_detail(selected_match_ids, raw_dir):
        _ensure_fetch_auth_available(provider)

    for match_id in selected_match_ids:
        if not budget.can_request():
            break
        detail_started = budget.completed_calls
        _fetch_detail(
            provider=provider,
            endpoint=endpoints["odds"],
            default_name="firo_limited_odds",
            match_id=match_id,
            raw_output_path=raw_dir / f"odds_{match_id}.json",
            budget=budget,
            refresh=refresh,
            fetcher=fetcher,
        )
        _fetch_detail(
            provider=provider,
            endpoint=endpoints["football_info"],
            default_name="firo_limited_football_info",
            match_id=match_id,
            raw_output_path=raw_dir / f"football_info_{match_id}.json",
            budget=budget,
            refresh=refresh,
            fetcher=fetcher,
        )
        if budget.completed_calls > detail_started or (raw_dir / f"odds_{match_id}.json").exists():
            sampled_match_ids.append(match_id)

    normalized = normalize_firo_sample_batch(raw_dir, normalized_dir)
    dataset = build_firo_training_dataset(normalized_dir, processed_output)
    rows = read_csv_rows(processed_output) if processed_output.exists() else []
    audit_result = audit_historical_rows(rows, training_config.get("data_quality", _limited_data_quality_config()))
    audit_paths = write_data_quality_report(audit_result, reports_dir)
    audit_result["paths"] = audit_paths
    training_result = _try_training(training_config, rows)
    report_path = write_sample_run_report(
        reports_dir=reports_dir,
        budget_summary=budget.summary(),
        config=config,
        training_config=training_config,
        candidate_count=len(unique_candidates),
        sampled_match_count=len(_dedupe(sampled_match_ids)),
        normalized_counts=normalized["counts"],
        dataset_counts=dataset["counts"],
        audit_result=audit_result,
        training_result=training_result,
        rows=rows,
    )

    return {
        "budget": budget.summary(),
        "candidate_match_count": len(unique_candidates),
        "sampled_match_count": len(_dedupe(sampled_match_ids)),
        "normalized": normalized,
        "dataset": dataset,
        "audit": audit_result,
        "training": training_result,
        "report_path": str(report_path),
    }


def write_sample_run_report(
    reports_dir: Path,
    budget_summary: dict[str, Any],
    config: dict[str, Any],
    training_config: dict[str, Any],
    candidate_count: int,
    sampled_match_count: int,
    normalized_counts: dict[str, int],
    dataset_counts: dict[str, int],
    audit_result: dict[str, Any],
    training_result: dict[str, Any],
    rows: list[dict[str, str]],
) -> Path:
    reports_dir.mkdir(parents=True, exist_ok=True)
    path = reports_dir / "sample_run_report.md"
    split_summary = _dataset_split_summary(rows, training_config)
    model_config = training_config.get("model", {})
    feature_set = str(model_config.get("feature_set", "default"))
    include_market_features = bool(model_config.get("include_market_features", False))
    include_closing_market_features = bool(model_config.get("include_closing_market_features", False))
    missing = (
        missing_value_stats(
            rows,
            include_market_features=include_market_features,
            feature_set=feature_set,
            include_closing_market_features=include_closing_market_features,
        )
        if rows
        else {}
    )
    firo_native_missing = (
        missing_value_stats(
            rows,
            include_market_features=include_market_features,
            feature_set="firo_native",
            include_closing_market_features=include_closing_market_features,
        )
        if rows
        else {}
    )
    coverage = _feature_coverage(rows)
    lines = [
        "# Version 3.3 Limited Firo Sample Run",
        "",
        "## API Budget",
        "",
        f"- max_api_calls: {budget_summary['max_api_calls']}",
        f"- completed_calls: {budget_summary['completed_calls']}",
        f"- remaining_calls: {budget_summary['remaining_calls']}",
        f"- skipped_due_to_budget: {budget_summary['skipped_due_to_budget']}",
        "",
        "## Sample",
        "",
        f"- date_range: {config['start_date']} to {config['end_date']}",
        f"- candidate_matches: {candidate_count}",
        f"- sampled_detail_matches: {sampled_match_count}",
        "",
        "## Normalized Rows",
        "",
    ]
    for filename, count in sorted(normalized_counts.items()):
        lines.append(f"- {filename}: {count}")
    lines.extend(
        [
            "",
            "## Training Dataset",
            "",
            f"- training_rows: {dataset_counts['output_training_rows']}",
            f"- high_quality_rows: {audit_result['summary']['high_quality_count']}",
            f"- average_quality_score: {audit_result['summary']['average_quality_score']:.2f}",
            "",
            "## Dataset Diagnostics",
            "",
            f"- split_counts: {json.dumps(split_summary.get('split_counts', {}), ensure_ascii=False)}",
            f"- class_distribution: {json.dumps(split_summary.get('class_distribution', {}), ensure_ascii=False)}",
            f"- feature_set: {feature_set}",
            f"- include_closing_market_features: {include_closing_market_features}",
            f"- missing_value_fields: {len(missing)}",
            f"- firo_native_missing_fields: {len(firo_native_missing)}",
            f"- open_odds_coverage: {coverage['open_odds']:.2%}",
            f"- standing_features_coverage: {coverage['standing_features']:.2%}",
            f"- injury_features_coverage: {coverage['injury_features']:.2%}",
            "",
            "## Training",
            "",
            f"- success: {training_result['success']}",
        ]
    )
    if training_result["success"]:
        report = training_result["report"]
        lines.extend(
            [
                f"- validation_accuracy: {report['raw_metrics']['validation']['accuracy']:.4f}",
                f"- validation_log_loss: {report['raw_metrics']['validation']['log_loss']:.6f}",
                f"- validation_brier_score: {report['raw_metrics']['validation']['brier_score']:.6f}",
                f"- calibrated_validation_accuracy: {report['calibrated_metrics']['validation']['accuracy']:.4f}",
                f"- calibrated_validation_log_loss: {report['calibrated_metrics']['validation']['log_loss']:.6f}",
                f"- calibrated_validation_brier_score: {report['calibrated_metrics']['validation']['brier_score']:.6f}",
                f"- test_accuracy: {report['raw_metrics']['test']['accuracy']:.4f}",
                f"- test_log_loss: {report['raw_metrics']['test']['log_loss']:.6f}",
                f"- test_brier_score: {report['raw_metrics']['test']['brier_score']:.6f}",
                f"- calibrated_test_accuracy: {report['calibrated_metrics']['test']['accuracy']:.4f}",
                f"- calibrated_test_log_loss: {report['calibrated_metrics']['test']['log_loss']:.6f}",
                f"- calibrated_test_brier_score: {report['calibrated_metrics']['test']['brier_score']:.6f}",
            ]
        )
    else:
        lines.extend(
            [
                f"- failure_reason: {training_result['error']}",
                "- next_step: expand date coverage or lower max_matches only after enough completed-result rows exist.",
            ]
        )

    path.write_text("\n".join(lines) + "\n", encoding="utf-8-sig")
    return path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Fetch a budget-limited Firo historical sample and run the 3.3 pipeline.")
    parser.add_argument("--config", required=True, help="Limited historical sample config path.")
    parser.add_argument("--refresh", action="store_true", help="Re-fetch raw files that already exist.")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    result = run_limited_sample(load_config(args.config), refresh=args.refresh)
    print("Firo limited sample run complete.")
    print(f"API calls completed: {result['budget']['completed_calls']} / {result['budget']['max_api_calls']}")
    print(f"Candidate matches: {result['candidate_match_count']}")
    print(f"Sampled detail matches: {result['sampled_match_count']}")
    print(f"Training rows: {result['dataset']['counts']['output_training_rows']}")
    print(f"Report: {result['report_path']}")


def _fetch_detail(
    provider: dict[str, Any],
    endpoint: dict[str, Any],
    default_name: str,
    match_id: str,
    raw_output_path: Path,
    budget: ApiCallBudget,
    refresh: bool,
    fetcher: FetchFn,
) -> None:
    param_name = str(endpoint.get("match_id_param", "matchId"))
    _fetch_or_cache(
        provider=provider,
        endpoint=endpoint,
        request_name=str(endpoint.get("name", default_name)),
        params={param_name: match_id},
        raw_output_path=raw_output_path,
        budget=budget,
        refresh=refresh,
        fetcher=fetcher,
    )


def _fetch_or_cache(
    provider: dict[str, Any],
    endpoint: dict[str, Any],
    request_name: str,
    params: dict[str, Any],
    raw_output_path: Path,
    budget: ApiCallBudget,
    refresh: bool,
    fetcher: FetchFn,
) -> dict[str, Any] | None:
    metadata_path = raw_output_path.with_suffix(raw_output_path.suffix + ".metadata.json")
    if raw_output_path.exists() and not refresh:
        budget.record_cached(request_name, str(endpoint["path"]), params, raw_output_path, metadata_path)
        return _load_json(metadata_path)

    if not budget.require_budget(request_name, str(endpoint["path"]), params, raw_output_path):
        return None

    request_config = {
        "name": request_name,
        "method": endpoint.get("method", "GET"),
        "path": endpoint["path"],
        "params": params,
        "output": str(raw_output_path),
    }
    try:
        metadata = fetcher(provider, request_config)
    except RuntimeError:
        raise
    except Exception as exc:  # noqa: BLE001 - record and keep sampling other requests.
        metadata = _write_error_metadata(provider, request_config, raw_output_path, metadata_path, exc)
    budget.record_completed(request_name, str(endpoint["path"]), params, metadata)
    return metadata


def _write_error_metadata(
    provider: dict[str, Any],
    request_config: dict[str, Any],
    raw_output_path: Path,
    metadata_path: Path,
    exc: Exception,
) -> dict[str, Any]:
    raw_output_path.parent.mkdir(parents=True, exist_ok=True)
    raw_output_path.write_text("", encoding="utf-8")
    metadata = {
        "provider": provider.get("name", ""),
        "request_name": request_config.get("name", ""),
        "method": request_config.get("method", "GET"),
        "url": request_config.get("path", ""),
        "status_code": None,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "elapsed_ms": 0,
        "content_type": "",
        "raw_output_path": str(raw_output_path),
        "metadata_output_path": str(metadata_path),
        "error": f"{type(exc).__name__}: {exc}",
    }
    metadata_path.write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8-sig")
    return metadata


def _try_training(training_config: dict[str, Any], rows: list[dict[str, str]]) -> dict[str, Any]:
    if not rows:
        return {"success": False, "error": "No training rows were produced.", "report": None}
    try:
        return {"success": True, "error": "", "report": train_from_config(training_config)}
    except Exception as exc:  # noqa: BLE001 - small samples often cannot satisfy train/validation/test.
        return {"success": False, "error": str(exc), "report": None}


def _load_limited_training_config(config: dict[str, Any]) -> dict[str, Any]:
    training_config_path = config.get("training_config")
    if training_config_path:
        loaded = load_config(_resolve_config_path(config, str(training_config_path)))
        return _align_training_config_with_sample_config(loaded, config)
    return _training_config_from_sample_config(config)


def _align_training_config_with_sample_config(training_config: dict[str, Any], sample_config: dict[str, Any]) -> dict[str, Any]:
    aligned = dict(training_config)
    aligned["inputs"] = dict(aligned.get("inputs", {}))
    aligned["outputs"] = dict(aligned.get("outputs", {}))
    aligned["inputs"]["historical_matches"] = str(_path(sample_config["processed_output"]))
    aligned["outputs"]["reports_dir"] = str(_path(sample_config["reports_dir"]))
    return aligned


def _training_config_from_sample_config(config: dict[str, Any]) -> dict[str, Any]:
    return _align_training_config_with_sample_config({
        "inputs": {"historical_matches": str(_path(config["processed_output"]))},
        "outputs": {
            "model_path": "artifacts/models/version3_3_firo_native_baseline.joblib",
            "reports_dir": str(_path(config["reports_dir"])),
        },
        "training": {
            "train_until": "2021-12-31",
            "validation_until": "2023-12-31",
            "test_after": "2024-01-01",
        },
        "model": {
            "type": "multinomial_logistic_regression",
            "version": "version3_3_firo_native",
            "imputer_strategy": "median",
            "feature_set": "firo_native",
            "include_market_features": True,
            "include_closing_market_features": False,
            "max_iter": 1000,
            "random_state": 42,
        },
        "calibration": {"method": "sigmoid"},
        "data_quality": _limited_data_quality_config(),
    }, config)


def _limited_data_quality_config() -> dict[str, Any]:
    return {
        "enabled": True,
        "min_quality_score": 80,
        "exclude_critical": True,
        "include_market_features": True,
        "require_timestamps": False,
        "block_on_critical": False,
        "allow_leakage_override": False,
        "default_source_reliability": 0.6,
        "source_score_weight": 0.0,
        "filter_training_data": True,
        "compare_full_vs_high_quality": False,
        "required_fields": [
            "match_id",
            "match_date",
            "competition",
            "season",
            "home_team",
            "away_team",
            "neutral_site",
            "home_goals",
            "away_goals",
        ],
        "source_reliability": {"firo": 0.9, "unknown": 0.6},
    }


def _dataset_split_summary(rows: list[dict[str, str]], training_config: dict[str, Any]) -> dict[str, Any]:
    if not rows:
        return {"split_counts": {}, "class_distribution": {}}
    try:
        labeled_rows = [add_result_label(row) for row in rows]
        split_config = training_config["training"]
        splits = time_split(
            labeled_rows,
            str(split_config["train_until"]),
            str(split_config["validation_until"]),
            str(split_config["test_after"]),
        )
        return {
            "split_counts": {name: len(split_rows) for name, split_rows in splits.items()},
            "class_distribution": {name: class_distribution(split_rows) for name, split_rows in splits.items()},
        }
    except Exception as exc:  # noqa: BLE001
        return {"split_counts": {}, "class_distribution": {}, "error": str(exc)}


def _feature_coverage(rows: list[dict[str, str]]) -> dict[str, float]:
    total = len(rows)
    if total == 0:
        return {"open_odds": 0.0, "standing_features": 0.0, "injury_features": 0.0}

    return {
        "open_odds": _coverage_rate(rows, ("home_odds_open", "draw_odds_open", "away_odds_open"), odds_only=True),
        "standing_features": _coverage_rate(
            rows,
            ("home_standing_points", "away_standing_points", "home_standing_rank", "away_standing_rank"),
        ),
        "injury_features": _coverage_rate(rows, ("home_injury_score", "away_injury_score")),
    }


def _coverage_rate(rows: list[dict[str, str]], fields: tuple[str, ...], odds_only: bool = False) -> float:
    present = 0
    for row in rows:
        if all(_has_valid_value(row.get(field), odds_only=odds_only) for field in fields):
            present += 1
    return present / len(rows)


def _has_valid_value(value: Any, odds_only: bool = False) -> bool:
    text = _clean(value)
    if not text:
        return False
    if not odds_only:
        return True
    try:
        return float(text) > 1
    except ValueError:
        return False


def _match_ids_from_list_payload(payload: Any) -> list[str]:
    ids = []
    data = payload.get("data") if isinstance(payload, dict) else []
    for item in data if isinstance(data, list) else []:
        match_main = item.get("matchMain") or {}
        match_id = _clean(match_main.get("matchId"))
        if match_id:
            ids.append(match_id)
    return ids


def _match_ids_from_results_payload(payload: Any) -> list[str]:
    ids = []
    data = payload.get("data") if isinstance(payload, dict) else {}
    results = data.get("results") if isinstance(data, dict) else []
    for item in results if isinstance(results, list) else []:
        match_id = _clean(item.get("matchId"))
        if match_id:
            ids.append(match_id)
    return ids


def _date_range(start: date, end: date) -> list[date]:
    days = []
    current = start
    while current <= end:
        days.append(current)
        current += timedelta(days=1)
    return days


def _parse_date(value: Any) -> date:
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value)[:10])


def _dedupe(values: list[str]) -> list[str]:
    return list(dict.fromkeys(value for value in values if value))


def _path(value: Any) -> Path:
    path = Path(str(value))
    return path if path.is_absolute() else Path.cwd() / path


def _resolve_config_path(config: dict[str, Any], value: str) -> Path:
    path = Path(value)
    if path.is_absolute():
        return path
    cwd_path = Path.cwd() / path
    if cwd_path.exists():
        return cwd_path
    config_dir = config.get("_config_dir")
    return Path(config_dir) / path if config_dir else cwd_path


def _load_json(path: Path) -> Any:
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError:
        return None


def _clean(value: Any) -> str:
    return "" if value is None else str(value).strip()


def _prioritized_detail_match_ids(
    match_ids: list[str],
    match_dates: dict[str, str],
    raw_dir: Path,
    training_config: dict[str, Any],
    max_matches: int,
) -> list[str]:
    train_until = _parse_date(training_config["training"]["train_until"])

    def sort_key(match_id: str) -> tuple[int, str, str]:
        match_date = _parse_date(match_dates.get(match_id)) if match_dates.get(match_id) else date.min
        missing_detail = not (raw_dir / f"odds_{match_id}.json").exists() or not (
            raw_dir / f"football_info_{match_id}.json"
        ).exists()
        validation_or_test = match_date > train_until
        if validation_or_test and missing_detail:
            priority = 0
        elif validation_or_test:
            priority = 1
        elif missing_detail:
            priority = 2
        else:
            priority = 3
        return (priority, match_date.isoformat(), match_id)

    return sorted(match_ids, key=sort_key)[:max_matches]


def _has_missing_detail(match_ids: list[str], raw_dir: Path) -> bool:
    for match_id in match_ids:
        if not (raw_dir / f"odds_{match_id}.json").exists():
            return True
        if not (raw_dir / f"football_info_{match_id}.json").exists():
            return True
    return False


def _ensure_fetch_auth_available(provider: dict[str, Any]) -> None:
    auth = provider.get("auth", {}) or {}
    auth_type = auth.get("type", "none")
    missing: list[str] = []
    if auth_type == "rsa_sha256_headers":
        for env_name in (
            str(auth.get("api_key_env") or provider.get("api_key_env") or "FIRO_API_KEY"),
            str(auth.get("private_key_env") or "FIRO_PRIVATE_KEY"),
        ):
            if not os.environ.get(env_name):
                missing.append(env_name)
    elif auth_type == "custom_headers":
        for header_config in auth.get("headers", []):
            env_name = str(header_config["env"])
            if not os.environ.get(env_name):
                missing.append(env_name)
    elif auth_type == "custom_query_params":
        for param_config in auth.get("params", []):
            env_name = str(param_config["env"])
            if not os.environ.get(env_name):
                missing.append(env_name)
    elif auth_type in {"bearer", "api_key_header", "query_param"}:
        env_name = str(provider.get("api_key_env") or auth.get("api_key_env") or "")
        if not env_name or not os.environ.get(env_name):
            missing.append(env_name or "api_key_env")

    if missing:
        joined = ", ".join(dict.fromkeys(missing))
        raise RuntimeError(f"Cannot fetch missing Firo detail data because required environment variables are missing: {joined}")


if __name__ == "__main__":
    main()
