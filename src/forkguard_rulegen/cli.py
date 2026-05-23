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

"""Typer command surface for ForkGuard Rulegen."""

from pathlib import Path
from typing import Annotated, cast

import structlog
import typer

from forkguard_rulegen.config import load_config
from forkguard_rulegen.ipc.schemas import OutputFormat, ProcessInput, ProcessOutput
from forkguard_rulegen.logging import setup as setup_logging

app = typer.Typer(help="Generate and manage ForkGuard Semgrep rule registries.")
_logger: structlog.BoundLogger | None = None


@app.callback()
def configure_logging(
    log_level: Annotated[str | None, typer.Option("--log-level", help="Log level.")] = None,
    log_format: Annotated[str | None, typer.Option("--log-format", help="Log format.")] = None,
) -> None:
    """Initialize project-wide structured logging."""
    global _logger
    config = load_config()
    _logger = setup_logging(log_level or config.log_level, log_format or config.log_format)


def get_logger() -> structlog.BoundLogger:
    """Return the configured CLI logger."""
    global _logger
    if _logger is None:
        config = load_config()
        _logger = setup_logging(config.log_level, config.log_format)
    return _logger


def _not_implemented(command: str) -> None:
    """Emit the standardized stub response and exit as unimplemented."""
    get_logger().info("stub command invoked", command=command, status="not_implemented")
    typer.echo("not implemented")
    raise typer.Exit(1)


@app.command()
def process(
    advisory_id: Annotated[str, typer.Option("--advisory-id", help="Advisory identifier.")],
    upstream: Annotated[str, typer.Option("--upstream", help="Upstream repository name.")],
    upstream_path: Annotated[
        Path,
        typer.Option("--upstream-path", help="Path to the local upstream mirror."),
    ],
    output_dir: Annotated[
        Path,
        typer.Option("--output-dir", help="Directory for generated registry artifacts."),
    ],
    output_format: Annotated[str, typer.Option("--output-format", help="Output format.")] = "json",
) -> None:
    """Process one advisory/upstream pair."""
    process_input = ProcessInput(
        advisory_id=advisory_id,
        upstream=upstream,
        upstream_path=upstream_path,
        output_dir=output_dir,
        output_format=cast(OutputFormat, output_format),
    )
    output = ProcessOutput(
        status="not_implemented",
        advisory_id=process_input.advisory_id,
        upstream=process_input.upstream,
        rules_generated=[],
        manual_review_needed=False,
        errors=[],
    )
    get_logger().info("stub command invoked", command="process", status="not_implemented")
    typer.echo(output.model_dump_json())


@app.command()
def validate(
    rule_path: Annotated[
        Path | None, typer.Option("--rule-path", help="Rule file to validate.")
    ] = None,
    target_path: Annotated[
        Path | None, typer.Option("--target-path", help="Repository checkout to scan.")
    ] = None,
) -> None:
    """Validate generated Semgrep rules."""
    _not_implemented("validate")


@app.command()
def author(
    template_id: Annotated[
        str | None, typer.Option("--template-id", help="Template identifier to author.")
    ] = None,
) -> None:
    """Author or edit hand-written rule templates."""
    _not_implemented("author")


@app.command()
def library(
    list_templates: Annotated[
        bool, typer.Option("--list", help="List templates in the local library.")
    ] = False,
) -> None:
    """Inspect the template library."""
    _not_implemented("library")


@app.command()
def registry(
    registry_dir: Annotated[
        Path | None, typer.Option("--registry-dir", help="Registry directory to inspect.")
    ] = None,
) -> None:
    """Inspect or publish registry artifacts."""
    _not_implemented("registry")


@app.command()
def review(
    queue_id: Annotated[
        int | None, typer.Option("--queue-id", help="Manual review queue id.")
    ] = None,
) -> None:
    """Work with manual-review queue items."""
    _not_implemented("review")


@app.command()
def submit(
    advisory_id: Annotated[
        str | None, typer.Option("--advisory-id", help="Advisory to submit.")
    ] = None,
) -> None:
    """Submit generated rules for upstream review."""
    _not_implemented("submit")


@app.command()
def revalidate(
    rule_path: Annotated[
        Path | None, typer.Option("--rule-path", help="Rule file to revalidate.")
    ] = None,
) -> None:
    """Re-run validation for existing rules."""
    _not_implemented("revalidate")


@app.command()
def stats(
    registry_dir: Annotated[
        Path | None, typer.Option("--registry-dir", help="Registry directory to summarize.")
    ] = None,
) -> None:
    """Show rule generation and registry statistics."""
    _not_implemented("stats")


@app.command()
def analyze(
    upstream_path: Annotated[
        Path | None, typer.Option("--upstream-path", help="Repository checkout to analyze.")
    ] = None,
) -> None:
    """Analyze repository diffs for rule generation."""
    _not_implemented("analyze")


@app.command()
def batch(
    input_file: Annotated[
        Path | None, typer.Option("--input-file", help="Batch input file.")
    ] = None,
) -> None:
    """Process a batch input file."""
    _not_implemented("batch")


@app.command(name="process-all")
def process_all(
    input_dir: Annotated[
        Path | None, typer.Option("--input-dir", help="Advisory input directory.")
    ] = None,
    output_dir: Annotated[
        Path | None, typer.Option("--output-dir", help="Registry output directory.")
    ] = None,
) -> None:
    """Process all advisory inputs in a directory."""
    _not_implemented("process-all")


def main() -> None:
    """Run the Typer application."""
    app()
