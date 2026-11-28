"""The records the claims database stores and returns (claims-db, Tools & Security).

The agents read them through `Services.get_policy` / `Services.claim_history`; the memory
interface (`claimsense.memory.HistoryStore`) names `PastClaim`. One definition for all of them.
"""

from __future__ import annotations

import hashlib
from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field

from claimsense.contracts import Claim


class PolicyInfo(BaseModel):
    policy_number: str
    period_start: date
    period_end: date
    first_inception: date  # waiting periods run from here, not from this year's renewal
    sum_insured: Decimal
    insured_pseudonym: str
    declared_peds: list[str] = Field(default_factory=list)
    city_tier: str = "tier_1"


class PastClaim(BaseModel):
    claim_id: str
    policy_number: str
    bill_fingerprints: list[str]
    sub_limits_used: dict[str, Decimal] = Field(default_factory=dict)  # e.g. {"cataract": 30000}
    admission_date: date


def line_fingerprint(claim: Claim, line_desc: str, amount: Decimal) -> str:
    """Stable id for 'the same bill line submitted again' (duplicate-bill check)."""
    key = f"{claim.policy_number}|{claim.admission_date}|{line_desc.strip().lower()}|{amount}"
    return hashlib.sha256(key.encode()).hexdigest()[:16]
