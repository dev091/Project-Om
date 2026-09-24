"""Structural quorum checks, and an honest statement of what they do not show.

`passed` here has always meant a **metadata** quorum: distinct identities,
more than one team, a red-team role present, no confident uncited claims.
Those are real checks and they stay exactly as they were.

What `passed` has never meant is that the panel catches defects at any
particular rate. `min_agents = 3` is a number with nothing behind it: below a
single-checker accuracy of 0.5 more checkers make a panel *worse*, so without
a measured rate even the sign of that 3 is unknown. The report now says so in
its own body rather than leaving the reader to assume.

See `src/council/panel.py` for the arithmetic and
`skills/fidelity-calibration` for the protocol that would close it.
"""

from __future__ import annotations

from dataclasses import dataclass
from .executor import AgentResult
from .panel import PanelAssessment, Sufficiency


@dataclass(frozen=True)
class QuorumPolicy:
    min_agents: int = 3
    min_teams: int = 2
    require_red_team: bool = True
    max_mean_confidence_without_citations: float = 0.6


def evaluate_quorum(
    results: list[AgentResult],
    policy: QuorumPolicy = QuorumPolicy(),
    assessment: PanelAssessment | None = None,
) -> dict:
    """Structural quorum, plus what is known about its defect-catching rate.

    `assessment` is optional and defaults to nothing measured, because
    nothing has been. When absent the report says UNMEASURED rather than
    staying silent, so a caller cannot read a structural pass as a
    sufficiency claim by omission.
    """
    agent_ids = [r.agent_id.strip() for r in results]
    unique_agent_ids = set(agent_ids) - {""}
    duplicate_agent_ids = sorted({agent_id for agent_id in agent_ids if agent_ids.count(agent_id) > 1})
    identities_valid = bool(agent_ids) and all(agent_ids) and not duplicate_agent_ids
    teams = {r.team_id for r in results}
    roles = {r.role for r in results}
    uncited = [r for r in results if not r.citations]
    mean_uncited_conf = (
        sum(r.confidence for r in uncited) / len(uncited)
        if uncited else 0.0
    )
    passed = (
        identities_valid
        and len(unique_agent_ids) >= policy.min_agents
        and len(teams) >= policy.min_teams
        and (not policy.require_red_team or any("red" in role or "skeptic" in role for role in roles))
        and mean_uncited_conf <= policy.max_mean_confidence_without_citations
    )
    sufficiency = (
        assessment.sufficiency if assessment is not None else Sufficiency.UNMEASURED
    )
    return {
        # Structural only. See the module docstring.
        "passed": passed,
        "structural_pass": passed,
        "sufficiency": sufficiency.value,
        "sufficiency_detail": (
            assessment.detail
            if assessment is not None
            else "no panel assessment supplied; the escape rate of this "
                 "quorum is unmeasured, including its sign"
        ),
        "escape_rate": None if assessment is None else assessment.escape_rate,
        "agent_count": len(results),
        "unique_agent_count": len(unique_agent_ids),
        "identities_valid": identities_valid,
        "duplicate_agent_ids": duplicate_agent_ids,
        "team_count": len(teams),
        "roles": sorted(roles),
        "uncited_result_count": len(uncited),
        "mean_uncited_confidence": round(mean_uncited_conf, 4),
        "material_dissent": [d for r in results for d in r.dissent],
    }
