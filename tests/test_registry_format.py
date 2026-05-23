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

import json
from datetime import UTC, datetime
from pathlib import Path

import pytest
from pydantic import ValidationError

from forkguard_rulegen.registry.format import (
    REGISTRY_FORMAT_VERSION,
    AdvisoryEntry,
    Manifest,
    RuleMetadata,
    UpstreamIndex,
    ValidationReport,
)
from forkguard_rulegen.schema_export import export_schemas


def test_registry_models_validate_sample_registry() -> None:
    generated_at = datetime(2026, 1, 1, tzinfo=UTC)
    report = ValidationReport(
        rule_path="openssl/CVE-2024-12345/rules/c-template-null_check.yaml",
        status="PASSED",
        criteria={"vulnerable-version": True, "patched-version": True},
        generated_at=generated_at,
    )
    rule = RuleMetadata(
        path="openssl/CVE-2024-12345/rules/c-template-null_check.yaml",
        layer="TEMPLATE",
        language="c",
        validation="PASSED",
        validation_report_path="openssl/CVE-2024-12345/validation/c-template.report.json",
    )
    advisory = AdvisoryEntry(
        advisory_id="CVE-2024-12345",
        upstream="github.com/openssl/openssl",
        rules=[rule],
        validation_reports=[report],
    )
    upstream = UpstreamIndex(
        upstream="github.com/openssl/openssl",
        advisories=[advisory],
        generated_at=generated_at,
    )
    manifest = Manifest(
        generated_at=generated_at,
        upstreams={"github.com/openssl/openssl": "github.com/openssl/openssl/index.json"},
        advisory_count=1,
        rule_count=1,
    )

    assert upstream.schema_version == REGISTRY_FORMAT_VERSION
    assert manifest.schema_version == REGISTRY_FORMAT_VERSION


def test_registry_models_reject_unknown_fields() -> None:
    with pytest.raises(ValidationError):
        Manifest(
            generated_at=datetime(2026, 1, 1, tzinfo=UTC),
            advisory_count=0,
            rule_count=0,
            unexpected=True,
        )


def test_registry_models_reject_unsafe_paths() -> None:
    with pytest.raises(ValidationError):
        RuleMetadata(
            path="../../outside.yaml",
            layer="TEMPLATE",
            language="c",
            validation="PASSED",
        )

    with pytest.raises(ValidationError):
        Manifest(
            generated_at=datetime(2026, 1, 1, tzinfo=UTC),
            upstreams={"test/repo": "/absolute/index.json"},
            advisory_count=0,
            rule_count=0,
        )

    with pytest.raises(ValidationError):
        RuleMetadata(
            path="C:/absolute.yaml",
            layer="TEMPLATE",
            language="c",
            validation="PASSED",
        )


def test_registry_models_reject_wrong_schema_version() -> None:
    with pytest.raises(ValidationError):
        Manifest(
            schema_version="2.0.0",
            generated_at=datetime(2026, 1, 1, tzinfo=UTC),
            advisory_count=0,
            rule_count=0,
        )


def test_registry_schema_export_writes_canonical_and_go_copy(tmp_path: Path) -> None:
    export_schemas(tmp_path)

    registry_schema = json.loads((tmp_path / "schemas/registry-v1.json").read_text())
    go_copy = json.loads((tmp_path / "api/registry-schema.json").read_text())

    assert registry_schema["title"] == "ForkGuardRegistryV1"
    assert set(registry_schema["$defs"]) == {
        "AdvisoryEntry",
        "Manifest",
        "RuleMetadata",
        "UpstreamIndex",
        "ValidationReport",
    }
    assert go_copy == registry_schema
