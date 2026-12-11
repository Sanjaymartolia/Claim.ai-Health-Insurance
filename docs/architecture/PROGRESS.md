# Architecture governance: progress

Branch `arch/governance` in the worktree `ClaimSense-arch`, based on `main` at `d95216a`.
Each round: scan, choose the simplest fix, baseline tests, migrate every caller, delete the old
code, review, verify, add an anti-regression check, record here.

**How the worktree is tested.** `.venv` in the worktree reuses the main checkout's installed
packages (`site.addsitedir`) with the worktree's `src/` first, so tests, the MCP server
subprocesses and the CLIs all run the worktree code. Nothing is downloaded.

## Round 1: one set of model roles (28 Nov) — done

- Found: `get_llm` gave unlisted roles the coverage model; guard and judge models never used;
  YAML roles `supervisor` and `fraud` were dead.
- Changed: `agents/llm.py` (`ROLES`, `KeyError`), `config/models.yaml` (v4), `CLAUDE.md`.
- Guard: `tests/test_config.py::test_roles_code_and_config_name_the_same_models`.
- Verified: product tests, strict API tests, pins, harness suite, eval experiment and tool-use tests.
- Commit: `54ab2a2`.

## Round 2: one rule for the repository root and the config (28 Nov) — done

- Found: 7 implementations of "where is the repository" (5 of them dead code); the
  `CLAIMSENSE_REPO` config rule in 3 places; `model_for` bypassing `MODELS`; `load_config()`
  fixed to an import-time path.
- Changed: `config.py` (`repo_root`, `config_path`, `load_config`, `ENV_VARS`); 14 callers
  migrated; 5 bootstraps, the tariff parent walk, the seeder search, `hooks._config_path` and
  `config.model_for` deleted. Net −121 lines.
- Guard: `tests/test_config.py::test_only_the_config_module_decides_where_the_repository_is`.
- Verified: product tests, strict API tests, pins (9 + 8 MCP), mypy, eval packages, harness suite,
  a foreign-cwd check (repository root, tariff CSV, seeder dry run), MCP end-to-end.
- Decision: `docs/adr/0016-one-source-for-settings-and-paths.md`.

## Round 3: the layer rule as a test (28 Nov) — done

- `tests/architecture/test_layers.py`: every runtime import checked against the layers; `calc`
  imports only `contracts`, `ui` only `api`. Five known exceptions, each with its task; the list
  can only shrink. A planted upward import in `calc/` made it fail.
- Commit: `386fd5f`.

## Round 4: the clause catalogue in layer 0 (28 Nov) — done

- Moved `agents/clauses.py` to `claimsense/clauses.py`; 22 files migrated; no alias kept.
- `calc` → `agents` now only for the lazy `in_bill_duplicates` import (T-10).
- Also fixed: a line in `test_layers.py` over the 100-character limit (missed in round 3; lint
  now runs before every commit).
- Verified: lint, format, product tests, mypy, pins, harness suite, eval tests. ADR-0017.

## Round 5: claims-db records and the calculator entry point with their owners (28 Nov) — done

- `PolicyInfo`, `PastClaim`, `line_fingerprint` → `mcp_servers/records.py`; `in_bill_duplicates`
  and `real_calculate` → `calc/adjudication.py`; 30 files migrated; the `claimsense.agents`
  re-exports of the two record types deleted. ADR-0018.
- Checked first: neither record type is in the graph state, so no checkpoint changes.
- Known layer exceptions: 5 → 3. `calc` now imports only `contracts`.

## Round 6: model access in layer 0; injection cues and the span check in guardrails (28 Nov) — done

- 6a: `agents/llm.py` → `claimsense/llm.py` (37 files, string patch targets included).
- 6b: `INJECTION_PATTERNS` and the span check move into `guardrails.py`; extraction keeps the
  messages; its circular-import workaround and the `hasattr` workaround in guardrails are deleted.
- Known layer exceptions: 3 → 2. ADR-0019.

## Round 7: tool access control in hooks; CLI main() as composition root (28 Nov) — done

- `agents/permissions.py` → `hooks/permissions.py`; 14 files migrated; three `claimsense.agents`
  re-exports deleted. The layer test exempts imports inside a CLI `main()`; a probe showed the
  same upward import is allowed in `main()` and caught in an ordinary function.
- Known layer exceptions: 2 → 1 (P-01 only). ADR-0020.

## Round 8: one endpoint constant, one key reader (28 Nov) — done

- The OpenRouter endpoint had 3 copies; the key was read 3 ways. Now `llm.OPENROUTER_BASE_URL`
  and `config.openrouter_api_key()`. New guard in `tests/test_config.py`, written first and seen
  failing on the two extra copies. ADR-0016 addendum.

## Round 9: the last direct YAML read; model pinning owned by llm (28 Nov) — done

- T-08: the hooks read their budgets through `load_config()` (same fallback to defaults). No module
  but `config.py` parses YAML now, and `tests/test_config.py` fails if one does.
