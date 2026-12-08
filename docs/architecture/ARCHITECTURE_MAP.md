# Architecture map

Scanned 28 November 2026 on branch `arch/governance` (base `d95216a`). Regenerate the import graph
with the AST scan described in `PROGRESS.md`; the layer rule itself is enforced by
`tests/architecture/` once round 3 lands.

## 1. Packages and intended layers

A package may import only packages in its own layer or a lower one.

| Layer | Packages | Responsibility |
|---|---|---|
| 0 | `contracts`, `config`, `tracing`, `clauses`, `llm` | Shared data types (frozen; changed only by a reviewed contracts PR), the repository root and settings, tracing redaction |
| 1 | `calc`, `retrieval`, `ingestion`, `memory` | Money (rule 1), policy search, policy-document ingestion, claim history |
| 2 | `mcp_servers` | Tools: claims database, approvals, tariff, policy search, calculator, as MCP servers |
| 3 | `guardrails`, `hooks` | Input/output checks; tool ACL, budget, audit |
| 4 | `agents` | Extraction, coverage, fraud, critic, settlement (model access is `claimsense/llm.py`, layer 0) |
| 5 | `graph` | The claim flow (LangGraph and the local runner) |
| 6 | `api`, `reflexion` | Case API; the offline learning loop |
| 7 | `ui` | Streamlit case UI: a client of the API over HTTP only |

`eval/` sits outside the product and may import any layer.

## 2. Imports that run against the layers

Removed so far: `calc` → `agents` (rounds 4 and 5), `mcp_servers` → `agents` (round 5), `guardrails` → `agents` (round 6), `hooks` → `agents` (round 7). Remaining:

Top-level imports (run at import time):

| From → to | Where | What is imported | Cause |
|---|---|---|---|
| `mcp_servers` → `graph` | `approvals.py` | `ReviewDecision`, `Status` | Approval types live in the graph state (they are stored in checkpoints) |

Lazy imports (inside functions) close these into cycles: `agents`↔`hooks`, `agents`↔`mcp_servers`,
`agents`↔`calc`, `agents`↔`guardrails`, `graph`↔`mcp_servers`. No cycle exists among top-level
imports alone.

## 3. Duplicate implementations found

| Concept | Copies | Status |
|---|---|---|
| Model role → model ID | `agents/llm.py` `ROLES` (6 roles), `config.model_for()`, fallback to the coverage model | Round 1: one set; round 2: `model_for` deleted |
| Repository root | 7: five dead `_ensure_claimsense_on_path` bootstraps, the seeder, tariff's parent walk, three `REPO_ROOT` constants, the pins lookup | Round 2: `config.repo_root()` only |
| Config file path with `CLAIMSENSE_REPO` override | `config.config_path()`, `hooks._config_path()`, `approvals.senior_threshold_inr()` | Round 2: `config.config_path()` only |
| Config file reading | `config.load_config()`, `approvals` own YAML read, `hooks._budgets_config` | Round 2: approvals uses `load_config`; round 9: the hooks read their budgets through `load_config` too, and no YAML parsing is left outside `config.py` (T-08, enforced) |
| Rupee calculation | `calc/adjudication.py` and the dev reference calculator | Kept: the stub services, Reflexion and the E3 experiment use it; the case API, the harness suite and the CI gate use `calc` (P-02, 29 Nov) |
| Starter-pack claim mapping | `reflexion/cases.py` and the eval adapter's copy | Done: one converter, the copy deleted (P-03, ADR-0002) |
| Injection cue patterns | `agents/extraction.py` `INJECTION_PATTERNS`, `guardrails/guardrails.py`, `guardrails/input_guardrails.py` | Done, round 6 (T-06): one base list, `guardrails.INJECTION_PATTERNS`, extended in `guardrails.py` and `input_guardrails.py`; `agents/extraction.py` keeps no copy |

## 4. State ownership

