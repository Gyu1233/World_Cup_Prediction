from __future__ import annotations

import json
import os
import base64
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urljoin, urlparse, urlunparse, parse_qsl
from urllib.request import Request, urlopen


SENSITIVE_KEY_NAMES = {"api_key", "apikey", "key", "token", "authorization", "x-api-key"}
REDACTED = "[REDACTED]"


def get_api_key(provider: dict[str, Any]) -> str | None:
    auth = provider.get("auth", {}) or {}
    if auth.get("type", "none") == "none":
        return None

    env_name = provider.get("api_key_env")
    if not env_name:
        raise RuntimeError("provider.api_key_env is required when auth.type is not none")
    value = os.environ.get(str(env_name))
    if not value:
        raise RuntimeError(f"Missing API key environment variable: {env_name}")
    return value


def get_env_secret(env_name: str | None, label: str) -> str:
    if not env_name:
        raise RuntimeError(f"{label} environment variable name is required")
    value = os.environ.get(str(env_name))
    if not value:
        raise RuntimeError(f"Missing {label} environment variable: {env_name}")
    return value


def build_request(provider: dict[str, Any], request_config: dict[str, Any]) -> dict[str, Any]:
    auth = provider.get("auth", {}) or {}
    auth_type = auth.get("type", "none")
    api_key = None if auth_type in {"none", "custom_headers", "custom_query_params", "rsa_sha256_headers"} else get_api_key(provider)
    method = str(request_config.get("method", "GET")).upper()
    params = dict(request_config.get("params") or {})
    params.update(build_dynamic_params(request_config.get("dynamic_params") or {}))
    headers = dict(request_config.get("headers") or {})

    if auth_type == "bearer":
        header_name = str(auth.get("header", "Authorization"))
        headers[header_name] = f"Bearer {api_key}"
    elif auth_type == "api_key_header":
        header_name = str(auth.get("header", "x-api-key"))
        headers[header_name] = str(api_key)
    elif auth_type == "query_param":
        param_name = str(auth.get("param", "api_key"))
        params[param_name] = str(api_key)
    elif auth_type == "custom_headers":
        secrets = []
        for header_config in auth.get("headers", []):
            header_name = str(header_config["name"])
            env_name = str(header_config["env"])
            secret = get_env_secret(env_name, header_name)
            headers[header_name] = secret
            secrets.append(secret)
        api_key = None
    elif auth_type == "custom_query_params":
        secrets = []
        for param_config in auth.get("params", []):
            param_name = str(param_config["name"])
            env_name = str(param_config["env"])
            secret = get_env_secret(env_name, param_name)
            params[param_name] = secret
            secrets.append(secret)
        api_key = None
    elif auth_type == "rsa_sha256_headers":
        api_key_env = str(auth.get("api_key_env") or provider.get("api_key_env") or "FIRO_API_KEY")
        private_key_env = str(auth.get("private_key_env") or "FIRO_PRIVATE_KEY")
        api_key_secret = get_env_secret(api_key_env, "apiKey")
        private_key_secret = get_env_secret(private_key_env, "privateKey")
        timestamp_param = str(auth.get("timestamp_param", "timestamp"))
        timestamp = int(params.pop(timestamp_param, int(time.time() * 1000)))
        string_to_sign = build_string_to_sign(api_key_secret, params, timestamp)
        signature = generate_rsa_sha256_signature(private_key_secret, string_to_sign)
        headers[str(auth.get("api_key_header", "X-API-Key"))] = api_key_secret
        headers[str(auth.get("timestamp_header", "X-Timestamp"))] = str(timestamp)
        headers[str(auth.get("signature_header", "X-Signature"))] = signature
        headers.setdefault("Accept", "application/json")
        secrets = [api_key_secret, private_key_secret, signature, string_to_sign]
        api_key = None
    elif auth_type == "none":
        pass
    else:
        raise ValueError(f"Unsupported auth.type: {auth_type}")

    url = _join_url(str(provider["base_url"]), str(request_config.get("path", "")))
    if params:
        url = f"{url}?{urlencode(params)}"

    secrets = locals().get("secrets", [])
    if api_key:
        secrets = [api_key]
    return {
        "method": method,
        "url": url,
        "headers": headers,
        "secrets": secrets,
        "sanitized_url": sanitize_url(url, secrets),
        "sanitized_headers": redact_value(headers, secrets),
    }


def build_dynamic_params(dynamic_params: dict[str, Any]) -> dict[str, str]:
    generated: dict[str, str] = {}
    for name, rule in dynamic_params.items():
        if rule == "epoch_ms":
            generated[str(name)] = str(int(time.time() * 1000))
        elif rule == "epoch_seconds":
            generated[str(name)] = str(int(time.time()))
        else:
            raise ValueError(f"Unsupported dynamic param rule for {name}: {rule}")
    return generated


