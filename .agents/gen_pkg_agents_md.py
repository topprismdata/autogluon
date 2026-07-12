#!/usr/bin/env python3
"""
Generate a nested AGENTS.md for each member package, driven by the JSON assets
produced by analyze.py. Data is fully derived from AST analysis — no hand-typed
stats.

Usage:  python3 .agents/gen_pkg_agents_md.py   (from repo root)
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AGENTS = os.path.join(ROOT, ".agents")
MEMBERS = ["common", "core", "features", "multimodal", "tabular", "timeseries"]

# Human-oriented one-liner per package + key sub-dirs to know about.
PKG_BLURB = {
    "common": ("Shared utilities used by every other member. The HPO *search "
               "space* primitives (`Space`, `Int`, `Real`, `Categorical`) live here."),
    "core": ("The abstract backbone: `AbstractTrainer`, `Learner`, `AbstractModel`, "
             "Ray/Tune-based HPO executors, calibrators, callbacks. Defines the "
             "contracts every predictor/model implements. Also the **version source "
             "of truth** (`version.py`)."),
    "features": ("Tabular feature generators (the `AbstractFeatureGenerator` "
                 "contract + concrete generators: datetime, text, categorical, etc.). "
                 "Consumed by `tabular`; depends only on `common`."),
    "multimodal": ("Deep-learning predictor for image/text/multimodal. The largest "
                   "member (~147 files). Built on PyTorch Lightning + transformers. "
                   "Entry point `MultiModalPredictor`. Also exposes the Chronos "
                   "foundation-model path via `timeseries` consumers."),
    "tabular": ("The flagship AutoML predictor. `TabularPredictor` orchestrates "
                "ensembles of many model types (RF, GBM, XT, KNN, NN, + the "
                "`multimodal`/`automm` deep models). Also houses `configs/` for "
                "preset hyperparameter sets."),
    "timeseries": ("Forecasting predictor. `TimeSeriesPredictor` + the "
                   "`TimeSeriesDataFrame` container. Includes Chronos foundation "
                   "models and many statistical/ML local models."),
}

# Key subdirectories worth pointing an agent at, per package.
KEY_DIRS = {
    "common": [("src/autogluon/common/space.py", "HPO search-space primitives (`Space`, `Int`, `Real`, `Categorical`)")],
    "core": [
        ("src/autogluon/core/learner.py", "`AbstractLearner` contract"),
        ("src/autogluon/core/trainer/abstract_trainer.py", "`AbstractTrainer` contract"),
        ("src/autogluon/core/models/abstract/abstract_model.py", "`AbstractModel` base for all models"),
        ("src/autogluon/core/hpo/", "Ray/Tune HPO executors + space converters"),
        ("src/autogluon/core/calibrate/", "probability calibration"),
        ("src/autogluon/core/_setup_utils.py", "shared version/dependency caps — single source of truth"),
    ],
    "features": [("src/autogluon/features/generators/", "concrete feature generators (datetime/text/categorical...)")],
    "multimodal": [
        ("src/autogluon/multimodal/predictor.py", "`MultiModalPredictor` entry point"),
        ("src/autogluon/multimodal/data/", "data processing / preprocessing"),
        ("src/autogluon/multimodal/models/", "torch model definitions"),
        ("src/autogluon/multimodal/optimization/", "training loop / Lightning modules"),
    ],
    "tabular": [
        ("src/autogluon/tabular/predictor/predictor.py", "`TabularPredictor` entry point"),
        ("src/autogluon/tabular/models/", "all model implementations, each in its own subpackage"),
        ("src/autogluon/tabular/models/automm/", "bridge that runs `MultiModalPredictor` inside tabular ensembles"),
        ("src/autogluon/tabular/configs/", "preset hyperparameter sets (referenced by `presets=`)"),
        ("src/autogluon/tabular/trainer/", "`AutoTrainer` — orchestrates the ensemble"),
        ("src/autogluon/tabular/learner/", "`TabularLearner`"),
    ],
    "timeseries": [
        ("src/autogluon/timeseries/predictor.py", "`TimeSeriesPredictor` entry point"),
        ("src/autogluon/timeseries/dataset/", "`TimeSeriesDataFrame` container"),
        ("src/autogluon/timeseries/models/", "all forecasting models incl. Chronos foundation models"),
        ("src/autogluon/timeseries/trainer/", "`AutoGluonTimeSeriesTrainer`"),
    ],
}


def load(name):
    with open(os.path.join(AGENTS, name), encoding="utf-8") as fh:
        return json.load(fh)


packages = load("packages.json")["packages"]
surface = load("api_surface.json")
entries = load("entry_points.json")["entry_points"]
graph = load("dependency_graph.json")["edges"]

for pkg in MEMBERS:
    stat = packages[pkg]
    pkg_entries = [e for e in entries if e["package"] == pkg]
    deps = graph.get(f"autogluon.{pkg}", [])
    deps = [d.replace("autogluon.", "") for d in deps]

    lines = []
    lines.append(f"# `autogluon.{pkg}` — AGENTS.md\n")
    lines.append(f"> Nested agent doc for the **`{pkg}/`** package. "
                 f"Parent: [`../AGENTS.md`](../AGENTS.md). "
                 f"Stats below are AST-derived (run `python3 ../.agents/analyze.py` to refresh).\n")
    lines.append(f"## Role\n\n{PKG_BLURB[pkg]}\n")

    lines.append("## Stats (AST-derived)\n")
    lines.append(f"| metric | value |\n|---|---|\n")
    lines.append(f"| python files | {stat['py_files']} |\n")
    lines.append(f"| public classes | {stat['public_classes']} |\n")
    lines.append(f"| public functions | {stat['public_functions']} |\n")
    lines.append(f"| test files | {stat['test_files']} |\n")
    lines.append(f"| depends on | {', '.join('`'+d+'`' for d in deps) if deps else '— (leaf)'} |\n")
    lines.append(f"\nLayout: `{pkg}/src/autogluon/{pkg}/` (source) · `{pkg}/tests/` (pytest).\n")

    if KEY_DIRS.get(pkg):
        lines.append("## Key locations\n\n| path | what |\n|---|---|\n")
        for path, what in KEY_DIRS[pkg]:
            lines.append(f"| `{path}` | {what} |\n")

    if pkg_entries:
        lines.append("## Entry-point classes (file:line)\n\n")
        lines.append("| class | location | key methods |\n|---|---|---|\n")
        for e in pkg_entries[:12]:
            meths = ", ".join(f"`{m}`" for m in e["methods"][:6])
            if len(e["methods"]) > 6:
                meths += ", …"
            lines.append(f"| `{e['name']}` | `{e['file']}:{e['line']}` | {meths} |\n")

    # Top public classes (most methods first) — the likely-interesting ones
    cls = sorted(surface[pkg]["classes"], key=lambda c: -len(c["methods"]))
    notable = [c for c in cls if len(c["methods"]) >= 4][:8]
    if notable:
        lines.append("\n## Largest public classes (by method count)\n\n")
        lines.append("| class | methods | location |\n|---|---|---|\n")
        for c in notable:
            lines.append(f"| `{c['name']}` | {len(c['methods'])} | `{c['file']}:{c['lineno']}` |\n")

    lines.append("\n## Build / test this package\n\n")
    lines.append("```bash\n")
    lines.append(f"pip install -e {pkg}/            # editable install of just this member\n")
    lines.append(f"cd {pkg} && pytest tests/ -x     # run this package's tests\n")
    lines.append("ruff check . && ruff format .   # lint/format (root config)\n")
    lines.append("```\n")

    lines.append("\n---\n*This file is generated by `.agents/gen_pkg_agents_md.py`. "
                 "Do not hand-edit the stats; re-run the generator after structural changes.*\n")

    out = os.path.join(ROOT, pkg, "AGENTS.md")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("".join(lines))
    print(f"  wrote {pkg}/AGENTS.md ({len(''.join(lines))} bytes)")

print("\nDone.")
