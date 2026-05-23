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

"""Database engine, session, and migration helpers."""

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from alembic import command
from alembic.config import Config as AlembicConfig
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from forkguard_rulegen.config import Config as RulegenConfig

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def database_url_from_path(db_path: Path | str) -> str:
    """Return a SQLite database URL for a local database path."""
    path = Path(db_path).expanduser().resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    return f"sqlite:///{path}"


def create_engine_for_path(db_path: Path | str, *, echo: bool = False) -> Engine:
    """Create a SQLAlchemy engine for the configured SQLite database path."""
    return create_engine(database_url_from_path(db_path), echo=echo, future=True)


def create_engine_from_config(config: RulegenConfig, *, echo: bool = False) -> Engine:
    """Create a SQLAlchemy engine from application configuration."""
    return create_engine_for_path(config.db_path, echo=echo)


@contextmanager
def session_scope(engine: Engine) -> Iterator[Session]:
    """Provide a transactional session scope."""
    session_factory = sessionmaker(bind=engine, expire_on_commit=False)
    session = session_factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def alembic_config(database_url: str) -> AlembicConfig:
    """Build an Alembic config object for programmatic migration runs."""
    config = AlembicConfig(str(PROJECT_ROOT / "alembic.ini"))
    config.set_main_option("script_location", str(PROJECT_ROOT / "migrations"))
    config.set_main_option("sqlalchemy.url", database_url)
    return config


def run_pending_migrations(db_path: Path | str) -> None:
    """Run all pending Alembic migrations for the configured database."""
    command.upgrade(alembic_config(database_url_from_path(db_path)), "head")
