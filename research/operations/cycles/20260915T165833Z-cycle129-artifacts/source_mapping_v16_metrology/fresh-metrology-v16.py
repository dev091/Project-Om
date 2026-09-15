from __future__ import annotations

import hashlib
import importlib.util
import json
import pathlib
import sys
import unittest


ROOT = pathlib.Path(sys.argv[1]).resolve()
sys.argv[:] = [sys.argv[0]]
ART = ROOT / "research/operations/cycles/20260915T165833Z-cycle129-artifacts/source_mapping_v16"
SOURCE = ROOT / "research/operations/cycles/20260915T155556Z-cycle128-artifacts/source_mapping_v15/retained-mapping-run-1.txt"
SPEC = importlib.util.spec_from_file_location("metrology_counting", ART / "count_provenance.py")
assert SPEC is not None and SPEC.loader is not None
counting = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(counting)


def compact(value: dict) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


def actual_component() -> bytes:
    return (ART / "retained-components-receipt.json").read_bytes()


def actual_pairs() -> list[tuple[bytes, bytes]]:
    return [
        (
            (ART / f"repository-gate-receipt-{run}.json").read_bytes(),
            (ART / f"repository-gate-run-{run}.txt").read_bytes(),
        )
        for run in (1, 2)
    ]


def derive(pairs=None, component=None, source=None):
    return counting.derive_accounting(
        actual_component() if component is None else component,
        SOURCE.read_bytes() if source is None else source,
        actual_pairs() if pairs is None else pairs,
    )


def self_consistent_gate(run: int, log: bytes, count: int = 126, **updates) -> bytes:
    value = json.loads((ART / f"repository-gate-receipt-{run}.json").read_bytes())
    value.update(
        log_bytes=len(log),
        log_sha256=hashlib.sha256(log).hexdigest(),
        log_git_blob_sha1=counting.git_blob_sha1(log),
        declared_tests=count,
        passed_tests=count,
    )
    value.update(updates)
    return compact(value)


class FreshMetrologyV16(unittest.TestCase):
    def test_exact_evidence_and_pair_permutation_are_invariant(self):
        expected = {
            "repository_gate_cases": 126,
            "repository_gate_repetitions": 2,
            "component_executions": 3438,
            "observed_assertions": 4124,
            "candidate_head": "32f9acc6dcaff0cb848fc7e28f4b3b1bcc7cd4ac",
            "candidate_tree": "45d87346493ef80c62ebe0fb33aafc67415e0748",
        }
        self.assertEqual(expected, derive())
        self.assertEqual(expected, derive(pairs=list(reversed(actual_pairs()))))

    def test_receipt_key_permutation_is_semantically_invariant(self):
        pairs = actual_pairs()
        value = json.loads(pairs[0][0])
        reordered = (json.dumps(value, sort_keys=False, separators=(",", ":")) + "\n").encode()
        self.assertEqual(derive(), derive(pairs=[(reordered, pairs[0][1]), pairs[1]]))

    def test_crlf_and_duplicate_count_framing_are_typed_rejections(self):
        raw = actual_pairs()[0][1]
        for mutation in (raw.replace(b"\n", b"\r\n"), raw + b"Ran 126 tests in $ELAPSED\n"):
            with self.subTest(mutation=mutation[-40:]):
                with self.assertRaises(counting.CountProvenanceError):
                    counting.parse_repository_gate_count(mutation)

    def test_false_success_token_is_rejected(self):
        raw = actual_pairs()[0][1].replace(b"\nOK\n", b"\nNOT OK\n")
        receipt = self_consistent_gate(1, raw)
        with self.assertRaises(counting.CountProvenanceError):
            derive(pairs=[(receipt, raw), actual_pairs()[1]])

    def test_malformed_pair_scalar_is_typed(self):
        with self.assertRaises(counting.CountProvenanceError):
            derive(pairs=[0, actual_pairs()[1]])

    def test_malformed_pair_cardinality_is_typed(self):
        one = actual_pairs()[0]
        with self.assertRaises(counting.CountProvenanceError):
            derive(pairs=[(one[0], one[1], b"extra"), actual_pairs()[1]])

    def test_stale_receipt_cannot_authorize_mutated_log(self):
        pairs = actual_pairs()
        changed = pairs[0][1].replace(b"126", b"127")
        with self.assertRaisesRegex(counting.CountProvenanceError, "^LOG_IDENTITY_MISMATCH$"):
            derive(pairs=[(pairs[0][0], changed), pairs[1]])

    def test_self_consistent_count_contradiction_is_typed(self):
        pairs = actual_pairs()
        other = pairs[1][1].replace(b"126", b"127")
        receipt = self_consistent_gate(2, other, count=127)
        with self.assertRaisesRegex(counting.CountProvenanceError, "^GATE_COUNT_CONFLICT$"):
            derive(pairs=[pairs[0], (receipt, other)])

    def test_declared_count_and_candidate_bindings_are_typed(self):
        pairs = actual_pairs()
        stale = json.loads(pairs[0][0])
        stale["declared_tests"] = 71
        stale["passed_tests"] = 71
        with self.assertRaisesRegex(counting.CountProvenanceError, "^GATE_RECEIPT_COUNT_MISMATCH$"):
            derive(pairs=[(compact(stale), pairs[0][1]), pairs[1]])
        wrong = json.loads(pairs[0][0])
        wrong["candidate_tree"] = "0" * 40
        with self.assertRaisesRegex(counting.CountProvenanceError, "^CANDIDATE_LINKAGE_MISMATCH$"):
            derive(pairs=[(compact(wrong), pairs[0][1]), pairs[1]])


if __name__ == "__main__":
    unittest.main(verbosity=2)
