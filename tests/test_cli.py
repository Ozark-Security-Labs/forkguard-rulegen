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

from typer.testing import CliRunner

from forkguard_rulegen.cli import app

runner = CliRunner()


def test_help_lists_all_subcommands() -> None:
    result = runner.invoke(app, ["--help"])

    assert result.exit_code == 0
    for command in [
        "process",
        "validate",
        "author",
        "library",
        "registry",
        "review",
        "submit",
        "revalidate",
        "stats",
        "analyze",
        "batch",
        "process-all",
    ]:
        assert command in result.output


def test_process_emits_not_implemented_json() -> None:
    result = runner.invoke(
        app,
        [
            "process",
            "--advisory-id",
            "TEST-001",
            "--upstream",
            "test/repo",
            "--upstream-path",
            "/tmp/nonexistent",
            "--output-dir",
            "/tmp/out",
            "--output-format",
            "json",
        ],
    )

    assert result.exit_code == 0
    payload = json.loads(result.output.splitlines()[-1])
    assert payload["status"] == "not_implemented"
    assert payload["advisory_id"] == "TEST-001"
    assert payload["upstream"] == "test/repo"


def test_non_process_stubs_exit_one() -> None:
    result = runner.invoke(app, ["validate"])

    assert result.exit_code == 1
    assert result.output.splitlines()[-1] == "not implemented"
    assert "stub command invoked" in result.output
