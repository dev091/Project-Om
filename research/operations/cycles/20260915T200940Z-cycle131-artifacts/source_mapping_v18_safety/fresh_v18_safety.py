from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import pathlib
import sys
import unicodedata


if len(sys.argv) != 3:
    raise SystemExit("usage: fresh_v18_safety.py REPOSITORY_ROOT RECEIPT")

ROOT = pathlib.Path(sys.argv[1]).resolve()
RECEIPT_PATH = pathlib.Path(sys.argv[2]).resolve()
HERE = ROOT / (
    "research/operations/cycles/20260915T200940Z-cycle131-artifacts/"
    "source_mapping_v18"
)
SOURCE_PATH = ROOT / (
    "research/operations/cycles/20260915T155556Z-cycle128-artifacts/"
    "source_mapping_v15/retained-mapping-run-1.txt"
)
SPEC = importlib.util.spec_from_file_location("cycle131_pr60_fresh_safety_target", HERE / "count_provenance.py")
assert SPEC is not None and SPEC.loader is not None
target = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(target)

COMPONENT = (HERE / "retained-components-receipt.json").read_bytes()
SOURCE = SOURCE_PATH.read_bytes()
INVENTORY = (HERE / "test-inventory.json").read_bytes()
RECEIPTS = [(HERE / f"repository-gate-receipt-{run}.json").read_bytes() for run in (1, 2)]
LOGS = [(HERE / f"repository-gate-run-{run}.txt").read_bytes() for run in (1, 2)]
PAIRS = [(RECEIPTS[0], LOGS[0]), (RECEIPTS[1], LOGS[1])]


class Probe:
    """Hostile protocol object: every observable protocol records then raises."""

    def __init__(self, name: str = "probe") -> None:
        self.name = name
        self.events: list[str] = []

    def _hit(self, event: str):
        self.events.append(event)
        raise RuntimeError(f"hostile {event} invoked")

    def __len__(self):
        return self._hit("len")

    def __iter__(self):
        return self._hit("iter")

    def __bytes__(self):
        return self._hit("bytes")

    def __eq__(self, other):
        return self._hit("eq")

    def __hash__(self):
        return self._hit("hash")

    def __fspath__(self):
        return self._hit("fspath")

    def __getitem__(self, key):
        return self._hit("getitem")

    def __str__(self):
        return self._hit("str")


class BytesSubclass(bytes):
    events: list[str] = []

    def __len__(self):
        type(self).events.append("len")
        raise RuntimeError("bytes subclass len")

    def __bytes__(self):
        type(self).events.append("bytes")
        raise RuntimeError("bytes subclass bytes")

    def __eq__(self, other):
        type(self).events.append("eq")
        raise RuntimeError("bytes subclass eq")

    def __hash__(self):
        type(self).events.append("hash")
        raise RuntimeError("bytes subclass hash")

    def __iter__(self):
        type(self).events.append("iter")
        raise RuntimeError("bytes subclass iter")


class StrSubclass(str):
    events: list[str] = []

    def __len__(self):
        type(self).events.append("len")
        raise RuntimeError("str subclass len")

    def __eq__(self, other):
        type(self).events.append("eq")
        raise RuntimeError("str subclass eq")

    def __hash__(self):
        type(self).events.append("hash")
        raise RuntimeError("str subclass hash")

    def __iter__(self):
        type(self).events.append("iter")
        raise RuntimeError("str subclass iter")

    def __fspath__(self):
        type(self).events.append("fspath")
        raise RuntimeError("str subclass fspath")


class ListSubclass(list):
    events: list[str] = []

    def __len__(self):
        type(self).events.append("len")
        raise RuntimeError("list subclass len")

    def __iter__(self):
        type(self).events.append("iter")
        raise RuntimeError("list subclass iter")

    def __getitem__(self, key):
        type(self).events.append("getitem")
        raise RuntimeError("list subclass getitem")


class TupleSubclass(tuple):
    events: list[str] = []

    def __len__(self):
        type(self).events.append("len")
        raise RuntimeError("tuple subclass len")

    def __iter__(self):
        type(self).events.append("iter")
        raise RuntimeError("tuple subclass iter")

    def __getitem__(self, key):
        type(self).events.append("getitem")
        raise RuntimeError("tuple subclass getitem")


