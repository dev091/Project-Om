"""Pinned three-stack integration checks; no independent AI agents are invoked."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import threading
import unittest

from src.council.executor import AgentResult, AgentTask
from src.council.orchestrator import CouncilOrchestrator
from src.council.parallel_executor import BoundedParallelExecutor
from src.simulation.water_reference import evaluate, load_manifest

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "benchmarks/water_reference.json"
GOLDEN = ROOT / "research/cycles/2026-09-10-water-reference-output.json"
# Git blob IDs read through the authenticated connector from the pinned PR heads.
# These assert source identity, NOT source truth, model execution or review approval.
SOURCE_BLOBS = {
    "AGENTS.md": "e58f6677f778f58f0df16ad537729c3da39879e1",
    "benchmarks/water_reference.json": "7d58dd94c81368396115dd7de4c29222291778ca",
    "examples/run_workbench.py": "4c312adc50cc69d59ef14521995f3f6ed42161e3",
    "examples/self_improvement_cycle.py": "fdbb5d78bbc12c42b219e821cdcc2e3c48bac7d8",
    "examples/verified_task.py": "8a96f4a59ff05e06bb9c3d05d6b67c31b5b56a2f",
    "research/cycles/2026-09-10-water-reference-output.json": "0beabb26ad63fc435d2d1ef1edea1a30e2ea2f6b",
    "research/operations/WORKBENCH.md": "805d89eaadeab7d6ee92cd5c5e93e2353214ab40",
    "research/operations/evaluation-authority.json": "ae02278d3b5c8ccaa9dd6d52584aee4ff1cb8840",
    "research/operations/self-improvement-policy.json": "9b30b6e644c7dcfd5c9557c8f320dbf8feeafc77",
    "skills/self-improvement/SKILL.md": "de8b6b9541d75047c2306c916448cb833b3ed7ec",
    "skills/workbench/SKILL.md": "793dd280bcb8c3d34155fb0c36629f004a9d9e0a",
    "src/brahma/core.py": "9df1ac78227bf8f8e27a54fd3f5f790a640cb603",
    "src/brahma/feasibility.py": "47d1b22fc551dd5e9c24dbb4e13023860cc66e16",
    "src/brahma/pna.py": "5d9634a55c8331f20c21847ec138aa089d0b945a",
    "src/brahma/pna_trust.py": "547011413d7ac65fcfea24d0d7fb6a92f938159b",
    "src/brahma/pna_trust_manifest.v2.json": "316db32eedbdb6c14996d281883ed60f8911613d",
    "src/brahma/provenance.py": "8baa0a09788decc333ccd3228d82365514cd6f73",
    "src/brahma/schemas.py": "e8966a74d2d94a2228ded551c5f82508f52f36c8",
    "src/council/evidence.py": "acd2983dedc9753c351d9de1f02b502596416711",
    "src/council/improvement_ledger.py": "af19a7ed09bfec10fd0ec72c9b942ff477878456",
    "src/council/operations.py": "184c49cc8f145f1cb6e4a840a0045b1776751199",
    "src/council/orchestrator.py": "9df57f7604547fcd84c3b9a60ade3eff3d2f9edf",
    "src/council/quality.py": "566105c21cfe0ed1acaeeb4ca4a4b468192f6eb1",
    "src/council/repository_trust.py": "2cc62aa3df899d9721709fdeaff09a6a2fddaffd",
    "src/council/self_improvement.py": "7ffb6ebc451c5eac398257c42bfc86ef3506f1ec",
    "src/council/workbench.py": "b0a84d7bb12b21cb2538b21564715fcdfc2d7af6",
    "src/simulation/water_reference.py": "792bbccf85519c75a85c8b999380395acc9ddaa6",
    "tests/fixtures/pna/cycle40_review_harness.py": "ecd1afc9fca979ba519238668ba26fe5c2adf12f",
    "tests/fixtures/pna/cycle40_sources.json": "a916c0b2a3213cad682ab8a7466d6ee47debc783",
    "tests/test_evidence_contract.py": "e4ea958060b9aa057067a5900748fadea9689fb3",
    "tests/test_evidence_redteam_cycle8.py": "d1d759e368d4db8532c3d8c32954e9ff18ad2d22",
    "tests/test_cycle256_candidate_only_evidence.py": "00baae82f688f827a4a67120bceeb8cc33f463e7",
    "tests/test_improvement_integration.py": "b89fd52d0da6e2fa9d1fae016ed0f32075c1957d",
    "tests/test_operations.py": "6df5baf180e8f28da33b30cf7bc0360e728ddb18",
    "tests/test_pna_contract.py": "e1b5ca21c64f487f86580f6c61027affeb8df538",
    "tests/test_repository_trust.py": "ed4f8252f2b6e9f9d1a3e2c2b57918e43533ee90",
    "tests/test_self_improvement.py": "7551a0bdce7790b5f3d1280aa347446507179068",
    "tests/test_water_reference.py": "0d074260343de0a1f6e1afe35be60fc6809d08e5",
    "tests/test_workbench.py": "8f8949983799fab4aea656d43b7ee84ca955a797",
    "validation/self-improvement-2026-09-11.json": "92abe4a08bd1306da174077a789accd829c89aba",
    "validation/self-improvement-2026-09-11.md": "2617bcdf5bf30705d940ffccf8e7b8018902994d",
    "validation/workbench-2026-09-11.json": "64398dae71f6f67659d26ea94009efbc7799761f",
    "src/council/executor.py": "bfe737eb2d65e43ed1ed36b14da272cc8c510e5a",
    "src/council/parallel_executor.py": "d83029eb34fb9506183f0054f9a28ed573990cc7",
    "tests/test_parallel_executor.py": "b929a8ec37e6ec51bdd8b7949e15f43e68937eb4",
    "docs/CHAT-WORKBENCH-STAGE1.md": "035fdc1fc265d7b95fc60df552ca1906534aeb9e",
}


class Phase1ParallelCombinedTests(unittest.TestCase):
    def test_pinned_source_bytes_preserved(self):
        for path, expected in SOURCE_BLOBS.items():
            with self.subTest(path=path):
                body = (ROOT / path).read_bytes()
                actual = hashlib.sha1(
                    b"blob " + str(len(body)).encode("ascii") + b"\0" + body
                ).hexdigest()
                self.assertEqual(actual, expected, "Changed source requires explicit repinning")

    def test_parallel_analytical_replay_without_model_claims(self):
        # Two real worker threads run the analytical Python implementation.
        # They are intentionally NOT represented as independent language models.
        barrier = threading.Barrier(2, timeout=5)

        class AnalyticalBackend:
            def run(self, task):
                barrier.wait()
                output = evaluate(load_manifest(MANIFEST))
                return AgentResult(
                    task.agent_id, task.team_id, task.role, json.dumps(output),
                    0.0, [], ["Analytical software replay only; no model invocation."], [],
                )

        tasks = [AgentTask(
            f"analytical-fixture-{i}", "integration", "deterministic-test-adapter",
            "Replay the checked analytical water ledger.",
            "Do not promote scientific evidence or claim independent model execution.",
        ) for i in range(2)]
        report = BoundedParallelExecutor(
            AnalyticalBackend, backend_label="deterministic-python-not-model",
            max_workers=2, max_tasks=2,
        ).run(tasks)
        self.assertTrue(report.succeeded)
        self.assertFalse(report.audit()["model_execution_verified"])
        expected = json.loads(GOLDEN.read_text(encoding="utf-8"))
        for receipt in report.tasks:
            actual = json.loads(receipt.result.output)
            self.assertEqual(actual, expected)
            self.assertIsNone(actual["outputs"]["minimum_electricity_kJ"])
            self.assertIsNone(actual["outputs"]["upstream_energy_kJ"])
        status = CouncilOrchestrator(ROOT).status()
        self.assertTrue(status["self_improvement_skill_loaded"])
        self.assertFalse(status["model_backend_configured"])
        self.assertEqual(status["independent_workers_started_by_api"], 0)


if __name__ == "__main__":
    unittest.main()
