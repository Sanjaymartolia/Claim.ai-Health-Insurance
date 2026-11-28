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

## Next round

T-03: the layer rule as a test, with today's exceptions listed so the list can only shrink.
