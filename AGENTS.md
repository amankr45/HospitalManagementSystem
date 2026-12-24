# AGENTS.md

Instructions for contributors and coding agents working in `HospitalManagementSystem`.

## Environment Setup

- Python version is pinned in `.python-version` (`3.12`).
- Dependencies are declared in `pyproject.toml` and locked in `uv.lock`.
- Use `uv` to manage the virtual environment and run commands.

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

## Local CI Verification Commands

Run these commands from the repository root to match every step in `.github/workflows/ci.yml`. Do not ignore or mask non-zero exit codes.

1. Sync locked dependencies (verifies `pyproject.toml` and `uv.lock` are in sync):

   ```bash
   uv sync --locked
   ```

2. Check Python syntax across the repository:

   ```bash
   uv run python -m compileall -q app main.py
   ```

3. Run the module import smoke check with a test `DATABASE_URL` (required by `app/config.py`):

   ```bash
   DATABASE_URL=sqlite+aiosqlite:///:memory: uv run python -c "
   import importlib
   import pathlib
   import sys

   modules = ['main']
   for path in sorted(pathlib.Path('app').rglob('*.py')):
       if '__pycache__' in path.parts:
           continue
       parts = path.with_suffix('').parts
       if parts[-1] == '__init__':
           parts = parts[:-1]
       modules.append('.'.join(parts))

   failures = []
   for module_name in modules:
       try:
           importlib.import_module(module_name)
           print(f'OK: {module_name}')
       except Exception as exc:
           print(f'FAIL: {module_name}: {type(exc).__name__}: {exc}', file=sys.stderr)
           failures.append(module_name)

   if failures:
       sys.exit(1)
   "
   ```

## Notes

- Pre-existing import-time defects in `app/db.py` and `app/models/doctor.py` will cause the import smoke check to fail until resolved in a follow-up fix.
