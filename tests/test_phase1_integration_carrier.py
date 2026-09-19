import copy
import importlib.util
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("carrier", ROOT / "tools/verify_phase1_integration_carrier.py")
carrier = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(carrier)


class CarrierContractTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "validation/integration-carriers/cycle231-pr122-pr170-suite-containment-recovery.json").read_text())

    def reject(self, mutation, code):
        value = copy.deepcopy(self.data)
        mutation(value)
        with self.assertRaisesRegex(carrier.VerificationError, code):
            carrier.validate_manifest(value)

    def test_exact_manifest(self):
        carrier.validate_manifest(copy.deepcopy(self.data))

    def test_parent_order(self):
        self.reject(lambda d: d["ordered_parents"].reverse(), "ORDERED_PARENTS_MISMATCH")

    def test_evidence_reuse_none(self):
        self.reject(lambda d: d.__setitem__("evidence_reuse", "PR176"), "EVIDENCE_REUSE_NOT_NONE")

    def test_gate_promotion(self):
        self.reject(lambda d: d["gates"].__setitem__("phase1", "COMPLETE"), "GATE_PROMOTION")

    def test_bool_integer_gate(self):
        self.reject(lambda d: d["gates"].__setitem__("merge_permitted", 0), "GATE_PROMOTION")

    def test_historical_failure_promotion(self):
        self.reject(lambda d: d.__setitem__("historical_workflow_failures_cleared", True), "HISTORICAL_FAILURE_PROMOTION")

    def test_source_diff_path_substitution(self):
        self.reject(lambda d: d["source_heads"]["pr170"]["parent_diff"][10].__setitem__("path", "README.md"), "PR170_PARENT_DIFF_MISMATCH")

    def test_source_diff_old_oid_substitution(self):
        self.reject(lambda d: d["source_heads"]["pr170"]["parent_diff"][0].__setitem__("old_oid", "0" * 40), "PR170_PARENT_DIFF_MISMATCH")

    def test_source_diff_status_substitution(self):
        self.reject(lambda d: d["source_heads"]["pr122"]["parent_diff"][0].__setitem__("status", "modify"), "PR122_PARENT_DIFF_MISMATCH")

    def test_source_diff_mode_substitution(self):
        self.reject(lambda d: d["source_heads"]["pr122"]["parent_diff"][0].__setitem__("new_mode", "100755"), "PR122_PARENT_DIFF_MISMATCH")

    def test_source_diff_order_substitution(self):
        self.reject(lambda d: d["source_heads"]["pr170"]["parent_diff"].reverse(), "PR170_PARENT_DIFF_MISMATCH")

    def test_payload_tree(self):
        self.reject(lambda d: d["combined_payload"].__setitem__("tree", "0" * 40), "PAYLOAD_TREE_MISMATCH")

    def test_metadata_paths(self):
        self.reject(lambda d: d["carrier_metadata_paths"].append("extra"), "METADATA_PATHS_MISMATCH")

    def test_suite_argv(self):
        self.reject(lambda d: d["suite_policy"]["argv"].append("--locals"), "SUITE_POLICY_MISMATCH")

    def test_suite_seed(self):
        self.reject(lambda d: d["suite_policy"]["seeds"].__setitem__(0, 18), "SUITE_POLICY_MISMATCH")

    def test_suite_minimum(self):
        self.reject(lambda d: d["suite_policy"].__setitem__("minimum_test_count", 1), "SUITE_COUNT_POLICY_MISMATCH")

    def test_duplicate_key(self):
        raw = json.dumps(self.data).replace('"evidence_reuse": "NONE"', '"evidence_reuse": "NONE", "evidence_reuse": "PR176"')
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "manifest.json"
            path.write_text(raw)
            with self.assertRaisesRegex(carrier.VerificationError, "DUPLICATE_MANIFEST_KEY"):
                carrier.load_manifest(path)

    def test_bidi_key(self):
        raw = json.dumps(self.data).replace('"authority"', '"authority\\u202e"', 1)
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "manifest.json"
            path.write_text(raw)
            with self.assertRaisesRegex(carrier.VerificationError, "MANIFEST_KEY_INVALID"):
                carrier.load_manifest(path)

    def test_manifest_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / "target.json"
            target.write_text(json.dumps(self.data))
            link = Path(temporary) / "manifest.json"
            link.symlink_to(target)
            with self.assertRaisesRegex(carrier.VerificationError, "MANIFEST_OPEN_FAILED"):
                carrier.load_manifest(link)

    def test_manifest_hardlink_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / "target.json"
            target.write_text(json.dumps(self.data))
            link = Path(temporary) / "manifest.json"
            os.link(target, link)
            with self.assertRaisesRegex(carrier.VerificationError, "MANIFEST_LINK_COUNT_MISMATCH"):
                carrier.load_manifest(link)

    def test_manifest_mode_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "manifest.json"
            path.write_text(json.dumps(self.data))
            path.chmod(0o600)
            with self.assertRaisesRegex(carrier.VerificationError, "MANIFEST_FILESYSTEM_MODE_MISMATCH"):
                carrier.load_manifest(path)

    def test_manifest_path_swap_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "manifest.json"
            path.write_text(json.dumps(self.data))
            snapshot = carrier.load_manifest_snapshot(path)
            replacement = Path(temporary) / "replacement.json"
            replacement.write_text(json.dumps(self.data))
            replacement.replace(path)
            try:
                with self.assertRaisesRegex(carrier.VerificationError, "MANIFEST_(?:PATH|DESCRIPTOR)_IDENTITY_CHANGED"):
                    snapshot.recheck()
            finally:
                snapshot.close()

    def test_exact_control_resolution(self):
        with mock.patch.object(carrier, "run_git", side_effect=[(carrier.EXPECTED_CONTROL_COMMIT + "\n").encode(), b"commit\n"]) as call:
            carrier.verify_control_object()
        self.assertNotIn("FETCH_HEAD", repr(call.call_args_list))

    def test_wrong_control_resolution(self):
        with mock.patch.object(carrier, "run_git", return_value=(("f" * 40) + "\n").encode()):
            with self.assertRaisesRegex(carrier.VerificationError, "CONTROL_COMMIT_OID_MISMATCH"):
                carrier.verify_control_object()

    def _suite_files(self, first_log=None, second_log=None, same_log=False, dirty=False):
        temporary = tempfile.TemporaryDirectory()
        root = Path(temporary.name)
        logs = []
        statuses = []
        containments = []
        records = []
        for index, seed in enumerate(carrier.EXPECTED_SUITE_SEEDS):
            path = root / f"full-suite-{seed}.log"
            text = (first_log if index == 0 else second_log) or f"test_{seed} ... ok\n\nRan 888 tests in {index + 1}.00s\n\nOK\n"
            path.write_text(text)
            logs.append(path)
            status = root / f"worktree-status-{seed}.nul"
            status.write_bytes(b"")
            statuses.append(status)
            containment = root / f"containment-{seed}.json"
            containment.write_text(json.dumps({
                "schema": "project-om-suite-containment/v1", "seed": seed,
                "head": "a" * 40, "tree": "b" * 40,
                "diagnosed_status_sha256": "fd5165b19037e0b2022ac8bab29a0d89ec356916a90496742e1e1d6aa98d09ad",
                "diagnosed_entry_count": 48, "roots": ["examples", "src"],
                "entries": [{"path": "examples", "device": 1, "inode": 200 + index,
                             "original_mode": 0o755, "protected_mode": 0o555}],
            }))
            containments.append(containment)
        if same_log:
            logs[1].write_bytes(logs[0].read_bytes())
        for index, (seed, log, status, containment) in enumerate(zip(carrier.EXPECTED_SUITE_SEEDS, logs, statuses, containments)):
            info = log.stat()
            status_info = status.stat()
            containment_info = containment.stat()
            record = {
                "schema": "project-om-full-suite-run/v1", "argv": carrier.EXPECTED_SUITE_ARGV,
                "seed": seed, "expected_count_policy": "EQUAL_COUNTS_AT_LEAST_PINNED_MINIMUM",
                "test_count": 888, "head": "a" * 40, "tree": "b" * 40,
                "worktree": {"path": f"/tmp/worktree-{seed}", "device": 1, "inode": 100 + index},
                "run_id": "1", "run_attempt": "1", "job_id": "verify-exact-carrier",
                "started_at": "2026-09-19T16:00:00Z", "ended_at": "2026-09-19T16:01:00Z", "exit_code": 0,
                "clean_before": True, "clean_after": not dirty, "clean_before_removal": True,
                "log_path": str(log), "log_bytes": info.st_size,
                "log_sha256": __import__("hashlib").sha256(log.read_bytes()).hexdigest(),
                "log_device": info.st_dev, "log_inode": info.st_ino,
                "log_mode": info.st_mode & 0o777, "log_nlink": info.st_nlink,
                "status_path": str(status), "status_bytes": status_info.st_size,
                "status_sha256": __import__("hashlib").sha256(status.read_bytes()).hexdigest(),
                "status_device": status_info.st_dev, "status_inode": status_info.st_ino,
                "status_mode": status_info.st_mode & 0o777, "status_nlink": status_info.st_nlink,
                "containment_path": str(containment), "containment_bytes": containment_info.st_size,
                "containment_sha256": __import__("hashlib").sha256(containment.read_bytes()).hexdigest(),
                "containment_device": containment_info.st_dev, "containment_inode": containment_info.st_ino,
                "containment_mode": containment_info.st_mode & 0o777,
                "containment_nlink": containment_info.st_nlink,
            }
            record_path = root / f"suite-{seed}.json"
            record_path.write_text(json.dumps(record))
            records.append(record_path)
        return temporary, records

    def test_suite_evidence_exact(self):
        temporary, records = self._suite_files()
        try:
            evidence = carrier.suite_evidence(records, "a" * 40, "b" * 40)
            self.assertEqual(evidence["test_count_each"], 888)
        finally:
            temporary.cleanup()

    def test_one_test_synthetic_rejected(self):
        temporary, records = self._suite_files("Ran 1 test in 0.01s\n\nOK\n")
        try:
            with self.assertRaisesRegex(carrier.VerificationError, "SUMMARY_MISMATCH"):
                carrier.suite_evidence(records, "a" * 40, "b" * 40)
        finally:
            temporary.cleanup()

    def test_failure_then_ok_rejected(self):
        log = "FAILED (failures=999)\nRan 888 tests in 1.0s\n\nOK\n"
        temporary, records = self._suite_files(log)
        try:
            with self.assertRaisesRegex(carrier.VerificationError, "CONTRADICTORY_OUTCOME"):
                carrier.suite_evidence(records, "a" * 40, "b" * 40)
        finally:
            temporary.cleanup()

    def test_duplicate_logs_rejected(self):
        temporary, records = self._suite_files(same_log=True)
        try:
            with self.assertRaisesRegex(carrier.VerificationError, "LOGS_NOT_DISTINCT"):
                carrier.suite_evidence(records, "a" * 40, "b" * 40)
        finally:
            temporary.cleanup()

    def test_appended_ok_rejected(self):
        log = "Ran 888 tests in 1.0s\n\nOK\nOK\n"
        temporary, records = self._suite_files(log)
        try:
            with self.assertRaisesRegex(carrier.VerificationError, "MULTIPLE_OK"):
                carrier.suite_evidence(records, "a" * 40, "b" * 40)
        finally:
            temporary.cleanup()

    def test_missing_count_rejected(self):
        temporary, records = self._suite_files("everything fine\nOK\n")
        try:
            with self.assertRaisesRegex(carrier.VerificationError, "SUMMARY_MISMATCH"):
                carrier.suite_evidence(records, "a" * 40, "b" * 40)
        finally:
            temporary.cleanup()

    def test_dirty_child_rejected(self):
        temporary, records = self._suite_files(dirty=True)
        try:
            with self.assertRaisesRegex(carrier.VerificationError, "WORKTREE_DIRTY"):
                carrier.suite_evidence(records, "a" * 40, "b" * 40)
        finally:
            temporary.cleanup()

    def test_wrong_command_rejected(self):
        temporary, records = self._suite_files()
        try:
            data = json.loads(records[0].read_text())
            data["argv"] = ["python", "-m", "unittest", "tests.test_one"]
            records[0].write_text(json.dumps(data))
            with self.assertRaisesRegex(carrier.VerificationError, "COMMAND_OR_SEED"):
                carrier.suite_evidence(records, "a" * 40, "b" * 40)
        finally:
            temporary.cleanup()

    def test_wrong_head_rejected(self):
        temporary, records = self._suite_files()
        try:
            data = json.loads(records[0].read_text())
            data["head"] = "c" * 40
            records[0].write_text(json.dumps(data))
            with self.assertRaisesRegex(carrier.VerificationError, "HEAD_TREE_MISMATCH"):
                carrier.suite_evidence(records, "a" * 40, "b" * 40)
        finally:
            temporary.cleanup()

    def test_swapped_hash_rejected(self):
        temporary, records = self._suite_files()
        try:
            data = json.loads(records[0].read_text())
            data["log_sha256"] = "0" * 64
            records[0].write_text(json.dumps(data))
            with self.assertRaisesRegex(carrier.VerificationError, "LOG_IDENTITY_MISMATCH"):
                carrier.suite_evidence(records, "a" * 40, "b" * 40)
        finally:
            temporary.cleanup()

    def test_skipped_rejected(self):
        log = "test_x ... skipped 'why'\nRan 888 tests in 1.0s\n\nOK\n"
        temporary, records = self._suite_files(log)
        try:
            with self.assertRaisesRegex(carrier.VerificationError, "CONTRADICTORY_OUTCOME"):
                carrier.suite_evidence(records, "a" * 40, "b" * 40)
        finally:
            temporary.cleanup()


if __name__ == "__main__":
    unittest.main()