def build_string_to_sign(api_key: str, params: dict[str, Any], timestamp: int) -> str:
    parts = [f"apiKey={api_key}", f"timestamp={timestamp}"]
    for key, value in sorted(params.items()):
        if value is not None:
            parts.append(f"{key}={value}")
    return "&".join(parts)


def generate_rsa_sha256_signature(private_key_base64: str, data: str) -> str:
    try:
        from cryptography.hazmat.backends import default_backend
        from cryptography.hazmat.primitives import hashes
        from cryptography.hazmat.primitives.asymmetric import padding
        from cryptography.hazmat.primitives.serialization import load_der_private_key
    except ImportError as exc:
        raise RuntimeError(
            "Firo RSA signing requires cryptography. Install dependencies with "
            "`python -m pip install -r requirements.txt`."
        ) from exc

    private_key = load_der_private_key(
        base64.b64decode(private_key_base64),
        password=None,
        backend=default_backend(),
    )
    signature = private_key.sign(
        data.encode("utf-8"),
        padding.PKCS1v15(),
        hashes.SHA256(),
    )
    return base64.b64encode(signature).decode("utf-8")


def fetch_and_save(provider: dict[str, Any], request_config: dict[str, Any]) -> dict[str, Any]:
    built = build_request(provider, request_config)
    output_path = Path(request_config["output"])
    output_path.parent.mkdir(parents=True, exist_ok=True)
    metadata_path = output_path.with_suffix(output_path.suffix + ".metadata.json")
    fetched_at = datetime.now(timezone.utc).isoformat()
    started = time.perf_counter()
    status_code = None
    content_type = ""
    error = None
    body = b""

    try:
        request = Request(
            built["url"],
            headers=built["headers"],
            method=built["method"],
        )
        with urlopen(request, timeout=float(request_config.get("timeout_seconds", 30))) as response:
            status_code = response.status
            content_type = response.headers.get("Content-Type", "")
            body = response.read()
    except HTTPError as exc:
        status_code = exc.code
        content_type = exc.headers.get("Content-Type", "") if exc.headers else ""
        body = exc.read()
        error = f"HTTPError: {exc.code} {exc.reason}"
    except URLError as exc:
        error = f"URLError: {exc.reason}"
    except OSError as exc:
        error = f"OSError: {exc}"

    elapsed_ms = round((time.perf_counter() - started) * 1000, 3)
    redacted_body = redact_bytes(body, built["secrets"])
    output_path.write_bytes(redacted_body)

    metadata = {
        "provider": provider.get("name", ""),
        "request_name": request_config.get("name", ""),
        "method": built["method"],
        "url": built["sanitized_url"],
        "status_code": status_code,
        "fetched_at": fetched_at,
        "elapsed_ms": elapsed_ms,
        "content_type": content_type,
        "raw_output_path": str(output_path),
        "metadata_output_path": str(metadata_path),
        "error": error,
    }
    metadata_path.write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8-sig")
    return metadata


def redact_bytes(payload: bytes, secrets: list[str]) -> bytes:
    if not payload:
        return payload
    try:
        text = payload.decode("utf-8")
    except UnicodeDecodeError:
        return payload
    return redact_text(text, secrets).encode("utf-8")


def redact_text(text: str, secrets: list[str]) -> str:
    redacted = text
    for secret in secrets:
        if secret:
            redacted = redacted.replace(secret, REDACTED)
    return redacted


def redact_value(value: Any, secrets: list[str]) -> Any:
    if isinstance(value, dict):
        redacted = {}
        for key, item in value.items():
            if str(key).lower() in SENSITIVE_KEY_NAMES:
                redacted[key] = REDACTED
            else:
                redacted[key] = redact_value(item, secrets)
        return redacted
    if isinstance(value, list):
        return [redact_value(item, secrets) for item in value]
    if isinstance(value, str):
        return redact_text(value, secrets)
    return value


def sanitize_url(url: str, secrets: list[str]) -> str:
    parsed = urlparse(url)
    redacted_query = []
    for key, value in parse_qsl(parsed.query, keep_blank_values=True):
        if key.lower() in SENSITIVE_KEY_NAMES or value in secrets:
            redacted_query.append((key, REDACTED))
        else:
            redacted_query.append((key, redact_text(value, secrets)))
    sanitized = urlunparse(parsed._replace(query=urlencode(redacted_query)))
    return redact_text(sanitized, secrets)


def _join_url(base_url: str, path: str) -> str:
    return urljoin(base_url.rstrip("/") + "/", path.lstrip("/"))
