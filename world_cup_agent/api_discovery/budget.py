from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class ApiCallBudget:
    def __init__(self, max_api_calls: int, reports_dir: str | Path) -> None:
        self.max_api_calls = int(max_api_calls)
        self.reports_dir = Path(reports_dir)
        self.manifest_path = self.reports_dir / "api_call_manifest.json"
        self.planned_calls = 0
        self.completed_calls = 0
        self.skipped_due_to_budget = 0
        self.records: list[dict[str, Any]] = []
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        self.write_manifest()

    def can_request(self) -> bool:
        return self.completed_calls < self.max_api_calls

    def require_budget(self, request_name: str, endpoint: str, params: dict[str, Any], raw_output_path: str | Path) -> bool:
        self.planned_calls += 1
        if self.can_request():
            return True

        self.skipped_due_to_budget += 1
        self.records.append(
            self._record(
                request_name=request_name,
                endpoint=endpoint,
                params=params,
                raw_output_path=raw_output_path,
                metadata_output_path="",
                status_code=None,
                fetched_at=datetime.now(timezone.utc).isoformat(),
                error="Skipped because API call budget is exhausted.",
                skipped_due_to_budget=True,
            )
        )
        self.write_manifest()
        return False

    def record_completed(
        self,
        request_name: str,
        endpoint: str,
        params: dict[str, Any],
        metadata: dict[str, Any],
    ) -> None:
        self.completed_calls += 1
        self.records.append(
            self._record(
                request_name=request_name,
                endpoint=endpoint,
                params=params,
                raw_output_path=metadata.get("raw_output_path", ""),
                metadata_output_path=metadata.get("metadata_output_path", ""),
                status_code=metadata.get("status_code"),
                fetched_at=metadata.get("fetched_at", ""),
                error=metadata.get("error"),
            )
        )
        self.write_manifest()

    def record_cached(
        self,
        request_name: str,
        endpoint: str,
        params: dict[str, Any],
        raw_output_path: str | Path,
        metadata_output_path: str | Path,
    ) -> None:
        self.records.append(
            self._record(
                request_name=request_name,
                endpoint=endpoint,
                params=params,
                raw_output_path=raw_output_path,
                metadata_output_path=metadata_output_path,
                status_code=None,
                fetched_at="",
                error=None,
                cached=True,
            )
        )
        self.write_manifest()

    def summary(self) -> dict[str, Any]:
        return {
            "max_api_calls": self.max_api_calls,
            "planned_calls": self.planned_calls,
            "completed_calls": self.completed_calls,
            "remaining_calls": max(0, self.max_api_calls - self.completed_calls),
            "skipped_due_to_budget": self.skipped_due_to_budget,
            "manifest_path": str(self.manifest_path),
        }

    def write_manifest(self) -> None:
        self.manifest_path.write_text(
            json.dumps(
                {
                    "max_api_calls": self.max_api_calls,
                    "planned_calls": self.planned_calls,
                    "completed_calls": self.completed_calls,
                    "skipped_due_to_budget": self.skipped_due_to_budget,
                    "requests": self.records,
                },
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8-sig",
        )

    def _record(
        self,
        request_name: str,
        endpoint: str,
        params: dict[str, Any],
        raw_output_path: str | Path,
        metadata_output_path: str | Path,
        status_code: Any,
        fetched_at: str,
        error: Any,
        cached: bool = False,
        skipped_due_to_budget: bool = False,
    ) -> dict[str, Any]:
        return {
            "request_name": request_name,
            "endpoint": endpoint,
            "params": dict(params),
            "raw_output_path": str(raw_output_path),
            "metadata_output_path": str(metadata_output_path),
            "status_code": status_code,
            "fetched_at": fetched_at,
            "error": error,
            "cached": cached,
            "skipped_due_to_budget": skipped_due_to_budget,
        }
