from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from world_cup_agent.api_discovery.client import build_dynamic_params, build_request, build_string_to_sign, fetch_and_save
from world_cup_agent.app.config import load_config


class ApiDiscoveryClientTest(unittest.TestCase):
    def test_missing_environment_variable_has_clear_error(self) -> None:
        provider = {
            "base_url": "https://example.com",
            "api_key_env": "MISSING_WORLD_CUP_AGENT_TEST_KEY",
            "auth": {"type": "bearer"},
        }

        with self.assertRaisesRegex(RuntimeError, "Missing API key environment variable"):
            build_request(provider, {"path": "/v1", "params": {}})

    def test_bearer_header_is_constructed_but_sanitized_metadata_omits_secret(self) -> None:
        os.environ["WORLD_CUP_AGENT_TEST_KEY"] = "secret-token"
        provider = {
            "base_url": "https://example.com",
            "api_key_env": "WORLD_CUP_AGENT_TEST_KEY",
            "auth": {"type": "bearer", "header": "Authorization"},
        }

        built = build_request(provider, {"path": "/v1", "params": {}})

        self.assertEqual(built["headers"]["Authorization"], "Bearer secret-token")
        self.assertNotIn("secret-token", built["sanitized_url"])
        self.assertEqual(built["sanitized_headers"]["Authorization"], "[REDACTED]")

    def test_query_param_auth_is_redacted(self) -> None:
        os.environ["WORLD_CUP_AGENT_TEST_KEY"] = "secret-token"
        provider = {
            "base_url": "https://example.com",
            "api_key_env": "WORLD_CUP_AGENT_TEST_KEY",
            "auth": {"type": "query_param", "param": "api_key"},
        }

        built = build_request(provider, {"path": "/v1", "params": {"team": "ARG"}})

        self.assertIn("api_key=%5BREDACTED%5D", built["sanitized_url"])
        self.assertNotIn("secret-token", built["sanitized_url"])

    def test_dynamic_epoch_ms_param_is_generated(self) -> None:
        generated = build_dynamic_params({"timestamp": "epoch_ms"})

        self.assertIn("timestamp", generated)
        self.assertEqual(len(generated["timestamp"]), 13)
        self.assertTrue(generated["timestamp"].isdigit())

    def test_rsa_string_to_sign_sorts_params(self) -> None:
        value = build_string_to_sign("api-key", {"z": "last", "a": "first", "empty": None}, 123)

        self.assertEqual(value, "apiKey=api-key&timestamp=123&a=first&z=last")

    def test_custom_headers_auth_is_redacted(self) -> None:
        os.environ["WORLD_CUP_AGENT_TEST_KEY"] = "api-secret"
        os.environ["WORLD_CUP_AGENT_PRIVATE_KEY"] = "private-secret"
        provider = {
            "base_url": "https://example.com",
            "auth": {
                "type": "custom_headers",
                "headers": [
                    {"name": "apiKey", "env": "WORLD_CUP_AGENT_TEST_KEY"},
                    {"name": "privateKey", "env": "WORLD_CUP_AGENT_PRIVATE_KEY"},
                ],
            },
        }

        built = build_request(provider, {"path": "/v1", "params": {}})

        self.assertEqual(built["headers"]["apiKey"], "api-secret")
        self.assertEqual(built["headers"]["privateKey"], "private-secret")
        self.assertEqual(built["sanitized_headers"]["apiKey"], "[REDACTED]")
        self.assertEqual(built["sanitized_headers"]["privateKey"], "[REDACTED]")

    def test_custom_query_params_auth_is_redacted(self) -> None:
        os.environ["WORLD_CUP_AGENT_TEST_KEY"] = "api-secret"
        os.environ["WORLD_CUP_AGENT_PRIVATE_KEY"] = "private-secret"
        provider = {
            "base_url": "https://example.com",
            "auth": {
                "type": "custom_query_params",
                "params": [
                    {"name": "apiKey", "env": "WORLD_CUP_AGENT_TEST_KEY"},
                    {"name": "privateKey", "env": "WORLD_CUP_AGENT_PRIVATE_KEY"},
                ],
            },
        }

        built = build_request(provider, {"path": "/v1", "params": {}})

        self.assertIn("apiKey=%5BREDACTED%5D", built["sanitized_url"])
        self.assertIn("privateKey=%5BREDACTED%5D", built["sanitized_url"])
        self.assertNotIn("api-secret", built["sanitized_url"])
        self.assertNotIn("private-secret", built["sanitized_url"])

    def test_raw_output_parent_directory_is_created(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            output = Path(tmp_dir) / "nested" / "sample.json"
            provider = {
                "name": "test",
                "base_url": "https://example.com",
                "auth": {"type": "none"},
            }
            request_config = {"name": "sample", "method": "GET", "path": "/sample", "params": {}, "output": str(output)}

            with patch("world_cup_agent.api_discovery.client.urlopen", side_effect=OSError("offline")):
                metadata = fetch_and_save(provider, request_config)

            self.assertTrue(output.parent.exists())
            self.assertTrue(output.exists())
            self.assertTrue(Path(metadata["metadata_output_path"]).exists())

    def test_api_discovery_yaml_config_loads_requests_list(self) -> None:
        config = load_config("examples/api_discovery_config.yaml")

        self.assertEqual(config["provider"]["name"], "firo")
        self.assertEqual(config["requests"][0]["name"], "firo_sports_lottery_list")


if __name__ == "__main__":
    unittest.main()
