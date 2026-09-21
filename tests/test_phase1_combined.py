"""Combined PR #1/#2 software checks; not independent scientific review."""
from __future__ import annotations

from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from src.council.orchestrator import CouncilOrchestrator
from src.council.protected_evaluation import freeze_candidate, observed_runtime_identity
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

    def test_candidate_freeze_cannot_promote_water_evidence(self):
        water_before = evaluate(load_manifest(MANIFEST))
        revision = exact_revision()
        authority = load_repository_authority(ROOT, revision=revision)
        modules = authority.candidate_specs["euler-8"]["dependency_modules"]
        frozen = freeze_candidate(
            authority, "euler-8", {"steps": 8}, observed_runtime_identity(modules),
        )
        self.assertEqual(frozen.candidate_id, "euler-8")
        self.assertEqual(dict(frozen.config), {"steps": 8})
        self.assertEqual(evaluate(load_manifest(MANIFEST)), water_before)

    @unittest.skipUnless(os.name == "posix", "workbench requires POSIX")
    def test_both_cli_contracts_coexist_without_consuming_operations_nonce(self):
        workbench = subprocess.run(
            [sys.executable, "-m", "examples.run_workbench", "--help"],
            cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        )
        self.assertEqual(workbench.returncode, 0, workbench.stdout)
        self.assertIn("--operations-root", workbench.stdout)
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
            source_record = {
                "candidate_tree_sha": subprocess.check_output(
                    ["git", "rev-parse", "HEAD^{tree}"], cwd=ROOT, text=True,
                ).strip(),
            }
            # This unit test injects a failed task; it does not publish or mint
            # production authority.  The runtime path still requires the
            # operations loader, whose validated return is isolated here.
            with mock.patch(
                "src.council.workbench._load_operations_source_authority",
                return_value=(authority, source_record, {}),
            ):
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
