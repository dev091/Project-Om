from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import pathlib
import sys
import unicodedata


if len(sys.argv) != 3:
    raise SystemExit("usage: retained-cycle130-safety470.py REPOSITORY_ROOT RECEIPT")

ROOT = pathlib.Path(sys.argv[1]).resolve()
RECEIPT = pathlib.Path(sys.argv[2])
HERE = ROOT / (
    "research/operations/cycles/20260915T200940Z-cycle131-artifacts/"
    "source_mapping_v18"
)
SOURCE_PATH = ROOT / (
    "research/operations/cycles/20260915T155556Z-cycle128-artifacts/"
    "source_mapping_v15/retained-mapping-run-1.txt"
)
SPEC = importlib.util.spec_from_file_location("cycle131_v18_safety_target", HERE / "count_provenance.py")
assert SPEC is not None and SPEC.loader is not None
target = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(target)

COMPONENT = (HERE / "retained-components-receipt.json").read_bytes()
SOURCE = SOURCE_PATH.read_bytes()
INVENTORY = (HERE / "test-inventory.json").read_bytes()
RECEIPTS = [(HERE / f"repository-gate-receipt-{run}.json").read_bytes() for run in (1, 2)]
LOGS = [(HERE / f"repository-gate-run-{run}.txt").read_bytes() for run in (1, 2)]
PAIRS = list(zip(RECEIPTS, LOGS))
CANONICAL_LOG = LOGS[0]


class ListSubclass(list):
    pass


class TupleSubclass(tuple):
    pass


class BytesSubclass(bytes):
    pass


class Trap:
    calls = 0

    def __len__(self):
        type(self).calls += 1
        raise RuntimeError("hostile __len__ invoked")

    def __iter__(self):
        type(self).calls += 1
        raise RuntimeError("hostile __iter__ invoked")

    def __getitem__(self, key):
        type(self).calls += 1
        raise RuntimeError("hostile __getitem__ invoked")


rows: list[dict[str, object]] = []
fd_before = len(os.listdir("/proc/self/fd")) if pathlib.Path("/proc/self/fd").exists() else None


def encoded(value: dict) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


def receipt(run: int, log: bytes | None = None, **updates: object) -> bytes:
    value = json.loads(RECEIPTS[run - 1])
    if log is not None:
        value.update({
            "log_bytes": len(log),
            "log_sha256": hashlib.sha256(log).hexdigest(),
            "log_git_blob_sha1": hashlib.sha1(
                b"blob " + str(len(log)).encode("ascii") + b"\0" + log
            ).hexdigest(),
        })
    value.update(updates)
    return encoded(value)


def component(**updates: object) -> bytes:
    value = json.loads(COMPONENT)
    value.update(updates)
    return encoded(value)


_DEFAULT = object()


def derive(*, component_raw: object = COMPONENT, source_raw: object = SOURCE,
           pairs: object = _DEFAULT):
    return target.derive_accounting(
        component_raw,
        source_raw,
        INVENTORY,
        PAIRS if pairs is _DEFAULT else pairs,
    )


def invoke(action):
    events: list[str] = []
    old1, old256 = target.hashlib.sha1, target.hashlib.sha256

    def sha1(*args, **kwargs):
        events.append("sha1")
        return old1(*args, **kwargs)

    def sha256(*args, **kwargs):
        events.append("sha256")
        return old256(*args, **kwargs)

    target.hashlib.sha1, target.hashlib.sha256 = sha1, sha256
    try:
        try:
            value = action()
            return "ACCEPT", value, events
        except target.CountProvenanceError as exc:
            return "REJECT", str(exc), events
        except Exception as exc:
            return "UNTYPED_ERROR", f"{type(exc).__name__}:{exc}", events
    finally:
        target.hashlib.sha1, target.hashlib.sha256 = old1, old256


