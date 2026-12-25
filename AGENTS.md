# Agent & Developer Guide

This repository uses [`uv`](https://docs.astral.sh/uv/) to manage dependencies and Python versions (`>=3.12`, tested on Python `3.12` and `3.13` in CI).

## Environment Setup & Lockfile Check

Install locked runtime dependencies:

```bash
uv sync --locked
```

Install locked runtime and development (`aiosqlite`, `pre-commit`, `pytest`, `ruff`) dependencies:

```bash
uv sync --locked --group dev
```

Or using the shorthand flag:

```bash
uv sync --dev
```

To target a specific Python version from the CI matrix (`3.12` or `3.13`), set `UV_PYTHON`:

```bash
UV_PYTHON=3.12 uv sync --locked
UV_PYTHON=3.13 uv sync --locked
```

## Linting and Formatting

This repository enforces strict linting (`E`, `F`, `I` rules), formatting with Ruff (configured in `pyproject.toml`), and file hygiene hooks (`trailing-whitespace`, `end-of-file-fixer`, `check-yaml`, `check-toml` from `.pre-commit-config.yaml`) via `.github/workflows/lint.yml`. Run all checks before committing:

```bash
uv run ruff check .
uv run ruff format --check .
for hook in trailing-whitespace end-of-file-fixer check-yaml check-toml; do
  uv run pre-commit run "$hook" --all-files --show-diff-on-failure
done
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

## Local CI Verification Commands

Run these commands from the repository root to mirror every check executed by `.github/workflows/ci.yml`.

### 1. Bytecode Compilation Check

Matches the `build-and-compile` CI job:

```bash
uv run python -m compileall -q app main.py
```

### 2. Entrypoint Startup & Module Import Verification

Matches the `import-and-startup` CI job (`DATABASE_URL` is required by `app/config.py`, and `aiosqlite` is provided by `uv sync --locked --group dev`):

```bash
DATABASE_URL=sqlite+aiosqlite:///:memory: uv run python main.py
```

Verify that all Python modules under `app/` import cleanly:

```bash
DATABASE_URL=sqlite+aiosqlite:///:memory: uv run python -c "
import importlib
import pathlib
import sys

modules = sorted({
    '.'.join(p.parent.parts if p.name == '__init__.py' else p.with_suffix('').parts)
    for p in pathlib.Path('app').rglob('*.py')
})
failures = []
for mod in modules:
    try:
        importlib.import_module(mod)
        print(f'OK: {mod}')
    except Exception as exc:
        print(f'FAIL: {mod}: {type(exc).__name__}: {exc}', file=sys.stderr)
        failures.append(mod)
if failures:
    sys.exit(1)
"
```

### 3. Automated Tests (`pytest`)

Matches the `pytest-harness` CI job. Once a `tests/` directory is added, CI runs `pytest` automatically on Python `3.12` and `3.13`:

```bash
DATABASE_URL=sqlite+aiosqlite:///:memory: uv run pytest
```
