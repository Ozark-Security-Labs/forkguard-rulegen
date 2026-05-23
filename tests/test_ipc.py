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
from pathlib import Path

import pytest
from pydantic import ValidationError

from forkguard_rulegen.ipc.schemas import (
    ProcessInput,
    ProcessOutput,
    RuleResult,
    export_ipc_schemas,
)


def test_process_input_rejects_unknown_fields(tmp_path: Path) -> None:
    with pytest.raises(ValidationError):
        ProcessInput(
            advisory_id="TEST-001",
            upstream="test/repo",
            upstream_path=tmp_path,
            output_dir=tmp_path / "out",
            output_format="json",
            unexpected=True,
        )


def test_process_output_serializes_contract() -> None:
    output = ProcessOutput(
        status="completed",
        advisory_id="TEST-001",
        upstream="test/repo",
        rules_generated=[
            RuleResult(
                path="test/rule.yaml",
                layer="TEMPLATE",
                language="python",
                validation="PASSED",
            )
        ],
    )

    serialized = json.loads(output.model_dump_json())

    assert serialized["status"] == "completed"
    assert serialized["manual_review_needed"] is False
    assert serialized["errors"] == []
    assert serialized["rules_generated"][0]["validation"] == "PASSED"


def test_schema_export_writes_ipc_and_compatibility_paths(tmp_path: Path) -> None:
    export_ipc_schemas(tmp_path)

    assert (tmp_path / "schemas/ipc-input-v1.json").is_file()
    output_schema = json.loads((tmp_path / "schemas/ipc-output-v1.json").read_text())
    compatibility_schema = json.loads((tmp_path / "api/registry-schema.json").read_text())

    assert output_schema["title"] == "ProcessOutput"
    assert compatibility_schema == output_schema
