"""The package layers of src/claimsense, checked on every import.

The layers are described in docs/architecture/ARCHITECTURE_MAP.md, section 1.

A package may import only its own layer or a lower one. Imports inside functions count too: they
hide the same dependency. Two kinds do not count: imports under `if TYPE_CHECKING:`, which never
run, and imports inside a function named `main`. A module's `main()` is a command-line entry point
(`python -m claimsense.<module>`): it assembles the application, so it may reach any layer.

`KNOWN` lists the upward imports that exist today, each with the task that removes it
(docs/architecture/TASK_POOL.md). A new upward import fails the first test; an entry that no
longer occurs fails the second, so the list can only shrink.
"""

from __future__ import annotations

import ast
import pathlib

import claimsense

SRC = pathlib.Path(claimsense.__file__).resolve().parent

LAYERS = {
    "contracts": 0,
    "clauses": 0,
    "llm": 0,
    "config": 0,
    "tracing": 0,
    "calc": 1,
    "retrieval": 1,
    "ingestion": 1,
    "memory": 1,
    "mcp_servers": 2,
    "guardrails": 3,
    "hooks": 3,
    "agents": 4,
    "graph": 5,
    "api": 6,
    "reflexion": 6,
    "ui": 7,
}

#: Packages whose dependencies are narrower than their layer allows.
ONLY = {
    "contracts": set(),  # shared data types depend on nothing in the product
    "calc": {"contracts"},  # the money layer (rule 1) depends only on the data types
    "ui": {"api", "contracts", "config"},  # a client of the case API only (ADR-0015)
}

#: Upward imports that exist today -> the task that removes them.
KNOWN = {
    ("mcp_servers", "graph"): "P-01: approvals import ReviewDecision/Status from graph.state",
}


def _package(path: pathlib.Path) -> str:
    parts = path.relative_to(SRC).parts
    return parts[0].removesuffix(".py") if parts != ("__init__.py",) else "claimsense"


def _imports() -> list[tuple[str, str, str]]:
    """(from package, to package, file:line) for every runtime import between packages."""
    found = []
    for path in SRC.rglob("*.py"):
        src_pkg = _package(path)
        tree = ast.parse(path.read_text(encoding="utf-8"))
        type_only = {
            id(child)
            for node in ast.walk(tree)
            if isinstance(node, ast.If) and "TYPE_CHECKING" in ast.unparse(node.test)
            for child in ast.walk(node)
        }
        entry_points = {  # composition roots: a CLI main() may import any layer
            id(child)
            for node in ast.walk(tree)
            if isinstance(node, ast.FunctionDef) and node.name == "main"
            for child in ast.walk(node)
        }
        for node in ast.walk(tree):
            if id(node) in type_only or id(node) in entry_points:
                continue
            if isinstance(node, ast.Import):
                modules = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                modules = [node.module]
            elif isinstance(node, ast.ImportFrom) and node.level:
                base = path.relative_to(SRC.parent).with_suffix("").parts[: -node.level]
                modules = [".".join((*base, node.module) if node.module else base)]
            else:
                continue
            for module in modules:
                parts = module.split(".")
                if parts[0] == "claimsense" and len(parts) > 1 and parts[1] != src_pkg:
                    found.append((src_pkg, parts[1], f"{path.relative_to(SRC)}:{node.lineno}"))
    return found


def _violations() -> dict[tuple[str, str], list[str]]:
    out: dict[tuple[str, str], list[str]] = {}
    for src_pkg, dst_pkg, where in _imports():
        if src_pkg not in LAYERS or dst_pkg not in LAYERS:
            continue
        upward = LAYERS[dst_pkg] > LAYERS[src_pkg]
        narrower = src_pkg in ONLY and dst_pkg not in ONLY[src_pkg]
        if upward or narrower:
            out.setdefault((src_pkg, dst_pkg), []).append(where)
    return out


def test_every_package_has_a_layer():
    packages = {p.name.removesuffix(".py") for p in SRC.iterdir() if p.name != "__init__.py"}
    packages -= {"__pycache__"}
    assert packages == set(LAYERS), packages ^ set(LAYERS)


def test_no_new_import_runs_against_the_layers():
    new = {pair: where for pair, where in _violations().items() if pair not in KNOWN}
    assert not new, f"imports against the layers (ARCHITECTURE_MAP.md section 1): {new}"


def test_the_list_of_known_exceptions_only_shrinks():
    gone = set(KNOWN) - set(_violations())
    assert not gone, f"fixed: remove {sorted(gone)} from KNOWN and the task pool"
