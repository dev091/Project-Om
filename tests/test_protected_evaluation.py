from __future__ import annotations
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
import json
import tempfile
import unittest

from src.council.protected_evaluation import (
    allocation_digest, authenticate_external_ledger, build_checksum_index, candidate_payload, case_identity,
    freeze_candidate, load_case_allocation, observed_runtime_identity,
    run_prediction_subprocess, score_predictions, verify_checksum_index,
)
from src.council.self_improvement import ImprovementPolicy, digest
from src.council.improvement_ledger import read_ledger


class ProtectedEvaluationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.records = [
            {"case_id": "d", "inputs": [0.2, 0.25], "split": "development"},
            {"case_id": "v1", "inputs": [0.5, 0.4], "split": "validation"},
            {"case_id": "v2", "inputs": [0.6, 0.5], "split": "validation"},
            {"case_id": "h", "inputs": [0.9, 0.7], "split": "holdout"},
        ]

    def write_allocation(self, records=None):
        path = self.root / "allocation.json"
        value = {"schema_version": "1.0", "allocation_id": "fixture", "cases": records or self.records}
        raw = (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()
        path.write_bytes(raw)
        return path, sha256(raw).hexdigest()

    def test_allocation_reorder_is_same_but_subset_superset_and_shift_change(self):
        expected = allocation_digest(self.records)
        self.assertEqual(expected, allocation_digest(list(reversed(self.records))))
        self.assertNotEqual(expected, allocation_digest(self.records[:-1]))
        extra = self.records + [{"case_id": "h2", "inputs": [1.0, .8], "split": "holdout"}]
        self.assertNotEqual(expected, allocation_digest(extra))
        shifted = deepcopy(self.records); shifted[1]["inputs"] = [.51, .4]
        self.assertNotEqual(expected, allocation_digest(shifted))

    def test_case_level_overlap_rejected_even_when_whole_set_changes(self):
        path, expected = self.write_allocation()
        consumed = case_identity(self.records[1]["inputs"])
        ledger = [{"payload": {"validation_consumed": True,
                               "validation_case_identities": [consumed]}}]
        with self.assertRaisesRegex(ValueError, "overlap/replay"):
            load_case_allocation(path, expected_sha256=expected, ledger_rows=ledger)

    def test_external_ledger_rejects_empty_reset_fork_and_accepts_exact_seed(self):
        genesis = {"sequence": 1, "previous_sha256": "0" * 64,
                   "recorded_at": "2026-09-21T00:00:00+00:00", "kind": "authority_genesis",
                   "payload": {"validation_consumed": False}, "lessons": ["seed"]}
        genesis["entry_sha256"] = digest(genesis)
        raw = (json.dumps(genesis, sort_keys=True, separators=(",", ":")) + "\n").encode()
        seed = self.root / "seed.jsonl"; seed.write_bytes(raw)
        external = self.root / "external.jsonl"; external.write_bytes(raw)
        identity = SimpleNamespace(sha256=sha256(raw).hexdigest(), size_bytes=len(raw))
        head = genesis["entry_sha256"]
        self.assertEqual(1, len(authenticate_external_ledger(
            external, seed_path=seed, seed_identity=identity, expected_head=head)))
        with self.assertRaisesRegex(ValueError, "empty ledger head"):
            authenticate_external_ledger(external, seed_path=seed, seed_identity=identity,
                                         expected_head="0" * 64)
        external.write_text("")
        with self.assertRaisesRegex(ValueError, "does not match"):
            authenticate_external_ledger(external, seed_path=seed, seed_identity=identity,
                                         expected_head=head)
        external.write_bytes(raw.replace(b"seed", b"fork"))
        with self.assertRaisesRegex(ValueError, "does not match"):
            authenticate_external_ledger(external, seed_path=seed, seed_identity=identity,
                                         expected_head=head)

    def test_renamed_case_cannot_reuse_same_inputs(self):
        records = deepcopy(self.records); records[2]["inputs"] = records[1]["inputs"]
        path, expected = self.write_allocation(records)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            load_case_allocation(path, expected_sha256=expected)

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
        runtime = observed_runtime_identity([])
        config = {"steps": 8}
        spec = {"version": "x", "source_path": "x.py", "callable_qualname": "predict",
                "config_sha256": digest(config), "dependencies_sha256": "0" * 64}
        authority = SimpleNamespace(verified=True, source_revision="a" * 40,
            candidate_specs={"x": spec}, files={"x.py": SimpleNamespace(path="x.py", sha256="b" * 64)})
        frozen = freeze_candidate(authority, "x", config, runtime)
        config["steps"] = 800
        self.assertEqual(8, dict(frozen.config)["steps"])
        with self.assertRaisesRegex(ValueError, "configuration differs"):
            freeze_candidate(authority, "x", config, runtime)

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
