# ADR-0019: Model access is a layer-0 module; injection cues and the span check belong to guardrails

- **Status:** accepted
- **Date:** 28 November 2026
- **Owner:** Sanjay Singh (all roles)

## Context

`guardrails` (layer 3) imported `agents` (layer 4) for two unrelated reasons:

1. **Model access.** `get_llm`, `stub_mode`, `as_data` and `DATA_RULE` lived in `agents/llm.py`.
   They are infrastructure: the guardrails, the learning loop and eval need them as much as the
   agents do.
2. **Injection cues and the span check.** `INJECTION_PATTERNS` and `verify_spans` lived in
   `agents/extraction.py`. Extraction no longer used the patterns (its detection already goes
   through `input_guardrails.classify_injection_fast`); their only consumer was `guardrails.py`.
   The span check existed twice: extraction's (strings) and a guardrails wrapper of the same name
   (findings). Extraction had to import guardrails inside a function, with a comment explaining
   the circular import this caused.

## Decision

- `agents/llm.py` moves unchanged to `claimsense/llm.py` (layer 0, beside `config.py`, which it
  uses). 37 files migrated, including string patch targets in tests.
- `INJECTION_PATTERNS` moves unchanged into `guardrails/guardrails.py`; the `hasattr(…, "search")`
  workaround for a pattern of unknown shape is deleted.
- The span check is one private function in guardrails (`_span_problems`) behind the public
  `guardrails.verify_spans` (findings). Extraction reports `finding.message` for each finding: the
  same text as before.
- Extraction imports guardrails at the top; the circular-import workaround is deleted.

## Consequences

- `guardrails` no longer imports `agents`. Known layer exceptions: 3 → 2.
- No behaviour change: the patterns, the span rule and the issue texts are identical, so the eval
  scores and the pinned suite rows do not move.
- `llm.py` left a package on mypy's skip list (`pyproject.toml` overrides for `agents`), so mypy
  now checks it, and found one error: the API key went to `ChatOpenAI` as `str`, not the declared
  `SecretStr`. It is now wrapped in `SecretStr`, which also keeps the key out of the model's repr.
