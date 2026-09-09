from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Any

from .registry import CouncilRegistry
from .router import CouncilRouter
from .skills import SkillRegistry


class CouncilOrchestrator:
    """Builds reproducible multi-team research plans.

    This v0 runtime materializes the complete council topology, skill registry,
    routing plan, verification gates, and safety gates. Model-backed execution
    can be attached behind the same contract without changing governance.
    """

    def __init__(self, root: str | Path = ".") -> None:
        root = Path(root)
        self.registry = CouncilRegistry(root / "agents" / "council.yaml")
        self.router = CouncilRouter(self.registry)
        self.skills = SkillRegistry(root)
        self.master_skill = (root / "skills" / "research-council" / "SKILL.md").read_text(encoding="utf-8")

    def plan(self, question: str) -> dict[str, Any]:
        team_ids = self.router.route(question)
        agents = self.registry.agents_for_teams(team_ids)
        team_skill_map = {s["team"]: s["id"] for s in self.skills.list_skills()}
        selected_skills = [team_skill_map[t] for t in team_ids if t in team_skill_map]
        return {
            "question": question,
            "selected_teams": team_ids,
            "selected_agent_count": len(agents),
            "agents": [asdict(a) for a in agents],
            "selected_skills": selected_skills,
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
                **self.skills.status(),
                "runtime": "council-v0",
                "execution_mode": "orchestration-ready",
            }
        )
        return summary