- T-09: not a bug (the eval helper cleared the model cache correctly), but eval reached into two
  `llm` internals. `llm.every_role_uses(model)` now does it; eval's copy is deleted and its test
  moved to the product tests.

## Round 10: forwarding functions (28 Nov) — done

- AST scan for functions whose body is only `return other(...)`: 6 found. Deletion test:
  `guardrails.wrap_as_data` had no caller, and `DATA_RULE` was re-exported by guardrails without
  a user; both deleted (guardrails no longer imports `as_data`/`DATA_RULE`). Kept: the four
  claims-db module functions (they bind the shared database and are the pinned tool
  definitions) and the tracing exporter's `force_flush` (required by the exporter interface).

## Round 11: duplicate ADR number (28 Nov) — done

- ADR-0005 is used twice (held-out scoring, memory ownership). Both now name the other and how to
  cite each; `tests/architecture/test_adr_numbers.py` fails on any new reuse (a planted 0016
  duplicate made it fail). Renumbering was rejected: it would break about a dozen citations.

## Round 12: the claims database path (28 Nov) — done

- A last scan for settings read in more than one module found one: the claims database path, in
  `claims_db` and `approvals` (synchronised only by a docstring). Now `config.claims_db_path()`;
  test written first and seen failing. ADR-0016 addendum 2.

## Independent review of rounds 1–12 (28 Nov)

A separate reviewer read the 12 commits, imported 39 moved modules in fresh interpreters, re-ran
the affected tests and checked callers, pins and checkpoint types. No blocker. Findings:

| Finding | Severity | Action (round 13) |
|---|---|---|
| The layer scanner ignored `from claimsense import x` and relative imports, so `calc` → `clauses` was not seen | should-fix | Scanner fixed; the rule says `calc` imports `contracts` and `clauses` |
| `guard` got Llama Guard, which cannot answer the INJECTION/SAFE prompt: the opt-in check could never fire | should-fix | `models.yaml` v5 restores the model the check ran on; test; P-08 |
| No check for import cycles inside a layer | gap | Cycle test: acyclic once the known exception is removed |
| `Path(__file__).parent.parent` passed the path rule | gap | Rule tightened; probe caught |
| An orphan comment in `calc`; stale paths in CLAUDE.md, the threat model, the model card, the rubric report, a README, ADR-0017 and the map | nit | Fixed (dated evidence kept) |
| Threshold read once per process; `every_role_uses` also pins judge and guard | note | Recorded in ADR-0016 addendum 3 |

## Round 13: the review's findings (28 Nov)

See the table above.

## Round 14: one name, one meaning (28 Nov) — done

- `ToolError` was defined in each of the four MCP servers; now `mcp_servers/errors.py`, with `code`
  required (the two calls that relied on a server default state it). MCP pins cover inputs only,
  so they are unchanged.
- `guardrails.assert_letter_ok` had no caller; it and its `OutputGuardViolation` (a second class of
  that name) are deleted. The letter check is `output_guardrails.check_letter_safe`.
- `ingestion`'s `Clause` (a parser's working record) is renamed `ParsedClause`: a different
  concept from `contracts.Clause`, so renamed rather than merged.
- Guard: `tests/architecture/test_unique_names.py`, written first and seen failing on all three.
- Verified: ruff, mypy, pins, product tests, strict API, harness suite, eval tests, MCP end-to-end.

## Round 15: money rounding, approval values, dependency list (28 Nov) — done

- `agents/services.py` had its own rupee rounding for the reference calculator; it now uses
  `calc.to_rupees` (same rule, all inputs are Decimal). The harness suite is unchanged (its
  `real-*` rows use the product calculator, not the reference one; corrected 8 Dec), and the
  reference calculator's hand-worked tests pass.
- `api/metrics.py` derived nothing from `ApprovalLevel`/`ApprovalDecision` and the request schema
  used a `Literal`; both now come from the enums (the metric label tuples are identical).
- `requirements.txt` mirrors `pyproject.toml` by hand; a test now compares them (a drifted pin
  made it fail).
- Guards: `tests/architecture/test_single_sources.py` (written first; three of four failed, the
  fourth was proved with a probe).
- Verified: ruff, mypy, pins, harness suite, product tests, strict API, eval tests.

## Independent review of rounds 12–15, and round 16 (28 Nov)

A second reviewer read the four commits and re-ran the affected suites (normal and strict API,
architecture, config, MCP servers, security, calc, orchestration, ingestion, UI, tool pins). No
blocker. Findings and round 16:

| Finding | Severity | Action |
|---|---|---|
| The rounding guard only looked for `ROUND_HALF_UP`; a banker's `quantize` slipped past, and one exists in `reflexion/metrics.py` | should-fix | Any `.quantize(` outside `calc/` fails unless listed with its reason (UI display, report statistic) |
| The decision reached LangGraph's checkpointed resume payload as an enum object, not the plain str it was | nit (data) | The route passes `.value`; a test spies the payload (it failed without the fix) |
| Class-name guard saw only top-level classes | nit | Also classes under `if`/`try`/`with` |
| `__file__` rule missed `os.path.dirname(__file__)` and similar | nit | `__file__` may appear only as `Path(__file__).with_name(...)` outside `config.py` |
| Guard-model test only banned `llama-guard` | nit | The guard must use one of the agents' instruction-following models until P-08 |
| Enum-copy guard matched exact strings only | nit | AST: any literal tuple/list/set/`Literal` naming two decisions, or both levels |