def check(name: str, action, expected: str = "REJECT", error: str | None = None,
          no_hash: bool = False, no_callback: bool = False) -> None:
    Trap.calls = 0
    first = invoke(action)
    first_callbacks = Trap.calls
    Trap.calls = 0
    second = invoke(action)
    second_callbacks = Trap.calls
    stable = first == second and first_callbacks == second_callbacks
    actual, detail, events = first
    match = actual == expected and stable
    if error is not None:
        match = match and detail == error
    if no_hash:
        match = match and events == []
    if no_callback:
        match = match and first_callbacks == 0
    rows.append({
        "name": name,
        "expected": expected,
        "actual": actual,
        "detail": detail if isinstance(detail, str) else detail,
        "expected_error": error,
        "hash_events": events,
        "callbacks": first_callbacks,
        "stable": stable,
        "no_hash_required": no_hash,
        "no_callback_required": no_callback,
        "match": match,
    })


expected_result = {
    "repository_gate_cases": 143,
    "repository_gate_repetitions": 2,
    "component_executions": 3472,
    "observed_assertions": 4158,
    "candidate_head": "32f9acc6dcaff0cb848fc7e28f4b3b1bcc7cd4ac",
    "candidate_tree": "45d87346493ef80c62ebe0fb33aafc67415e0748",
}
check("positive-control-exact", lambda: derive(), expected="ACCEPT")
if rows[-1]["detail"] != expected_result:
    rows[-1]["match"] = False
check("positive-parser-exact", lambda: target.parse_repository_gate_count(CANONICAL_LOG), expected="ACCEPT")
if rows[-1]["detail"] != 143:
    rows[-1]["match"] = False


transcripts = {
    "not-ok": CANONICAL_LOG.replace(b"\nOK\n", b"\nNOT OK\n"),
    "embedded-failed-after-ok": CANONICAL_LOG.replace(b"\nOK\n", b"\nOK\nFAILED (failures=1)\n"),
    "conflicting-failed-before-ok": CANONICAL_LOG.replace(b"\nOK\n", b"\nFAILED\nOK\n"),
    "duplicate-ok": CANONICAL_LOG.replace(b"\nOK\n", b"\nOK\nOK\n"),
    "embedded-ok": CANONICAL_LOG.replace(b"\nOK\n", b"\nprefixOKsuffix\n"),
    "extra-ran": CANONICAL_LOG + b"Ran 143 tests in $ELAPSED\n",
    "duplicate-ran": CANONICAL_LOG.replace(b"Ran 143", b"Ran 143 tests in $ELAPSED\nRan 143"),
    "exit-one": CANONICAL_LOG.replace(b"exit_code=0", b"exit_code=1"),
    "exit-zero-space": CANONICAL_LOG.replace(b"exit_code=0", b"exit_code = 0"),
    "crlf": CANONICAL_LOG.replace(b"\n", b"\r\n"),
    "leading-space": b" " + CANONICAL_LOG,
    "trailing-space": CANONICAL_LOG + b" ",
    "leading-newline": b"\n" + CANONICAL_LOG,
    "trailing-newline": CANONICAL_LOG + b"\n",
    "prefix": b"misleading OK substring\n" + CANONICAL_LOG,
    "suffix": CANONICAL_LOG + b"misleading Ran 143 tests OK exit_code=0\n",
    "concatenated": CANONICAL_LOG + CANONICAL_LOG,
    "tabs": CANONICAL_LOG.replace(b"Ran 143 tests", b"Ran\t143 tests"),
    "real-elapsed": CANONICAL_LOG.replace(b"$ELAPSED", b"0.001s"),
    "only-ran": b"Ran 143 tests in $ELAPSED\n",
    "only-ok": b"OK\nexit_code=0\n",
    "empty": b"",
    "over-bound": b"x" * (target.MAX_DOCUMENT_BYTES + 1),
}
for name, raw in transcripts.items():
    error = "LOG_BYTES_OUT_OF_RANGE" if name in {"empty", "over-bound"} else "GATE_LOG_FORMAT_MISMATCH"
    check(f"transcript-{name}", lambda raw=raw: target.parse_repository_gate_count(raw), error=error, no_hash=True)
check(
    "transcript-count-over-bound",
    lambda: target.parse_repository_gate_count(CANONICAL_LOG.replace(b"143", b"1000001")),
    error="GATE_COUNT_OUT_OF_RANGE",
    no_hash=True,
)


