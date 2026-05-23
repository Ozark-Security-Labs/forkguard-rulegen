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

"""Structured logging setup for ForkGuard Rulegen."""

import logging as stdlib_logging
import sys
from typing import cast

import structlog

LOG_LEVELS = {
    "debug": stdlib_logging.DEBUG,
    "info": stdlib_logging.INFO,
    "warn": stdlib_logging.WARNING,
    "warning": stdlib_logging.WARNING,
    "error": stdlib_logging.ERROR,
}


def setup(level: str, format: str = "json") -> structlog.BoundLogger:
    """Configure structlog and return a project logger."""
    normalized_level = level.lower()
    if normalized_level not in LOG_LEVELS:
        raise ValueError(f"unsupported log level: {level}")

    processors: list[structlog.types.Processor] = [
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
    ]

    match format.lower():
        case "json":
            processors.append(structlog.processors.JSONRenderer())
        case "console":
            processors.append(structlog.dev.ConsoleRenderer())
        case _:
            raise ValueError(f"unsupported log format: {format}")

    structlog.reset_defaults()
    stdlib_logging.basicConfig(
        format="%(message)s",
        level=LOG_LEVELS[normalized_level],
        stream=sys.stderr,
        force=True,
    )
    structlog.configure(
        processors=processors,
        wrapper_class=structlog.make_filtering_bound_logger(LOG_LEVELS[normalized_level]),
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=False,
    )
    project_logger = stdlib_logging.getLogger("forkguard_rulegen")
    project_logger.handlers.clear()
    project_logger.propagate = True
    project_logger.setLevel(LOG_LEVELS[normalized_level])
    return cast(structlog.BoundLogger, structlog.get_logger("forkguard_rulegen"))
