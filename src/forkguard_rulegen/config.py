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

"""Configuration loading for ForkGuard Rulegen."""

from pathlib import Path
from typing import Any

import yaml
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Config(BaseSettings):
    """Runtime configuration sourced from env vars and optional YAML files."""

    db_path: Path = Path("~/.forkguard-rulegen/state.db")
    cache_dir: Path = Path("~/.forkguard-rulegen/cache")
    github_token: str | None = None
    semgrep_path: str = "semgrep"
    log_level: str = "info"
    log_format: str = "json"

    model_config = SettingsConfigDict(
        env_prefix="FORKGUARD_RULEGEN_",
        env_file=".env",
        extra="ignore",
    )

    @field_validator("db_path", "cache_dir", mode="before")
    @classmethod
    def expand_user_path(cls, value: Any) -> Path:
        """Expand `~` for filesystem paths before pydantic coerces them."""
        return Path(value).expanduser()

    @classmethod
    def from_file(cls, path: Path | str) -> "Config":
        """Load configuration defaults from a YAML file."""
        config_path = Path(path).expanduser()
        with config_path.open(encoding="utf-8") as config_file:
            loaded = yaml.safe_load(config_file) or {}
        if not isinstance(loaded, dict):
            raise ValueError("configuration file must contain a mapping")
        return cls(**loaded)


def load_config(config_file: Path | str | None = None) -> Config:
    """Load configuration from a file when provided, otherwise from settings sources."""
    if config_file is None:
        return Config()
    return Config.from_file(config_file)
