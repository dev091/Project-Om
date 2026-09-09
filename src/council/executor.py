from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Protocol, Any


@dataclass(frozen=True)
class AgentTask:
    agent_id: str
    team_id: str
    role: str
    question: str
    instructions: str


@dataclass(frozen=True)
class AgentResult:
    agent_id: str
    team_id: str
    role: str
    output: str
    confidence: float
    citations: list[str]
    assumptions: list[str]
    dissent: list[str]


class AgentBackend(Protocol):
    def run(self, task: AgentTask) -> AgentResult: ...


class IndependentExecutor:
    """Execution contract for genuinely independent specialist runs.

    The backend must guarantee isolation of scratch state between agents. A single
    model may be used, but each result must be generated independently rather
    than copied from a shared chain of thought.
    """

    def __init__(self, backend: AgentBackend) -> None:
        self.backend = backend

    def run_parallel_plan(self, tasks: list[AgentTask]) -> list[AgentResult]:
        # v0 contract is deterministic and backend-agnostic. Runtime adapters may
        # parallelize externally while preserving one-task/one-context isolation.
        return [self.backend.run(task) for task in tasks]

    @staticmethod
    def audit(results: list[AgentResult]) -> dict[str, Any]:
        return {
            "agent_count": len(results),
            "unique_agents": len({r.agent_id for r in results}),
            "teams": sorted({r.team_id for r in results}),
            "roles": sorted({r.role for r in results}),
            "results": [asdict(r) for r in results],
        }
