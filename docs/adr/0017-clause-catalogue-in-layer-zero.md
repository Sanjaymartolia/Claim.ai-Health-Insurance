# ADR-0017: The clause catalogue is a layer-0 module

- **Status:** accepted
- **Date:** 28 November 2026
- **Owner:** Sanjay Singh (all roles)

## Context

The clause ids of the policy wording (`HOSPITALISATION`, `CO_PAY`, `POLICY_PERIOD`, …) lived in
`agents/clauses.py`. The calculator needs them for its deduction reasons, so the money layer
imported the agents package (`calc` → `agents`), against the layers of
`docs/architecture/ARCHITECTURE_MAP.md`. 23 modules imported the catalogue.

Options:

1. `calc/clauses.py`: clause ids are policy wording, not money logic; this mixes two concepts.
2. `contracts/clauses.py`: correct layer, but `contracts/` changes need a reviewed contracts PR.
3. `claimsense/clauses.py`, a top-level module in layer 0 beside `config.py`.

## Decision

Option 3. The module is moved unchanged (constants only, no types), every importer is migrated,
and `agents/clauses.py` is deleted without a compatibility alias.

## Consequences

- `calc` → `agents` remained only for the lazy `in_bill_duplicates` import (task T-10); that moved too
  (ADR-0018), so `calc` now imports only `contracts` and `clauses`.
- No stored data changes: clause ids are strings, and no checkpoint stores this module's path.
- Historical records (ADRs, contribution logs) keep the old path: they describe their date.
