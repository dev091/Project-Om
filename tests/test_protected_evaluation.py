from __future__ import annotations
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
import json
import subprocess
import tempfile
import unittest

from src.council.protected_evaluation import (
    allocation_digest, build_checksum_index, candidate_payload, case_identity,
    freeze_candidate, load_case_allocation, observed_runtime_identity,
    run_prediction_subprocess, score_predictions, verify_checksum_index,
    WORKFLOW_PATH,
)
from src.council.self_improvement import ImprovementPolicy, digest
from src.council.improvement_ledger import read_ledger
from src.council.repository_trust import load_repository_authority


class ProtectedEvaluationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.repo = Path(__file__).resolve().parents[1]
        revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=self.repo, text=True).strip()
        self.authority = load_repository_authority(self.repo, revision=revision)
        self.records = [
            {"case_id": "d", "inputs": [0.2, 0.25], "split": "development"},
            {"case_id": "v1", "inputs": [0.5, 0.4], "split": "validation"},
            {"case_id": "v2", "inputs": [0.6, 0.5], "split": "validation"},
            {"case_id": "h", "inputs": [0.9, 0.7], "split": "holdout"},
        ]

    def test_allocation_reorder_is_same_but_subset_superset_and_shift_change(self):
        expected = allocation_digest(self.records)
        self.assertEqual(expected, allocation_digest(list(reversed(self.records))))
        self.assertNotEqual(expected, allocation_digest(self.records[:-1]))
        extra = self.records + [{"case_id": "h2", "inputs": [1.0, .8], "split": "holdout"}]
        self.assertNotEqual(expected, allocation_digest(extra))
        shifted = deepcopy(self.records); shifted[1]["inputs"] = [.51, .4]
        self.assertNotEqual(expected, allocation_digest(shifted))

    def test_case_level_overlap_rejected_even_when_whole_set_changes(self):
        allocation = load_case_allocation(self.authority)
        validation = next(row for row in allocation["cases"] if row["split"] == "validation")
        consumed = case_identity(validation["inputs"])
        ledger = [{"payload": {"validation_consumed": True,
                               "validation_case_identities": [consumed]}}]
        with self.assertRaisesRegex(ValueError, "overlap/replay"):
            load_case_allocation(self.authority, ledger_rows=ledger)

    def test_external_allocation_cannot_self_authenticate(self):
        external = self.root / "allocation.json"
        external.write_text(json.dumps({"schema_version": "1.0", "allocation_id": "caller", "cases": self.records}))
        with self.assertRaises(TypeError):
            load_case_allocation(external, expected_sha256=sha256(external.read_bytes()).hexdigest())
        loaded = load_case_allocation(self.authority)
        self.assertEqual(self.authority.case_allocation_path,
                         "research/operations/evaluation-case-allocation-v2.json")
        self.assertNotEqual("caller", loaded["allocation_id"])

    def test_final_workflow_is_repository_authenticated_and_pipefail_closed(self):
        self.assertIn(WORKFLOW_PATH, self.authority.files)
        workflow = (self.repo / WORKFLOW_PATH).read_text(encoding="utf-8")
        self.assertIn("path: cycle269-source", workflow)
        self.assertIn("path: cycle269-operations", workflow)
        self.assertNotIn("path: cycle269-source/cycle269-operations", workflow)
        lines = workflow.splitlines()
        run_blocks = [index for index, line in enumerate(lines) if line.strip() == "run: |"]
        self.assertTrue(run_blocks)
        self.assertTrue(all(lines[index + 1].strip() == "set -euo pipefail" for index in run_blocks))
        self.assertIn("bash -o pipefail -c", workflow)
        self.assertIn("git -C \"$OPS_ROOT\" push origin HEAD:om-research-operations", workflow)

    def test_renamed_case_cannot_reuse_same_inputs(self):
        records = deepcopy(self.records); records[2]["inputs"] = records[1]["inputs"]
        with self.assertRaisesRegex(ValueError, "duplicate"):
            allocation_digest(records)

    def test_candidate_payload_excludes_references(self):
        rows = [{"case_id": "a", "inputs": [1.0], "expected": 999.0}]
        data = json.loads(candidate_payload(rows))
        self.assertEqual(set(data[0]), {"case_id", "inputs"})
        self.assertNotIn(b"999", candidate_payload(rows))

    def test_runtime_identity_binds_interpreter_and_module_artifact(self):
        identity = observed_runtime_identity(["json"])
        self.assertEqual(64, len(identity["interpreter"]["sha256"]))
        self.assertEqual(64, len(identity["identity_sha256"]))
        self.assertEqual("json", identity["modules"][0]["name"])

    def test_mutable_config_divergence_rejected_before_execution(self):
        modules = self.authority.candidate_specs["euler-8"]["dependency_modules"]
        runtime = observed_runtime_identity(modules)
        config = {"steps": 8}
        frozen = freeze_candidate(self.authority, "euler-8", config, runtime)
        config["steps"] = 800
        self.assertEqual(8, dict(frozen.config)["steps"])
        with self.assertRaisesRegex(ValueError, "configuration differs"):
            freeze_candidate(self.authority, "euler-8", config, runtime)

    def test_empty_dependency_closure_and_forged_verified_flag_reject(self):
        with self.assertRaisesRegex(ValueError, "dependency closure"):
            freeze_candidate(self.authority, "euler-8", {"steps": 8}, observed_runtime_identity([]))
        forged = SimpleNamespace(verified=True, source_revision=self.authority.source_revision,
                                 candidate_specs=self.authority.candidate_specs,
                                 files=self.authority.files)
        runtime = observed_runtime_identity(
            self.authority.candidate_specs["euler-8"]["dependency_modules"])
        with self.assertRaisesRegex(ValueError, "concrete verifier-minted"):
            freeze_candidate(forged, "euler-8", {"steps": 8}, runtime)

    def test_partial_or_extra_repository_dependency_closure_rejects(self):
        spec = self.authority.candidate_specs["euler-8"]
        original = list(spec["dependency_modules"])
        try:
            spec["dependency_modules"] = original[:-1]
            with self.assertRaisesRegex(ValueError, "closure"):
                freeze_candidate(self.authority, "euler-8", {"steps": 8},
                                 observed_runtime_identity(original[:-1]))
            spec["dependency_modules"] = original + ["hashlib"]
            with self.assertRaisesRegex(ValueError, "closure"):
                freeze_candidate(self.authority, "euler-8", {"steps": 8},
                                 observed_runtime_identity(original + ["hashlib"]))
        finally:
            spec["dependency_modules"] = original

    def test_subprocess_gets_inputs_only_and_cache_is_external(self):
        repo = Path(__file__).resolve().parents[1]
        runtime = observed_runtime_identity([])
        frozen = SimpleNamespace(candidate_id="euler-8", config=(("steps", 8),),
                                 identity_sha256="f" * 64)
        result = run_prediction_subprocess(frozen,
            candidate_payload([{"case_id": "a", "inputs": [.2, .25], "expected": 7}]),
            root=repo, cache_dir=self.root / "cache")
        self.assertEqual("succeeded", result["status"])
        self.assertNotIn("expected", result["stdout"])
        self.assertTrue((self.root / "cache").is_dir())

    def test_scoring_preserves_per_case_non_regression_and_one_percent_rule(self):
        policy = ImprovementPolicy(minimum_validation_cases=2)
        rows = [{"case_id": "a", "inputs": [1], "expected": 1},
                {"case_id": "b", "inputs": [2], "expected": 2}]
        report = score_predictions(rows, [1.2, 2.2], [1.0, 2.3], policy)
        self.assertEqual(1, report["validation_regressions"])
        self.assertFalse(report["candidate_for_review"])
        self.assertFalse(report["production_promotion_performed"])

    def test_checksum_index_detects_omission_and_relabel(self):
        (self.root / "a").write_text("a")
        index = build_checksum_index(self.root)
        self.assertTrue(verify_checksum_index(self.root, index))
        (self.root / "b").write_text("b")
        self.assertFalse(verify_checksum_index(self.root, index))
        index2 = build_checksum_index(self.root)
        index2["entries"][0]["path"] = "renamed"
        self.assertFalse(verify_checksum_index(self.root, index2))


if __name__ == "__main__": unittest.main()
