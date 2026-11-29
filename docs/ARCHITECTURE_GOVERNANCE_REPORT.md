# ClaimSense Architecture Governance Report

## What we fixed after the work report of 28 November 2026

| Item | Detail |
|---|---|
| Document | CS-ARCH-RPT-001, Issue 1 |
| Date | 29 November 2026 |
| Author | Sanjay Singh (solo; all owner roles), with Claude Code |
| Status | For review |
| Scope | The architecture governance work: 16 refactoring rounds, two independent reviews, 14 guard tests |
| Code | Branch `arch/governance`, 17 commits (`54ab2a2` to `8cf0eaf`); pull request #10, CI green, mergeable |
| Size | 116 files changed: 1,515 lines added, 675 lines removed (much of the addition is tests and records) |
| Writing standard | ASD-STE100 Simplified Technical English, adapted: short sentences, active voice, normal technical terms |
| Detail records | `docs/architecture/` (map, task pool, progress), ADR-0016 to ADR-0020 |

## 1. Summary

The goal was a codebase with one clear source for each rule, clear module boundaries, and checks
that stop old problems from coming back. We worked in rounds. Each round found one kind of
problem, fixed it everywhere, deleted the old code, and added a test that fails if the problem
returns.

**Results.**

- **One source per rule.** Model roles, the repository path, the config file, the model endpoint,
   the API key, the claims database path, money rounding, the approval levels and decisions, and
   the MCP error type each have one definition now. Before, some had up to seven.
- **Layered packages.** A test checks every import. Imports against the layer order went from 5 to
   1. The one left needs your decision (P-01). No import cycle exists apart from it.
- **14 guard tests.** Each one was seen failing before it passed: it was written before the fix, or
   proved with a planted copy of the problem.
- **No behaviour change.** No type stored in saved cases moved. The tool pins, the harness-suite
   scores and the saved resume payload are unchanged. CI is green on every push.
- **Two independent reviews.** A separate reviewer checked rounds 1–12 and then rounds 12–15. They
   found no blockers. We fixed every finding (rounds 13 and 16).

**What is left.** Eight items need your decision (section 9). Then merge pull request #10.

## 2. How we worked

Each round followed the same loop:

1. Scan the code for one kind of problem.
2. Find every place that uses the problem code.
3. Choose the option with the least total complexity.
4. Write the guard test first and see it fail, or prove it later with a planted copy.
5. Move every caller to the new code.
6. Delete the old code. Keep no alias that has no caller.
7. Run the checks. Commit the round on its own.

**The checks for each round.** `ruff` (lint and format), `mypy`, all product tests, the API tests
with strict checkpoint loading, the tool-pin check, the harness suite (its scores are pinned), and
the eval tests. Rounds that touched the tool servers also ran the MCP end-to-end test, which starts
all four servers as separate processes.

**An isolated copy.** The work used a separate git worktree (`ClaimSense-arch`, branch
`arch/governance`). Its own virtual environment loads the worktree's code first and reuses the
installed packages, so nothing was downloaded and your main folder did not change.

**Independent review.** A separate reviewer, with no part in writing the code, read the commits,
imported every moved module in a fresh interpreter, and re-ran the tests.

## 3. Problems found and fixed

### 3.1 One source per rule

| Round | Problem | Where it was | Fix | Guard (section 8) |
|---|---|---|---|---|
| 1 | The code listed 6 model roles, the YAML 9, and the code asked for 7. An unlisted role silently got the coverage model, so the configured judge and guard models were never used | `agents/llm.py` `ROLES`, `get_llm` | `ROLES` equals the roles the code asks for and the YAML; an unknown role raises; two dead YAML roles removed (`models.yaml` v4) | Roles test |
| 2 | The repository root was found 7 ways. 5 were copies of a bootstrap that could never run | guardrails, hooks, approvals, claims-db, policy-kb, seeder, tariff, 3 `REPO_ROOT` constants | `config.repo_root()` and `config.config_path()`; 14 callers moved; 121 net lines deleted | Repository-root test |
| 8 | The model endpoint was written in 3 files, and the key was read 3 ways | `llm.py`, `reflexion/dspy_coverage.py`, the eval judge | `llm.OPENROUTER_BASE_URL`; `config.openrouter_api_key()` | Endpoint and key test |
| 9 | The hooks parsed YAML with their own code. Eval rewrote the model table and the model cache by itself | `hooks/hooks.py`; `eval/experiments/run.py` | Budgets read through `load_config`; `llm.every_role_uses(model)` | YAML check in the path test |
| 12 | The claims database path was defined twice, kept equal only by a comment | `claims_db.py`, `approvals.py` | `config.claims_db_path()` | Database-path test |
| 15 | Money was rounded by a second function outside `calc`. The levels and decisions were restated as string tuples and a `Literal` | `agents/services.py`; `api/metrics.py`, `api/schemas.py` | `calc.to_rupees`; values derived from `ApprovalLevel` and `ApprovalDecision` | Rounding test; levels and decisions test |

