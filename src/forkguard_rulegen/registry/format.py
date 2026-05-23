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

"""Versioned on-disk registry format models."""

from datetime import datetime
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter

RegistryVersion = Literal["1.0.0"]
REGISTRY_FORMAT_VERSION: RegistryVersion = "1.0.0"
PATH_SEGMENT_PATTERN = r"[A-Za-z0-9_:-](?:[A-Za-z0-9._:-]*[A-Za-z0-9_:-])?"
RELATIVE_PATH_PATTERN = rf"^{PATH_SEGMENT_PATTERN}(?:/{PATH_SEGMENT_PATTERN})*$"
RelativeRegistryPath = Annotated[
    str,
    Field(
        min_length=1,
        pattern=RELATIVE_PATH_PATTERN,
        description=(
            "Normalized relative registry path; absolute paths, dot segments, "
            "backslashes, and control characters are forbidden."
        ),
    ),
]

RuleLayer = Literal["TEMPLATE", "FUNCTION_BODY", "HAND_AUTHORED"]
ValidationStatus = Literal["PENDING", "PASSED", "FAILED", "MANUAL_REVIEW", "NOT_RUN"]


class ValidationReport(BaseModel):
    """Validation evidence for a generated rule."""

    rule_path: RelativeRegistryPath
    status: ValidationStatus
    criteria: dict[str, bool] = Field(default_factory=dict)
    evidence: dict[str, Any] = Field(default_factory=dict)
    generated_at: datetime

    model_config = ConfigDict(extra="forbid")


class RuleMetadata(BaseModel):
    """Metadata for one generated Semgrep rule file."""

    path: RelativeRegistryPath
    layer: RuleLayer
    language: str = Field(min_length=1)
    validation: ValidationStatus
    validation_report_path: RelativeRegistryPath | None = None
    sha256: str | None = Field(default=None, min_length=64, max_length=64)
    size_bytes: int | None = Field(default=None, ge=0)

    model_config = ConfigDict(extra="forbid")


class AdvisoryEntry(BaseModel):
    """Per-advisory metadata and rule listing."""

    advisory_id: str = Field(min_length=1)
    upstream: str = Field(min_length=1)
    rules: list[RuleMetadata] = Field(default_factory=list)
    validation_reports: list[ValidationReport] = Field(default_factory=list)
    manual_review_needed: bool = False
    errors: list[str] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")


class UpstreamIndex(BaseModel):
    """Per-upstream advisory index."""

    schema_version: RegistryVersion = REGISTRY_FORMAT_VERSION
    upstream: str = Field(min_length=1)
    advisories: list[AdvisoryEntry] = Field(default_factory=list)
    generated_at: datetime

    model_config = ConfigDict(extra="forbid")


class Manifest(BaseModel):
    """Top-level registry index."""

    schema_version: RegistryVersion = REGISTRY_FORMAT_VERSION
    generated_at: datetime
    upstreams: dict[str, RelativeRegistryPath] = Field(
        default_factory=dict,
        description="Mapping from upstream name to its index.json path.",
    )
    advisory_count: int = Field(ge=0)
    rule_count: int = Field(ge=0)

    model_config = ConfigDict(extra="forbid")


RegistryDocument = Manifest | UpstreamIndex | AdvisoryEntry | RuleMetadata | ValidationReport


def registry_json_schema() -> dict[str, object]:
    """Return the canonical registry v1 JSON Schema."""
    schema = TypeAdapter(RegistryDocument).json_schema()
    schema["title"] = "ForkGuardRegistryV1"
    schema["description"] = (
        "Union schema for ForkGuard registry v1 documents: manifest.json, "
        "per-upstream index.json, advisory metadata, rule metadata, and validation reports."
    )
    return schema
