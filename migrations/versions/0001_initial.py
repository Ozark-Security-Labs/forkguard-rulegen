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

"""Create initial rulegen tables."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001_initial"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "generated_rules",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("advisory_id", sa.String(length=255), nullable=False),
        sa.Column("upstream_name", sa.String(length=512), nullable=False),
        sa.Column("fix_commit_sha", sa.String(length=64), nullable=False),
        sa.Column("layer", sa.String(length=64), nullable=False),
        sa.Column("template_id", sa.String(length=255), nullable=True),
        sa.Column("rule_yaml", sa.Text(), nullable=False),
        sa.Column("target_language", sa.String(length=64), nullable=False),
        sa.Column("validation_status", sa.String(length=64), nullable=False),
        sa.Column("validation_evidence_json", sa.Text(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_generated_rules_advisory_id", "generated_rules", ["advisory_id"])
    op.create_index("ix_generated_rules_fix_commit_sha", "generated_rules", ["fix_commit_sha"])
    op.create_index("ix_generated_rules_upstream_name", "generated_rules", ["upstream_name"])
    op.create_index(
        "ix_generated_rules_validation_status", "generated_rules", ["validation_status"]
    )

    op.create_table(
        "template_library",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("template_name", sa.String(length=255), nullable=False),
        sa.Column("version", sa.String(length=64), nullable=False),
        sa.Column("target_languages", sa.Text(), nullable=False),
        sa.Column("detection_predicate", sa.Text(), nullable=False),
        sa.Column("rule_template_yaml", sa.Text(), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_template_library_template_name",
        "template_library",
        ["template_name"],
        unique=True,
    )

    op.create_table(
        "manual_review_queue",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("advisory_id", sa.String(length=255), nullable=False),
        sa.Column("upstream_name", sa.String(length=512), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("priority", sa.Integer(), nullable=False),
        sa.Column("assigned_to", sa.String(length=255), nullable=True),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("notes", sa.Text(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_manual_review_queue_advisory_id", "manual_review_queue", ["advisory_id"])
    op.create_index("ix_manual_review_queue_status", "manual_review_queue", ["status"])
    op.create_index(
        "ix_manual_review_queue_upstream_name", "manual_review_queue", ["upstream_name"]
    )

    op.create_table(
        "rule_validation_runs",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("rule_id", sa.Integer(), nullable=False),
        sa.Column("criterion", sa.String(length=255), nullable=False),
        sa.Column("result", sa.String(length=64), nullable=False),
        sa.Column("evidence_json", sa.Text(), nullable=False),
        sa.Column(
            "run_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.ForeignKeyConstraint(["rule_id"], ["generated_rules.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    op.drop_table("rule_validation_runs")
    op.drop_index("ix_manual_review_queue_upstream_name", table_name="manual_review_queue")
    op.drop_index("ix_manual_review_queue_status", table_name="manual_review_queue")
    op.drop_index("ix_manual_review_queue_advisory_id", table_name="manual_review_queue")
    op.drop_table("manual_review_queue")
    op.drop_index("ix_template_library_template_name", table_name="template_library")
    op.drop_table("template_library")
    op.drop_index("ix_generated_rules_validation_status", table_name="generated_rules")
    op.drop_index("ix_generated_rules_upstream_name", table_name="generated_rules")
    op.drop_index("ix_generated_rules_fix_commit_sha", table_name="generated_rules")
    op.drop_index("ix_generated_rules_advisory_id", table_name="generated_rules")
    op.drop_table("generated_rules")
