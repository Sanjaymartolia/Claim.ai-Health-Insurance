"""Model IDs live only in config/models.yaml (L16): the agents read them from there (AGT-09)."""

import ast
import os
import pathlib
import re

import pytest
import yaml

from claimsense import config, llm

SRC = pathlib.Path(llm.__file__).resolve().parent  # src/claimsense


def _roles_requested_in_code() -> set[str]:
    """Every literal role passed to get_llm(...) anywhere in src/claimsense."""
    roles = set()
    for path in SRC.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if (
                isinstance(node, ast.Call)
                and getattr(node.func, "id", getattr(node.func, "attr", None)) == "get_llm"
                and node.args
                and isinstance(node.args[0], ast.Constant)
            ):
                roles.add(node.args[0].value)
    return roles


def test_roles_code_and_config_name_the_same_models():
    """One source for model roles: the roles the code asks for, ROLES and the `models:` section
    of models.yaml are the same set. A role missing from ROLES used to fall back to the coverage
    model in silence (the guard and judge models were never used); a YAML role no code asks for
    is dead configuration."""
    requested = _roles_requested_in_code()
    assert requested == set(llm.ROLES)
    assert set(llm.ROLES) == set(_configured())


def test_each_role_gets_its_own_model(monkeypatch):
    monkeypatch.setenv("CLAIMSENSE_LLM", "real")
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key-not-used")
    llm.get_llm.cache_clear()
    try:
        for role in ("guard", "judge"):
            assert llm.get_llm(role).model_name == llm.MODELS[role]
    finally:
        llm.get_llm.cache_clear()


def test_an_unknown_role_is_refused_not_given_another_model(monkeypatch):
    monkeypatch.setenv("CLAIMSENSE_LLM", "real")
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key-not-used")
    llm.get_llm.cache_clear()
    try:
        with pytest.raises(KeyError, match="no-such-role"):
            llm.get_llm("no-such-role")
    finally:
        llm.get_llm.cache_clear()


def _configured() -> dict:
    return yaml.safe_load(config.config_path().read_text(encoding="utf-8"))["models"]


def test_every_agent_role_takes_its_model_from_the_config():
    configured = _configured()
    for role in llm.ROLES:
        assert llm.MODELS[role] == os.getenv(f"CLAIMSENSE_MODEL_{role.upper()}", configured[role])


def test_an_environment_override_changes_one_role_only(monkeypatch):
    monkeypatch.setenv("CLAIMSENSE_MODEL_CRITIC", "test/critic-model")
    models = llm._models()
    assert models["critic"] == "test/critic-model"
    assert models["coverage"] == os.getenv("CLAIMSENSE_MODEL_COVERAGE", _configured()["coverage"])


def test_the_config_is_found_from_a_subfolder(monkeypatch, tmp_path):
    monkeypatch.delenv("CLAIMSENSE_CONFIG", raising=False)
    monkeypatch.chdir(tmp_path)
    found = config.config_path()
    assert found.exists() and found.name == "models.yaml"


def test_a_config_without_an_agent_role_is_refused(monkeypatch, tmp_path):
    broken = tmp_path / "models.yaml"
    broken.write_text("models:\n  coverage: x/y\n", encoding="utf-8")
    monkeypatch.setenv("CLAIMSENSE_CONFIG", str(broken))
    with pytest.raises(RuntimeError, match="no model for"):
        llm._models()


# ------------------------------------------------------------------ where the repository is
CHECKOUT = SRC.parent.parent  # src/claimsense -> repository root


def test_the_repository_root_is_the_override_then_the_working_folder_then_the_checkout(
    monkeypatch, tmp_path
):
    """One rule finds config/, data/ and eval/ for every module (config.repo_root)."""
    monkeypatch.delenv("CLAIMSENSE_REPO", raising=False)
    monkeypatch.chdir(tmp_path)
    assert config.repo_root() == CHECKOUT  # a folder without config/models.yaml
    (tmp_path / "config").mkdir()
    (tmp_path / "config" / "models.yaml").write_text("models: {}\n", encoding="utf-8")
    assert config.repo_root() == tmp_path  # a container runs from its app folder
    monkeypatch.setenv("CLAIMSENSE_REPO", str(CHECKOUT))
    assert config.repo_root() == CHECKOUT  # the override wins


def test_the_config_file_follows_the_repository_root(monkeypatch, tmp_path):
    monkeypatch.delenv("CLAIMSENSE_CONFIG", raising=False)
    monkeypatch.setenv("CLAIMSENSE_REPO", str(tmp_path))
    assert config.config_path() == tmp_path / "config" / "models.yaml"
    monkeypatch.setenv("CLAIMSENSE_CONFIG", str(tmp_path / "other.yaml"))
    assert config.config_path() == tmp_path / "other.yaml"