outer_values = (
    ("scalar", 7), ("none", None), ("tuple", tuple(PAIRS)),
    ("list-subclass", ListSubclass(PAIRS)), ("empty", []), ("short", PAIRS[:1]),
    ("long", PAIRS + [PAIRS[0]]), ("bytes-subclass", BytesSubclass(b"x")),
    ("trap", Trap()),
)
for name, value in outer_values:
    check(f"pair-set-{name}", lambda value=value: derive(pairs=value),
          error="GATE_PAIR_SET_MISMATCH", no_hash=True, no_callback=True)

pair_shapes = (
    ("scalar", 7, "GATE_PAIR_TUPLE_REQUIRED"),
    ("list", [RECEIPTS[0], LOGS[0]], "GATE_PAIR_TUPLE_REQUIRED"),
    ("tuple-subclass", TupleSubclass((RECEIPTS[0], LOGS[0])), "GATE_PAIR_TUPLE_REQUIRED"),
    ("short", (RECEIPTS[0],), "GATE_PAIR_CARDINALITY_MISMATCH"),
    ("long", (RECEIPTS[0], LOGS[0], b"extra"), "GATE_PAIR_CARDINALITY_MISMATCH"),
    ("bytes-subclass", BytesSubclass(b"x"), "GATE_PAIR_TUPLE_REQUIRED"),
    ("wrong-type", Trap(), "GATE_PAIR_TUPLE_REQUIRED"),
)
for position in (0, 1):
    for name, malformed, error in pair_shapes:
        changed = list(PAIRS)
        changed[position] = malformed
        check(f"pair-{position}-{name}", lambda changed=changed: derive(pairs=changed),
              error=error, no_hash=True, no_callback=True)

element_values = (
    ("bytearray", bytearray(RECEIPTS[0])),
    ("memoryview", memoryview(RECEIPTS[0])),
    ("bytes-subclass", BytesSubclass(RECEIPTS[0])),
    ("string", "receipt"), ("none", None), ("trap", Trap()),
)
for position in (0, 1):
    for name, malformed in element_values:
        changed = list(PAIRS)
        pair = list(changed[position])
        pair[0] = malformed
        changed[position] = tuple(pair)
        check(f"pair-{position}-receipt-{name}", lambda changed=changed: derive(pairs=changed),
              error="GATE_RECEIPT_BYTES_REQUIRED", no_hash=True, no_callback=True)
    for name, malformed in (
        ("bytearray", bytearray(LOGS[position])),
        ("memoryview", memoryview(LOGS[position])),
        ("bytes-subclass", BytesSubclass(LOGS[position])),
        ("string", "log"), ("none", None), ("trap", Trap()),
    ):
        changed = list(PAIRS)
        pair = list(changed[position])
        pair[1] = malformed
        changed[position] = tuple(pair)
        check(f"pair-{position}-log-{name}", lambda changed=changed: derive(pairs=changed),
              error="LOG_BYTES_REQUIRED", no_hash=True, no_callback=True)


identity_cases = (
    ("candidate-head", {"candidate_head": "0" * 40}, "CANDIDATE_HEAD_AUTHORITY_MISMATCH"),
    ("candidate-tree", {"candidate_tree": "0" * 40}, "CANDIDATE_TREE_AUTHORITY_MISMATCH"),
    ("execution-commit", {"execution_source_commit": "0" * 40}, "EXECUTION_SOURCE_COMMIT_AUTHORITY_MISMATCH"),
    ("execution-tree", {"execution_source_tree": "0" * 40}, "EXECUTION_SOURCE_TREE_AUTHORITY_MISMATCH"),
    ("command", {"command": "python3 -m unittest -q"}, "COMMAND_MISMATCH"),
    ("command-sha", {"command_sha256": "0" * 64}, "COMMAND_IDENTITY_MISMATCH"),
    ("tests-path", {"command_target_path": "tests/test_count_provenance_v18.py"}, "COMMAND_TARGET_PATH_MISMATCH"),
    ("tests-tree", {"command_target_git_tree_sha1": "0" * 40}, "COMMAND_TARGET_GIT_TREE_SHA1_AUTHORITY_MISMATCH"),
    ("run", {"run_id": "cycle131-repository-gate-3"}, "RUN_ID_MISMATCH"),
    ("log-path", {"log_path": "forged.txt"}, "LOG_PATH_MISMATCH"),
    ("log-bytes", {"log_bytes": len(LOGS[0]) + 1}, "LOG_IDENTITY_MISMATCH"),
    ("log-sha", {"log_sha256": "0" * 64}, "LOG_IDENTITY_MISMATCH"),
    ("log-blob", {"log_git_blob_sha1": "0" * 40}, "LOG_IDENTITY_MISMATCH"),
    ("exit-mismatch", {"exit_code": 1}, "GATE_RECEIPT_COUNT_MISMATCH"),
)
for name, updates, error in identity_cases:
    changed = list(PAIRS)
    changed[0] = (receipt(1, **updates), LOGS[0])
    check(f"identity-{name}", lambda changed=changed: derive(pairs=changed), error=error)

