"""One name, one meaning: no two top-level classes in src/claimsense share a name.

A second class with the same name is either a parallel implementation (`ToolError` was defined in
each of the four MCP servers) or a different concept that reads like the first (`Clause` meant a
policy clause in `contracts` and a parser's working record in `ingestion`). Both cost the reader:
an `except` or `isinstance` that names one silently misses the other.
"""

import ast
import pathlib
from collections import defaultdict

import claimsense

SRC = pathlib.Path(claimsense.__file__).resolve().parent


def _module_classes(statements):
    """Classes a module defines, also inside `if`, `try` and `with` blocks (not inside functions,
    where a class is local)."""
    for node in statements:
        if isinstance(node, ast.ClassDef):
            yield node
        elif isinstance(node, (ast.If, ast.Try, ast.With)):
            for block in ("body", "orelse", "finalbody"):
                yield from _module_classes(getattr(node, block, []))
            for handler in getattr(node, "handlers", []):
                yield from _module_classes(handler.body)


def test_no_two_classes_share_a_name():
    where: dict[str, list[str]] = defaultdict(list)
    for path in SRC.rglob("*.py"):
        for node in _module_classes(ast.parse(path.read_text(encoding="utf-8")).body):
            where[node.name].append(path.relative_to(SRC).as_posix())
    shared = {name: files for name, files in where.items() if len(files) > 1}
    assert not shared, shared