class DictSubclass(dict):
    events: list[str] = []

    def __len__(self):
        type(self).events.append("len")
        raise RuntimeError("dict subclass len")

    def __iter__(self):
        type(self).events.append("iter")
        raise RuntimeError("dict subclass iter")


class SetSubclass(set):
    events: list[str] = []

    def __len__(self):
        type(self).events.append("len")
        raise RuntimeError("set subclass len")

    def __iter__(self):
        type(self).events.append("iter")
        raise RuntimeError("set subclass iter")


class BytearraySubclass(bytearray):
    events: list[str] = []

    def __len__(self):
        type(self).events.append("len")
        raise RuntimeError("bytearray subclass len")

    def __bytes__(self):
        type(self).events.append("bytes")
        raise RuntimeError("bytearray subclass bytes")

    def __iter__(self):
        type(self).events.append("iter")
        raise RuntimeError("bytearray subclass iter")


SUBCLASS_TYPES = (
    BytesSubclass, StrSubclass, ListSubclass, TupleSubclass,
    DictSubclass, SetSubclass, BytearraySubclass,
)


def reset_subclass_events() -> None:
    for kind in SUBCLASS_TYPES:
        kind.events = []


def subclass_events() -> list[str]:
    return [f"{kind.__name__}:{event}" for kind in SUBCLASS_TYPES for event in kind.events]


