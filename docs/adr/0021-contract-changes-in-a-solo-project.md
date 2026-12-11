# ADR-0021: How a contract change is reviewed now that the project is solo

- **Status:** accepted (replaces the review clause of ADR-0001)
- **Date:** 29 November 2026
- **Owner:** Sanjay Singh (all roles)

## Context

ADR-0001 says: "Contract changes need review from two roles." `CLAUDE.md` and the pull-request
template repeat it. The project started with six people. Now one person holds every role, so
nobody can satisfy the rule. A rule that nobody can satisfy is ignored, or it blocks the
contract decisions that are still open (ADR-0002, P-03).

The reason for the rule is still valid. Every layer imports `contracts/`. LangGraph checkpoints
store some of its types by module path, and the claims database and the eval fixtures store its
fields. A careless change can make saved cases unreadable or move pinned eval scores.

## Options considered

- **A. Keep "two roles".** No one can satisfy it, so in practice there is no rule.
- **B. No special rule.** A contract change is reviewed like any other change. This loses the
  extra checks that a shared type needs.
- **C. Replace the second reviewer with written evidence and checks.** Chosen.

## Decision

A change to `src/claimsense/contracts/` needs all of these:

1. **An ADR** that names the changed types and fields and states the effect on stored data:
   checkpoints, the claims database, eval fixtures and gold files. If the change is a breaking
   change, the ADR also gives the migration.
2. **A pull request of its own** with one task ID. It changes `contracts/` and only the code that
   must follow it. It does not include unrelated work.
3. **Green CI on that pull request**: `test` (with the strict-msgpack API tests), `compose` and
   `eval-gate`.
4. **A wait of one day** after you open the pull request, before you merge it, and a second
   reading of the diff then. This replaces the second person.

Claude Code still stops and asks before it edits `contracts/` (CLAUDE.md, "Layout and
ownership").

## Consequences

- `CLAUDE.md` (the ownership table and "How we work") and `.github/pull_request_template.md`
  refer to this ADR. ADR-0001 is not edited; this ADR replaces its review clause.
- If the project gets a second contributor again, the two-role review can come back with a new
  ADR.

## Addendum, 11 December 2026: the first change under this rule

The docstring of `src/claimsense/contracts/__init__.py` still stated the old rule ("PR + review
from two roles"). A review of the P-01 to P-08 work found it (finding D07). It now names this ADR.

- **Changed types and fields:** none. Only the module docstring changes.
- **Effect on stored data:** none. Checkpoints, the claims database, the eval fixtures and the gold
  files hold no docstring, and no import path changes.
- **Process:** its own pull request with only this change, green `test`, `compose` and
  `eval-gate`, and a merge no earlier than one day after the pull request opened.

## Links

ADR-0001, ADR-0002, `docs/architecture/TASK_POOL.md` (P-05).
