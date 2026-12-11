# Architecture task pool

Ordered by value and risk. Items that need a decision from the owner (Sanjay Singh) are listed
under "Owner decisions", each with the decision and its result.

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

## Owner decisions (29 November 2026)

The owner asked for every pending item to be done in the recommended way.

| ID | Item | Decision | Result |
|---|---|---|---|
| P-01 | `approvals` imports `ReviewDecision`/`Status` from `graph.state` | **Keep** as the one known layer exception | Moving them changes the module path stored in checkpoints, so saved cases would no longer load. Gain too small for a breaking migration. The layer test still allows only this one |
| P-02 | T-04: the dev reference calculator (`agents.services.reference_calculate`) | **Keep** as the stub-mode and eval reference | Used by `make_stub_services` (the default for product tests and the Reflexion stub factory), `reflexion/dspy_coverage.py::score_choices` and the E3 experiment config (`calculator: reference`). The case API (`api/runner.py`), the harness suite's `real-*` rows, the agent suite and the CI eval gate use `calc.real_calculate`. It has its own hand-worked tests (`tests/orchestration/test_reference_calculator.py`). Deleting it means re-pointing those callers and their tests |
| P-03 | T-05 / ADR-0002: two starter-pack claim mappings | **Done**: one converter | ADR-0002 accepted (addendum). The eval adapter uses `reflexion.cases`, and its copy was deleted. Same output for all 52 claims (104 packets). Red-team claims are now validated against `Claim` |
| P-04 | Agent prompts inline in code | **Done**: `config/prompts/<role>.md` | Five prompts moved word for word (each compared with the old string). `llm.prompt()`; `models.yaml` version 6; a guard test refuses a `("system", ...)` message or a `SYSTEM`/`PROMPT` string in `src/` (four guardrail prompts stay inline: CLAUDE.md) |
| P-05 | Any change in `contracts/` | **Done**: new rule | ADR-0021: its own PR, an ADR with the stored-data effect, green CI, a one-day wait. CLAUDE.md and the PR template follow it |
| P-06 | Hand-worked rounding cases for `calc/` (CI-H1) | **Done**: 7 hand-worked cases | The owner worked out the answers by hand (`P-06_ROUNDING_CASES.md`); all 7 agree with the calculator (`tests/calc/test_adjudication.py::test_p06_*`). Banker's rounding would fail cases 1, 2 and 4. Follow-up decided on 30 Nov (ADR-0006 addendum): the policy wording governs the proportional cut, not the prospectus; a consumables line ruled payable is cut too. Case 8 (owner's answer Rs 411.33) is a test for each calculator; both failed first, and both calculators now cut such a line |
| P-07 | The judges load the key from `.env` (`load_key_from_dotenv`) | **Done**: environment only | Loader deleted; the three judges use `config.openrouter_api_key()`; a guard test refuses a `.env` reader in `eval/` |
| P-08 | A dedicated guard model for the opt-in LLM injection check | **Keep** `gpt-4.1-mini` | The check is off by default and works with the current model. A dedicated model needs its own prompt, parser and a measurement; reopen only with that work |