check(
    "identity-component-head",
    lambda: derive(component_raw=component(candidate_head="0" * 40)),
    error="CANDIDATE_HEAD_AUTHORITY_MISMATCH",
)
check(
    "identity-component-tree",
    lambda: derive(component_raw=component(candidate_tree="0" * 40)),
    error="CANDIDATE_TREE_AUTHORITY_MISMATCH",
)
check(
    "identity-component-source-path",
    lambda: derive(component_raw=component(source_receipt_path="forged.txt")),
    error="SOURCE_RECEIPT_PATH_MISMATCH",
)
for field, value in (
    ("source_receipt_bytes", len(SOURCE) + 1),
    ("source_receipt_sha256", "0" * 64),
    ("source_receipt_git_blob_sha1", "0" * 40),
):
    check(f"identity-component-{field}",
          lambda field=field, value=value: derive(component_raw=component(**{field: value})),
          error="SOURCE_RECEIPT_AUTHORITY_MISMATCH")

changed = list(PAIRS)
changed[1] = (receipt(1), LOGS[0])
check("identity-duplicate-run", lambda: derive(pairs=changed), error="GATE_RUN_ID_DUPLICATE")
other = CANONICAL_LOG.replace(b"143", b"144")
changed = list(PAIRS)
changed[1] = (receipt(2, other, declared_tests=144, passed_tests=144), other)
check("identity-conflicting-counts", lambda: derive(pairs=changed), error="GATE_RECEIPT_COUNT_MISMATCH")


for field in ("declared_tests", "passed_tests"):
    for label, value, error in (
        ("bool", True, f"{field.upper()}_INTEGER_REQUIRED"),
        ("float", 143.0, "DOCUMENT_FLOAT_FORBIDDEN"),
        ("string", "143", f"{field.upper()}_INTEGER_REQUIRED"),
        ("none", None, f"{field.upper()}_INTEGER_REQUIRED"),
        ("negative", -1, f"{field.upper()}_OUT_OF_RANGE"),
        ("over", target.MAX_COUNT + 1, f"{field.upper()}_OUT_OF_RANGE"),
        ("huge", 1 << 4096, f"{field.upper()}_OUT_OF_RANGE"),
    ):
        changed = list(PAIRS)
        changed[0] = (receipt(1, **{field: value}), LOGS[0])
        check(f"numeric-{field}-{label}", lambda changed=changed: derive(pairs=changed), error=error)
for label, value, error in (
    ("bool", True, "EXIT_CODE_INTEGER_REQUIRED"),
    ("float", 0.0, "DOCUMENT_FLOAT_FORBIDDEN"),
    ("negative", -1, "EXIT_CODE_OUT_OF_RANGE"),
    ("over", 256, "EXIT_CODE_OUT_OF_RANGE"),
):
    changed = list(PAIRS)
    changed[0] = (receipt(1, exit_code=value), LOGS[0])
    check(f"numeric-exit-{label}", lambda changed=changed: derive(pairs=changed), error=error)


