# ADR-0020: Tool access control lives in `hooks`; a CLI `main()` is a composition root

- **Status:** accepted
- **Date:** 28 November 2026
- **Owner:** Sanjay Singh (all roles)

## Context

`agents/permissions.py` held `TOOL_ACL` (which agent may call which tool), `ToolBelt` (the one
seam every agent tool call goes through) and `ToolPermissionError`. It depends only on
`contracts`. `hooks` (layer 3), which owns the per-claim ACL, the budget and the audit and
subclasses `ToolBelt` as `HookedToolBelt`, therefore imported `agents` (layer 4).

The pin CLI, `python -m claimsense.hooks.pins --update`, also imported `agents` inside `main()`
to build the real tool set it fingerprints. That command is documented and run in CI.

## Decision

1. `agents/permissions.py` moves unchanged to `hooks/permissions.py`. Every importer is migrated;
   the `claimsense.agents` re-exports of `TOOL_ACL`, `ToolBelt` and `ToolPermissionError` are
   deleted.
2. The layer test treats imports inside a function named `main` as a composition root: a module's
   command-line entry point assembles the application and may import any layer. The rule is
   written in the test and in CLAUDE.md, not hidden in the exception list.

## Consequences

- `hooks` no longer imports `agents` at run time. Known layer exceptions: 2 → 1 (P-01, which needs
  a decision because it changes the module path stored in checkpoints).
- Tool access control has one owner, next to the hooks that extend it.
- A `main()` that grows into library code would escape the layer rule; review keeps `main()`
  functions to argument parsing and wiring.
