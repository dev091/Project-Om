from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Any

from .registry import CouncilRegistry
from .router import CouncilRouter
from .skills import SkillRegistry


class CouncilOrchestrator:
    """Builds reproducible multi-team research plans.

    This runtime materializes the complete council topology, skill registry,
    routing plan, verification gates, safety gates, and Research-99 quality
    controls. Model-backed execution can be attached behind the same contract
    without changing governance.
    """

    def __init__(self, root: str | Path = ".") -> None:
        root = Path(root)
        self.registry = CouncilRegistry(root / "agents" / "council.yaml")
        self.router = CouncilRouter(self.registry)
        self.skills = SkillRegistry(root)
        self.master_skill = (root / "skills" / "research-council" / "SKILL.md").read_text(encoding="utf-8")
        self.research_99_protocol = (root / "research" / "RESEARCH-99-PROTOCOL.md").read_text(encoding="utf-8")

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
                "independent_parallel_specialist_review",
                "primary_evidence_collection",
                "assumption_ledger",
                "conservation_dimensional_and_order_of_magnitude_checks",
                "independent_math_and_calculation_verification",
                "simulation_validation_and_sensitivity",
                "red_team_falsification",
                "uncertainty_budget",
                "cross_domain_challenge",
                "reproducibility_review",
                "vishnu_verification",
                "mahesh_safety_gate",
                "research_99_quality_score",
                "council_synthesis_with_dissent",
            ],
            "evidence_grades": [
                "demonstrated",
                "engineering_feasible",
                "frontier",
                "speculative",
            ],
            "quality_target": 99,
            "research_99_protocol_loaded": bool(self.research_99_protocol.strip()),
            "skill_loaded": bool(self.master_skill.strip()),
        }

    def status(self) -> dict[str, Any]:
        summary = self.registry.summary()
        summary.update(
            {
                **self.skills.status(),
                "runtime": "council-v0.2",
                "execution_mode": "research-99-orchestration-ready",
                "runtime_scope": "planning_and_registry",
                "model_backend_configured": False,
                "independent_workers_started_by_api": 0,
                "research_execution_verified_by_health": False,
                "quality_target": 99,
                "research_99_protocol_loaded": bool(self.research_99_protocol.strip()),
            }
        )
        return summary