# Exhaust the Unicode Cf set in both authority paths. Exact raw comparison must
# reject every visually misleading path; the retained Cycle127 matrix separately
# proves rejection before normalization/pathlib/hash callbacks.
cf_codepoints = [cp for cp in range(sys.maxunicode + 1) if unicodedata.category(chr(cp)) == "Cf"]
for cp in cf_codepoints:
    char = chr(cp)
    check(
        f"unicode-cf-source-U+{cp:06X}",
        lambda char=char: derive(component_raw=component(source_receipt_path=(
            "research/operations/cycles/20260915T155556Z-cycle128-artifacts/"
            f"source_mapping_v15/{char}retained-mapping-run-1.txt"
        ))),
        error="SOURCE_RECEIPT_PATH_MISMATCH",
    )
    changed = list(PAIRS)
    raw = json.loads(RECEIPTS[0])
    raw["log_path"] = raw["log_path"].replace("repository-gate", f"repository{char}-gate")
    changed[0] = (encoded(raw), LOGS[0])
    check(f"unicode-cf-log-U+{cp:06X}", lambda changed=changed: derive(pairs=changed),
          error="LOG_PATH_MISMATCH")


# Freshly probe all top-level raw arguments. These are deliberately required to
# reject with the typed domain exception and without hostile callbacks/hashes.
for label, value in (
    ("none", None), ("int", 7), ("string-short", "x"),
    ("string-same-length", "x" * len(SOURCE)),
    ("list-same-length", [0] * len(SOURCE)),
    ("bytearray", bytearray(SOURCE)), ("memoryview", memoryview(SOURCE)),
    ("bytes-subclass", BytesSubclass(SOURCE)), ("trap", Trap()),
):
    check(f"top-level-source-{label}", lambda value=value: derive(source_raw=value),
          no_hash=True, no_callback=True)
for label, value in (
    ("none", None), ("int", 7), ("string", "x"), ("list", []),
    ("bytearray", bytearray(COMPONENT)), ("memoryview", memoryview(COMPONENT)),
    ("bytes-subclass", BytesSubclass(COMPONENT)), ("trap", Trap()),
):
    check(f"top-level-component-{label}", lambda value=value: derive(component_raw=value),
          error="COMPONENT_RECEIPT_BYTES_REQUIRED", no_hash=True, no_callback=True)


fd_after = len(os.listdir("/proc/self/fd")) if fd_before is not None else None
summary = {
    "schema": "project-om.cycle131.mapping-v18.retained-cycle130-safety.v1",
    "runtime_id": "/root/cycle131_mapping_v18",
    "target": {
        "pr": 59,
        "head": "c1fc80ef9f5a1882238cdf6245796ad5f81493a9",
        "tree": "a012cb5deff6299c0f9db5bce3b1d931066f6ce5",
        "manifest_blob": "64c2c4411caf4b12128e583cd711a4ac0be759b6",
    },
    "unicode": {"version": unicodedata.unidata_version, "cf_total": len(cf_codepoints)},
    "cases": len(rows),
    "matched": sum(bool(row["match"]) for row in rows),
    "unexpected_acceptance": sum(row["expected"] == "REJECT" and row["actual"] == "ACCEPT" for row in rows),
    "false_rejection": sum(row["expected"] == "ACCEPT" and row["actual"] != "ACCEPT" for row in rows),
    "untyped_errors": sum(row["actual"] == "UNTYPED_ERROR" for row in rows),
    "unexpected_hash_rows": sum(bool(row["no_hash_required"]) and bool(row["hash_events"]) for row in rows),
    "unexpected_callback_rows": sum(bool(row["no_callback_required"]) and int(row["callbacks"]) != 0 for row in rows),
    "classification_drift": sum(not bool(row["stable"]) for row in rows),
    "fd_delta": None if fd_before is None else fd_after - fd_before,
    "rows": rows,
}
RECEIPT.parent.mkdir(parents=True, exist_ok=True)
RECEIPT.write_bytes((json.dumps(summary, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode())
print(json.dumps({key: summary[key] for key in (
    "cases", "matched", "unexpected_acceptance", "false_rejection", "untyped_errors",
    "unexpected_hash_rows", "unexpected_callback_rows", "classification_drift", "fd_delta",
)}, sort_keys=True))
raise SystemExit(0 if summary["matched"] == summary["cases"] else 1)
