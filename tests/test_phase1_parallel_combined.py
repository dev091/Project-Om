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
    "src/brahma/core.py": "9df1ac78227bf8f8e27a54fd3f5f790a640cb603",
    "src/brahma/feasibility.py": "47d1b22fc551dd5e9c24dbb4e13023860cc66e16",
    "src/brahma/pna.py": "5d9634a55c8331f20c21847ec138aa089d0b945a",
    "src/brahma/pna_trust.py": "69a7ae21bf983946c7695d27beb51f4adf19f476",
    "src/brahma/pna_trust_manifest.v1.json": "351f54aa9c4eed57bbce05e89439fa0c8e24e419",
    "src/brahma/provenance.py": "8baa0a09788decc333ccd3228d82365514cd6f73",
    "src/brahma/schemas.py": "e8966a74d2d94a2228ded551c5f82508f52f36c8",
    "src/council/evidence.py": "acd2983dedc9753c351d9de1f02b502596416711",
    "tests/fixtures/pna/cycle40_review_harness.py": "ecd1afc9fca979ba519238668ba26fe5c2adf12f",
    "tests/fixtures/pna/cycle40_sources.json": "a916c0b2a3213cad682ab8a7466d6ee47debc783",
    "tests/test_pna_contract.py": "b6360c96cff795a4f6897e603a97ce8b4ab2a18f",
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
