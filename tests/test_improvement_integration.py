"""Orchestrator integration using explicit temporary fixtures, not live agents."""
from dataclasses import asdict
from pathlib import Path
import json
import tempfile
import unittest

from src.council.orchestrator import CouncilOrchestrator
from src.council.self_improvement import ImprovementPolicy


class OrchestratorImprovementTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        files = {
            "agents/council.yaml": 'council: fixture\nstandard_roles: [theorist, skeptic_red_team]\nteams:\n  - id: scientific_computing\n    domains: [numerical]\n',
            "skills/registry.yaml": 'skills:\n  - id: numerical\n    team: scientific_computing\ninstallation:\n  mode: runtime_registry\n  master_skill: skills/research-council/SKILL.md\n',
            "skills/research-council/SKILL.md": 'Fixture master skill',
            "research/RESEARCH-99-PROTOCOL.md": 'Fixture protocol',
            "skills/self-improvement/SKILL.md": 'Fixture improvement skill',
            "research/operations/self-improvement-policy.json": json.dumps(asdict(ImprovementPolicy())),
        }
        for name, text in files.items():
            p = self.root / name; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text)

    def test_configured_policy_and_skill_load_without_workers(self):
        c = CouncilOrchestrator(self.root)
        status = c.status()
        self.assertTrue(status["self_improvement_policy_loaded"])
        self.assertTrue(status["self_improvement_skill_loaded"])
        self.assertFalse(status["model_backend_configured"])
        self.assertEqual(status["independent_workers_started_by_api"], 0)
        self.assertFalse(status["self_improvement_running"])
        self.assertFalse(status["automatic_production_promotion"])

    def test_plans_include_post_run_contract_not_execution_claim(self):
        p = CouncilOrchestrator(self.root).plan("numerical simulation")
        self.assertEqual(p["post_run_improvement"]["policy"]["target_relative_error_reduction"], .01)
        self.assertTrue(p["post_run_improvement"]["requires_actual_execution_evidence"])
        self.assertTrue(p["post_run_improvement"]["skill_loaded"])

    def test_absent_policy_uses_explicit_defaults_without_false_loaded_claim(self):
        (self.root / "research/operations/self-improvement-policy.json").unlink()
        self.assertFalse(CouncilOrchestrator(self.root).status()["self_improvement_policy_loaded"])

    def test_invalid_policy_fails_closed(self):
        (self.root / "research/operations/self-improvement-policy.json").write_text('{"repetitions": 0}')
        with self.assertRaises(ValueError): CouncilOrchestrator(self.root)

    def test_missing_improvement_skill_not_reported_installed(self):
        (self.root / "skills/self-improvement/SKILL.md").unlink()
        self.assertFalse(CouncilOrchestrator(self.root).status()["self_improvement_skill_loaded"])


if __name__ == "__main__": unittest.main()
