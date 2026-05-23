.PHONY: install lint format typecheck test clean

install:
	uv sync --locked

lint:
	uv run ruff check .

format:
	uv run ruff format .

typecheck:
	uv run mypy src/forkguard_rulegen

test:
	uv run pytest

clean:
	rm -rf .coverage .mypy_cache .pytest_cache .ruff_cache build dist htmlcov reports
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
