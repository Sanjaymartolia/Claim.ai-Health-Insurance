"""The structured error every MCP tool returns instead of raising to an agent (CLAUDE.md: MCP
tools return structured errors, never raise to the agent). One class for all four servers."""

from __future__ import annotations

from pydantic import BaseModel


class ToolError(BaseModel):
    """Structured error returned at the MCP boundary instead of raising to an agent. `code` names
    the failure (`invalid_claim`, `kb_missing`, `db_error`, ...); every caller states it."""

    error: str
    code: str
    retryable: bool = False
