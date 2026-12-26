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

This repository enforces strict linting (`E`, `F`, `I` rules) and formatting with Ruff (configured in `pyproject.toml`, checked by `.github/workflows/lint.yml`). Run both checks before committing:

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

Run these commands from the repository root to mirror every check executed by `.github/workflows/ci.yml`.

### 1. Bytecode Compilation Check

Matches the `build-and-compile` CI job:

```bash
uv run python -m compileall -q app main.py
```

### 2. Entrypoint Startup & Module Import Verification

Matches the `import-and-startup` CI job (`DATABASE_URL` is required by `app/config.py`):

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

Matches the `pytest-harness` CI job. Once a `tests/` directory is added, CI runs `pytest` automatically on Python `3.12` and `3.13`:

```bash
DATABASE_URL=sqlite+aiosqlite:///:memory: uv run pytest
```

## GitHub Rulesets & Branch Protection

Repository branch protection is version-controlled in `.github/rulesets/protect-main.json` and synchronized to GitHub via `.github/scripts/sync-rulesets.sh` (requires `jq` and `gh` authenticated with repository Administration permissions).

### Required Status Checks on `main`

`.github/rulesets/protect-main.json` targets `~DEFAULT_BRANCH` (`main`), enforces pull request reviews, blocks branch deletion and force pushes, enables `strict_required_status_checks_policy`, and requires these exact GitHub Actions check-runs from `.github/workflows/ci.yml` and `.github/workflows/lint.yml`:

- `Build & Compile (Python 3.12)`
- `Build & Compile (Python 3.13)`
- `Import & Startup (Python 3.12)`
- `Import & Startup (Python 3.13)`
- `Pytest Harness (Python 3.12)`
- `Pytest Harness (Python 3.13)`
- `lint`

### Ruleset Validation, Drift Audit, and Apply Commands

- **Validate manifests offline**:
  ```bash
  .github/scripts/sync-rulesets.sh --validate-local
  ```
- **Audit live GitHub Rulesets for drift** (exits non-zero if any discrepancy is found):
  ```bash
  .github/scripts/sync-rulesets.sh --check
  ```
- **Apply or update GitHub Rulesets idempotently**:
  ```bash
  .github/scripts/sync-rulesets.sh --apply
  ```
- **Verify active rulesets via GitHub API**:
  ```bash
  gh api repos/amankr45/HospitalManagementSystem/rulesets
  gh api repos/amankr45/HospitalManagementSystem/rules/branches/main
  ```

### Local CI Parity & Pending Workflow Coordination

- Run the local CI parity commands in [Linting and Formatting](#linting-and-formatting) and [Local CI Verification Commands](#local-ci-verification-commands) (`uv run ruff check .`, `uv run ruff format --check .`, `uv run python -m compileall -q app main.py`, `DATABASE_URL=sqlite+aiosqlite:///:memory: uv run python main.py`, and `DATABASE_URL=sqlite+aiosqlite:///:memory: uv run pytest`) before pushing.
- **Open PR #5 coordination**: When PR #5 merges and consolidates the six Python 3.12/3.13 matrix jobs (`Build & Compile`, `Import & Startup`, `Pytest Harness`) into `Verify (Python 3.12)` and `Verify (Python 3.13)`, update `.github/rulesets/protect-main.json` in the same change set (or immediately upon merge) to replace those six contexts with `Verify (Python 3.12)` and `Verify (Python 3.13)` (keeping `lint`) and re-run `.github/scripts/sync-rulesets.sh --apply`.
