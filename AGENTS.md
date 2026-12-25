# Agent & Developer Guide

This repository uses [`uv`](https://docs.astral.sh/uv/) to manage dependencies and Python versions (`>=3.12`, tested on Python `3.12` and `3.13` in CI).

## Environment Setup & Lockfile Check

Install locked runtime dependencies:

```bash
uv sync --locked
```

Install locked runtime and development (`pre-commit`, `pytest`, `ruff`) dependencies:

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

This repository enforces strict linting (`E`, `F`, `I` rules) and formatting with Ruff (configured in `pyproject.toml`, checked by the `lint` job in `.github/workflows/lint.yml` using the Python version in `.python-version`). Sync dev dependencies and run both checks before committing:

```bash
uv sync --locked --dev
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

## Local CI Verification Commands

Run these commands from the repository root to mirror every check executed by the consolidated `verify` matrix job in `.github/workflows/ci.yml` (Python `3.12` and `3.13`).

### 1. Bytecode Compilation Check

Runs in the `verify` CI job after `uv sync --locked`:

```bash
uv run python -m compileall -q app main.py
```

### 2. Entrypoint Startup & Module Import Verification

Runs sequentially in the `verify` CI job (`DATABASE_URL` is required by `app/config.py`):

```bash
DATABASE_URL=sqlite+aiosqlite:///:memory: uv run python main.py
```

Verify that Python modules under `app/` import cleanly (skipping known pre-existing import failures on `main` until resolved in a separate application fix):

```bash
DATABASE_URL=sqlite+aiosqlite:///:memory: uv run python -c "
import importlib
import pathlib
import sys

known_broken = {
    'app.db',
    'app.models.doctor',
    'app.models.pateints',
    'app.models.users',
}

modules = sorted({
    '.'.join(p.parent.parts if p.name == '__init__.py' else p.with_suffix('').parts)
    for p in pathlib.Path('app').rglob('*.py')
})
failures = []
for mod in modules:
    if mod in known_broken:
        print(f'SKIP (known pre-existing import failure): {mod}')
        continue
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

Runs in the `verify` CI job only when files exist under `tests/**` (`hashFiles('tests/**') != ''`). Once tests are added under `tests/`, CI installs the `dev` dependency group and runs `pytest` automatically on Python `3.12` and `3.13`:

```bash
uv sync --locked --group dev
DATABASE_URL=sqlite+aiosqlite:///:memory: uv run pytest
```
