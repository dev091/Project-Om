"""Combined PR #1/#2 software checks; not independent scientific review."""
from __future__ import annotations

from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile
import unittest

from examples.self_improvement_cycle import cases, euler, heun, make_candidate
from src.council.orchestrator import CouncilOrchestrator
from src.council.repository_trust import load_repository_authority
from src.council.workbench import WorkLimits, WorkTask, run_batch, verify_batch_report
from src.simulation.water_reference import evaluate, load_manifest

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "benchmarks/water_reference.json"
GOLDEN = ROOT / "research/cycles/2026-09-10-water-reference-output.json"
def exact_revision() -> str:
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
    ).strip()


class Phase1CombinedTests(unittest.TestCase):
    def test_registry_and_improvement_coexist_without_claiming_workers(self):
        status = CouncilOrchestrator(ROOT).status()
        self.assertEqual(status["team_count"], 13)
        self.assertEqual(status["logical_agent_count"], 104)
        self.assertTrue(status["self_improvement_skill_loaded"])
        self.assertTrue(status["self_improvement_policy_loaded"])
        self.assertFalse(status["model_backend_configured"])
        self.assertEqual(status["independent_workers_started_by_api"], 0)

    def test_analytical_water_stays_identical_to_pr1_golden(self):
        actual = evaluate(load_manifest(MANIFEST))
        self.assertEqual(actual, json.loads(GOLDEN.read_text(encoding="utf-8")))
        self.assertEqual(actual["status"], "analytical_accounting_passed")
        self.assertEqual(actual["claim_scope"], "source_transcription_and_analytical_ledger_only")
        self.assertIsNone(actual["outputs"]["minimum_electricity_kJ"])
        self.assertIsNone(actual["outputs"]["upstream_energy_kJ"])

    def test_candidate_nomination_cannot_promote_water_evidence(self):
        water_before = evaluate(load_manifest(MANIFEST))
        council = CouncilOrchestrator(ROOT)
        revision = exact_revision()
        authority = load_repository_authority(ROOT, revision=revision)
        result = council.evaluate_improvement(
            make_candidate(authority, "euler-8", euler, 8),
            [make_candidate(authority, "heun-8", heun, 8)],
            cases("dev", 0, 8), cases("validation", 20, 30),
            source_revision=revision,
            previously_used_validation_digests=set(),
        )
        self.assertEqual(result["decision"], "development_candidate_only")
        self.assertFalse(result["production_promotion_performed"])
        self.assertFalse(result["scientific_capability_certified"])
        self.assertEqual(result["independent_model_runs"], 0)
        self.assertEqual(evaluate(load_manifest(MANIFEST)), water_before)

    @unittest.skipUnless(os.name == "posix", "workbench requires POSIX")
    def test_both_cli_paths_execute_under_command_workbench(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "batch"
            revision = exact_revision()
            completed = subprocess.run(
                [sys.executable, "-m", "examples.run_workbench",
                 "--output", str(out), "--source-revision", revision],
                cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            )
            self.assertEqual(completed.returncode, 0, completed.stdout)
            report = json.loads((out / "report.json").read_text())
            authority = load_repository_authority(ROOT, revision=revision)
            self.assertTrue(report["all_succeeded"], report["tasks"])
            self.assertTrue(verify_batch_report(report, out, authority))
            self.assertEqual(report["independent_model_agents_started"], 0)
            numerical = json.loads((out / "numerical/evaluation.json").read_text())
            self.assertEqual(numerical["decision"], "development_candidate_only")
            self.assertFalse(numerical["scientific_capability_certified"])
            water = subprocess.run(
                [sys.executable, "-m", "src.simulation.water_reference",
                 "--manifest", str(MANIFEST)],
                cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            )
            self.assertEqual(water.returncode, 0, water.stdout)
            self.assertEqual(json.loads(water.stdout), json.loads(GOLDEN.read_text()))

    @unittest.skipUnless(os.name == "posix", "workbench requires POSIX")
    def test_failed_gate_prevents_dependent_release_command(self):
        # Failure injection only; the test does NOT impersonate a real reviewer.
        with tempfile.TemporaryDirectory() as directory:
            revision = exact_revision()
            authority = load_repository_authority(ROOT, revision=revision)
            tasks = [
                WorkTask(
                    "review-fixture",
                    (sys.executable, "examples/verified_task.py", "invalid-command"),
                    owner_role="integration-gate",
                    source_path="examples/verified_task.py",
                ),
                WorkTask(
                    "release-fixture",
                    (sys.executable, "examples/verified_task.py", "compile"),
                    ("review-fixture",), "integration-release",
                    "examples/verified_task.py",
                ),
            ]
            out = Path(directory) / "batch"
            report = run_batch(
                tasks, root=ROOT, output_dir=out, authority=authority,
                limits=WorkLimits(), run_id="integration-failure-fixture",
            )
            self.assertFalse(report["all_succeeded"])
            self.assertEqual(report["tasks"][1]["status"], "blocked_dependency")
            self.assertIsNone(report["tasks"][1]["pid"])
            self.assertTrue(verify_batch_report(report, out, authority))


if __name__ == "__main__":
    unittest.main()
