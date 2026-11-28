# Architecture task pool

Ordered by value and risk. "Pending" items need a decision from the owner (Sanjay Singh) before
code changes; independent work continues meanwhile.

## Done

| ID | Task | Round |
|---|---|---|
| T-01 | One set of model roles in code and YAML; no silent fallback model (SEC-1) | 1 |
| T-02 | One rule for the repository root and the config path; dead bootstraps deleted; `model_for` deleted | 2 |

## Next

| ID | Task | Value | Risk | Notes |
|---|---|---|---|---|
| T-03 | Layer rule as a test (`tests/architecture/`), with today's exceptions listed and shrinking | High: stops new upward imports | Low | Round 3 |
| T-07 | Move the clause catalogue (`agents/clauses.py`) below `calc` | High: money layer stops depending on agents | Medium: many importers | Not into `contracts/` (that needs a reviewed contracts PR) |
| T-10 | Move `PolicyInfo`, `PastClaim`, `line_fingerprint`, `in_bill_duplicates` out of `agents/services.py` to the layer that owns them | High | Medium | Check MCP tool schemas and pins after the move |
| T-11 | Move `as_data`, `DATA_RULE` and the injection patterns to `guardrails` (their owner); agents import them | Medium | Medium | Rule 2 code in one place |
| T-12 | Tool access control (`agents/permissions.py`) and hooks: decide the owner | Medium | Medium | |
| T-06 | Examine the three injection-pattern lists for real duplication | Medium | Low | |
| T-08 | `hooks._budgets_config` reads YAML itself; use `load_config` with the same tolerance | Low | Low | |
| T-09 | Mutable module state: `llm.MODELS` rewritten by experiments | Low | Low | Document or replace with a context manager |
| T-13 | Duplicate ADR number 0005 (two files) | Low | Low | Docs only |

## Pending confirmation

| ID | Item | Why it needs you |
|---|---|---|
| P-01 | `approvals` imports `ReviewDecision`/`Status` from `graph.state` | Moving them changes the module path stored in checkpoints: saved cases would no longer load. A breaking migration |
| P-02 | T-04: the eval dev reference calculator is a second rupee implementation | Deleting it changes how `eval.full` scores; the agent-suite composite is pinned in reports |
| P-03 | T-05 / ADR-0002: two starter-pack claim mappings | A contracts decision (ADR-0002 is still "proposed") |
| P-04 | Agent prompts inline in code (CLAUDE.md known drift, REF-16) | The owner's call per CLAUDE.md |
| P-05 | Any change in `contracts/` | Needs a reviewed contracts PR |
| P-06 | Hand-worked rounding cases for `calc/` (CI-H1) | The human writes `calc/` cases first |
