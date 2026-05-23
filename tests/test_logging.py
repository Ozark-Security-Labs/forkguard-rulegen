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
import subprocess
import sys

import pytest

from forkguard_rulegen.logging import setup


def test_setup_emits_json_to_stderr() -> None:
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            (
                "from forkguard_rulegen.logging import setup; "
                "setup('info').info('test event', component='unit')"
            ),
        ],
        capture_output=True,
        check=True,
        text=True,
    )

    event = json.loads(result.stderr)
    assert event["event"] == "test event"
    assert event["component"] == "unit"
    assert event["level"] == "info"


def test_setup_rejects_unknown_level() -> None:
    with pytest.raises(ValueError, match="unsupported log level"):
        setup("trace")
