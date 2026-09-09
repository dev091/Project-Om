from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Any

from .registry import CouncilRegistry
from .router import CouncilRouter


class CouncilOrchestrator:
    """Builds reproducible multi-team research plans.

    This v0 runtime materializes the complete council topology and routing plan.
    Model-backed execution can be attached behind the same contract without
    changing the research governance layer.
    """

    def __init__(self, root: str | Path = ".") -> None:
        root = Path(root)
        self.registry = CouncilRegistry(root / "agents" / "council.yaml")
        self.router = CouncilRouter(self.registry)
        self.master_skill = (root / "skills" / "research-council" / "SKILL.md").read_text(encoding="utf-8")

    def plan(self, question: str) -> dict[str, Any]:
        team_ids = self.router.route(question)
        agents = self.registry.agents_for_teams(team_ids)
        return {
            "question": question,
            "selected_teams": team_ids,
            "selected_agent_count": len(agents),
            "agents": [asdict(a) for a in agents],
            "workflow": [
                "domain_routing",
                "parallel_specialist_review",
                "evidence_collection",
                "mathematical_physical_consistency",
                "red_team_falsification",
                "uncertainty_assessment",
                "vishnu_verification",
                "mahesh_safety_gate",
                "council_synthesis",
            ],
            "evidence_grades": [
                "demonstrated",
                "engineering_feasible",
                "frontier",
                "speculative",
            ],
            "skill_loaded": bool(self.master_skill.strip()),
        }

    def status(self) -> dict[str, Any]:
        summary = self.registry.summary()
        summary.update(
            {
                "master_skill_loaded": bool(self.master_skill.strip()),
                "runtime": "council-v0",
                "execution_mode": "orchestration-ready",
            }
        )
        return summary
