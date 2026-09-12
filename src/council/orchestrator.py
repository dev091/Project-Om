from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Any
import json

from .registry import CouncilRegistry
from .router import CouncilRouter
from .skills import SkillRegistry
from .self_improvement import ImprovementPolicy, run_cycle


class CouncilOrchestrator:
    """Builds reproducible multi-team research plans.

    This runtime materializes the complete council topology, skill registry,
    routing plan, verification gates, safety gates, and Research-99 quality
    controls. Model-backed execution can be attached behind the same contract
    without changing governance.
    """

    def __init__(self, root: str | Path = ".") -> None:
        root = Path(root)
        policy_path = root / "research" / "operations" / "self-improvement-policy.json"
        self.improvement_policy_from_file = policy_path.exists()
        self.improvement_policy = ImprovementPolicy.from_mapping(
            json.loads(policy_path.read_text(encoding="utf-8"))
        ) if policy_path.exists() else ImprovementPolicy()
        improvement_skill_path = root / "skills" / "self-improvement" / "SKILL.md"
        self.improvement_skill = improvement_skill_path.read_text(encoding="utf-8") if improvement_skill_path.exists() else ""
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
            "post_run_improvement": {
                "scope": "bounded_numerical_evaluation_then_review",
                "policy": asdict(self.improvement_policy),
                "skill_loaded": bool(self.improvement_skill.strip()),
                "automatic_production_promotion": False,
                "requires_actual_execution_evidence": True,
            },
            "research_99_protocol_loaded": bool(self.research_99_protocol.strip()),
            "skill_loaded": bool(self.master_skill.strip()),
        }

    def status(self) -> dict[str, Any]:
        summary = self.registry.summary()
        summary.update(
            {
                **self.skills.status(),
                "runtime": "council-v0.3",
                "execution_mode": "research-99-orchestration-ready",
                "runtime_scope": "planning_registry_and_bounded_numerical_evaluation",
                "self_improvement_policy_loaded": self.improvement_policy_from_file,
                "self_improvement_evaluator_available": True,
                "self_improvement_skill_loaded": bool(self.improvement_skill.strip()),
                "self_improvement_running": False,
                "automatic_production_promotion": False,
                "model_backend_configured": False,
                "independent_workers_started_by_api": 0,
                "research_execution_verified_by_health": False,
                "quality_target": 99,
                "research_99_protocol_loaded": bool(self.research_99_protocol.strip()),
            }
        )
        return summary

    def evaluate_improvement(self, baseline, candidates, development, validation, *,
                             source_revision: str, previously_used_validation_digests=()) -> dict[str, Any]:
        """Run trusted numerical callbacks now; no worker/model is spawned."""
        return run_cycle(baseline, candidates, development, validation,
                         source_revision=source_revision, policy=self.improvement_policy,
                         previously_used_validation_digests=previously_used_validation_digests)
