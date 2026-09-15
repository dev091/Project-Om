from __future__ import annotations

import ast
import hashlib
import importlib.util
import itertools
import json
import pathlib
import random
import sys


if len(sys.argv) != 4:
    raise SystemExit("usage: retained-cycle130-metrology104.py REPOSITORY_ROOT HISTORICAL_TESTS OUTPUT")
WORK = pathlib.Path(__file__).resolve().parent
TARGET = pathlib.Path(sys.argv[1]).resolve()
HISTORICAL_TESTS = pathlib.Path(sys.argv[2]).resolve()
PAYLOAD = TARGET / (
    "research/operations/cycles/20260915T185823Z-cycle130-artifacts/"
    "source_mapping_v17"
)
COUNT_PATH = TARGET / (
    "research/operations/cycles/20260915T200940Z-cycle131-artifacts/"
    "source_mapping_v18/count_provenance.py"
)
SOURCE_PATH = TARGET / (
    "research/operations/cycles/20260915T155556Z-cycle128-artifacts/"
    "source_mapping_v15/retained-mapping-run-1.txt"
)
V18 = TARGET / (
    "research/operations/cycles/20260915T200940Z-cycle131-artifacts/"
    "source_mapping_v18"
)
SPEC = importlib.util.spec_from_file_location("fresh_c130_count", COUNT_PATH)
assert SPEC and SPEC.loader
counting = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(counting)


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def compact(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


source_raw = SOURCE_PATH.read_bytes()
component_raw = (V18 / "retained-components-receipt.json").read_bytes()
inventory_raw = (V18 / "test-inventory.json").read_bytes()
receipts = [(V18 / f"repository-gate-receipt-{i}.json").read_bytes() for i in (1, 2)]
logs = [(V18 / f"repository-gate-run-{i}.txt").read_bytes() for i in (1, 2)]


def pairs() -> list[tuple[bytes, bytes]]:
    return [(receipts[0], logs[0]), (receipts[1], logs[1])]


def mutate(raw: bytes, field: str, value: object) -> bytes:
    item = json.loads(raw)
    item[field] = value
    return compact(item)


rows: list[dict[str, object]] = []


def accept(name: str, action, expected: object) -> None:
    try:
        actual = action()
        matched = actual == expected
        rows.append({"name": name, "expected": expected, "actual": actual, "match": matched})
    except Exception as exc:  # measurement boundary: record, never mask
        rows.append({
            "name": name, "expected": expected, "actual": type(exc).__name__,
            "detail": str(exc), "match": False, "untyped": not isinstance(exc, counting.CountProvenanceError),
        })


def reject(name: str, action, code: str) -> None:
    try:
        actual = action()
        rows.append({"name": name, "expected_error": code, "actual": actual, "match": False})
    except counting.CountProvenanceError as exc:
        rows.append({
            "name": name, "expected_error": code, "actual_error": str(exc),
            "match": str(exc) == code, "untyped": False,
        })
    except Exception as exc:  # measurement boundary: untyped failure is a defect
        rows.append({
            "name": name, "expected_error": code, "actual_error": type(exc).__name__,
            "detail": str(exc), "match": False, "untyped": True,
        })


expected_accounting = {
    "candidate_head": "32f9acc6dcaff0cb848fc7e28f4b3b1bcc7cd4ac",
    "candidate_tree": "45d87346493ef80c62ebe0fb33aafc67415e0748",
    "component_executions": 3472,
    "observed_assertions": 4158,
    "repository_gate_cases": 143,
    "repository_gate_repetitions": 2,
}
accept("positive-accounting", lambda: counting.derive_accounting(component_raw, source_raw, inventory_raw, pairs()), expected_accounting)
accept("pair-order-permutation", lambda: counting.derive_accounting(component_raw, source_raw, inventory_raw, list(reversed(pairs()))), expected_accounting)
accept("canonical-log-positive", lambda: counting.parse_repository_gate_count(logs[0]), 143)
historical_test_count = sum(
    1
    for path in sorted(HISTORICAL_TESTS.glob("test_*.py"))
    for node in ast.walk(ast.parse(path.read_bytes()))
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    and node.name.startswith("test_")
)
accept("bound-tests-static-count", lambda: historical_test_count, 143)
accept("sealed-count-corrected", lambda: historical_test_count == 143, True)
accept(
    "corrected-accounting-from-bound-count",
    lambda: {"component_executions": 3312 + (historical_test_count - 63) * 2,
             "observed_assertions": 3872 + historical_test_count * 2},
    {"component_executions": 3472, "observed_assertions": 4158},
)


bad_logs = {
    "not-ok": logs[0].replace(b"\nOK\n", b"\nNOT OK\n"),
    "failed-after-ok": logs[0].replace(b"\nOK\n", b"\nOK\nFAILED (failures=1)\n"),
    "duplicate-ok": logs[0].replace(b"\nOK\n", b"\nOK\nOK\n"),
    "nonzero-exit": logs[0].replace(b"exit_code=0", b"exit_code=1"),
    "crlf": logs[0].replace(b"\n", b"\r\n"),
    "prefix": b"prefix\n" + logs[0],
    "suffix": logs[0] + b"suffix\n",
    "duplicate-transcript": logs[0] + logs[0],
    "extra-count": logs[0] + b"Ran 143 tests in $ELAPSED\n",
    "missing-dashes": logs[0].split(b"\n", 1)[1],
    "empty": b"",
    "too-large": b"x" * (counting.MAX_DOCUMENT_BYTES + 1),
}
for name, raw in bad_logs.items():
    code = "LOG_BYTES_OUT_OF_RANGE" if name in {"empty", "too-large"} else "GATE_LOG_FORMAT_MISMATCH"
    reject(f"transcript-{name}", lambda raw=raw: counting.parse_repository_gate_count(raw), code)


class ListSubclass(list):
    pass


class TupleSubclass(tuple):
    pass


class BytesSubclass(bytes):
    pass


for name, value in {
    "outer-tuple": tuple(pairs()), "outer-subclass": ListSubclass(pairs()),
    "outer-empty": [], "outer-one": pairs()[:1], "outer-three": pairs() + [pairs()[0]],
    "outer-none": None,
}.items():
    reject(f"pair-set-{name}", lambda value=value: counting.derive_accounting(component_raw, source_raw, inventory_raw, value), "GATE_PAIR_SET_MISMATCH")
for name, value, code in (
    ("scalar", 0, "GATE_PAIR_TUPLE_REQUIRED"),
    ("none", None, "GATE_PAIR_TUPLE_REQUIRED"),
    ("list", [receipts[0], logs[0]], "GATE_PAIR_TUPLE_REQUIRED"),
    ("tuple-subclass", TupleSubclass((receipts[0], logs[0])), "GATE_PAIR_TUPLE_REQUIRED"),
    ("zero", tuple(), "GATE_PAIR_CARDINALITY_MISMATCH"),
    ("one", (receipts[0],), "GATE_PAIR_CARDINALITY_MISMATCH"),
    ("three", (receipts[0], logs[0], b"x"), "GATE_PAIR_CARDINALITY_MISMATCH"),
):
    reject(f"pair-{name}", lambda value=value: counting.derive_accounting(component_raw, source_raw, inventory_raw, [value, pairs()[1]]), code)
for name, value in (
    ("bytearray", bytearray(receipts[0])), ("memoryview", memoryview(receipts[0])),
    ("subclass", BytesSubclass(receipts[0])), ("string", "receipt"),
):
    reject(f"receipt-type-{name}", lambda value=value: counting.derive_accounting(component_raw, source_raw, inventory_raw, [(value, logs[0]), pairs()[1]]), "GATE_RECEIPT_BYTES_REQUIRED")
for name, value in (
    ("bytearray", bytearray(logs[0])), ("memoryview", memoryview(logs[0])),
    ("subclass", BytesSubclass(logs[0])), ("string", "log"),
):
    reject(f"log-type-{name}", lambda value=value: counting.derive_accounting(component_raw, source_raw, inventory_raw, [(receipts[0], value), pairs()[1]]), "LOG_BYTES_REQUIRED")


mutations = (
    ("candidate-head", "candidate_head", "0" * 40, "CANDIDATE_HEAD_AUTHORITY_MISMATCH"),
    ("candidate-tree", "candidate_tree", "0" * 40, "CANDIDATE_TREE_AUTHORITY_MISMATCH"),
    ("execution-commit", "execution_source_commit", "0" * 40, "EXECUTION_SOURCE_COMMIT_AUTHORITY_MISMATCH"),
    ("execution-tree", "execution_source_tree", "0" * 40, "EXECUTION_SOURCE_TREE_AUTHORITY_MISMATCH"),
    ("command", "command", "python3 -m unittest -q", "COMMAND_MISMATCH"),
    ("command-hash", "command_sha256", "0" * 64, "COMMAND_IDENTITY_MISMATCH"),
    ("target-path", "command_target_path", "tests/test_fake.py", "COMMAND_TARGET_PATH_MISMATCH"),
    ("tests-tree", "command_target_git_tree_sha1", "0" * 40, "COMMAND_TARGET_GIT_TREE_SHA1_AUTHORITY_MISMATCH"),
    ("run", "run_id", "cycle129-repository-gate-3", "RUN_ID_MISMATCH"),
    ("log-path", "log_path", "forged.txt", "LOG_PATH_MISMATCH"),
    ("log-bytes", "log_bytes", 115, "LOG_IDENTITY_MISMATCH"),
    ("log-sha256", "log_sha256", "0" * 64, "LOG_IDENTITY_MISMATCH"),
    ("log-git-blob", "log_git_blob_sha1", "0" * 40, "LOG_IDENTITY_MISMATCH"),
    ("declared-count", "declared_tests", 125, "GATE_RECEIPT_COUNT_MISMATCH"),
    ("passed-count", "passed_tests", 125, "GATE_RECEIPT_COUNT_MISMATCH"),
    ("exit", "exit_code", 1, "GATE_RECEIPT_COUNT_MISMATCH"),
)
for name, field, value, code in mutations:
    changed = pairs()
    changed[0] = (mutate(receipts[0], field, value), logs[0])
    reject(f"mutation-{name}", lambda changed=changed: counting.derive_accounting(component_raw, source_raw, inventory_raw, changed), code)


changed_log = logs[0].replace(b"143", b"144")
changed_receipt = json.loads(receipts[1])
changed_receipt.update({
    "declared_tests": 144, "passed_tests": 144, "log_bytes": len(changed_log),
    "log_sha256": sha256(changed_log), "log_git_blob_sha1": git_blob(changed_log),
})
reject(
    "count-conflict",
    lambda: counting.derive_accounting(component_raw, source_raw, inventory_raw, [pairs()[0], (compact(changed_receipt), changed_log)]),
    "GATE_RECEIPT_COUNT_MISMATCH",
)
reject(
    "duplicate-run",
    lambda: counting.derive_accounting(component_raw, source_raw, inventory_raw, [pairs()[0], pairs()[0]]),
    "GATE_RUN_ID_DUPLICATE",
)


manifest = json.loads((PAYLOAD / "artifact-manifest.json").read_bytes())
entries = manifest["payloads"]


def root_preimage(items: list[dict[str, object]]) -> bytes:
    return b"".join(compact(item) for item in sorted(items, key=lambda x: str(x["path"]).encode("utf-8")))


preimage = root_preimage(entries)
accept("root-count", lambda: len(entries), 14)
accept("root-preimage-bytes", lambda: len(preimage), 3602)
accept("root-sha256", lambda: sha256(preimage), "3f50adaea1e0e8ea153961498b39c8bfbc1aff0233a4212d4c07024018fc278d")
whole_line = b"".join(sorted(compact(item) for item in entries))
accept("path-order-differs-from-whole-line-order", lambda: whole_line != preimage, True)
accept("lf-framing", lambda: len(preimage.splitlines(keepends=True)) == 14 and all(x.endswith(b"\n") for x in preimage.splitlines(keepends=True)), True)
for seed in range(32):
    shuffled = list(entries)
    random.Random(seed).shuffle(shuffled)
    accept(f"entry-permutation-{seed:02d}", lambda shuffled=shuffled: sha256(root_preimage(shuffled)), sha256(preimage))
for index, field in itertools.product((0, len(entries) - 1), ("bytes", "git_blob_sha1", "path", "sha256")):
    changed = [dict(x) for x in entries]
    if field == "bytes":
        changed[index][field] = int(changed[index][field]) + 1
    elif field == "path":
        changed[index][field] = str(changed[index][field]) + ".mutated"
    else:
        changed[index][field] = "0" * len(str(changed[index][field]))
    accept(f"entry-mutation-{index}-{field}", lambda changed=changed: sha256(root_preimage(changed)) != sha256(preimage), True)
accept("framing-mutation-extra-lf", lambda: sha256(preimage + b"\n") != sha256(preimage), True)
accept("framing-mutation-missing-lf", lambda: sha256(preimage[:-1]) != sha256(preimage), True)


failed = sum(not bool(row["match"]) for row in rows)
untyped = sum(bool(row.get("untyped")) for row in rows)
summary = {
    "schema": "project-om.cycle131.mapping-v18.retained-cycle130-metrology.v1",
    "cases": len(rows),
    "matched": len(rows) - failed,
    "mismatches": failed,
    "untyped_errors": untyped,
    "rows": rows,
}
pathlib.Path(sys.argv[3]).write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
print(json.dumps({key: value for key, value in summary.items() if key != "rows"}, sort_keys=True))
raise SystemExit(0 if failed == 0 and untyped == 0 else 1)
