from __future__ import annotations

from pathlib import Path
from typing import Any


def save_model(model: Any, path: str | Path) -> str:
    _require_joblib()
    import joblib

    model_path = Path(path)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, model_path)
    return str(model_path)


def load_model(path: str | Path) -> Any:
    _require_joblib()
    import joblib

    return joblib.load(Path(path))


def _require_joblib() -> None:
    try:
        import joblib  # noqa: F401
    except ImportError as exc:
        raise RuntimeError(
            "Loading Version 2 models requires joblib. Install dependencies with "
            "`python -m pip install -r requirements.txt`."
        ) from exc