def test_only_the_config_module_decides_where_the_repository_is():
    """The repository root used to be found seven ways (each module walked its own parents or
    read CLAIMSENSE_REPO / CLAIMSENSE_SRC itself). Only claimsense/config.py may do that now."""
    offenders = []
    for path in SRC.rglob("*.py"):
        if path.name == "config.py" and path.parent == SRC:
            continue
        text = path.read_text(encoding="utf-8")
        for needle in (
            "CLAIMSENSE_REPO",
            "CLAIMSENSE_SRC",
            '"CLAIMSENSE_CONFIG"',
            ".resolve().parents[",
            '"ClaimSense-Insurance"',
            "yaml.safe_load(",
        ):
            if needle in text:
                offenders.append(f"{path.relative_to(SRC)}: {needle}")
        # __file__ only to name a sibling file (Path(__file__).with_name(...)); any other use,
        # however written (.parent, .parents[n], os.path.dirname, .absolute()), walks the tree
        for match in re.finditer(r"__file__", text):
            if not text.startswith(").with_name(", match.end()):
                offenders.append(f"{path.relative_to(SRC)}: __file__ used for a path")
                break
    assert not offenders, offenders


def test_one_place_names_the_model_endpoint_and_one_reads_the_key():
    """The OpenRouter endpoint was written in three files and the key read in three ways. Now
    `llm.OPENROUTER_BASE_URL` is the endpoint and `config.openrouter_api_key()` reads the key."""
    repo = SRC.parent.parent
    url_files, key_reads = [], []
    for folder in ("src", "eval", "scripts"):
        for path in (repo / folder).rglob("*.py"):
            text = path.read_text(encoding="utf-8")
            rel = path.relative_to(repo).as_posix()
            if "openrouter.ai/api/v1" in text and rel != "src/claimsense/llm.py":
                url_files.append(rel)
            if folder == "src" and 'environ["OPENROUTER_API_KEY"]' in text:
                if rel != "src/claimsense/config.py":
                    key_reads.append(rel)
    assert not url_files, url_files
    assert not key_reads, key_reads


def test_every_role_uses_one_model_for_a_run_and_then_its_own():
    before = dict(llm.MODELS)
    with llm.every_role_uses("x/model"):
        assert set(llm.MODELS.values()) == {"x/model"}
    assert llm.MODELS == before


def test_one_function_says_where_the_claims_database_is(monkeypatch):
    """claims_db and approvals each had a copy of this rule ("same default path as claims_db");
    one SQLite file holds claims, settlements and approvals, so they must never disagree."""
    monkeypatch.delenv("CLAIMSENSE_CLAIMS_DB", raising=False)
    assert config.claims_db_path() == "claimsense_claims.db"
    monkeypatch.setenv("CLAIMSENSE_CLAIMS_DB", "/data/claims.db")
    assert config.claims_db_path() == "/data/claims.db"
    copies = [
        path.relative_to(SRC).as_posix()
        for path in SRC.rglob("*.py")
        if '"claimsense_claims.db"' in path.read_text(encoding="utf-8")
    ]
    assert copies == ["config.py"], copies


AGENT_PROMPTS = ("extraction", "coverage", "critic", "settlement", "reflector")


def _inline_prompts(tree: ast.AST) -> list[int]:
    """Lines with a ("system", <text>) message or a SYSTEM / PROMPT = <text> assignment."""
    text = (ast.Constant, ast.JoinedStr)
    found = []
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Tuple)
            and len(node.elts) == 2
            and isinstance(node.elts[0], ast.Constant)
            and node.elts[0].value == "system"
            and isinstance(node.elts[1], text)
        ):
            found.append(node.lineno)
        if (
            isinstance(node, ast.Assign)
            and any(getattr(t, "id", None) in {"SYSTEM", "PROMPT"} for t in node.targets)
            and isinstance(node.value, text)
        ):
            found.append(node.lineno)
    return found


def test_agent_prompts_live_in_config_prompts():
    """P-04: the agents' prompts were inline strings; now each is config/prompts/<role>.md, read
    by `llm.prompt`. Four guardrail prompts stay inline, and this check does not see them: each
    is a local `prompt` string (CLAUDE.md; the two guard prompts until P-08)."""
    folder = config.repo_root() / config.load_config()["prompts_dir"]
    assert all((folder / f"{name}.md").is_file() for name in AGENT_PROMPTS)
    inline = [
        f"{path.relative_to(SRC).as_posix()}:{line}"
        for path in SRC.rglob("*.py")
        for line in _inline_prompts(ast.parse(path.read_text(encoding="utf-8")))
    ]
    assert not inline, inline


def test_a_prompt_file_gets_the_data_rule_and_keeps_its_other_fields():
    coverage = llm.prompt("coverage")
    assert llm.DATA_RULE in coverage and "{DATA_RULE}" not in coverage
    assert not coverage.endswith("\n")
    assert "{clause_text}" in llm.prompt("reflector")  # filled later by reflect()


def test_the_guard_model_can_answer_the_guard_prompt():
    """Both guard prompts ask for the word INJECTION or SAFE and parse for it. Llama Guard answers
    "safe"/"unsafe Sn" instead, so with it the opt-in LLM injection check could never fire
    (models.yaml version 5). Until a dedicated guard model gets its own prompt and parser (P-08),
    the guard uses one of the instruction-following models the agents already run on."""
    configured = _configured()
    agent_models = {configured[role] for role in ("extraction", "coverage", "critic", "settlement")}
    assert configured["guard"] in agent_models, configured["guard"]
