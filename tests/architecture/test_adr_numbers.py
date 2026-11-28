"""Each architecture decision record has its own number (docs/adr/NNNN-title.md).

Two ADRs written in parallel by different team members share 0005; both now say so and name the
other. Renumbering would break the citations in a dozen documents, so that pair is the one known
exception, and the list may only shrink.
"""

from collections import Counter

from claimsense.config import repo_root

KNOWN_SHARED = {"0005"}  # held-out scoring / memory ownership


def _numbers() -> Counter:
    return Counter(
        path.name[:4] for path in (repo_root() / "docs" / "adr").glob("[0-9][0-9][0-9][0-9]-*.md")
    )


def test_no_new_adr_reuses_a_number():
    shared = {number for number, count in _numbers().items() if count > 1}
    assert shared <= KNOWN_SHARED, f"ADR numbers used twice: {sorted(shared - KNOWN_SHARED)}"


def test_the_known_shared_numbers_only_shrink():
    shared = {number for number, count in _numbers().items() if count > 1}
    assert KNOWN_SHARED <= shared, f"no longer shared: remove {sorted(KNOWN_SHARED - shared)}"
