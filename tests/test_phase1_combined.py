"""Combined PR #1/#2 software checks; not independent scientific review."""
from __future__ import annotations

from pathlib import Path
import json
import os
import sys
import tempfile
import unittest

from examples.self_improvement_cycle import cases, euler, heun, make_candidate
from src.council.orchestrator import CouncilOrchestrator
from src.council.workbench import WorkLimits, WorkTask, run_batch, verify_batch_report
from src.simulation.water_reference import evaluate, load_manifest

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "benchmarks/water_reference.json"
GOLDEN = ROOT / "research/cycles/2026-09-10-water-reference-output.json"
# This value identifies fixture command receipts only, NOT the tested Git checkout.
# The CI job's checkout/log is the authoritative revision evidence.
FIXTURE_REVISION = "a" * 40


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
        result = council.evaluate_improvement(
            make_candidate(euler, 8), [make_candidate(heun, 8)],
            cases("dev", 0, 8), cases("validation", 20, 30),
            source_revision="public-numerical-fixture-not-scientific-approval",
        )
        self.assertEqual(result["decision"], "candidate_for_review")
        self.assertFalse(result["production_promotion_performed"])
        self.assertFalse(result["scientific_capability_certified"])
        self.assertEqual(result["independent_model_runs"], 0)
        self.assertEqual(evaluate(load_manifest(MANIFEST)), water_before)

    @unittest.skipUnless(os.name == "posix", "workbench requires POSIX")
    def test_both_cli_paths_execute_under_command_workbench(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "batch"
            tasks = [
                WorkTask("water", (sys.executable, "-m", "src.simulation.water_reference",
                                   "--manifest", str(MANIFEST)), owner_role="analytical-ledger-check"),
                WorkTask("numerical", (sys.executable, "-m", "examples.self_improvement_cycle",
                                       "--output", str(out / "numerical-evidence"),
                                       "--source-revision", FIXTURE_REVISION),
                         owner_role="numerical-development-check"),
            ]
            paths = ["src/simulation/water_reference.py", "src/council/self_improvement.py",
                     "src/council/workbench.py", "src/council/improvement_ledger.py",
                     "examples/self_improvement_cycle.py", "benchmarks/water_reference.json",
                     "research/cycles/2026-09-10-water-reference-output.json"]
            report = run_batch(tasks, root=ROOT, output_dir=out, source_revision=FIXTURE_REVISION,
                               source_paths=paths, limits=WorkLimits(task_timeout_seconds=10, batch_timeout_seconds=25))
            self.assertTrue(report["all_succeeded"], report["tasks"])
            self.assertTrue(verify_batch_report(report, out))
            self.assertEqual(report["independent_model_agents_started"], 0)
            self.assertEqual(json.loads((out / "water.log").read_text()), json.loads(GOLDEN.read_text()))
            numerical = json.loads((out / "numerical.log").read_text())
            self.assertEqual(numerical["decision"], "candidate_for_review")
            self.assertFalse(numerical["scientific_capability_certified"])

    @unittest.skipUnless(os.name == "posix", "workbench requires POSIX")
    def test_failed_gate_prevents_dependent_release_command(self):
        # Failure injection only; the test does NOT impersonate a real reviewer.
        with tempfile.TemporaryDirectory() as directory:
            tasks = [WorkTask("review-fixture", (sys.executable, "-c", "raise SystemExit(1)")),
                     WorkTask("release-fixture", (sys.executable, "-c", "print('MUST NOT EXECUTE')"),
                              ("review-fixture",))]
            report = run_batch(tasks, root=ROOT, output_dir=Path(directory) / "batch",
                               source_revision=FIXTURE_REVISION, source_paths=["tests/test_phase1_combined.py"])
            self.assertFalse(report["all_succeeded"])
            self.assertEqual(report["tasks"][1]["status"], "blocked_dependency")
            self.assertIsNone(report["tasks"][1]["pid"])


if __name__ == "__main__":
    unittest.main()
