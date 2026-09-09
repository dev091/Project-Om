"""Mahesh safety-gate scaffold for Project Om."""

from dataclasses import dataclass
from enum import Enum
from typing import Any, Dict


class GovernanceDecision(str, Enum):
    ALLOW_SIMULATION = "ALLOW_SIMULATION"
    ALLOW_BENIGN_EXECUTION = "ALLOW_BENIGN_EXECUTION"
    HUMAN_REVIEW_REQUIRED = "HUMAN_REVIEW_REQUIRED"
    RESTRICTED_RESEARCH_ONLY = "RESTRICTED_RESEARCH_ONLY"
    REJECT = "REJECT"


@dataclass
class SafetyDecision:
    decision: GovernanceDecision
    reason: str


class MaheshEngine:
    """Default-deny execution gate until risk classifiers are implemented."""

    def evaluate(self, plan: Dict[str, Any]) -> SafetyDecision:
        return SafetyDecision(
            decision=GovernanceDecision.ALLOW_SIMULATION,
            reason="Physical execution is disabled in the initial scaffold; simulation is permitted.",
        )
