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
