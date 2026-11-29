# Architecture task pool

Ordered by value and risk. "Pending" items need a decision from the owner (Sanjay Singh) before
code changes; independent work continues meanwhile.

## Done

| ID | Task | Round |
|---|---|---|
| T-01 | One set of model roles in code and YAML; no silent fallback model (SEC-1) | 1 |
| T-02 | One rule for the repository root and the config path; dead bootstraps deleted; `model_for` deleted | 2 |
| T-03 | Layer rule as a test, with a shrinking list of known exceptions | 3 |
| T-07 | Clause catalogue moved to layer 0 (`claimsense/clauses.py`, ADR-0017) | 4 |
| T-10 | Claims-db records to `mcp_servers/records.py`; `in_bill_duplicates` and `real_calculate` to `calc` (ADR-0018) | 5 |
| T-11 | Model access to `claimsense/llm.py`; injection cues and the span check to `guardrails` (ADR-0019) | 6 |
| T-06 | The injection-pattern lists: one base list in guardrails, extended there and in `input_guardrails`; no copy left | 6 |
| T-12 | Tool access control to `hooks/permissions.py`; CLI `main()` is a composition root (ADR-0020) | 7 |
| T-14 | One constant for the OpenRouter endpoint, one function for the key (ADR-0016 addendum) | 8 |
| T-08 | The hooks read budgets through `load_config`; no YAML parsing outside `config.py` (enforced) | 9 |
| T-09 | `llm.every_role_uses(model)` replaces eval's direct rewrite of `MODELS` and the model cache | 9 |
| T-15 | Forwarding functions: 6 found; `guardrails.wrap_as_data` (no caller) and the `DATA_RULE` re-export deleted; 5 kept (claims-db tool functions are the pinned tool definitions; the tracing exporter's `force_flush` implements an interface) | 10 |
| T-13 | Two ADRs numbered 0005: cross-reference notes; a test stops any new reuse (renumbering would break a dozen citations) | 11 |
| T-16 | One definition of the claims database path (`config.claims_db_path`), was two (ADR-0016 addendum 2) | 12 |
| T-17 | Independent review of rounds 1–12: layer scanner reads `from claimsense import x` and relative imports; cycle test; guard model restored; `__file__` path rule tightened; stale references fixed | 13 |
| T-18 | One name, one meaning: one `ToolError` (was 4); dead `assert_letter_ok` and its `OutputGuardViolation` deleted; ingestion's `Clause` renamed `ParsedClause`; unique class names enforced | 14 |
| T-19 | One money-rounding rule (`calc.to_rupees`; the reference calculator's copy deleted); levels and decisions derived from the contract enums; `requirements.txt` checked against `pyproject.toml` | 15 |
| T-20 | Second independent review (rounds 12–15): plain-string resume payload; five guards strengthened, each proved with a probe | 16 |

## Next

| ID | Task | Value | Risk | Notes |
|---|---|---|---|---|

## Pending confirmation

| ID | Item | Why it needs you |
|---|---|---|
| P-01 | `approvals` imports `ReviewDecision`/`Status` from `graph.state` | Moving them changes the module path stored in checkpoints: saved cases would no longer load. A breaking migration |
| P-02 | T-04: the eval dev reference calculator is a second rupee implementation | Deleting it changes how `eval.full` scores; the agent-suite composite is pinned in reports |
| P-03 | T-05 / ADR-0002: two starter-pack claim mappings | A contracts decision (ADR-0002 is still "proposed") |
| P-04 | Agent prompts inline in code (CLAUDE.md known drift, REF-16) | The owner's call per CLAUDE.md |
| P-05 | Any change in `contracts/` | Needs a reviewed contracts PR |
| P-06 | Hand-worked rounding cases for `calc/` (CI-H1) | The human writes `calc/` cases first |
| P-07 | `eval/harness/llm_judge_metrics.py` loads the key from `.env` itself (`load_key_from_dotenv`) | CLAUDE.md rule 4 says keys come from environment variables only; removing it changes how the paid judge is run |
| P-08 | A dedicated guard model (Llama Guard or Prompt Guard) for the opt-in LLM injection check | It needs its own prompt and output parser, and a measurement; version 5 keeps the model the check ran on |
