# Repository Guidelines

## Environment Setup

Install dependencies (including dev tools) with `uv`:

```bash
uv sync --dev
```

## Linting and Formatting

This repository enforces strict linting (`E`, `F`, `I` rules) and formatting with Ruff (configured in `pyproject.toml`). Run both checks before committing:

```bash
uv run ruff check .
uv run ruff format --check .
```

To auto-fix lint issues and format files:

```bash
uv run ruff check --fix .
uv run ruff format .
```

## Pre-commit Hooks

Install the local Git pre-commit hooks defined in `.pre-commit-config.yaml`:

```bash
uv run pre-commit install
```

Run all pre-commit hooks manually across the repository:

```bash
uv run pre-commit run --all-files
```