### 3.2 Module boundaries

| Round | Problem | Fix |
|---|---|---|
| 3 | No check of the package layers | `tests/architecture/test_layers.py`: every import checked; a list of known exceptions that may only shrink |
| 4 | The calculator imported the agents package to name clause ids | Clause catalogue moved to `claimsense/clauses.py` (layer 0, ADR-0017) |
| 5 | The tool servers and the calculator imported `agents/services.py` for records and helpers | `PolicyInfo`, `PastClaim`, `line_fingerprint` to `mcp_servers/records.py`; `in_bill_duplicates`, `real_calculate` to `calc` (ADR-0018) |
| 6 | The guardrails imported `agents` for model access and for injection cues; extraction needed a circular-import workaround | Model access to `claimsense/llm.py` (layer 0); injection cues and the span check to `guardrails`; the workaround deleted (ADR-0019) |
| 7 | The hooks imported `agents` for tool access control | `agents/permissions.py` to `hooks/permissions.py`; a CLI `main()` may import any layer, as a composition root (ADR-0020) |

### 3.3 Duplicates and dead code

| Round | Problem | Fix |
|---|---|---|
| 10 | A forwarding function with no caller, and a re-export with no user | `guardrails.wrap_as_data` and the `DATA_RULE` re-export deleted; 5 other forwarders kept with a reason |
| 11 | Two ADRs share the number 0005 | Each names the other; a test stops any new reuse (renumbering would break about a dozen citations) |
| 14 | `ToolError` was defined in each of the 4 MCP servers. A second `OutputGuardViolation` existed only for a dead function. Two concepts were both called `Clause` | One `ToolError` (`mcp_servers/errors.py`); `assert_letter_ok` and its exception deleted; the parser's class renamed `ParsedClause` |
| 15 | `requirements.txt` mirrors `pyproject.toml` by hand, and nothing checked it | A test compares the two |

## 4. Where we hit real problems

| Problem | Effect | What we did |
|---|---|---|
| Round 1 gave the `guard` role the configured Llama Guard model. Llama Guard cannot answer the guard prompt's INJECTION/SAFE question | The opt-in LLM injection check could never fire. The first review found it | `models.yaml` v5 restores the model the check ran on; a test; P-08 for a real guard model |
| The layer test could not see `from claimsense import x` | A rule we called enforced (calc imports only contracts) was already broken. The first review found it | The scanner reads every import form; the rule now says what is true (contracts and clauses) |
| Round 15 put the decision into the saved resume payload as an enum object, not a string | Strict checkpoint loading refuses the unregistered type. The second review found it | The route passes `.value`; a test spies the payload |
| Round 5 rewrote a pinned tool docstring | The tool-pin check failed | The reviewed docstring restored; the explanation moved to a comment |
| A module left a package that mypy skips | mypy found a hidden type error (the API key as `str`) | The key goes in as `SecretStr`, which also hides it in the repr |
| A regex written through a shell heredoc got a hidden backspace byte | The new rule matched nothing. The negative probe caught it | Fixed with the editor tool; heredocs are not used for backslashes |
| The search index was copied into the wrong folder | A false failure in the MCP end-to-end test | Copied correctly; the test passed |
| The connection to the model hub dropped | Three retrieval tests errored | Re-run offline with the cached models: 72 of 72 pass; offline mode used from then on |
| We wrote "8 guard tests" from memory | The count was wrong | Corrected to 14, each listed with its test |
| Lines over 100 characters slipped into two commits | CI would have failed lint | Fixed; `ruff` runs before every commit |

## 5. Independent reviews

**Review 1 (rounds 1–12).** No blockers. Should-fix: the layer scanner's blind spot; the guard
model. Gaps: no cycle check; one path form not caught. Nits: an orphan comment and stale paths in
seven documents. All fixed in round 13.

**Review 2 (rounds 12–15).** No blockers. Should-fix: the rounding guard looked only for
`ROUND_HALF_UP`, so a banker's `quantize` passed. Nits: the enum in the resume payload; four guards
that a plausible regression could pass. All fixed in round 16, and each strengthened guard was
proved with the reviewer's own example.

## 6. Review by area

