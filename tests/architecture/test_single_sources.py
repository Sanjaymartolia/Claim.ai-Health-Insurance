"""Rules that must have one definition: money rounding, the approval levels and decisions, and
the dependency list. Each test fails when a second copy appears."""

import ast
import pathlib
import re
import tomllib

import claimsense
from claimsense.config import repo_root

SRC = pathlib.Path(claimsense.__file__).resolve().parent


#: Rounding outside calc/ that is not money arithmetic, with the reason. Anything else that calls
#: `.quantize(` (half-up or the default banker's rounding) is a second money rule.
NOT_MONEY_ROUNDING = {
    "ui/views.py": "display: formats an amount the API computed (the UI may not import calc)",
    "reflexion/metrics.py": "report: rounds a mean error statistic for printing",
}


def test_money_is_rounded_only_in_calc():
    """Rule 1: rupees are computed in calc/. `agents/services.py` had its own rounding function
    for the reference calculator."""
    found = sorted(
        rel
        for path in SRC.rglob("*.py")
        if not (rel := path.relative_to(SRC).as_posix()).startswith("calc/")
        and rel not in NOT_MONEY_ROUNDING
        and ".quantize(" in path.read_text(encoding="utf-8")
    )
    assert not found, found


DECISIONS = {"approve", "edit", "reject"}
LEVELS = {"adjudicator", "senior"}


def _string_sets(tree: ast.AST):
    """Each tuple, list or set literal of strings, and each Literal[...] of strings."""
    for node in ast.walk(tree):
        elements = None
        if isinstance(node, (ast.Tuple, ast.List, ast.Set)):
            elements = node.elts
        elif isinstance(node, ast.Subscript) and ast.unparse(node.value).endswith("Literal"):
            inner = node.slice
            elements = inner.elts if isinstance(inner, ast.Tuple) else [inner]
        if elements and all(
            isinstance(e, ast.Constant) and isinstance(e.value, str) for e in elements
        ):
            yield node.lineno, {e.value for e in elements}


def test_levels_and_decisions_are_written_once():
    """`contracts.ApprovalLevel` and `ApprovalDecision` define them; the API metrics and the
    request schema restated them as string tuples and a Literal. Any literal collection naming two
    or more decisions, or both levels, outside contracts/ is a copy, in any order."""
    copies = []
    for path in SRC.rglob("*.py"):
        if path.relative_to(SRC).parts[0] == "contracts":
            continue
        for line, values in _string_sets(ast.parse(path.read_text(encoding="utf-8"))):
            if len(values & DECISIONS) >= 2 or values >= LEVELS:
                copies.append(f"{path.relative_to(SRC)}:{line} {sorted(values)}")
    assert not copies, copies


def _requirements(text_lines) -> set[str]:
    out = set()
    for line in text_lines:
        line = line.split(" #")[0].strip()
        if line and not line.startswith(("#", "-")):
            out.add(re.sub(r"\s+", "", line).replace('"', "'").lower())
    return out


def test_requirements_txt_mirrors_pyproject():
    """pyproject.toml is the source; requirements.txt mirrors every dependency and extra (its
    header says so). Nothing checked it, so the two could drift silently."""
    root = repo_root()
    project = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    declared = [*project.get("dependencies", [])]
    for extra in project.get("optional-dependencies", {}).values():
        declared += [d for d in extra if not d.lower().startswith("claimsense")]
    mirrored = (root / "requirements.txt").read_text(encoding="utf-8").splitlines()
    assert _requirements(declared) == _requirements(mirrored)


def test_the_request_schema_uses_the_decision_enum():
    from claimsense.api.schemas import DecisionIn
    from claimsense.contracts import ApprovalDecision

    assert DecisionIn.model_fields["decision"].annotation is ApprovalDecision
