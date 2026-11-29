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
    # the money layer (rule 1) depends only on the shared data types and the clause catalogue
    "calc": {"contracts", "clauses"},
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
    """(from package, to package, file:line) for every runtime import between packages.

    Reads `import claimsense.x`, `from claimsense.x import y`, `from claimsense import x` (each
    name is a package) and relative imports. Skips the body of `if TYPE_CHECKING:` (never runs)
    and a module-level `def main()` (a composition root, ADR-0020).
    """
    found = []
    for path in SRC.rglob("*.py"):
        src_pkg = _package(path)
        tree = ast.parse(path.read_text(encoding="utf-8"))
        skipped = set()
        for node in tree.body:
            if isinstance(node, ast.If) and "TYPE_CHECKING" in ast.unparse(node.test):
                skipped |= {id(child) for stmt in node.body for child in ast.walk(stmt)}
            if isinstance(node, ast.FunctionDef) and node.name == "main":
                skipped |= {id(child) for child in ast.walk(node)}
        for node in ast.walk(tree):
            if id(node) in skipped:
                continue
            if isinstance(node, ast.Import):
                modules = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                if node.level:
                    base = path.relative_to(SRC.parent).with_suffix("").parts[: -node.level]
                    module = ".".join((*base, node.module) if node.module else base)
                else:
                    module = node.module or ""
                # `from claimsense import x`: each imported name is a package of its own
                modules = (
                    [f"claimsense.{alias.name}" for alias in node.names]
                    if module == "claimsense"
                    else [module]
                )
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


def test_no_import_cycle_apart_from_the_known_exceptions():
    """Every package cycle today runs through a KNOWN upward import (P-01, mcp_servers -> graph).
    With those removed, the package graph must be acyclic, inside a layer as well as across."""
    graph: dict[str, set[str]] = {}
    for src_pkg, dst_pkg, _ in _imports():
        if src_pkg in LAYERS and dst_pkg in LAYERS and (src_pkg, dst_pkg) not in KNOWN:
            graph.setdefault(src_pkg, set()).add(dst_pkg)
    state: dict[str, int] = {}  # 1 = on the current path, 2 = done

    def cycle_from(node: str, path: list[str]) -> list[str] | None:
        state[node] = 1
        for nxt in sorted(graph.get(node, ())):
            if state.get(nxt) == 1:
                return [*path, node, nxt]
            if nxt not in state and (found := cycle_from(nxt, [*path, node])):
                return found
        state[node] = 2
        return None

    for package in sorted(graph):
        if package not in state and (found := cycle_from(package, [])):
            raise AssertionError(f"import cycle: {' -> '.join(found)}")
