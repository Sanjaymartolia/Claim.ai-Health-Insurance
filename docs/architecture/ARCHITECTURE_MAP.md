# Architecture map

Scanned 28 November 2026 on branch `arch/governance` (base `d95216a`). Regenerate the import graph
with the AST scan described in `PROGRESS.md`; the layer rule itself is enforced by
`tests/architecture/` once round 3 lands.

## 1. Packages and intended layers

A package may import only packages in its own layer or a lower one.

| Layer | Packages | Responsibility |
|---|---|---|
| 0 | `contracts`, `config`, `tracing`, `clauses` | Shared data types (frozen; changed only by a reviewed contracts PR), the repository root and settings, tracing redaction |
| 1 | `calc`, `retrieval`, `ingestion`, `memory` | Money (rule 1), policy search, policy-document ingestion, claim history |
| 2 | `mcp_servers` | Tools: claims database, approvals, tariff, policy search, calculator, as MCP servers |
| 3 | `guardrails`, `hooks` | Input/output checks; tool ACL, budget, audit |
| 4 | `agents` | Extraction, coverage, fraud, critic, settlement; model access (`llm.py`) |
| 5 | `graph` | The claim flow (LangGraph and the local runner) |
| 6 | `api`, `reflexion` | Case API; the offline learning loop |
| 7 | `ui` | Streamlit case UI: a client of the API over HTTP only |

`eval/` sits outside the product and may import any layer.

## 2. Imports that run against the layers (28 Nov)

Top-level imports (run at import time):

| From → to | Where | What is imported | Cause |
|---|---|---|---|
| `calc` → `agents` | `calc/adjudication.py` (lazy) | `in_bill_duplicates` | Lives in `agents/services.py` (T-10). The clause catalogue moved to layer 0 in round 4 |
| `mcp_servers` → `agents` | `claims_db.py`, `seed_dev_policies.py` | `PolicyInfo`, `PastClaim`, `line_fingerprint` | Tool data types live in `agents/services.py` |
| `mcp_servers` → `graph` | `approvals.py` | `ReviewDecision`, `Status` | Approval types live in the graph state (they are stored in checkpoints) |
| `guardrails` → `agents` | `guardrails.py` | `INJECTION_PATTERNS`, `verify_spans`, `as_data`, `DATA_RULE` | Injection patterns and the data-tagging rule live in `agents` |
| `hooks` → `agents` | `hooks.py` | `TOOL_ACL`, `ToolBelt`, `ToolPermissionError` | Tool access control lives in `agents/permissions.py` |

Lazy imports (inside functions) close these into cycles: `agents`↔`hooks`, `agents`↔`mcp_servers`,
`agents`↔`calc`, `agents`↔`guardrails`, `graph`↔`mcp_servers`. No cycle exists among top-level
imports alone.

## 3. Duplicate implementations found

| Concept | Copies | Status |
|---|---|---|
| Model role → model ID | `agents/llm.py` `ROLES` (6 roles), `config.model_for()`, fallback to the coverage model | Round 1: one set; round 2: `model_for` deleted |
| Repository root | 7: five dead `_ensure_claimsense_on_path` bootstraps, the seeder, tariff's parent walk, three `REPO_ROOT` constants, the pins lookup | Round 2: `config.repo_root()` only |
| Config file path with `CLAIMSENSE_REPO` override | `config.config_path()`, `hooks._config_path()`, `approvals.senior_threshold_inr()` | Round 2: `config.config_path()` only |
| Config file reading | `config.load_config()`, `approvals` own YAML read, `hooks._budgets_config` | Round 2: approvals uses `load_config`; hooks keeps its tolerant budget reader (task T-08) |
| Rupee calculation | `calc/adjudication.py` and the eval dev reference calculator | Open (task T-04) |
| Starter-pack claim mapping | `api/demo.py` and `reflexion/cases.py` | Open (task T-05, ADR-0002) |
| Injection cue patterns | `agents/extraction.py` `INJECTION_PATTERNS`, `guardrails/guardrails.py`, `guardrails/input_guardrails.py` | To examine (task T-06) |

## 4. State ownership

| State | Owner | Store |
|---|---|---|
| Case run (graph state, checkpoints) | `graph` via `api.runner.CaseService` | SQLite checkpointer (`case-data` volume) |
| Policies, claims, settlements, approvals | `mcp_servers.claims_db` | One SQLite file (`CLAIMSENSE_CLAIMS_DB`) |
| Search index | `retrieval` | `chroma-data/` |
| Settings and model IDs | `config` (`config/models.yaml`) | Read-only, cached per path |
| Tool pins | `hooks.pins` (`config/tool_pins.json`) | Read-only |
| Mutable module state to review | `agents.llm.MODELS` (rewritten by `eval/experiments` for a run), `policy_kb._cached_hits` (per-process search cache) | See task T-09 |
