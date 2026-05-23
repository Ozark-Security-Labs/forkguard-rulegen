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

"""SQLAlchemy ORM models for rule generation state."""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base class for SQLAlchemy models."""


class GeneratedRule(Base):
    """Generated Semgrep rule and publication state."""

    __tablename__ = "generated_rules"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    advisory_id: Mapped[str] = mapped_column(String(255), index=True)
    upstream_name: Mapped[str] = mapped_column(String(512), index=True)
    fix_commit_sha: Mapped[str] = mapped_column(String(64), index=True)
    layer: Mapped[str] = mapped_column(String(64))
    template_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    rule_yaml: Mapped[str] = mapped_column(Text)
    target_language: Mapped[str] = mapped_column(String(64))
    validation_status: Mapped[str] = mapped_column(String(64), index=True, default="PENDING")
    validation_evidence_json: Mapped[str] = mapped_column(Text, default="{}")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    validation_runs: Mapped[list["RuleValidationRun"]] = relationship(
        back_populates="rule",
        cascade="all, delete-orphan",
    )


class RuleValidationRun(Base):
    """Result for one validation criterion against a generated rule."""

    __tablename__ = "rule_validation_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    rule_id: Mapped[int] = mapped_column(ForeignKey("generated_rules.id", ondelete="CASCADE"))
    criterion: Mapped[str] = mapped_column(String(255))
    result: Mapped[str] = mapped_column(String(64))
    evidence_json: Mapped[str] = mapped_column(Text, default="{}")
    run_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    rule: Mapped[GeneratedRule] = relationship(back_populates="validation_runs")


class TemplateLibrary(Base):
    """Stored template metadata and rendering source."""

    __tablename__ = "template_library"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    template_name: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    version: Mapped[str] = mapped_column(String(64))
    target_languages: Mapped[str] = mapped_column(Text)
    detection_predicate: Mapped[str] = mapped_column(Text)
    rule_template_yaml: Mapped[str] = mapped_column(Text)
    description: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class ManualReviewQueue(Base):
    """Advisory/upstream pairs deferred to human review."""

    __tablename__ = "manual_review_queue"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    advisory_id: Mapped[str] = mapped_column(String(255), index=True)
    upstream_name: Mapped[str] = mapped_column(String(512), index=True)
    reason: Mapped[str] = mapped_column(Text)
    priority: Mapped[int] = mapped_column(Integer, default=0)
    assigned_to: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[str] = mapped_column(String(64), index=True, default="OPEN")
    notes: Mapped[str] = mapped_column(Text, default="")
