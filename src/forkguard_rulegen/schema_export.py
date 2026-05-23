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

"""Schema export orchestration."""

from pathlib import Path

from forkguard_rulegen.ipc.schemas import export_ipc_schemas, write_schema
from forkguard_rulegen.registry.format import registry_json_schema


def export_schemas(project_root: Path) -> None:
    """Export all currently implemented schemas."""
    export_ipc_schemas(project_root)
    schema = registry_json_schema()
    write_schema(project_root / "schemas" / "registry-v1.json", schema)
    write_schema(project_root / "api" / "registry-schema.json", schema)
