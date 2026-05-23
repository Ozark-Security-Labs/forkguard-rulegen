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

"""Pydantic models for the Go/Python subprocess IPC contract."""

import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

OutputFormat = Literal["json"]
ProcessStatus = Literal["completed", "failed", "requires_review", "not_implemented"]
RuleLayer = Literal["TEMPLATE", "FUNCTION_BODY", "HAND_AUTHORED"]
ValidationStatus = Literal["PENDING", "PASSED", "FAILED", "MANUAL_REVIEW", "NOT_RUN"]


class ProcessInput(BaseModel):
    """Arguments provided by the Go CLI to `forkguard-rulegen process`."""

    advisory_id: str = Field(min_length=1)
    upstream: str = Field(min_length=1)
    upstream_path: Path
    output_dir: Path
    output_format: OutputFormat = "json"

    model_config = ConfigDict(extra="forbid")


class RuleResult(BaseModel):
    """One generated rule returned in the process response."""

    path: str = Field(min_length=1)
    layer: RuleLayer
    language: str = Field(min_length=1)
    validation: ValidationStatus

    model_config = ConfigDict(extra="forbid")


class ProcessOutput(BaseModel):
    """One-line JSON summary emitted on stdout for the Go CLI."""

    status: ProcessStatus
    advisory_id: str = Field(min_length=1)
    upstream: str = Field(min_length=1)
    rules_generated: list[RuleResult] = Field(default_factory=list)
    manual_review_needed: bool = False
    errors: list[str] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")


def ipc_json_schemas() -> dict[str, dict[str, object]]:
    """Return JSON Schema documents for the IPC models."""
    return {
        "ipc-input-v1.json": ProcessInput.model_json_schema(),
        "ipc-output-v1.json": ProcessOutput.model_json_schema(),
    }


def write_schema(path: Path, schema: dict[str, object]) -> None:
    """Write a schema with deterministic formatting."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(schema, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def export_ipc_schemas(project_root: Path) -> None:
    """Export IPC schemas and the P1.8 compatibility copy."""
    schema_dir = project_root / "schemas"
    for filename, schema in ipc_json_schemas().items():
        write_schema(schema_dir / filename, schema)

    # P1.8's issue text asks for this path. The canonical IPC schema remains
    # schemas/ipc-output-v1.json; P1.9 owns the final registry-v1 schema.
    write_schema(project_root / "api" / "registry-schema.json", ProcessOutput.model_json_schema())
