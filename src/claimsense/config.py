"""Where the repository is, and config/models.yaml: the single place for model IDs, budgets and
the approval threshold (L16).

This is the only module that reads CLAIMSENSE_REPO and CLAIMSENSE_CONFIG or derives a path from
its own location; `tests/test_config.py` checks that. Every other module asks `repo_root()` for
data/, eval/ and config/ files, and `load_config()` for settings.
"""

import os
from functools import lru_cache
from pathlib import Path

import yaml

#: The settings this module reads. The MCP client passes them on to its tool servers.
ENV_VARS = ("CLAIMSENSE_REPO", "CLAIMSENSE_CONFIG")

_CHECKOUT = Path(__file__).resolve().parents[2]  # src/claimsense/config.py -> repository root


def repo_root() -> Path:
    """The folder that holds config/, data/ and eval/: $CLAIMSENSE_REPO; else the working
    directory when it holds config/models.yaml (a container runs from its app folder, and a
    non-editable install puts this module in site-packages); else this source checkout."""
    env = os.environ.get("CLAIMSENSE_REPO")
    if env:
        return Path(env)
    cwd = Path.cwd()
    if (cwd / "config" / "models.yaml").is_file():
        return cwd
    return _CHECKOUT


def config_path() -> Path:
    """$CLAIMSENSE_CONFIG, else config/models.yaml under `repo_root()`."""
    env = os.environ.get("CLAIMSENSE_CONFIG")
    if env:
        return Path(env)
    return repo_root() / "config" / "models.yaml"


def claims_db_path() -> str:
    """The claims database file, which holds claims, settlements and approvals in one SQLite file:
    $CLAIMSENSE_CLAIMS_DB, else claimsense_claims.db in the working directory."""
    return os.environ.get("CLAIMSENSE_CLAIMS_DB", "claimsense_claims.db")


def load_config(path: Path | None = None) -> dict:
    """The parsed config file: `path`, else `config_path()` now (cached per path)."""
    return _load(Path(path) if path is not None else config_path())


@lru_cache
def _load(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def openrouter_api_key() -> str:
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        raise RuntimeError("OPENROUTER_API_KEY is not set (see .env.example)")
    return key