| Area | Result |
|---|---|
| UI components and design system | In order: one theme file, one money formatter, one colour rule; the UI imports only the API |
| Business logic and domain model | Rounding and the DEC-04 rule in `calc`; clause ids in `clauses`; the reference calculator is pending (P-02) |
| API interfaces and data contracts | Decision values from the contract enum; the two claim mappings are pending (P-03) |
| State management and data flow | No checkpointed type moved; the checkpoint types in `graph.state` are pending (P-01) |
| Data access and caching | 3 SQLite connections and 4 caches, each with one owner; one database path |
| Configuration and environment variables | One rule each for the root, the config, the roles, the endpoint, the key and the database path |
| Error handling and retry | One `ToolError`; one `OutputGuardViolation`; retry is the case API's stopped status and retry route |
| Logging and observability | In order: named audit channels, `print` only in CLIs, one redaction allowlist |
| Permissions and authentication | Tool access control in `hooks`; levels and decisions from the enums |
| Naming, directory structure, module boundaries | One class per name; 7 layers, checked on every import |
| Utilities and shared infrastructure | 6 forwarders examined: 1 deleted, 5 kept with a reason |
| Testing, build and toolchain | The dependency lists are checked against each other |

## 7. Acceptance criteria

| Criterion of the brief | State |
|---|---|
| Each core business concept has one authoritative implementation | Met, apart from P-02 and P-03 |
| Each core module has a clear responsibility and public interface | Met (map, sections 1 and 4) |
| No unexplained multiple implementations of the same semantics | Met; three tests refuse new copies |
| No unapproved circular dependencies | Met; the cycle test allows only the P-01 edge |
| Business logic decoupled from UI, storage, frameworks and external services | Met within the layers |
| New features within clear module boundaries | Met; CLAUDE.md states each rule with its test |
| Automated checks for the critical standards | Met; 14 guard tests |
| Functionality, data compatibility and external contracts preserved | Met; CI, the MCP end-to-end test and the strict checkpoint tests are green |
| Every batch independently reviewed | Met; two reviews, every finding fixed |

## 8. The guard tests

| Standard | Test |
|---|---|
| Model roles: code, `ROLES` and YAML are one set | `test_config.py::test_roles_code_and_config_name_the_same_models` |
| Only `config` finds the repository and the config | `test_config.py::test_only_the_config_module_decides_where_the_repository_is` |
| One endpoint constant, one key reader | `test_config.py::test_one_place_names_the_model_endpoint_and_one_reads_the_key` |
| One claims database path | `test_config.py::test_one_function_says_where_the_claims_database_is` |
| The guard model can answer the guard prompt | `test_config.py::test_the_guard_model_can_answer_the_guard_prompt` |
| Package layers | `test_layers.py::test_no_new_import_runs_against_the_layers` |
| Known exceptions only shrink | `test_layers.py::test_the_list_of_known_exceptions_only_shrinks` |
| No import cycles | `test_layers.py::test_no_import_cycle_apart_from_the_known_exceptions` |
| No reused ADR number | `test_adr_numbers.py::test_no_new_adr_reuses_a_number` |
| One class per name | `test_unique_names.py::test_no_two_classes_share_a_name` |
| Money rounded only in `calc` | `test_single_sources.py::test_money_is_rounded_only_in_calc` |
| Levels and decisions written once | `test_single_sources.py::test_levels_and_decisions_are_written_once` |
| `requirements.txt` mirrors `pyproject.toml` | `test_single_sources.py::test_requirements_txt_mirrors_pyproject` |
| Plain-string decision in the checkpoint | `tests/api/test_cases.py::test_the_resume_payload_carries_the_decision_as_a_plain_string` |

## 9. Decisions that need you

| ID | Item | Why it needs you |
|---|---|---|
| P-01 | `approvals` imports `ReviewDecision` and `Status` from `graph.state` | Moving them changes the module path stored in saved cases: a breaking migration |
| P-02 | The eval reference calculator is a second rupee calculator | Removing it changes how `eval.full` scores; its scores are quoted in reports |
| P-03 | Two starter-pack claim mappings (ADR-0002) | A contracts decision |
| P-04 | The agent prompts are inline in the code | The prompt owner's call (CLAUDE.md, REF-16) |
| P-05 | Any change in `contracts/` | Needs a reviewed contracts pull request |
| P-06 | Hand-worked rounding cases for `calc` | The person writes the `calc` cases first (CLAUDE.md) |
| P-07 | The eval judge loads the key from `.env` itself | Rule 4 says keys come from environment variables only |
| P-08 | A dedicated guard model | It needs its own prompt and parser, and a measurement |

## 10. Next steps

1. Read pull request #10 and merge it. All required checks pass.
2. Decide P-01 to P-08. Each one can become its own round, with the same loop and checks.
3. Keep the rules: a new model role means one `get_llm` call, one `ROLES` entry and one YAML line;
   a new package needs a layer in `tests/architecture/test_layers.py`; paths and settings come only
   from `claimsense.config`.
