from __future__ import annotations

import hashlib
import importlib.util
import json
import pathlib
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
HERE = ROOT / (
    "research/operations/cycles/20260915T200940Z-cycle131-artifacts/"
    "source_mapping_v18"
)
SOURCE_PATH = ROOT / (
    "research/operations/cycles/20260915T155556Z-cycle128-artifacts/"
    "source_mapping_v15/retained-mapping-run-1.txt"
)
SPEC = importlib.util.spec_from_file_location("count_provenance_v18", HERE / "count_provenance.py")
assert SPEC is not None and SPEC.loader is not None
counting = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(counting)

COMPONENT = (HERE / "retained-components-receipt.json").read_bytes()
SOURCE = SOURCE_PATH.read_bytes()
INVENTORY = (HERE / "test-inventory.json").read_bytes()
RECEIPTS = [(HERE / f"repository-gate-receipt-{run}.json").read_bytes() for run in (1, 2)]
LOGS = [(HERE / f"repository-gate-run-{run}.txt").read_bytes() for run in (1, 2)]


class ListSubclass(list):
    pass


class TupleSubclass(tuple):
    pass


class BytesSubclass(bytes):
    pass


class Trap:
    calls = 0

    def _hit(self):
        type(self).calls += 1
        raise RuntimeError("hostile protocol invoked")

    __len__ = __iter__ = __getitem__ = __eq__ = __hash__ = __str__ = _hit


_DEFAULT = object()


