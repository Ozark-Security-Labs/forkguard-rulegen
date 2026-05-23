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

from sqlalchemy import inspect, select

from forkguard_rulegen.db import create_engine_for_path, run_pending_migrations, session_scope
from forkguard_rulegen.models import GeneratedRule, RuleValidationRun


def test_migrations_apply_cleanly(tmp_path: Path) -> None:
    db_path = tmp_path / "state.db"

    run_pending_migrations(db_path)

    engine = create_engine_for_path(db_path)
    inspector = inspect(engine)
    assert set(inspector.get_table_names()) == {
        "alembic_version",
        "generated_rules",
        "manual_review_queue",
        "rule_validation_runs",
        "template_library",
    }


def test_session_scope_commits_rule(tmp_path: Path) -> None:
    db_path = tmp_path / "state.db"
    run_pending_migrations(db_path)
    engine = create_engine_for_path(db_path)

    with session_scope(engine) as session:
        rule = GeneratedRule(
            advisory_id="TEST-001",
            upstream_name="test/repo",
            fix_commit_sha="abc123",
            layer="TEMPLATE",
            rule_yaml="rules: []",
            target_language="python",
            validation_status="PASSED",
            validation_evidence_json="{}",
        )
        rule.validation_runs.append(
            RuleValidationRun(criterion="vulnerable-version", result="PASS", evidence_json="{}")
        )
        session.add(rule)

    with session_scope(engine) as session:
        persisted = session.scalar(
            select(GeneratedRule).where(GeneratedRule.advisory_id == "TEST-001")
        )
        assert persisted is not None
        assert persisted.validation_runs[0].criterion == "vulnerable-version"