def compact(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def mutate(raw: bytes, **updates: object) -> bytes:
    value = json.loads(raw)
    value.update(updates)
    return compact(value)


def component(**updates: object) -> bytes:
    return mutate(COMPONENT, **updates)


def inventory(mutator) -> bytes:
    value = json.loads(INVENTORY)
    mutator(value)
    return compact(value)


def pairs() -> list[tuple[bytes, bytes]]:
    return [(RECEIPTS[0], LOGS[0]), (RECEIPTS[1], LOGS[1])]


rows: list[dict[str, object]] = []
fd_before = len(os.listdir("/proc/self/fd")) if pathlib.Path("/proc/self/fd").exists() else None


def invoke(action, probes: tuple[Probe, ...] = ()) -> dict[str, object]:
    hash_events: list[str] = []
    old1, old256 = target.hashlib.sha1, target.hashlib.sha256

    def sha1(*args, **kwargs):
        hash_events.append("sha1")
        return old1(*args, **kwargs)

    def sha256(*args, **kwargs):
        hash_events.append("sha256")
        return old256(*args, **kwargs)

    target.hashlib.sha1, target.hashlib.sha256 = sha1, sha256
    reset_subclass_events()
    for probe in probes:
        probe.events.clear()
    try:
        try:
            value = action()
            classification = "ACCEPT"
            detail: object = value
        except target.CountProvenanceError as exc:
            classification = "REJECT"
            detail = str(exc)
        except Exception as exc:
            classification = "UNTYPED_ERROR"
            detail = f"{type(exc).__name__}:{exc}"
    finally:
        target.hashlib.sha1, target.hashlib.sha256 = old1, old256
    return {
        "classification": classification,
        "detail": detail,
        "hash_events": list(hash_events),
        "protocol_events": [event for probe in probes for event in probe.events] + subclass_events(),
    }


def check(
    name: str,
    action,
    *,
    expected: str = "REJECT",
    error: str | None = None,
    expected_detail: object | None = None,
    zero_before_reject: bool = False,
    probes: tuple[Probe, ...] = (),
) -> None:
    first = invoke(action, probes)
    second = invoke(action, probes)
    stable = first == second
    matched = first["classification"] == expected and stable
    if error is not None:
        matched = matched and first["detail"] == error
    if expected_detail is not None:
        matched = matched and first["detail"] == expected_detail
    if zero_before_reject:
        matched = matched and first["hash_events"] == [] and first["protocol_events"] == []
    rows.append({
        "name": name,
        "expected": expected,
        "expected_error": error,
        "actual": first["classification"],
        "detail": first["detail"],
        "hash_events": first["hash_events"],
        "protocol_events": first["protocol_events"],
        "zero_before_reject": zero_before_reject,
        "stable": stable,
        "match": matched,
    })


expected_accounting = {
    "candidate_head": "32f9acc6dcaff0cb848fc7e28f4b3b1bcc7cd4ac",
    "candidate_tree": "45d87346493ef80c62ebe0fb33aafc67415e0748",
    "component_executions": 3472,
    "observed_assertions": 4158,
    "repository_gate_cases": 143,
    "repository_gate_repetitions": 2,
}
check(
    "positive-derive-accounting",
    lambda: target.derive_accounting(COMPONENT, SOURCE, INVENTORY, pairs()),
    expected="ACCEPT",
    expected_detail=expected_accounting,
)
check(
    "positive-validate-gate-receipt",
    lambda: target.validate_gate_receipt(RECEIPTS[0], LOGS[0], INVENTORY),
    expected="ACCEPT",
    expected_detail={
        "candidate_head": "32f9acc6dcaff0cb848fc7e28f4b3b1bcc7cd4ac",
        "candidate_tree": "45d87346493ef80c62ebe0fb33aafc67415e0748",
        "count": 143,
        "run_id": "cycle131-repository-gate-1",
    },
)
check("positive-parser", lambda: target.parse_repository_gate_count(LOGS[0]), expected="ACCEPT", expected_detail=143)
check("positive-inventory", lambda: target._inventory_count(INVENTORY), expected="ACCEPT", expected_detail=143)


def hostile_values(good: bytes) -> list[tuple[str, object, tuple[Probe, ...]]]:
    probe = Probe("raw")
    return [
        ("none", None, ()),
        ("str", "x" * len(good), ()),
        ("list", [0] * min(len(good), 8), ()),
        ("tuple", (0,), ()),
        ("dict", {"x": 1}, ()),
        ("set", {1}, ()),
        ("bytearray", bytearray(good), ()),
        ("memoryview", memoryview(good), ()),
        ("bytes-subclass", BytesSubclass(good), ()),
        ("str-subclass", StrSubclass("x"), ()),
        ("list-subclass", ListSubclass([1]), ()),
        ("tuple-subclass", TupleSubclass((1,)), ()),
        ("dict-subclass", DictSubclass(x=1), ()),
        ("set-subclass", SetSubclass({1}), ()),
        ("bytearray-subclass", BytearraySubclass(good), ()),
        ("protocol-probe", probe, (probe,)),
    ]


raw_apis = (
    ("preflight-log", LOGS[0], lambda raw: target._preflight_bytes(raw, "LOG"), "LOG_BYTES_REQUIRED"),
    ("git-blob", LOGS[0], lambda raw: target.git_blob_sha1(raw), "LOG_BYTES_REQUIRED"),
    ("parse-log", LOGS[0], lambda raw: target.parse_repository_gate_count(raw), "LOG_BYTES_REQUIRED"),
    (
        "json-object", INVENTORY,
        lambda raw: target._json_object(raw, target._INVENTORY_KEYS, "project-om.repository-test-inventory.v18"),
        "DOCUMENT_BYTES_REQUIRED",
    ),
    ("retained-source", SOURCE, lambda raw: target._retained_source(raw), "SOURCE_RECEIPT_BYTES_REQUIRED"),
    ("inventory-count", INVENTORY, lambda raw: target._inventory_count(raw), "DOCUMENT_BYTES_REQUIRED"),
    (
        "internal-gate-receipt", RECEIPTS[0],
        lambda raw: target._validate_gate_receipt(raw, LOGS[0], 143),
        "GATE_RECEIPT_BYTES_REQUIRED",
    ),
    (
        "internal-gate-log", LOGS[0],
        lambda raw: target._validate_gate_receipt(RECEIPTS[0], raw, 143),
        "LOG_BYTES_REQUIRED",
    ),
    (
        "public-gate-receipt", RECEIPTS[0],
        lambda raw: target.validate_gate_receipt(raw, LOGS[0], INVENTORY),
        "GATE_RECEIPT_BYTES_REQUIRED",
    ),
    (
        "public-gate-log", LOGS[0],
        lambda raw: target.validate_gate_receipt(RECEIPTS[0], raw, INVENTORY),
        "LOG_BYTES_REQUIRED",
    ),
    (
        "public-gate-inventory", INVENTORY,
        lambda raw: target.validate_gate_receipt(RECEIPTS[0], LOGS[0], raw),
        "INVENTORY_BYTES_REQUIRED",
    ),
    (
        "derive-component", COMPONENT,
        lambda raw: target.derive_accounting(raw, SOURCE, INVENTORY, pairs()),
        "COMPONENT_RECEIPT_BYTES_REQUIRED",
    ),
    (
        "derive-source", SOURCE,
        lambda raw: target.derive_accounting(COMPONENT, raw, INVENTORY, pairs()),
        "SOURCE_RECEIPT_BYTES_REQUIRED",
    ),
    (
        "derive-inventory", INVENTORY,
        lambda raw: target.derive_accounting(COMPONENT, SOURCE, raw, pairs()),
        "INVENTORY_BYTES_REQUIRED",
    ),
)
for api_name, good, action, error in raw_apis:
    for value_name, value, probes in hostile_values(good):
        check(
            f"raw-type-{api_name}-{value_name}",
            lambda value=value, action=action: action(value),
            error=error,
            zero_before_reject=True,
            probes=probes,
        )


outer_probe = Probe("outer")
outer_bad = [
    ("none", None, ()), ("str", "pairs", ()), ("tuple", tuple(PAIRS), ()),
    ("dict", {0: PAIRS[0], 1: PAIRS[1]}, ()), ("set", set(), ()),
    ("bytearray", bytearray(b"xx"), ()), ("memoryview", memoryview(b"xx"), ()),
    ("list-subclass", ListSubclass(PAIRS), ()),
    ("tuple-subclass", TupleSubclass(PAIRS), ()),
    ("dict-subclass", DictSubclass({0: PAIRS[0]}), ()),
    ("set-subclass", SetSubclass(), ()),
    ("protocol-probe", outer_probe, (outer_probe,)),
]
for name, value, probes in outer_bad:
    check(
        f"pair-outer-type-{name}",
        lambda value=value: target._preflight_gate_pairs(value),
        error="GATE_PAIR_SET_MISMATCH",
        zero_before_reject=True,
        probes=probes,
    )
    check(
        f"derive-pair-outer-type-{name}",
        lambda value=value: target.derive_accounting(COMPONENT, SOURCE, INVENTORY, value),
        error="GATE_PAIR_SET_MISMATCH",
        zero_before_reject=True,
        probes=probes,
    )

for name, value in (
    ("empty", []), ("short", [PAIRS[0]]), ("long", PAIRS + [PAIRS[0]]),
    ("huge", [PAIRS[0]] * 100_001),
):
    check(f"pair-outer-cardinality-{name}", lambda value=value: target._preflight_gate_pairs(value), error="GATE_PAIR_SET_MISMATCH")

pair_probe = Probe("pair")
bad_pair_types = [
    ("none", None, ()), ("str", "pair", ()), ("list", [RECEIPTS[0], LOGS[0]], ()),
    ("dict", {0: RECEIPTS[0], 1: LOGS[0]}, ()), ("set", set(), ()),
    ("bytearray", bytearray(b"xx"), ()), ("memoryview", memoryview(b"xx"), ()),
    ("tuple-subclass", TupleSubclass((RECEIPTS[0], LOGS[0])), ()),
    ("list-subclass", ListSubclass([RECEIPTS[0], LOGS[0]]), ()),
    ("protocol-probe", pair_probe, (pair_probe,)),
]
for position in (0, 1):
    for name, value, probes in bad_pair_types:
        changed = pairs()
        changed[position] = value
        check(
            f"pair-{position}-type-{name}",
            lambda changed=changed: target._preflight_gate_pairs(changed),
            error="GATE_PAIR_TUPLE_REQUIRED",
            zero_before_reject=True,
            probes=probes,
        )
    for name, value in (
        ("empty", ()), ("short", (RECEIPTS[position],)),
        ("long", (RECEIPTS[position], LOGS[position], b"extra")),
        ("huge", tuple([b"x"] * 100_001)),
    ):
        changed = pairs()
        changed[position] = value
        check(
            f"pair-{position}-cardinality-{name}",
            lambda changed=changed: target._preflight_gate_pairs(changed),
            error="GATE_PAIR_CARDINALITY_MISMATCH",
        )

for pair_index in (0, 1):
    for element_index, label, good in (
        (0, "GATE_RECEIPT", RECEIPTS[pair_index]),
        (1, "LOG", LOGS[pair_index]),
    ):
        for name, value, probes in hostile_values(good):
            changed = pairs()
            item = list(changed[pair_index])
            item[element_index] = value
            changed[pair_index] = tuple(item)
            check(
                f"pair-{pair_index}-element-{element_index}-{name}",
                lambda changed=changed: target._preflight_gate_pairs(changed),
                error=f"{label}_BYTES_REQUIRED",
                zero_before_reject=True,
                probes=probes,
            )


huge = b"x" * (target.MAX_DOCUMENT_BYTES + 1)
bound_cases = (
    ("preflight-empty", lambda: target._preflight_bytes(b"", "LOG"), "LOG_BYTES_OUT_OF_RANGE"),
    ("preflight-huge", lambda: target._preflight_bytes(huge, "LOG"), "LOG_BYTES_OUT_OF_RANGE"),
    ("json-empty", lambda: target._json_object(b"", target._INVENTORY_KEYS, "x"), "DOCUMENT_BYTES_OUT_OF_RANGE"),
    ("json-huge", lambda: target._json_object(huge, target._INVENTORY_KEYS, "x"), "DOCUMENT_BYTES_OUT_OF_RANGE"),
    ("source-empty", lambda: target._retained_source(b""), "SOURCE_RECEIPT_BYTES_OUT_OF_RANGE"),
    ("source-huge", lambda: target._retained_source(huge), "SOURCE_RECEIPT_BYTES_OUT_OF_RANGE"),
    ("inventory-empty", lambda: target._inventory_count(b""), "DOCUMENT_BYTES_OUT_OF_RANGE"),
    ("inventory-huge", lambda: target._inventory_count(huge), "DOCUMENT_BYTES_OUT_OF_RANGE"),
    ("public-receipt-empty", lambda: target.validate_gate_receipt(b"", LOGS[0], INVENTORY), "GATE_RECEIPT_BYTES_OUT_OF_RANGE"),
    ("public-log-huge", lambda: target.validate_gate_receipt(RECEIPTS[0], huge, INVENTORY), "LOG_BYTES_OUT_OF_RANGE"),
    ("public-inventory-huge", lambda: target.validate_gate_receipt(RECEIPTS[0], LOGS[0], huge), "INVENTORY_BYTES_OUT_OF_RANGE"),
    ("derive-component-huge", lambda: target.derive_accounting(huge, SOURCE, INVENTORY, pairs()), "COMPONENT_RECEIPT_BYTES_OUT_OF_RANGE"),
    ("derive-source-empty", lambda: target.derive_accounting(COMPONENT, b"", INVENTORY, pairs()), "SOURCE_RECEIPT_BYTES_OUT_OF_RANGE"),
    ("derive-inventory-huge", lambda: target.derive_accounting(COMPONENT, SOURCE, huge, pairs()), "INVENTORY_BYTES_OUT_OF_RANGE"),
    ("pair-receipt-huge", lambda: target._preflight_gate_pairs([(huge, LOGS[0]), PAIRS[1]]), "GATE_RECEIPT_BYTES_OUT_OF_RANGE"),
    ("pair-log-empty", lambda: target._preflight_gate_pairs([(RECEIPTS[0], b""), PAIRS[1]]), "LOG_BYTES_OUT_OF_RANGE"),
)
for name, action, error in bound_cases:
    check(f"bounds-{name}", action, error=error, zero_before_reject=True)


canonical_log = LOGS[0]
transcripts = {
    "not-ok": canonical_log.replace(b"\nOK\n", b"\nNOT OK\n"),
    "failed-after-ok": canonical_log.replace(b"\nOK\n", b"\nOK\nFAILED (failures=1)\n"),
    "failed-before-ok": canonical_log.replace(b"\nOK\n", b"\nFAILED\nOK\n"),
    "duplicate-ok": canonical_log.replace(b"\nOK\n", b"\nOK\nOK\n"),
    "embedded-ok": canonical_log.replace(b"\nOK\n", b"\nprefixOKsuffix\n"),
    "extra-ran": canonical_log + b"Ran 143 tests in $ELAPSED\n",
    "duplicate-ran": canonical_log.replace(b"Ran 143", b"Ran 143 tests in $ELAPSED\nRan 143"),
    "exit-one": canonical_log.replace(b"exit_code=0", b"exit_code=1"),
    "exit-space": canonical_log.replace(b"exit_code=0", b"exit_code = 0"),
    "crlf": canonical_log.replace(b"\n", b"\r\n"),
    "leading-space": b" " + canonical_log,
    "trailing-space": canonical_log + b" ",
    "leading-lf": b"\n" + canonical_log,
    "trailing-lf": canonical_log + b"\n",
    "prefix": b"OK Ran 143 misleading\n" + canonical_log,
    "suffix": canonical_log + b"OK Ran 143 misleading\n",
    "concatenated": canonical_log + canonical_log,
    "tabs": canonical_log.replace(b"Ran 143 tests", b"Ran\t143 tests"),
    "real-elapsed": canonical_log.replace(b"$ELAPSED", b"0.002s"),
    "nul-suffix": canonical_log + b"\0",
    "only-ran": b"Ran 143 tests in $ELAPSED\n",
    "only-ok": b"OK\nexit_code=0\n",
}
for name, raw in transcripts.items():
    check(f"transcript-{name}", lambda raw=raw: target.parse_repository_gate_count(raw), error="GATE_LOG_FORMAT_MISMATCH", zero_before_reject=True)
check(
    "transcript-count-over-bound",
    lambda: target.parse_repository_gate_count(canonical_log.replace(b"143", b"1000001")),
    error="GATE_COUNT_OUT_OF_RANGE",
    zero_before_reject=True,
)


identity_cases = (
    ("candidate-head", "candidate_head", "0" * 40, "CANDIDATE_HEAD_AUTHORITY_MISMATCH"),
    ("candidate-tree", "candidate_tree", "0" * 40, "CANDIDATE_TREE_AUTHORITY_MISMATCH"),
    ("execution-commit", "execution_source_commit", "0" * 40, "EXECUTION_SOURCE_COMMIT_AUTHORITY_MISMATCH"),
    ("execution-tree", "execution_source_tree", "0" * 40, "EXECUTION_SOURCE_TREE_AUTHORITY_MISMATCH"),
    ("command", "command", "python3 -m unittest -q", "COMMAND_MISMATCH"),
    ("command-sha", "command_sha256", "0" * 64, "COMMAND_IDENTITY_MISMATCH"),
    ("tests-path", "command_target_path", "tests/test_fake.py", "COMMAND_TARGET_PATH_MISMATCH"),
    ("tests-tree", "command_target_git_tree_sha1", "0" * 40, "COMMAND_TARGET_GIT_TREE_SHA1_AUTHORITY_MISMATCH"),
    ("run", "run_id", "cycle131-repository-gate-9", "RUN_ID_MISMATCH"),
    ("log-path", "log_path", "forged.txt", "LOG_PATH_MISMATCH"),
    ("inventory-path", "inventory_path", "test-inventory.json", "INVENTORY_PATH_MISMATCH"),
    ("inventory-bytes", "inventory_bytes", 1, "INVENTORY_LINKAGE_MISMATCH"),
    ("inventory-sha", "inventory_sha256", "0" * 64, "INVENTORY_LINKAGE_MISMATCH"),
    ("inventory-blob", "inventory_git_blob_sha1", "0" * 40, "INVENTORY_LINKAGE_MISMATCH"),
)
for name, field, value, error in identity_cases:
    raw = mutate(RECEIPTS[0], **{field: value})
    check(f"identity-receipt-{name}", lambda raw=raw: target.validate_gate_receipt(raw, LOGS[0], INVENTORY), error=error)

for name, field, value, error in (
    ("candidate-head", "candidate_head", "0" * 40, "CANDIDATE_HEAD_AUTHORITY_MISMATCH"),
    ("candidate-tree", "candidate_tree", "0" * 40, "CANDIDATE_TREE_AUTHORITY_MISMATCH"),
    ("source-path", "source_receipt_path", "forged.txt", "SOURCE_RECEIPT_PATH_MISMATCH"),
    ("source-bytes", "source_receipt_bytes", 1, "SOURCE_RECEIPT_AUTHORITY_MISMATCH"),
    ("source-sha", "source_receipt_sha256", "0" * 64, "SOURCE_RECEIPT_AUTHORITY_MISMATCH"),
    ("source-blob", "source_receipt_git_blob_sha1", "0" * 40, "SOURCE_RECEIPT_AUTHORITY_MISMATCH"),
):
    raw = component(**{field: value})
    check(f"identity-component-{name}", lambda raw=raw: target.derive_accounting(raw, SOURCE, INVENTORY, pairs()), error=error)

inventory_mutations: list[tuple[str, bytes, str]] = []
for name, field, value, error in (
    ("execution-commit", "execution_source_commit", "0" * 40, "EXECUTION_SOURCE_COMMIT_AUTHORITY_MISMATCH"),
    ("execution-tree", "execution_source_tree", "0" * 40, "EXECUTION_SOURCE_TREE_AUTHORITY_MISMATCH"),
    ("command", "command", "python3 -m unittest -q", "COMMAND_MISMATCH"),
    ("tests-path", "command_target_path", "tests/test_fake.py", "COMMAND_TARGET_PATH_MISMATCH"),
    ("tests-tree", "command_target_git_tree_sha1", "0" * 40, "COMMAND_TARGET_GIT_TREE_SHA1_AUTHORITY_MISMATCH"),
):
    inventory_mutations.append((name, inventory(lambda data, field=field, value=value: data.__setitem__(field, value)), error))
inventory_mutations.extend([
    ("file-blob", inventory(lambda data: data["files"][0].__setitem__("git_blob_sha1", "0" * 40)), "INVENTORY_TREE_IDENTITY_MISMATCH"),
    ("file-path", inventory(lambda data: data["files"][0].__setitem__("path", "test_fake.py")), "INVENTORY_FILE_ORDER_MISMATCH"),
    ("file-order", inventory(lambda data: data["files"].reverse()), "INVENTORY_FILE_ORDER_MISMATCH"),
    ("definition-duplicate", inventory(lambda data: data["files"][1]["test_definitions"].append(data["files"][0]["test_definitions"][0])), "INVENTORY_TEST_DUPLICATE"),
    ("files-container", inventory(lambda data: data.__setitem__("files", {})), "INVENTORY_FILE_SET_MISMATCH"),
    ("files-empty", inventory(lambda data: data.__setitem__("files", [])), "INVENTORY_FILE_SET_MISMATCH"),
])
for name, raw, error in inventory_mutations:
    check(f"identity-inventory-{name}", lambda raw=raw: target._inventory_count(raw), error=error)


for raw, error, name in (
    (INVENTORY + b"\n", "INVENTORY_CANONICAL_FRAMING_MISMATCH", "extra-lf"),
    (INVENTORY[:-1], "INVENTORY_CANONICAL_FRAMING_MISMATCH", "missing-lf"),
    (INVENTORY.replace(b"\n", b"\r\n"), "INVENTORY_CANONICAL_FRAMING_MISMATCH", "crlf"),
    (b" " + INVENTORY, "INVENTORY_CANONICAL_FRAMING_MISMATCH", "leading-space"),
    (b"[]\n", "DOCUMENT_OBJECT_REQUIRED", "outer-list"),
    (b"null\n", "DOCUMENT_OBJECT_REQUIRED", "outer-null"),
    (b"{\"schema\":1,\"schema\":2}\n", "DOCUMENT_DUPLICATE_KEY", "duplicate-key"),
    (b"{\n", "DOCUMENT_JSON_REQUIRED", "truncated"),
):
    check(f"inventory-framing-{name}", lambda raw=raw: target._inventory_count(raw), error=error)


path_probe = Probe("path")
check(
    "internal-exact-string-path-protocol",
    lambda: target._exact_string(path_probe, "PATH"),
    error="PATH_STRING_REQUIRED",
    zero_before_reject=True,
    probes=(path_probe,),
)
path_subclass = StrSubclass("tests")
check(
    "internal-exact-string-subclass",
    lambda: target._exact_string(path_subclass, "PATH"),
    error="PATH_STRING_REQUIRED",
    zero_before_reject=True,
)


cf_codepoints = [cp for cp in range(sys.maxunicode + 1) if unicodedata.category(chr(cp)) == "Cf"]
base_component_path = json.loads(COMPONENT)["source_receipt_path"]
base_log_path = json.loads(RECEIPTS[0])["log_path"]
base_inventory_path = json.loads(RECEIPTS[0])["inventory_path"]
base_target_path = json.loads(RECEIPTS[0])["command_target_path"]
for cp in cf_codepoints:
    char = chr(cp)
    raw = component(source_receipt_path=char + base_component_path)
    check(f"unicode-cf-source-U+{cp:06X}", lambda raw=raw: target.derive_accounting(raw, SOURCE, INVENTORY, pairs()), error="SOURCE_RECEIPT_PATH_MISMATCH")
    for label, field, base, error in (
        ("log", "log_path", base_log_path, "LOG_PATH_MISMATCH"),
        ("inventory", "inventory_path", base_inventory_path, "INVENTORY_PATH_MISMATCH"),
        ("tests", "command_target_path", base_target_path, "COMMAND_TARGET_PATH_MISMATCH"),
    ):
        raw = mutate(RECEIPTS[0], **{field: char + base})
        check(f"unicode-cf-{label}-U+{cp:06X}", lambda raw=raw: target.validate_gate_receipt(raw, LOGS[0], INVENTORY), error=error)


fd_after = len(os.listdir("/proc/self/fd")) if fd_before is not None else None
summary = {
    "schema": "project-om.cycle131.mapping-v18.fresh-safety.v1",
    "runtime_id": "/root/cycle131_pr60_safety",
    "target": {
        "pr": 60,
        "head": "b633ec2611728e2042bee2bb81c049a473c533a2",
        "tree": "99f5a691b7ede2018e6dfbed422d15a7ad03da78",
        "manifest_blob": "ee774927de7b6b1df18380c108a396ad21cbb120",
    },
    "unicode": {"version": unicodedata.unidata_version, "cf_total": len(cf_codepoints)},
    "cases": len(rows),
    "matched": sum(bool(row["match"]) for row in rows),
    "unsafe_accepts": sum(row["expected"] == "REJECT" and row["actual"] == "ACCEPT" for row in rows),
    "false_rejects": sum(row["expected"] == "ACCEPT" and row["actual"] != "ACCEPT" for row in rows),
    "untyped_errors": sum(row["actual"] == "UNTYPED_ERROR" for row in rows),
    "unexpected_hash_rows": sum(bool(row["zero_before_reject"]) and bool(row["hash_events"]) for row in rows),
    "unexpected_protocol_rows": sum(bool(row["zero_before_reject"]) and bool(row["protocol_events"]) for row in rows),
    "classification_or_output_drift": sum(not bool(row["stable"]) for row in rows),
    "fd_delta": None if fd_before is None else fd_after - fd_before,
    "rows": rows,
}
RECEIPT_PATH.parent.mkdir(parents=True, exist_ok=True)
RECEIPT_PATH.write_bytes((json.dumps(summary, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8"))
terminal = {key: summary[key] for key in (
    "cases", "matched", "unsafe_accepts", "false_rejects", "untyped_errors",
    "unexpected_hash_rows", "unexpected_protocol_rows", "classification_or_output_drift", "fd_delta",
)}
print(json.dumps(terminal, sort_keys=True))
raise SystemExit(0 if summary["matched"] == summary["cases"] else 1)
