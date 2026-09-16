from __future__ import annotations

import hashlib
import importlib.util
import json
import pathlib
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
TARGET = ROOT / (
    "research/operations/cycles/20260915T185823Z-cycle130-artifacts/"
    "source_mapping_v17/count_provenance.py"
)
SOURCE = ROOT / (
    "research/operations/cycles/20260915T155556Z-cycle128-artifacts/"
    "source_mapping_v15/retained-mapping-run-1.txt"
)
SPEC = importlib.util.spec_from_file_location("cycle130_count_provenance", TARGET)
assert SPEC is not None and SPEC.loader is not None
counting = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(counting)


HEAD = "32f9acc6dcaff0cb848fc7e28f4b3b1bcc7cd4ac"
TREE = "45d87346493ef80c62ebe0fb33aafc67415e0748"
SOURCE_COMMIT = "921081973d39c380ccfdd92c2edb98348bd89d89"
SOURCE_TREE = "6cb7a9efed0f63046c3c2c54588d635ea498d204"
TESTS_TREE = "6900dbc40b2a45bd7322dde138179c5b6730821c"
COMMAND = "python3 -m unittest discover -s tests -q"
LOG = b"----------------------------------------------------------------------\nRan 126 tests in $ELAPSED\n\nOK\n\nexit_code=0\n"


def encoded(value: dict) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


def component(**updates) -> bytes:
    raw = SOURCE.read_bytes()
    value = {
        "schema": "project-om.retained-components-receipt.v17",
        "candidate_head": HEAD,
        "candidate_tree": TREE,
        "source_receipt_path": (
            "research/operations/cycles/20260915T155556Z-cycle128-artifacts/"
            "source_mapping_v15/retained-mapping-run-1.txt"
        ),
        "source_receipt_bytes": len(raw),
        "source_receipt_sha256": hashlib.sha256(raw).hexdigest(),
        "source_receipt_git_blob_sha1": counting.git_blob_sha1(raw),
    }
    value.update(updates)
    return encoded(value)


def gate(run: int, log: bytes = LOG, **updates) -> bytes:
    value = {
        "schema": "project-om.repository-gate-receipt.v17",
        "candidate_head": HEAD,
        "candidate_tree": TREE,
        "execution_source_commit": SOURCE_COMMIT,
        "execution_source_tree": SOURCE_TREE,
        "run_id": f"cycle129-repository-gate-{run}",
        "command": COMMAND,
        "command_sha256": hashlib.sha256(COMMAND.encode()).hexdigest(),
        "command_target_path": "tests",
        "command_target_git_tree_sha1": TESTS_TREE,
        "log_path": (
            "research/operations/cycles/20260915T165833Z-cycle129-artifacts/"
            f"source_mapping_v16/repository-gate-run-{run}.txt"
        ),
        "log_bytes": len(log),
        "log_sha256": hashlib.sha256(log).hexdigest(),
        "log_git_blob_sha1": counting.git_blob_sha1(log),
        "declared_tests": 126,
        "passed_tests": 126,
        "exit_code": 0,
    }
    value.update(updates)
    return encoded(value)


def pairs() -> list[tuple[bytes, bytes]]:
    return [(gate(1), LOG), (gate(2), LOG)]


_DEFAULT = object()


def derive(component_raw=None, source_raw=None, gate_pairs=_DEFAULT):
    return counting.derive_accounting(
        component() if component_raw is None else component_raw,
        SOURCE.read_bytes() if source_raw is None else source_raw,
        pairs() if gate_pairs is _DEFAULT else gate_pairs,
    )


