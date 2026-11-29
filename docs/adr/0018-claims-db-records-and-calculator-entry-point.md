# ADR-0018: Claims-database records and the calculator's entry point live with their owners

- **Status:** accepted
- **Date:** 28 November 2026
- **Owner:** Sanjay Singh (all roles)

## Context

`agents/services.py` defined five things that lower layers need:

| Name | What it is | Used by |
|---|---|---|
| `PolicyInfo`, `PastClaim` | The records the claims database stores and returns | claims-db, the seeder, the agents, the memory interface, the API, eval |
| `line_fingerprint` | The stored id of a bill line, for the cross-claim duplicate check | claims-db, the fraud screen |
| `in_bill_duplicates` | The DEC-04 money rule: a line billed twice in one bill is deducted | the calculator, the fraud screen, the reference calculator |
| `real_calculate` | The calculator's entry point: `adjudicate` with the default rules, plus version and flags | the calculator tool, the agents' `Services`, eval |

So `calc` and `mcp_servers` imported `agents`, against the layers.

## Decision

- `PolicyInfo`, `PastClaim`, `line_fingerprint` move unchanged to `mcp_servers/records.py`, next to
  the claims database that owns them. The `memory.HistoryStore` interface refers to `PastClaim`
  there (type-only import). Not into `contracts/`, which needs a reviewed contracts PR.
- `in_bill_duplicates` and `real_calculate` move unchanged to `calc/adjudication.py`, the owner of
  the money rule and of the calculator.
- Every caller is migrated; the `claimsense.agents` re-exports of `PolicyInfo` and `PastClaim` are
  deleted. No compatibility alias.

## Consequences

- `calc` imports only `contracts`, as the layer test requires; `mcp_servers` no longer imports
  `agents`. The known exceptions in `tests/architecture/test_layers.py` drop from 5 to 3.
- No stored data changes: neither record type is part of the graph state (checked: the state holds
  `Admissibility`, which has only plain fields), and the claims database stores columns, not
  objects.
- The relocation adds no money logic; the existing calculator, fraud and settlement tests cover it.
