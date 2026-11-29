"""Extraction, coverage, fraud, critic, settlement agents (Agents & Orchestration, L11)"""

from .coverage import Admissibility, CoverageAgent
from .critic import CriticAgent, CriticReport
from .extraction import ExtractionAgent
from .fraud import FraudAgent
from .services import Services, make_stub_services, reference_calculate
from .settlement import OutputGuardError, SettlementAgent


class Team:
    """The five specialists sharing one Services object (one per graph)."""

    def __init__(self, services: Services, playbook=None, chooser=None):
        self.services = services
        self.extraction = ExtractionAgent(services)
        self.coverage = CoverageAgent(services, playbook=playbook, chooser=chooser)
        self.fraud = FraudAgent(services)
        self.critic = CriticAgent(services)
        self.settlement = SettlementAgent(services)


__all__ = [
    "Admissibility",
    "CoverageAgent",
    "CriticAgent",
    "CriticReport",
    "ExtractionAgent",
    "FraudAgent",
    "OutputGuardError",
    "Services",
    "SettlementAgent",
    "Team",
    "make_stub_services",
    "reference_calculate",
]