def compact(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def pairs() -> list[tuple[bytes, bytes]]:
    return [(RECEIPTS[0], LOGS[0]), (RECEIPTS[1], LOGS[1])]


def mutate(raw: bytes, **updates: object) -> bytes:
    value = json.loads(raw)
    value.update(updates)
    return compact(value)


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


class CountProvenanceV18Tests(unittest.TestCase):
    expected = {
        "candidate_head": "32f9acc6dcaff0cb848fc7e28f4b3b1bcc7cd4ac",
        "candidate_tree": "45d87346493ef80c62ebe0fb33aafc67415e0748",
        "component_executions": 3472,
        "observed_assertions": 4158,
        "repository_gate_cases": 143,
        "repository_gate_repetitions": 2,
    }

    def derive(self, component=COMPONENT, source=SOURCE, inventory=INVENTORY, gate_pairs=_DEFAULT):
        return counting.derive_accounting(
            component, source, inventory, pairs() if gate_pairs is _DEFAULT else gate_pairs
        )

    def invoke_without_hash(self, action):
        events: list[str] = []
        old1, old256 = counting.hashlib.sha1, counting.hashlib.sha256

        def sha1(*args, **kwargs):
            events.append("sha1")
            return old1(*args, **kwargs)

        def sha256(*args, **kwargs):
            events.append("sha256")
            return old256(*args, **kwargs)

        counting.hashlib.sha1, counting.hashlib.sha256 = sha1, sha256
        Trap.calls = 0
        try:
            with self.assertRaises(counting.CountProvenanceError) as raised:
                action()
        finally:
            counting.hashlib.sha1, counting.hashlib.sha256 = old1, old256
        self.assertEqual(events, [])
        self.assertEqual(Trap.calls, 0)
        return str(raised.exception)

    def test_positive_inventory_and_corrected_accounting(self):
        self.assertEqual(self.derive(), self.expected)
        self.assertEqual(self.derive(gate_pairs=list(reversed(pairs()))), self.expected)
        self.assertEqual(counting._inventory_count(INVENTORY), 143)
        self.assertEqual(counting.parse_repository_gate_count(LOGS[0]), 143)

    def test_top_level_raw_types_are_rejected_before_len_hash_or_protocols(self):
        cases = []
        for label, good in (("component", COMPONENT), ("source", SOURCE), ("inventory", INVENTORY)):
            cases.extend((label, value) for value in (
                None, 7, "x" * len(good), [0] * len(good), bytearray(good),
                memoryview(good), BytesSubclass(good), Trap(),
            ))
        for label, bad in cases:
            with self.subTest(label=label, kind=type(bad).__name__):
                kwargs = {label: bad}
                code = self.invoke_without_hash(lambda kwargs=kwargs: self.derive(**kwargs))
                prefix = {"component": "COMPONENT_RECEIPT", "source": "SOURCE_RECEIPT", "inventory": "INVENTORY"}[label]
                self.assertEqual(code, f"{prefix}_BYTES_REQUIRED")

    def test_pair_outer_types_are_rejected_before_len_hash_or_protocols(self):
        for bad in (None, 7, tuple(pairs()), ListSubclass(pairs()), Trap()):
            with self.subTest(kind=type(bad).__name__):
                self.assertEqual(
                    self.invoke_without_hash(lambda bad=bad: self.derive(gate_pairs=bad)),
                    "GATE_PAIR_SET_MISMATCH",
                )

    def test_pair_element_types_and_cardinality_are_preflighted(self):
        for bad, code in (
            (None, "GATE_PAIR_TUPLE_REQUIRED"),
            (7, "GATE_PAIR_TUPLE_REQUIRED"),
            ([RECEIPTS[0], LOGS[0]], "GATE_PAIR_TUPLE_REQUIRED"),
            (TupleSubclass((RECEIPTS[0], LOGS[0])), "GATE_PAIR_TUPLE_REQUIRED"),
            ((), "GATE_PAIR_CARDINALITY_MISMATCH"),
            ((RECEIPTS[0],), "GATE_PAIR_CARDINALITY_MISMATCH"),
            ((RECEIPTS[0], LOGS[0], b"x"), "GATE_PAIR_CARDINALITY_MISMATCH"),
        ):
            with self.subTest(kind=type(bad).__name__, size=getattr(bad, "__len__", None)):
                changed = [bad, pairs()[1]]
                self.assertEqual(
                    self.invoke_without_hash(lambda changed=changed: self.derive(gate_pairs=changed)), code
                )

    def test_pair_raw_values_require_exact_bytes_before_hashing(self):
        for index, label, good in ((0, "GATE_RECEIPT", RECEIPTS[0]), (1, "LOG", LOGS[0])):
            for bad in (None, "x" * len(good), [0] * len(good), bytearray(good),
                        memoryview(good), BytesSubclass(good), Trap()):
                with self.subTest(index=index, kind=type(bad).__name__):
                    changed = pairs()
                    item = list(changed[0])
                    item[index] = bad
                    changed[0] = tuple(item)
                    self.assertEqual(
                        self.invoke_without_hash(lambda changed=changed: self.derive(gate_pairs=changed)),
                        f"{label}_BYTES_REQUIRED",
                    )

    def test_all_raw_cardinality_bounds_precede_hashing(self):
        huge = b"x" * (counting.MAX_DOCUMENT_BYTES + 1)
        cases = (
            (lambda: self.derive(component=b""), "COMPONENT_RECEIPT_BYTES_OUT_OF_RANGE"),
            (lambda: self.derive(source=huge), "SOURCE_RECEIPT_BYTES_OUT_OF_RANGE"),
            (lambda: self.derive(inventory=b""), "INVENTORY_BYTES_OUT_OF_RANGE"),
            (lambda: self.derive(gate_pairs=[(huge, LOGS[0]), pairs()[1]]), "GATE_RECEIPT_BYTES_OUT_OF_RANGE"),
            (lambda: self.derive(gate_pairs=[(RECEIPTS[0], b""), pairs()[1]]), "LOG_BYTES_OUT_OF_RANGE"),
        )
        for action, expected in cases:
            with self.subTest(expected=expected):
                self.assertEqual(self.invoke_without_hash(action), expected)

    def test_inventory_is_canonical_and_bound_to_repository_tree(self):
        value = json.loads(INVENTORY)
        self.assertEqual(value["execution_source_commit"], "921081973d39c380ccfdd92c2edb98348bd89d89")
        self.assertEqual(value["execution_source_tree"], "6cb7a9efed0f63046c3c2c54588d635ea498d204")
        self.assertEqual(value["command_target_git_tree_sha1"], "6900dbc40b2a45bd7322dde138179c5b6730821c")
        self.assertEqual(len(value["files"]), 14)
        self.assertEqual(sum(len(item["test_definitions"]) for item in value["files"]), 143)

    def test_inventory_file_mutation_cannot_preserve_tree_authority(self):
        value = json.loads(INVENTORY)
        value["files"][0]["git_blob_sha1"] = "0" * 40
        with self.assertRaisesRegex(counting.CountProvenanceError, "^INVENTORY_TREE_IDENTITY_MISMATCH$"):
            self.derive(inventory=compact(value))

    def test_inventory_duplicate_definition_is_rejected(self):
        value = json.loads(INVENTORY)
        duplicate = value["files"][0]["test_definitions"][0]
        value["files"][1]["test_definitions"].append(duplicate)
        value["files"][1]["test_definitions"].sort()
        with self.assertRaisesRegex(counting.CountProvenanceError, "^INVENTORY_TEST_DUPLICATE$"):
            self.derive(inventory=compact(value))

    def test_inventory_non_test_definition_is_rejected(self):
        value = json.loads(INVENTORY)
        value["files"][0]["test_definitions"][0] = "AcceptanceAccountingV10Tests.helper"
        with self.assertRaisesRegex(counting.CountProvenanceError, "^INVENTORY_TEST_ORDER_MISMATCH$"):
            self.derive(inventory=compact(value))

    def test_inventory_order_and_framing_mutations_are_rejected(self):
        value = json.loads(INVENTORY)
        value["files"][0], value["files"][1] = value["files"][1], value["files"][0]
        with self.assertRaisesRegex(counting.CountProvenanceError, "^INVENTORY_FILE_ORDER_MISMATCH$"):
            self.derive(inventory=compact(value))
        for framed in (INVENTORY + b"\n", json.dumps(json.loads(INVENTORY), indent=2).encode() + b"\n"):
            with self.subTest(bytes=len(framed)):
                with self.assertRaisesRegex(counting.CountProvenanceError, "^INVENTORY_CANONICAL_FRAMING_MISMATCH$"):
                    self.derive(inventory=framed)

    def test_inventory_missing_extra_duplicate_and_wrong_container_are_typed(self):
        value = json.loads(INVENTORY)
        missing = dict(value)
        missing.pop("command")
        extra = dict(value, test_count=143)
        wrong = dict(value, files={})
        duplicate = INVENTORY.replace(
            b'{"command":', b'{"schema":"project-om.repository-test-inventory.v18","command":', 1
        )
        for raw in (compact(missing), compact(extra), compact(wrong), duplicate, b"[]\n", b"{\n"):
            with self.subTest(raw=raw[:50]):
                with self.assertRaises(counting.CountProvenanceError):
                    self.derive(inventory=raw)

    def test_inventory_count_cannot_be_replaced_by_declared_scalar(self):
        changed = pairs()
        changed[0] = (mutate(RECEIPTS[0], declared_tests=142, passed_tests=142), LOGS[0])
        with self.assertRaisesRegex(counting.CountProvenanceError, "^GATE_RECEIPT_COUNT_MISMATCH$"):
            self.derive(gate_pairs=changed)
        changed_log = LOGS[0].replace(b"143", b"142")
        changed_receipt = mutate(
            RECEIPTS[0], declared_tests=142, passed_tests=142,
            log_bytes=len(changed_log), log_sha256=hashlib.sha256(changed_log).hexdigest(),
            log_git_blob_sha1=git_blob(changed_log),
        )
        with self.assertRaisesRegex(counting.CountProvenanceError, "^GATE_RECEIPT_COUNT_MISMATCH$"):
            self.derive(gate_pairs=[(changed_receipt, changed_log), pairs()[1]])

    def test_inventory_link_fields_are_exact(self):
        for field, value in (
            ("inventory_path", "test-inventory.json"),
            ("inventory_bytes", 1),
            ("inventory_sha256", "0" * 64),
            ("inventory_git_blob_sha1", "0" * 40),
        ):
            changed = pairs()
            changed[0] = (mutate(RECEIPTS[0], **{field: value}), LOGS[0])
            with self.subTest(field=field):
                with self.assertRaises(counting.CountProvenanceError):
                    self.derive(gate_pairs=changed)

    def test_gate_identity_run_uniqueness_and_count_agreement(self):
        changed = pairs()
        changed[1] = (mutate(RECEIPTS[1], run_id="cycle131-repository-gate-1",
                             log_path=json.loads(RECEIPTS[0])["log_path"]), LOGS[1])
        with self.assertRaisesRegex(counting.CountProvenanceError, "^GATE_RUN_ID_DUPLICATE$"):
            self.derive(gate_pairs=changed)
        for field in ("candidate_head", "candidate_tree", "execution_source_commit",
                      "execution_source_tree", "command_target_git_tree_sha1"):
            changed = pairs()
            changed[0] = (mutate(RECEIPTS[0], **{field: "0" * 40}), LOGS[0])
            with self.subTest(field=field):
                with self.assertRaises(counting.CountProvenanceError):
                    self.derive(gate_pairs=changed)

    def test_log_grammar_remains_exact(self):
        bad = (
            LOGS[0].replace(b"\nOK\n", b"\nNOT OK\n"),
            LOGS[0] + b"\n",
            LOGS[0].replace(b"\n", b"\r\n"),
            LOGS[0].replace(b"$ELAPSED", b"0.1s"),
            LOGS[0] + LOGS[0],
        )
        for raw in bad:
            with self.subTest(raw=raw[:60]):
                with self.assertRaisesRegex(counting.CountProvenanceError, "^GATE_LOG_FORMAT_MISMATCH$"):
                    counting.parse_repository_gate_count(raw)

    def test_source_receipt_paths_and_component_types_remain_exact(self):
        for path in (
            json.loads(COMPONENT)["source_receipt_path"] + "\u200b",
            json.loads(COMPONENT)["source_receipt_path"] + "\u0301",
        ):
            with self.subTest(path=repr(path)):
                with self.assertRaisesRegex(counting.CountProvenanceError, "^SOURCE_RECEIPT_PATH_MISMATCH$"):
                    self.derive(component=mutate(COMPONENT, source_receipt_path=path))
        for value in (True, 1016.0, "1016", None, -1, counting.MAX_DOCUMENT_BYTES + 1):
            with self.subTest(value=value):
                with self.assertRaises(counting.CountProvenanceError):
                    self.derive(component=mutate(COMPONENT, source_receipt_bytes=value))


if __name__ == "__main__":
    unittest.main()
