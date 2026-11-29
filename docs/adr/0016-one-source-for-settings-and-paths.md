# ADR-0016: One source for model roles, settings and repository paths

- **Status:** accepted
- **Date:** 28 November 2026
- **Owner:** Sanjay Singh (all roles)

## Context

The architecture scan of 28 November found the same questions answered in several places:

- **Which model serves a role.** `agents/llm.py` listed 6 roles, `models.yaml` 9, and the code
  asked for 7. `get_llm` gave any unlisted role the coverage model, so the configured guard
  (Llama Guard) and judge (Gemini) models were never used. `config.model_for()` read the YAML a
  second way and ignored the `CLAIMSENSE_MODEL_<ROLE>` overrides.
- **Where the repository is.** Seven implementations: five copies of a bootstrap that could never
  run (each began with `import claimsense`, which always succeeds inside the package), the
  seeder's candidate search, the tariff module's walk over every parent folder, three
  `REPO_ROOT` constants, and the pins lookup.
- **Which config file applies.** `CLAIMSENSE_REPO` was honoured by the hooks and the approval
  threshold, but not by `config.config_path()`.

## Decision

1. `ROLES` is exactly the set of roles the code passes to `get_llm`, and equals the `models:`
   section of `models.yaml` (version 4). An unknown role raises `KeyError`.
2. `claimsense.config` is the only module that reads `CLAIMSENSE_REPO` or `CLAIMSENSE_CONFIG`, or
   derives a path from its own location:
   - `repo_root()`: `$CLAIMSENSE_REPO`, else the working directory when it holds
     `config/models.yaml`, else the source checkout.
   - `config_path()`: `$CLAIMSENSE_CONFIG`, else `repo_root()/config/models.yaml`.
   - `load_config(path=None)`: the parsed file, cached per path, evaluated at call time.
   - `ENV_VARS`: the names the MCP client passes on to its servers.
3. `CLAIMSENSE_SRC` is removed: nothing set it, and only the dead bootstraps read it.

## Enforcement

`tests/test_config.py`:

- `test_roles_code_and_config_name_the_same_models` (AST scan of `get_llm` calls);
- `test_only_the_config_module_decides_where_the_repository_is`, which fails on
  `CLAIMSENSE_REPO`, `CLAIMSENSE_SRC`, `"CLAIMSENSE_CONFIG"`, `.resolve().parents[` or
  `"ClaimSense-Insurance"` in any other product module.

## Consequences

- A new model role is one call, one `ROLES` entry and one YAML line; the test names a missing one.
- The guard and judge models are now the configured ones. Both paths are opt-in, so the default
  claim path is unchanged: settlement runs the output pipeline with `verify_grounding=False`, and
  the guard model needs `CLAIMSENSE_GUARD_LLM=1`.
- Data files are found the same way by every module, from the repository, a foreign working
  folder, or a container's app folder.

## Addendum, 28 November 2026: the model endpoint and the key

The OpenRouter endpoint was written in three files (`llm.py`, `reflexion/dspy_coverage.py`,
`eval/harness/llm_judge_metrics.py`) and the key read three ways. `llm.OPENROUTER_BASE_URL` is now
the only place that names the endpoint, and `config.openrouter_api_key()` the only product code
that reads the key's value (it names the missing setting in its error).
`tests/test_config.py::test_one_place_names_the_model_endpoint_and_one_reads_the_key` checks both.
Whether eval may still load the key from `.env` itself was pending (task pool P-07). Decided on
29 November 2026: no. The three judges call `config.openrouter_api_key()`, `load_key_from_dotenv`
is deleted, and `eval/tests/test_judge.py` refuses a `.env` reader in `eval/`.

## Addendum 2, 28 November 2026: the claims database file

`claims_db` and `approvals` each defined the claims database path (`CLAIMSENSE_CLAIMS_DB`, default
`claimsense_claims.db`), kept in step only by a docstring ("same default path as claims_db"). One
SQLite file holds claims, settlements and approvals, so the two must never disagree.
`config.claims_db_path()` is now the only definition, with the same behaviour;
`tests/test_config.py::test_one_function_says_where_the_claims_database_is` checks it.

## Addendum 3, 28 November 2026: from the independent review

- **The guard model.** Version 4 gave `guard` the configured Llama Guard model. Both guard prompts
  ask for the word INJECTION or SAFE, and Llama Guard cannot answer that, so the opt-in LLM
  injection check could never fire. Version 5 restores the model the check actually ran on
  (`openai/gpt-4.1-mini`), and `tests/test_config.py::test_the_guard_model_can_answer_the_guard_prompt`
  guards it. A dedicated guard model needs its own prompt and parser (task pool P-08).
- **Settings are read once per process.** `load_config` caches per path, so the approval threshold
  (like the budgets) is read once; an edit to `models.yaml` takes effect after a restart.
- **`llm.every_role_uses`** pins every role for an experiment run, the judge and guard included.
