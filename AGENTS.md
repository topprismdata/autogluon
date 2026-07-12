# AGENTS.md

> This file is for AI coding agents. It is a concise map of the repo so you can
> navigate, build, test, and edit AutoGluon without reading every README first.
> Humans: see [README.md](./README.md) and [CONTRIBUTING.md](./CONTRIBUTING.md).

## What this project is

AutoGluon is an AutoML toolkit by AWS. It trains high-accuracy ML / DL models
on **tabular**, **time series**, **image/text/multimodal** data with a few lines
of code. Python 3.10–3.13, Apache-2.0.

## Repo layout — it is a uv workspace monorepo

AutoGluon is **NOT** a single package. The root `pyproject.toml` declares a
`[tool.uv.workspace]` with **7 members**, each an independently-publishable
PEP 621 package living in its own top-level directory:

```
<module>/                 # one workspace member each
  pyproject.toml          # build config; version/deps are DYNAMIC (see below)
  setup.py                # thin wrapper, pulls caps from core/_setup_utils.py
  src/autogluon/<module>/ # actual importable package (namespace package)
  tests/                  # pytest suite for this member only
```

| Dir | Imports as | What it does |
|-----|-----------|--------------|
| `common/`  | `autogluon.common`    | Shared utils, `Space` HPO types |
| `core/`    | `autogluon.core`      | Base classes, trainer/learner abstractions, **version source of truth** |
| `features/`| `autogluon.features`  | Feature generators (tabular) |
| `tabular/` | `autogluon.tabular`   | `TabularPredictor` + models (RF, GBM, NN, etc.) |
| `timeseries/` | `autogluon.timeseries` | `TimeSeriesPredictor`, Chronos foundation models |
| `multimodal/` | `autogluon.multimodal` | `MultiModalPredictor` (image/text/Vision-Language) |
| `autogluon/`  | `autogluon`           | Meta-package that depends on all of the above |

**Key gotcha:** when editing a module, work under `<module>/src/autogluon/<module>/`,
never under a top-level `autogluon/` source tree — that meta-dir only holds packaging.

## Versioning — single source of truth

- The current version lives in **`VERSION`** at the repo root (e.g. `1.5.1`).
- `core/src/autogluon/core/version.py` exposes `__version__`.
- Per-package `pyproject.toml` files mark `version` as `dynamic` — they do **not**
  hardcode it. At build time, each `setup.py` reads shared dependency caps from
  `core/_setup_utils.py`. If you touch version or dependency bounds, edit there.

## Build & install

This repo uses **uv** (the workspace + `uv.lock` are committed).

```bash
# Full dev install from source (handles GPU/CPU detection, optional extras):
./full_install.sh

# Or with uv directly:
uv sync --all-extras            # resolves the whole workspace from uv.lock

# Editable install of one member, e.g. tabular only:
pip install -e tabular/
```

Install docs are split by OS / install-method (15+ files under `docs/install-*.md`).
As an agent, default to `docs/install-cpu-pip.md` unless the user needs GPU/conda.

## Tests

Each member has its own `tests/` dir with a `conftest.py`. Run from the member dir:

```bash
cd tabular && pytest tests/ -x          # this member only
cd timeseries && pytest tests/ -x
```

Pytest is the test runner. `-x` stops at first failure (recommended for iteration).

## Linting & formatting

- **Ruff** is the linter/formatter (see root `pyproject.toml` → `[tool.ruff]`).
  - `line-length = 119`, `target-version = "py310"`
  - `isort.known-first-party = ["autogluon"]` — sibling imports are first-party.
- pre-commit hooks are configured in `.pre-commit-config.yaml`.
- `codespell.yml` runs spell checks in CI.

```bash
ruff check .          # lint
ruff format .         # format
pre-commit run --all-files
```

## CI

Workflows live in `.github/workflows/`. The ones that matter for contributors:
- `continuous_integration.yml` — main PR gate (lint + tests across modules).
- `platform_tests-command.yml` — scheduled platform matrix tests.
- `codeql.yml` / `codeguru-reviewer.yml` — security scans.

Keep your change green on `continuous_integration.yml` at minimum.

## Docs

- Source: `docs/` — **71 markdown + 12 rst** files. API references are `.rst`
  consumed by Sphinx (`docs/api/*.rst`), tutorials and install guides are `.md`
  (MkDocs/Material-style). Built site → `https://auto.gluon.ai`.
- The hosted docs are aimed at humans and contain many image-heavy, badge-laden
  pages. When an agent needs AutoGluon knowledge, prefer reading the `.md`/`.rst`
  source in this repo over scraping the rendered HTML.

## Conventions to respect when editing

1. **Namespace packages**: imports look like `autogluon.tabular.models...`.
   When adding a module, place it under the right `<member>/src/autogluon/<member>/`.
2. **Don't hardcode versions or dependency bounds** in a member's `pyproject.toml`;
   they're injected by `setup.py` from `core/_setup_utils.py`.
3. **Sibling deps stay local**: the root `[tool.uv.sources]` maps
   `autogluon.*` to workspace members, so don't replace them with PyPI pins.
4. **Match Ruff style** (line length 119, isort first-party = `autogluon`).
5. **One concern per PR**; follow `.github/PULL_REQUEST_TEMPLATE.md`.

## Quick entry points for common tasks

| Task | Start here |
|------|-----------|
| Add a new tabular model | `tabular/src/autogluon/tabular/models/` + registry in `tabular/src/autogluon/tabular/models/__init__.py` |
| Add a time-series model | `timeseries/src/autogluon/timeseries/models/` |
| Change default hyperparameters | `tabular/src/autogluon/tabular/configs/` |
| Modify the public `TabularPredictor` API | `tabular/src/autogluon/tabular/predictor/predictor.py` |
| Bump version | `VERSION` (+ `core/src/autogluon/core/version.py` is generated) |

## Where humans go for more

- [CONTRIBUTING.md](./CONTRIBUTING.md) — contribution flow, dev setup details.
- [AWESOME.md](./AWESOME.md) — curated tutorials, talks, ecosystem (large file).
- [docs/index.md](./docs/index.md) — documentation site root.
