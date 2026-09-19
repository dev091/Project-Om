from __future__ import annotations

import hashlib
import importlib.util
import json
import pathlib
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
TARGET = ROOT / "research/operations/cycles/20260915T165833Z-cycle129-artifacts/source_mapping_v16/count_provenance.py"
SOURCE = ROOT / "research/operations/cycles/20260915T155556Z-cycle128-artifacts/source_mapping_v15/retained-mapping-run-1.txt"
SPEC = importlib.util.spec_from_file_location("cycle129_count_provenance", TARGET)
assert SPEC is not None and SPEC.loader is not None
counting = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(counting)


HEAD = "1" * 40
TREE = "2" * 40
COMMAND = "python3 -m unittest discover -s tests -q"
LOG = b"----------------------------------------------------------------------\nRan 126 tests in $ELAPSED\n\nOK\n\nexit_code=0\n"


def encoded(value: dict) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


def component(**updates) -> bytes:
    raw = SOURCE.read_bytes()
    value = {
        "schema": "project-om.retained-components-receipt.v16",
        "candidate_head": HEAD,
        "candidate_tree": TREE,
        "source_receipt_path": "research/operations/cycles/20260915T155556Z-cycle128-artifacts/source_mapping_v15/retained-mapping-run-1.txt",
        "source_receipt_bytes": len(raw),
        "source_receipt_sha256": hashlib.sha256(raw).hexdigest(),
        "source_receipt_git_blob_sha1": counting.git_blob_sha1(raw),
    }
    value.update(updates)
    return encoded(value)


def gate(run: int, log: bytes = LOG, **updates) -> bytes:
    value = {
        "schema": "project-om.repository-gate-receipt.v16",
        "candidate_head": HEAD,
        "candidate_tree": TREE,
        "run_id": f"cycle129-repository-gate-{run}",
        "command": COMMAND,
        "command_sha256": hashlib.sha256(COMMAND.encode()).hexdigest(),
        "log_path": f"research/operations/cycles/20260915T165833Z-cycle129-artifacts/source_mapping_v16/repository-gate-run-{run}.txt",
        "log_bytes": len(log),
        "log_sha256": hashlib.sha256(log).hexdigest(),
        "log_git_blob_sha1": counting.git_blob_sha1(log),
        "declared_tests": 126,
        "passed_tests": 126,
        "exit_code": 0,
    }
    value.update(updates)
    return encoded(value)


def derive(component_raw=None, source_raw=None, pairs=None):
    return counting.derive_accounting(
        component_raw or component(),
        source_raw or SOURCE.read_bytes(),
        [(gate(1), LOG), (gate(2), LOG)] if pairs is None else pairs,
    )