Each strengthened guard was proved with a probe of the reviewer's example.

## Acceptance criteria (29 Nov)

| Criterion of the brief | State | Evidence |
|---|---|---|
| Each core business concept has one authoritative implementation | Met, with one exception the owner kept | Money: `calc` (rounding, DEC-04 rule, calculator entry point); clause ids: `clauses`; records: `mcp_servers/records`; settings and paths: `config`; model access: `llm`; tool errors: `mcp_servers/errors`; starter-pack mapping: `reflexion/cases.py` (P-03, 29 Nov). Kept (P-02, 29 Nov): the dev reference calculator, used by the stub services, Reflexion's `dspy_coverage` and the E3 experiment; the case API, the harness suite and the CI eval gate use `calc` |
| Each core module has a clear responsibility and public interface | Met | Layer table and owners in `ARCHITECTURE_MAP.md` sections 1 and 4 |
| No unexplained multiple implementations of the same semantics | Met | Duplicates found and removed: section 3 and the area review (section 5); `test_unique_names.py`, `test_single_sources.py`, `test_config.py` refuse new copies |
| No unapproved circular dependencies between core modules | Met | `test_no_import_cycle_apart_from_the_known_exceptions`; the one known exception is P-01 |
| Business logic decoupled from UI, storage, frameworks, external services | Met within the layers | `calc` imports only `contracts` and `clauses`; `ui` only `api`, `contracts`, `config`; model access behind `llm` |
| New features within clear module boundaries | Met | CLAUDE.md states the layer rule, the config rule and the role rule, each with its test |
| Critical standards have automated anti-regression checks | Met | 18 guard tests (listed below), each seen failing: written first, or proved with a probe. 14 come from the governance rounds; the owner decisions of 29 Nov added 4 |
| Existing functionality, data compatibility and external contracts preserved | Met | No checkpointed type moved; resume payload kept a plain str; tool pins unchanged; harness suite composites unchanged; MCP end-to-end, strict-msgpack API tests and CI green |
| Every batch independently reviewed | Met | Two independent reviews (rounds 1–12, rounds 12–15); all findings fixed in rounds 13 and 16 |

Owner decisions (29 Nov): P-03 to P-07 done (P-06 with the owner's hand-worked numbers); P-01,
P-02 and P-08 kept with the reason recorded. See `TASK_POOL.md`.

### The guard tests

| Standard | Test |
|---|---|
| Model roles: code, `ROLES` and YAML are one set | `tests/test_config.py::test_roles_code_and_config_name_the_same_models` |
| Only `config` finds the repository and the config | `tests/test_config.py::test_only_the_config_module_decides_where_the_repository_is` |
| One endpoint constant, one key reader | `tests/test_config.py::test_one_place_names_the_model_endpoint_and_one_reads_the_key` |
| One claims-database path | `tests/test_config.py::test_one_function_says_where_the_claims_database_is` |
| The guard model can answer the guard prompt | `tests/test_config.py::test_the_guard_model_can_answer_the_guard_prompt` |
| Package layers | `tests/architecture/test_layers.py::test_no_new_import_runs_against_the_layers` |
| Known exceptions only shrink | `tests/architecture/test_layers.py::test_the_list_of_known_exceptions_only_shrinks` |
| No import cycles | `tests/architecture/test_layers.py::test_no_import_cycle_apart_from_the_known_exceptions` |
| No reused ADR number | `tests/architecture/test_adr_numbers.py::test_no_new_adr_reuses_a_number` |
| One class per name | `tests/architecture/test_unique_names.py::test_no_two_classes_share_a_name` |
| Money rounded only in `calc` | `tests/architecture/test_single_sources.py::test_money_is_rounded_only_in_calc` |
| Levels and decisions written once | `tests/architecture/test_single_sources.py::test_levels_and_decisions_are_written_once` |
| `requirements.txt` mirrors `pyproject.toml` | `tests/architecture/test_single_sources.py::test_requirements_txt_mirrors_pyproject` |
| Plain-string decision in the checkpoint | `tests/api/test_cases.py::test_the_resume_payload_carries_the_decision_as_a_plain_string` |
| Agent prompts live in `config/prompts/` (P-04) | `tests/test_config.py::test_agent_prompts_live_in_config_prompts` |
| No `.env` reader in `eval/` (P-07) | `eval/tests/test_judge.py::test_no_eval_code_reads_the_dotenv_file` |
| The judge ignores a `.env` file (P-07) | `eval/tests/test_judge.py::test_the_judge_ignores_a_dotenv_file` |
| Money rounds half up to paise (P-06) | `tests/calc/test_adjudication.py::test_p06_*` (banker's rounding fails cases 1, 2 and 4) |
