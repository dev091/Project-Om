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
    "examples/run_workbench.py": "220fc68881c4dc214acdce974d1da8767f2ee24c",
    "examples/self_improvement_cycle.py": "fdbb5d78bbc12c42b219e821cdcc2e3c48bac7d8",
    "examples/verified_task.py": "0737bd63d48d2c9f6bf1ebb3cfe6aeb25010f156",
    "research/cycles/2026-09-10-water-reference-output.json": "0beabb26ad63fc435d2d1ef1edea1a30e2ea2f6b",
    "research/operations/WORKBENCH.md": "805d89eaadeab7d6ee92cd5c5e93e2353214ab40",
    "research/operations/evaluation-authority.json": "8296b6b6bd00e5ba88192ac6514426f0b57c7931",
    ".github/workflows/pr2-workbench-recovery-ci.yml": "85eb4fc0c11a783f35f330993b66ea7d07d15c75",
    "examples/isolated_candidate_worker.py": "c20e1cc5d3840f66446cb9ec87ec708e651d617f",
    "examples/run_institutional_evaluation.py": "7034ccc8d936ce8f105ff83ecfbd86d2541a7ee8",
    "research/operations/workbench-learning-ledger.jsonl": "b2feaeec89c71de8f21a9d25b189046dbd7200a7",
    "research/operations/workbench-ledger-authority.json": "ef7f3ccc4fd45aa8e76d7820ce43375b5c6b00d5",
    "src/council/execution_authority.py": "e06a4126a1af9c229ac85d874b818113ff1f2c31",
    "src/council/institutional_ledger.py": "a7568411871c3a290c68f9126989b126f378443a",
    "src/council/isolated_validation.py": "b741a7553bebe88e2a53d06f63a36678b3a1d8bd",
    "tests/test_cycle160_workbench_recovery.py": "9abe8174dc2da2b9deacb063c11f5fc2c0b94c2e",
    "tests/test_cycle161_dynamic_import_closure.py": "12f1bc6187bf2a01a10cbe16774767070716971c",
    "tests/test_institutional_workbench.py": "da0e12d4231144f4ffdf1bd6c31dfb72b3c33671",
    "research/operations/self-improvement-policy.json": "9b30b6e644c7dcfd5c9557c8f320dbf8feeafc77",
    "skills/self-improvement/SKILL.md": "de8b6b9541d75047c2306c916448cb833b3ed7ec",
    "skills/workbench/SKILL.md": "75b4832ff75c878a5f7415bf0ad5075c960785b3",
    "src/brahma/core.py": "9d478b68743b903d1b344391cba9837c17194d70",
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
    "src/council/repository_trust.py": "8b4adaf06b6e10dd041ea7cc1d98a184709ab01e",
    "src/council/self_improvement.py": "6f837ca8fd87e202450275a6d9f38ec8f33c32e3",
    "src/council/workbench.py": "343aa0d3b6feb34e68815b92cace1d7241525f7f",
    "src/simulation/water_reference.py": "792bbccf85519c75a85c8b999380395acc9ddaa6",
    "tests/fixtures/pna/cycle40_review_harness.py": "ecd1afc9fca979ba519238668ba26fe5c2adf12f",
    "tests/fixtures/pna/cycle40_sources.json": "a916c0b2a3213cad682ab8a7466d6ee47debc783",
    "tests/test_evidence_contract.py": "e4ea958060b9aa057067a5900748fadea9689fb3",
    "tests/test_evidence_redteam_cycle8.py": "d1d759e368d4db8532c3d8c32954e9ff18ad2d22",
    "tests/test_improvement_integration.py": "b89fd52d0da6e2fa9d1fae016ed0f32075c1957d",
    "tests/test_operations.py": "6df5baf180e8f28da33b30cf7bc0360e728ddb18",
    "tests/test_pna_contract.py": "e1b5ca21c64f487f86580f6c61027affeb8df538",
    "tests/test_repository_trust.py": "ad92597ac6144da728a871eed7a2576146a35fad",
    "tests/test_self_improvement.py": "7551a0bdce7790b5f3d1280aa347446507179068",
    "tests/test_water_reference.py": "0d074260343de0a1f6e1afe35be60fc6809d08e5",
    "tests/test_workbench.py": "7ba8ffa95e9ab6082c7cce908064a43f4417300d",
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
