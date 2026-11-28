"""Rules that must have one definition: money rounding, the approval levels and decisions, and
the dependency list. Each test fails when a second copy appears."""

import pathlib
import re
import tomllib

import claimsense
from claimsense.config import repo_root

SRC = pathlib.Path(claimsense.__file__).resolve().parent


def test_money_is_rounded_only_in_calc():
    """Rule 1: rupees are computed in calc/. `agents/services.py` had its own rounding function
    for the reference calculator. The UI may round an amount the API already computed, for
    display only (ui/views.py, which may not import calc)."""
    allowed = {"ui/views.py"}
    found = [
        rel
        for path in SRC.rglob("*.py")
        if not (rel := path.relative_to(SRC).as_posix()).startswith("calc/")
        and rel not in allowed
        and "ROUND_HALF_UP" in path.read_text(encoding="utf-8")
    ]
    assert not found, found


def test_levels_and_decisions_are_written_once():
    """`contracts.ApprovalLevel` and `ApprovalDecision` define them; the API metrics and the
    request schema restated them as string tuples and a Literal."""
    copies = []
    for path in SRC.rglob("*.py"):
        if path.relative_to(SRC).parts[0] == "contracts":
            continue
        text = path.read_text(encoding="utf-8")
        for sequence in ('"approve", "edit", "reject"', '"adjudicator", "senior"'):
            if sequence in text:
                copies.append(f"{path.relative_to(SRC)}: {sequence}")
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
