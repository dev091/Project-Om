from __future__ import annotations

from dataclasses import dataclass
from .executor import AgentResult


@dataclass(frozen=True)
class QuorumPolicy:
    min_agents: int = 3
    min_teams: int = 2
    require_red_team: bool = True
    max_mean_confidence_without_citations: float = 0.6


def evaluate_quorum(results: list[AgentResult], policy: QuorumPolicy = QuorumPolicy()) -> dict:
    teams = {r.team_id for r in results}
    roles = {r.role for r in results}
    uncited = [r for r in results if not r.citations]
    mean_uncited_conf = (
        sum(r.confidence for r in uncited) / len(uncited)
        if uncited else 0.0
    )
    passed = (
        len(results) >= policy.min_agents
        and len(teams) >= policy.min_teams
        and (not policy.require_red_team or any("red" in role or "skeptic" in role for role in roles))
        and mean_uncited_conf <= policy.max_mean_confidence_without_citations
    )
    return {
        "passed": passed,
        "agent_count": len(results),
        "team_count": len(teams),
        "roles": sorted(roles),
        "uncited_result_count": len(uncited),
        "mean_uncited_confidence": round(mean_uncited_conf, 4),
        "material_dissent": [d for r in results for d in r.dissent],
    }