| State | Owner | Store |
|---|---|---|
| Case run (graph state, checkpoints) | `graph` via `api.runner.CaseService` | SQLite checkpointer (`case-data` volume) |
| Policies, claims, settlements, approvals | `mcp_servers.claims_db` | One SQLite file (`CLAIMSENSE_CLAIMS_DB`) |
| Search index | `retrieval` | `chroma-data/` |
| Settings and model IDs | `config` (`config/models.yaml`) | Read-only, cached per path |
| Tool pins | `hooks.pins` (`config/tool_pins.json`) | Read-only |
| Mutable module state to review | `llm.MODELS` (rewritten by `eval/experiments` for a run), `policy_kb._cached_hits` (per-process search cache) | Round 9 (T-09): `llm.every_role_uses(model)` replaces eval's direct rewrite of `MODELS`; `_cached_hits` stays, documented in CLAUDE.md |

## 5. Review by area (second scan, 28 November)

Each area of the governance brief, what was checked, what was found, and its status.

| Area | Checked | Found | Status |
|---|---|---|---|
| UI components and design system | `ui/` modules, `.streamlit/config.toml`, inline styling, formatters | One theme file; one money formatter (`views.inr`); one colour rule (flag badges); screens built in `views.py`, tested without Streamlit; UI imports only `api` (layer test) | In order |
| Business logic and domain model | Money, clause ids, duplicate rules, records | Rupee rounding defined twice (`calc.to_rupees`, `agents.services.rupees`); clause catalogue, records and the DEC-04 rule moved to their owners (rounds 4–5); the eval reference calculator is a second calculator (P-02) | Done, round 15; P-02 kept (29 Nov) |
| API interfaces and data contracts | `api/schemas.py`, `contracts/` | The decision `Literal["approve","edit","reject"]` restates `contracts.ApprovalDecision`; starter-pack mapping twice (P-03) | Done, round 15; P-03 done (29 Nov) |
| State management and data flow | Graph state, checkpoint types, module state | `ReviewDecision`/`Status` stored in checkpoints but imported by `approvals` (P-01); `llm.MODELS` mutation now owned by `llm` (round 9) | P-01 kept: the one known layer exception (29 Nov) |
| Data access and caching | SQLite connections, caches, singletons | 3 connections (checkpointer, claims DB, approval store sharing the claims DB connection); 4 caches, each owned and keyed by path or role; 3 lazy singletons; the claims DB path was defined twice | Round 12 (path); rest in order |
| Configuration and environment variables | Every `CLAIMSENSE_*` read, YAML reads, paths | Repository root ×7, config path ×3, model roles, endpoint ×3, key ×3, YAML parsing ×3 | Rounds 1, 2, 8, 9, 12 |
| Error handling and retry | Exception classes, broad excepts, retry paths | `ToolError` defined 4× (one per MCP server); `OutputGuardViolation` defined 2× (one dead with its only raiser `assert_letter_ok`); broad excepts are the guardrails' documented fail-safes; retry is the case API's `stopped` + `/retry` route | Done, round 14 |
| Logging and observability | Logger names, prints, tracing allowlist | Named audit channels (`claimsense.hooks.audit`, `claimsense.api.audit`) are deliberate; `print` only in CLIs; the redaction allowlist lives once in `claimsense.tracing` | In order |
| Permissions and authentication | Levels, decisions, ACL, approvals | `api/metrics.py` restates `ApprovalLevel` and `ApprovalDecision` as string tuples; tool ACL moved to `hooks` (round 7); approvals sign per purpose | Done, round 15 |
| Naming, directory structure, module boundaries | Duplicate class names, package layers | Three class names used twice: `ToolError`, `OutputGuardViolation`, and `Clause` (the ingestion parser's builder is a different concept from `contracts.Clause`) | Done, round 14 (`ParsedClause`; unique-name test) |
| Utilities and shared infrastructure | Forwarding functions, helpers defined in 3+ modules | 6 forwarders (1 deleted, 5 justified, round 10); no top-level helper defined in three or more modules | Round 10 |
| Testing, build and toolchain | `pyproject.toml` vs `requirements.txt`, Docker constraints, CI | The two dependency lists match today but nothing checks it; Docker constraints are a snapshot (open item in the failure report) | Done, round 15 (guard test) |
