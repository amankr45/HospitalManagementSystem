# Agent & Developer Guide

This repository uses [`uv`](https://docs.astral.sh/uv/) to manage dependencies and Python versions (`>=3.12`, tested on Python `3.12` and `3.13` in CI).

## Local Verification Commands

Run these commands from the repository root to mirror every check executed by `.github/workflows/ci.yml`.

### 1. Dependency Sync & Lockfile Check

Install locked runtime dependencies:

```bash
uv sync --locked
```

Install locked runtime and development (`pytest`) dependencies:

```bash
uv sync --locked --group dev
```

To target a specific Python version from the CI matrix (`3.12` or `3.13`), set `UV_PYTHON`:

```bash
UV_PYTHON=3.12 uv sync --locked
UV_PYTHON=3.13 uv sync --locked
```

### 2. Bytecode Compilation Check

Matches the `build-and-compile` CI job:

```bash
uv run python -m compileall -q app main.py
```

### 3. Entrypoint Startup & Module Import Verification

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

### 4. Automated Tests (`pytest`)

Matches the `pytest-harness` CI job. Once a `tests/` directory is added, CI runs `pytest` automatically on Python `3.12` and `3.13`:

```bash
DATABASE_URL=sqlite+aiosqlite:///:memory: uv run pytest
```