class CountProvenanceV16Tests(unittest.TestCase):
    def test_positive_derives_corrected_totals_from_executed_logs(self):
        result = derive()
        self.assertEqual(126, result["repository_gate_cases"])
        self.assertEqual(3438, result["component_executions"])
        self.assertEqual(4124, result["observed_assertions"])

    def test_reproduces_cycle128_stale_count_gap(self):
        stale = json.loads(SOURCE.read_text().splitlines()[0])
        self.assertEqual(71, stale["components"]["current_repository_gate_cases"])
        self.assertEqual(3328, stale["successful_executions"])
        self.assertEqual(4014, stale["all_observed_assertions"])
        result = derive()
        self.assertEqual(110, result["component_executions"] - stale["successful_executions"])
        self.assertEqual(110, result["observed_assertions"] - stale["all_observed_assertions"])

    def test_source_receipt_mutation_is_not_authoritative(self):
        mutated = SOURCE.read_bytes().replace(b'"current_repository_gate_cases":71',
                                              b'"current_repository_gate_cases":72')
        with self.assertRaisesRegex(counting.CountProvenanceError,
                                    "^SOURCE_RECEIPT_IDENTITY_MISMATCH$"):
            derive(source_raw=mutated)

    def test_forged_source_identity_fields_fail_against_repository_authority(self):
        raw = SOURCE.read_bytes()
        for name, value in (
            ("source_receipt_bytes", len(raw) + 1),
            ("source_receipt_sha256", "0" * 64),
            ("source_receipt_git_blob_sha1", "0" * 40),
        ):
            with self.subTest(name=name):
                with self.assertRaisesRegex(counting.CountProvenanceError,
                                            "^SOURCE_RECEIPT_AUTHORITY_MISMATCH$"):
                    derive(component_raw=component(**{name: value}))

    def test_stale_declared_gate_count_conflicts_with_log(self):
        with self.assertRaisesRegex(counting.CountProvenanceError,
                                    "^GATE_RECEIPT_COUNT_MISMATCH$"):
            derive(pairs=[(gate(1, declared_tests=71, passed_tests=71), LOG),
                          (gate(2), LOG)])

    def test_mutated_log_fails_identity(self):
        changed = LOG.replace(b"126", b"127")
        with self.assertRaisesRegex(counting.CountProvenanceError,
                                    "^LOG_IDENTITY_MISMATCH$"):
            derive(pairs=[(gate(1), changed), (gate(2), LOG)])

    def test_conflicting_exact_run_counts_fail(self):
        other = LOG.replace(b"126", b"127")
        with self.assertRaisesRegex(counting.CountProvenanceError,
                                    "^GATE_COUNT_CONFLICT$"):
            derive(pairs=[(gate(1), LOG), (gate(2, other, declared_tests=127,
                                                     passed_tests=127), other)])

    def test_duplicate_run_identity_fails(self):
        with self.assertRaisesRegex(counting.CountProvenanceError,
                                    "^GATE_RUN_ID_DUPLICATE$"):
            derive(pairs=[(gate(1), LOG), (gate(1), LOG)])

    def test_candidate_head_or_tree_mismatch_fails(self):
        for update in ({"candidate_head": "3" * 40}, {"candidate_tree": "4" * 40}):
            with self.subTest(update=update):
                with self.assertRaisesRegex(counting.CountProvenanceError,
                                            "^CANDIDATE_LINKAGE_MISMATCH$"):
                    derive(pairs=[(gate(1, **update), LOG), (gate(2), LOG)])

    def test_command_and_run_linkage_fail_closed(self):
        for update, error in (
            ({"command": "python3 -m unittest -q"}, "COMMAND_MISMATCH"),
            ({"command_sha256": "0" * 64}, "COMMAND_IDENTITY_MISMATCH"),
            ({"run_id": "cycle129-repository-gate-3"}, "RUN_ID_MISMATCH"),
            ({"log_path": "forged.txt"}, "LOG_PATH_MISMATCH"),
        ):
            with self.subTest(update=update):
                with self.assertRaisesRegex(counting.CountProvenanceError,
                                            f"^{error}$"):
                    derive(pairs=[(gate(1, **update), LOG), (gate(2), LOG)])

    def test_missing_extra_and_duplicate_keys_fail_closed(self):
        base = json.loads(gate(1))
        missing = dict(base)
        missing.pop("passed_tests")
        extra = dict(base, authenticated=True)
        duplicate = gate(1).replace(b'"declared_tests":126',
                                    b'"declared_tests":126,"declared_tests":126')
        for raw in (encoded(missing), encoded(extra), duplicate):
            with self.subTest(raw=raw[:40]):
                with self.assertRaises(counting.CountProvenanceError):
                    derive(pairs=[(raw, LOG), (gate(2), LOG)])

    def test_non_exact_count_types_fail_before_arithmetic(self):
        for value in (True, 126.0, "126", None):
            with self.subTest(value=repr(value)):
                with self.assertRaises(counting.CountProvenanceError):
                    derive(pairs=[(gate(1, declared_tests=value), LOG), (gate(2), LOG)])

    def test_negative_and_huge_counts_fail_before_arithmetic(self):
        for value in (-1, counting.MAX_COUNT + 1, 1 << 4096):
            with self.subTest(bits=value.bit_length()):
                with self.assertRaisesRegex(counting.CountProvenanceError,
                                            "^DECLARED_TESTS_OUT_OF_RANGE$"):
                    derive(pairs=[(gate(1, declared_tests=value), LOG), (gate(2), LOG)])

    def test_partial_and_failed_logs_are_not_counts(self):
        for raw in (
            b"Ran 126 tests in $ELAPSED\n",
            LOG.replace(b"OK\n", b"FAILED (failures=1)\n"),
            LOG.replace(b"exit_code=0", b"exit_code=1"),
            LOG + b"Ran 126 tests in $ELAPSED\n",
        ):
            with self.subTest(raw=raw):
                with self.assertRaises(counting.CountProvenanceError):
                    counting.parse_repository_gate_count(raw)

    def test_exact_bytes_boundaries_reject_subclasses_and_containers(self):
        class BytesSubclass(bytes):
            pass
        for raw in (bytearray(LOG), memoryview(LOG), BytesSubclass(LOG), "log"):
            with self.subTest(value=type(raw).__name__):
                with self.assertRaisesRegex(counting.CountProvenanceError,
                                            "^LOG_BYTES_REQUIRED$"):
                    counting.parse_repository_gate_count(raw)

    def test_gate_pair_container_and_cardinality_are_closed(self):
        for pairs in (tuple(), [], [(gate(1), LOG)], [(gate(1), LOG)] * 3):
            with self.subTest(size=len(pairs)):
                with self.assertRaisesRegex(counting.CountProvenanceError,
                                            "^GATE_PAIR_SET_MISMATCH$"):
                    derive(pairs=pairs)

    def test_source_path_is_exact_and_not_caller_selected(self):
        with self.assertRaisesRegex(counting.CountProvenanceError,
                                    "^SOURCE_RECEIPT_PATH_MISMATCH$"):
            derive(component_raw=component(source_receipt_path="other.txt"))


if __name__ == "__main__":
    unittest.main()
