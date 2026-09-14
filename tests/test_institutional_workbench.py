import json
from hashlib import sha256
from pathlib import Path
import subprocess
import tempfile
import unittest

from src.council.improvement_ledger import EMPTY_LEDGER_HEAD, record_cycle
from src.council.institutional_ledger import append_from_authority, load_ledger_authority, next_manifest
from src.council.isolated_validation import IsolatedLimits, evaluate_candidate_process
from src.council.self_improvement import NumericalCase, digest


def report(validation_digest="a" * 64, run_id="run-1"):
    value = {
        "run_id": run_id, "source_revision": "b" * 40,
        "validation_digest": validation_digest, "validation_consumed": True,
        "decision": "development_candidate_only", "production_promotion_performed": False,
        "scientific_capability_certified": False,
    }
    value["report_sha256"] = digest(value)
    return value


class InstitutionalLedgerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "repo"; self.root.mkdir()
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(["git", "config", "user.email", "test@example.invalid"], cwd=self.root, check=True)
        subprocess.run(["git", "config", "user.name", "Test"], cwd=self.root, check=True)
        ledger = self.root / "ledger.jsonl"
        seed = report("1" * 64, "seed-run")
        head = record_cycle(ledger, seed, ["immutable nonzero seed"], expected_head=EMPTY_LEDGER_HEAD)
        subprocess.run(["git", "add", "ledger.jsonl"], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "seed"], cwd=self.root, check=True)
        ledger_blob = subprocess.check_output(["git", "rev-parse", "HEAD:ledger.jsonl"], cwd=self.root, text=True).strip()
        manifest = {
            "schema_version": "1.0", "authority_id": "test-ledger-authority",
            "repository": "dev091/Project-Om", "ledger_path": "ledger.jsonl",
            "ledger_git_blob_sha": ledger_blob, "ledger_sha256": sha256(ledger.read_bytes()).hexdigest(),
            "ledger_size_bytes": ledger.stat().st_size, "ledger_head": head,
            "ledger_sequence": 1, "validation_policy_sha256": "2" * 64,
        }
        (self.root / "authority.json").write_text(json.dumps(manifest, sort_keys=True))
        subprocess.run(["git", "add", "authority.json"], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "authority"], cwd=self.root, check=True)
        self.revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=self.root, text=True).strip()
        self.authority = load_ledger_authority(self.root, revision=self.revision, manifest_path="authority.json")

    def test_nonzero_continuation_and_same_validation_rejected(self):
        destination = Path(self.temp.name) / "out" / "ledger.jsonl"
        head, checkpoint = append_from_authority(self.authority, destination, report(), ["bounded result"])
        self.assertNotEqual(head, EMPTY_LEDGER_HEAD)
        self.assertEqual(checkpoint["ledger_sequence"], 2)
        with self.assertRaises(ValueError):
            append_from_authority(self.authority, Path(self.temp.name) / "second" / "ledger.jsonl",
                                  report("1" * 64, "second-run"), ["must reject reused seed validation"])

    def test_missing_stale_zero_reset_rollback_truncation_split_and_lock_rejected(self):
        manifest = json.loads((self.root / "authority.json").read_text())
        mutations = {
            "zero": lambda m: m.__setitem__("ledger_head", EMPTY_LEDGER_HEAD),
            "stale": lambda m: m.__setitem__("ledger_sequence", 2),
            "split": lambda m: m.__setitem__("ledger_head", "f" * 64),
            "truncated": lambda m: m.__setitem__("ledger_size_bytes", m["ledger_size_bytes"] - 1),
        }
        for name, mutate in mutations.items():
            trial = Path(self.temp.name) / name; subprocess.run(["cp", "-a", str(self.root), str(trial)], check=True)
            value = json.loads((trial / "authority.json").read_text()); mutate(value)
            (trial / "authority.json").write_text(json.dumps(value, sort_keys=True))
            subprocess.run(["git", "add", "authority.json"], cwd=trial, check=True)
            subprocess.run(["git", "commit", "-qm", name], cwd=trial, check=True)
            with self.subTest(name=name), self.assertRaises(ValueError):
                load_ledger_authority(trial, revision="HEAD", manifest_path="authority.json")
        destination = Path(self.temp.name) / "locked.jsonl"
        lineage_lock = (self.authority.root / self.authority.ledger_path).with_name(
            Path(self.authority.ledger_path).name + ".continuation.lock"
        )
        lineage_lock.touch()
        with self.assertRaises(FileExistsError):
            append_from_authority(self.authority, destination, report(), ["locked"])

    def test_next_manifest_requires_valid_checkpoint_and_real_blob_shape(self):
        destination = Path(self.temp.name) / "out2" / "ledger.jsonl"
        _, checkpoint = append_from_authority(self.authority, destination, report(), ["result"])
        value = next_manifest(checkpoint, ledger_path="ledger.jsonl", ledger_git_blob_sha="a" * 40)
        self.assertEqual(value["ledger_sequence"], 2)
        checkpoint["ledger_head"] = "e" * 64
        with self.assertRaises(ValueError): next_manifest(checkpoint, ledger_path="ledger.jsonl", ledger_git_blob_sha="a" * 40)


class IsolatedValidationTests(unittest.TestCase):
    def test_reference_answers_are_not_sent_and_stream_limits_are_separate(self):
        root = Path(__file__).resolve().parents[1]
        cases = [NumericalCase("h-1", (0.2, 0.25), 0.951229424500714)]
        result = evaluate_candidate_process(
            root=root, worker_path="examples/isolated_candidate_worker.py", candidate_id="heun-8",
            cases=cases, repetitions=2, limits=IsolatedLimits(stdout_limit_bytes=4096, stderr_limit_bytes=4096),
        )
        self.assertTrue(result["valid"])
        self.assertFalse(result["callback_process_received_reference_answers"])
        self.assertFalse(result["security_sandbox_provided"])
        self.assertEqual(result["prediction_calls"], 2)
        self.assertEqual(result["stderr_bytes"], 0)
        self.assertLessEqual(result["stdout_bytes"], result["stdout_limit_bytes"])

    def test_unknown_candidate_fails_closed(self):
        root = Path(__file__).resolve().parents[1]
        with self.assertRaises(RuntimeError):
            evaluate_candidate_process(root=root, worker_path="examples/isolated_candidate_worker.py",
                                       candidate_id="unknown", cases=[NumericalCase("x", (1.0,), 1.0)],
                                       repetitions=2)


if __name__ == "__main__": unittest.main()
