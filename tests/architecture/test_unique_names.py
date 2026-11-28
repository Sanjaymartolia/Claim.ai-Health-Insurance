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


def test_no_two_classes_share_a_name():
    where: dict[str, list[str]] = defaultdict(list)
    for path in SRC.rglob("*.py"):
        for node in ast.parse(path.read_text(encoding="utf-8")).body:
            if isinstance(node, ast.ClassDef):
                where[node.name].append(path.relative_to(SRC).as_posix())
    shared = {name: files for name, files in where.items() if len(files) > 1}
    assert not shared, shared