class CountProvenanceV17Tests(unittest.TestCase):
    def test_positive_derives_exact_preserved_accounting(self):
        result = derive()
        self.assertEqual(126, result["repository_gate_cases"])
        self.assertEqual(2, result["repository_gate_repetitions"])
        self.assertEqual(3438, result["component_executions"])
        self.assertEqual(4124, result["observed_assertions"])
        self.assertEqual(HEAD, result["candidate_head"])
        self.assertEqual(TREE, result["candidate_tree"])

    def test_two_run_permutation_is_invariant(self):
        self.assertEqual(derive(), derive(gate_pairs=list(reversed(pairs()))))

    def test_reproduces_cycle128_stale_count_gap(self):
        stale = json.loads(SOURCE.read_text().splitlines()[0])
        self.assertEqual(71, stale["components"]["current_repository_gate_cases"])
        self.assertEqual(3328, stale["successful_executions"])
        self.assertEqual(4014, stale["all_observed_assertions"])
        result = derive()
        self.assertEqual(110, result["component_executions"] - stale["successful_executions"])
        self.assertEqual(110, result["observed_assertions"] - stale["all_observed_assertions"])

    def test_source_receipt_mutation_and_forged_authority_fail(self):
        mutated = SOURCE.read_bytes().replace(
            b'"current_repository_gate_cases":71', b'"current_repository_gate_cases":72'
        )
        with self.assertRaisesRegex(counting.CountProvenanceError,
                                    "^SOURCE_RECEIPT_IDENTITY_MISMATCH$"):
            derive(source_raw=mutated)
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

    def test_candidate_identity_is_repository_authority_not_caller_selected(self):
        for field, error in (
            ("candidate_head", "CANDIDATE_HEAD_AUTHORITY_MISMATCH"),
            ("candidate_tree", "CANDIDATE_TREE_AUTHORITY_MISMATCH"),
        ):
            with self.subTest(field=field):
                with self.assertRaisesRegex(counting.CountProvenanceError, f"^{error}$"):
                    derive(component_raw=component(**{field: "0" * 40}))
                changed = pairs()
                changed[0] = (gate(1, **{field: "0" * 40}), LOG)
                with self.assertRaisesRegex(counting.CountProvenanceError, f"^{error}$"):
                    derive(gate_pairs=changed)

    def test_execution_source_and_existing_command_target_are_exact(self):
        for update, error in (
            ({"execution_source_commit": "0" * 40},
             "EXECUTION_SOURCE_COMMIT_AUTHORITY_MISMATCH"),
            ({"execution_source_tree": "0" * 40},
             "EXECUTION_SOURCE_TREE_AUTHORITY_MISMATCH"),
            ({"command_target_path": "tests/test_count_provenance_v12.py"},
             "COMMAND_TARGET_PATH_MISMATCH"),
            ({"command_target_git_tree_sha1": "0" * 40},
             "COMMAND_TARGET_GIT_TREE_SHA1_AUTHORITY_MISMATCH"),
        ):
            with self.subTest(update=update):
                changed = pairs()
                changed[0] = (gate(1, **update), LOG)
                with self.assertRaisesRegex(counting.CountProvenanceError, f"^{error}$"):
                    derive(gate_pairs=changed)

    def test_command_hash_run_and_log_path_linkage_are_exact(self):
        for update, error in (
            ({"command": "python3 -m unittest -q"}, "COMMAND_MISMATCH"),
            ({"command_sha256": "0" * 64}, "COMMAND_IDENTITY_MISMATCH"),
            ({"run_id": "cycle129-repository-gate-3"}, "RUN_ID_MISMATCH"),
            ({"log_path": "forged.txt"}, "LOG_PATH_MISMATCH"),
        ):
            with self.subTest(update=update):
                changed = pairs()
                changed[0] = (gate(1, **update), LOG)
                with self.assertRaisesRegex(counting.CountProvenanceError, f"^{error}$"):
                    derive(gate_pairs=changed)

    def test_log_byte_identities_are_exact(self):
        for update in (
            {"log_bytes": len(LOG) + 1},
            {"log_sha256": "0" * 64},
            {"log_git_blob_sha1": "0" * 40},
        ):
            with self.subTest(update=update):
                changed = pairs()
                changed[0] = (gate(1, **update), LOG)
                with self.assertRaisesRegex(counting.CountProvenanceError,
                                            "^LOG_IDENTITY_MISMATCH$"):
                    derive(gate_pairs=changed)
        changed_log = LOG.replace(b"126", b"127")
        with self.assertRaisesRegex(counting.CountProvenanceError,
                                    "^LOG_IDENTITY_MISMATCH$"):
            derive(gate_pairs=[(gate(1), changed_log), (gate(2), LOG)])

    def test_stale_declared_and_nonzero_receipt_cannot_override_log(self):
        for update in (
            {"declared_tests": 71, "passed_tests": 71},
            {"exit_code": 1},
        ):
            with self.subTest(update=update):
                changed = pairs()
                changed[0] = (gate(1, **update), LOG)
                with self.assertRaisesRegex(counting.CountProvenanceError,
                                            "^GATE_RECEIPT_COUNT_MISMATCH$"):
                    derive(gate_pairs=changed)

    def test_conflicting_counts_and_duplicate_runs_fail(self):
        other = LOG.replace(b"126", b"127")
        with self.assertRaisesRegex(counting.CountProvenanceError, "^GATE_COUNT_CONFLICT$"):
            derive(gate_pairs=[(gate(1), LOG),
                               (gate(2, other, declared_tests=127, passed_tests=127), other)])
        with self.assertRaisesRegex(counting.CountProvenanceError,
                                    "^GATE_RUN_ID_DUPLICATE$"):
            derive(gate_pairs=[(gate(1), LOG), (gate(1), LOG)])

    def test_parser_accepts_only_anchored_canonical_positive_transcript(self):
        self.assertEqual(126, counting.parse_repository_gate_count(LOG))
        malformed = (
            LOG.replace(b"\nOK\n", b"\nNOT OK\n"),
            LOG.replace(b"\nOK\n", b"\nOK\nFAILED (failures=1)\n"),
            LOG.replace(b"\nOK\n", b"\nOK\nOK\n"),
            LOG.replace(b"exit_code=0", b"exit_code=1"),
            LOG.replace(b"\n", b"\r\n"),
            b"prefix\n" + LOG,
            LOG + b"suffix\n",
            LOG + LOG,
            LOG + b"Ran 126 tests in $ELAPSED\n",
            b"Ran 126 tests in $ELAPSED\n",
        )
        for raw in malformed:
            with self.subTest(raw=raw[:60]):
                with self.assertRaisesRegex(counting.CountProvenanceError,
                                            "^GATE_LOG_FORMAT_MISMATCH$"):
                    counting.parse_repository_gate_count(raw)

    def test_parser_exact_bytes_and_bounds(self):
        class BytesSubclass(bytes):
            pass
        for raw in (bytearray(LOG), memoryview(LOG), BytesSubclass(LOG), "log", None):
            with self.subTest(value=type(raw).__name__):
                with self.assertRaisesRegex(counting.CountProvenanceError,
                                            "^LOG_BYTES_REQUIRED$"):
                    counting.parse_repository_gate_count(raw)
        for raw in (b"", b"x" * (counting.MAX_DOCUMENT_BYTES + 1)):
            with self.assertRaises(counting.CountProvenanceError):
                counting.parse_repository_gate_count(raw)

    def test_outer_gate_pair_collection_type_and_cardinality_are_exact(self):
        class ListSubclass(list):
            pass
        for value in (tuple(pairs()), ListSubclass(pairs()), [], pairs()[:1], pairs() + [pairs()[0]], None):
            with self.subTest(value=type(value).__name__):
                with self.assertRaisesRegex(counting.CountProvenanceError,
                                            "^GATE_PAIR_SET_MISMATCH$"):
                    derive(gate_pairs=value)

    def test_every_pair_type_is_checked_before_destructuring(self):
        class TupleSubclass(tuple):
            pass
        for malformed in (0, None, [gate(1), LOG], TupleSubclass((gate(1), LOG))):
            with self.subTest(value=type(malformed).__name__):
                with self.assertRaisesRegex(counting.CountProvenanceError,
                                            "^GATE_PAIR_TUPLE_REQUIRED$"):
                    derive(gate_pairs=[malformed, pairs()[1]])

    def test_every_pair_cardinality_is_checked_before_destructuring(self):
        for malformed in (tuple(), (gate(1),), (gate(1), LOG, b"extra")):
            with self.subTest(size=len(malformed)):
                with self.assertRaisesRegex(counting.CountProvenanceError,
                                            "^GATE_PAIR_CARDINALITY_MISMATCH$"):
                    derive(gate_pairs=[malformed, pairs()[1]])

    def test_every_pair_element_requires_exact_bytes_before_parsing(self):
        class BytesSubclass(bytes):
            pass
        for bad in (bytearray(gate(1)), memoryview(gate(1)), BytesSubclass(gate(1)), "receipt"):
            with self.subTest(receipt=type(bad).__name__):
                with self.assertRaisesRegex(counting.CountProvenanceError,
                                            "^GATE_RECEIPT_BYTES_REQUIRED$"):
                    derive(gate_pairs=[(bad, LOG), pairs()[1]])
        for bad in (bytearray(LOG), memoryview(LOG), BytesSubclass(LOG), "log"):
            with self.subTest(log=type(bad).__name__):
                with self.assertRaisesRegex(counting.CountProvenanceError,
                                            "^LOG_BYTES_REQUIRED$"):
                    derive(gate_pairs=[(gate(1), bad), pairs()[1]])

    def test_missing_extra_duplicate_and_malformed_documents_are_typed(self):
        value = json.loads(gate(1))
        missing = dict(value)
        missing.pop("passed_tests")
        extra = dict(value, authenticated=True)
        duplicate = gate(1).replace(
            b'"declared_tests":126', b'"declared_tests":126,"declared_tests":126'
        )
        huge_integer = gate(1).replace(
            b'"declared_tests":126', b'"declared_tests":' + b"9" * 5000
        )
        for raw in (encoded(missing), encoded(extra), duplicate, huge_integer,
                    b"{", b"\xff", b"[]", b""):
            with self.subTest(raw=raw[:40]):
                with self.assertRaises(counting.CountProvenanceError):
                    derive(gate_pairs=[(raw, LOG), pairs()[1]])

    def test_numeric_types_signs_and_bounds_remain_exact(self):
        for value in (True, 126.0, "126", None, -1, counting.MAX_COUNT + 1, 1 << 4096):
            with self.subTest(value=repr(value)[:50]):
                changed = pairs()
                changed[0] = (gate(1, declared_tests=value), LOG)
                with self.assertRaises(counting.CountProvenanceError):
                    derive(gate_pairs=changed)

    def test_exact_paths_preserve_raw_pre_normalization_unicode_safety(self):
        for path in (
            "research/operations/cycles/20260915T155556Z-cycle128-artifacts/"
            "source_mapping_v15/retained-mapping-run-1.txt\u200b",
            "research/operations/cycles/20260915T155556Z-cycle128-artifacts/"
            "source_mapping_v15/retained-mapping-run-1.tx\u0074\u0301",
        ):
            with self.subTest(path=repr(path)):
                with self.assertRaisesRegex(counting.CountProvenanceError,
                                            "^SOURCE_RECEIPT_PATH_MISMATCH$"):
                    derive(component_raw=component(source_receipt_path=path))


if __name__ == "__main__":
    unittest.main()
