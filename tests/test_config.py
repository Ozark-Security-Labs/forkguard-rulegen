# Copyright 2026 Ozark Security Labs LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from pathlib import Path

import pytest

from forkguard_rulegen.config import Config, load_config


def test_defaults_expand_tilde(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("FORKGUARD_RULEGEN_DB_PATH", raising=False)
    monkeypatch.delenv("FORKGUARD_RULEGEN_CACHE_DIR", raising=False)

    config = Config()

    assert config.db_path == Path.home() / ".forkguard-rulegen/state.db"
    assert config.cache_dir == Path.home() / ".forkguard-rulegen/cache"
    assert config.github_token is None
    assert config.semgrep_path == "semgrep"
    assert config.log_level == "info"
    assert config.log_format == "json"


def test_env_based_loading(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("FORKGUARD_RULEGEN_DB_PATH", "~/custom/state.db")
    monkeypatch.setenv("FORKGUARD_RULEGEN_CACHE_DIR", "~/custom/cache")
    monkeypatch.setenv("FORKGUARD_RULEGEN_GITHUB_TOKEN", "token-value")
    monkeypatch.setenv("FORKGUARD_RULEGEN_SEMGREP_PATH", "/usr/local/bin/semgrep")
    monkeypatch.setenv("FORKGUARD_RULEGEN_LOG_LEVEL", "debug")
    monkeypatch.setenv("FORKGUARD_RULEGEN_LOG_FORMAT", "console")

    config = Config()

    assert config.db_path == Path.home() / "custom/state.db"
    assert config.cache_dir == Path.home() / "custom/cache"
    assert config.github_token == "token-value"
    assert config.semgrep_path == "/usr/local/bin/semgrep"
    assert config.log_level == "debug"
    assert config.log_format == "console"


def test_file_based_loading(tmp_path: Path) -> None:
    config_file = tmp_path / "rulegen.yml"
    config_file.write_text(
        "\n".join(
            [
                "db_path: ~/file/state.db",
                "cache_dir: ~/file/cache",
                "github_token: file-token",
                "semgrep_path: file-semgrep",
                "log_level: warn",
                "log_format: json",
            ]
        ),
        encoding="utf-8",
    )

    config = load_config(config_file)

    assert config.db_path == Path.home() / "file/state.db"
    assert config.cache_dir == Path.home() / "file/cache"
    assert config.github_token == "file-token"
    assert config.semgrep_path == "file-semgrep"
    assert config.log_level == "warn"
    assert config.log_format == "json"
