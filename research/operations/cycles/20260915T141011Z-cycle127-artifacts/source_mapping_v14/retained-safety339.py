from __future__ import annotations

import collections
import decimal
import fractions
import importlib.util
import json
import math
import os
import pathlib
import sys
import types

ROOT = pathlib.Path(__file__).resolve().parents[5] if "research" in pathlib.Path(__file__).parts else pathlib.Path(__file__).resolve().parent
TARGET_PATH = ROOT / "research/operations/cycles/20260915T110924Z-cycle124-artifacts/source_mapping_v11/acceptance_accounting.py"
if TARGET_PATH.exists():
    spec = importlib.util.spec_from_file_location("cycle124_mapping_v11_target", TARGET_PATH)
    assert spec is not None and spec.loader is not None
    target = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(target)
else:
    import acceptance_accounting as target


class IntSubclass(int):
    pass


class StrSubclass(str):
    pass


class HostileEq:
    __hash__ = object.__hash__

    def __eq__(self, other):
        raise RuntimeError("hostile equality invoked")


rows = []
fd_before = len(os.listdir("/proc/self/fd")) if pathlib.Path("/proc/self/fd").exists() else None


def record(name, action, expected="REJECT"):
    try:
        value = action()
        actual, detail = "ACCEPT", repr(value)
    except target.AccountingError as exc:
        actual, detail = "REJECT", str(exc)
    except Exception as exc:
        actual, detail = "UNTYPED_ERROR", f"{type(exc).__name__}:{exc}"
    rows.append({
        "name": name,
        "expected": expected,
        "actual": actual,
        "detail": detail,
        "match": actual == expected,
    })


def changed(name, value):
    candidate = target.expected_components()
    candidate[name] = value
    return target.derive_successful_executions(candidate)


def asserted_changed(name, value, declared=3378):
    candidate = target.expected_components()
    candidate[name] = value
    return target.assert_expected_total(candidate, declared)


record("positive-authority", lambda: target.assert_expected_total(
    target.expected_components(), target.expected_total()), "ACCEPT")
record("positive-derive", lambda: target.derive_successful_executions(
    target.expected_components()), "ACCEPT")
record("positive-fresh-copy", lambda: (
    target.expected_components().__setitem__("corrected_pr49_total", 0),
    target.assert_expected_total(target.expected_components(), 3378),
)[1], "ACCEPT")
zero = {name: 0 for name in target.expected_components()}
record("positive-zero-derived-calculator", lambda: target.derive_successful_executions(
    dict(zero)), "ACCEPT")
bounded = dict(zero)
bounded["unicode_focus_cases"] = 10
bounded["unicode_focus_repetitions"] = 1_000_000
record("positive-exact-product-bound", lambda: target.derive_successful_executions(
    bounded), "ACCEPT")
equal_gates = dict(zero)
equal_gates["historical_repository_gate_cases"] = 1_000_000
equal_gates["current_repository_gate_cases"] = 1_000_000
equal_gates["repository_gate_repetitions"] = 1_000_000
record("positive-zero-gate-delta-at-scalar-bounds",
       lambda: target.derive_successful_executions(equal_gates), "ACCEPT")

base = target.expected_components()
for index, container in enumerate((
    None,
    [],
    tuple(base.items()),
    collections.UserDict(base),
    collections.OrderedDict(base),
    types.MappingProxyType(base),
)):
    record(f"container-type-{index}",
           lambda container=container: target.derive_successful_executions(container))

for name in tuple(base):
    candidate = dict(base)
    candidate.pop(name)
    record(f"missing-key-{name}",
           lambda candidate=candidate: target.derive_successful_executions(candidate))
for index, key in enumerate(("extra", "", " extra", "EXTRA")):
    candidate = dict(base)
    candidate[key] = 0
    record(f"extra-key-{index}",
           lambda candidate=candidate: target.derive_successful_executions(candidate))

first_name = next(iter(base))
for index, key in enumerate((True, False, 0, 1.0, b"x", StrSubclass(first_name),
                             ("x",), None, HostileEq())):
    candidate = dict(base)
    candidate.pop(first_name)
    candidate[key] = base[first_name]
    record(f"key-type-{index}",
           lambda candidate=candidate: target.derive_successful_executions(candidate))

wrong_values = (
    True, False, 1.0, -0.0, float("nan"), float("inf"), IntSubclass(2),
    decimal.Decimal(2), fractions.Fraction(2), "2", b"2", bytearray(b"2"),
    memoryview(b"2"), None, [], {}, HostileEq(),
)
for name in tuple(base):
    for index, value in enumerate(wrong_values):
        record(f"value-type-{name}-{index}",
               lambda name=name, value=value: changed(name, value))
    for label, value in (
        ("negative", -1),
        ("over-limit", 1_000_001),
        ("huge-4097-bit", 1 << 4096),
    ):
        record(f"value-bound-{name}-{label}",
               lambda name=name, value=value: changed(name, value))

for index, value in enumerate(wrong_values):
    record(f"declared-type-{index}", lambda value=value:
           target.assert_expected_total(target.expected_components(), value))
for label, value in (
    ("negative", -1),
    ("over-limit", 10_000_001),
    ("huge-4097-bit", 1 << 4096),
):
    record(f"declared-bound-{label}", lambda value=value:
           target.assert_expected_total(target.expected_components(), value))

for name, original in base.items():
    for delta in (-1, 1):
        replacement = original + delta
        if replacement < 0:
            replacement = original + 1
        candidate = dict(base)
        candidate[name] = replacement
        derived = target.derive_successful_executions(candidate)
        record(f"authority-mutation-{name}-{delta}", lambda candidate=candidate,
               derived=derived: target.assert_expected_total(candidate, derived))

for current, historical in ((62, 63), (0, 1), (1, 1_000_000), (999_999, 1_000_000)):
    candidate = dict(base)
    candidate["current_repository_gate_cases"] = current
    candidate["historical_repository_gate_cases"] = historical
    record(f"gate-regression-{current}-{historical}",
           lambda candidate=candidate: target.derive_successful_executions(candidate))

for left_name, right_name in (
    ("unicode_focus_cases", "unicode_focus_repetitions"),
    ("frozen_safety_cases", "frozen_safety_repetitions"),
    ("cycle123_remediation_focus_cases", "cycle123_remediation_focus_repetitions"),
    ("cycle124_remediation_focus_cases", "cycle124_remediation_focus_repetitions"),
):
    for left, right in ((11, 1_000_000), (1_000_000, 11)):
        candidate = dict(zero)
        candidate[left_name] = left
        candidate[right_name] = right
        record(f"product-overflow-{left_name}-{left}-{right}",
               lambda candidate=candidate: target.derive_successful_executions(candidate))
for delta, repetitions in ((11, 1_000_000), (1_000_000, 11)):
    candidate = dict(zero)
    candidate["current_repository_gate_cases"] = delta
    candidate["repository_gate_repetitions"] = repetitions
    record(f"gate-product-overflow-{delta}-{repetitions}",
           lambda candidate=candidate: target.derive_successful_executions(candidate))

aggregate = dict(zero)
aggregate["corrected_pr49_total"] = 1_000_000
aggregate["unicode_focus_cases"] = 10
aggregate["unicode_focus_repetitions"] = 1_000_000
record("aggregate-overflow-after-valid-product",
       lambda: target.derive_successful_executions(aggregate))

for label, candidate in (
    ("shallow-copy-compensation", {**base, "corrected_pr49_total": 2712,
                                    "unicode_focus_cases": 20}),
    ("gate-delta-compensation", {**base, "corrected_pr49_total": 2716,
                                 "current_repository_gate_cases": 78}),
    ("case-repeat-compensation", {**base, "unicode_focus_cases": 38,
                                  "unicode_focus_repetitions": 1}),
):
    derived = target.derive_successful_executions(candidate)
    record(label, lambda candidate=candidate, derived=derived:
           target.assert_expected_total(candidate, derived))

summary = {
    "schema": "project-om.cycle124.mapping-v11.safety-recovery.v1",
    "runtime_id": "/root/cycle124_pr53_safety_recovery",
    "target_head": "278b843247d524af97f51f78a183d32fe0c81f9b",
    "target_tree": "bbc87f2ee96e994276706670c898013a0c3a5544",
    "cases": len(rows),
    "matched": sum(row["match"] for row in rows),
    "unsafe_accepts": sum(row["expected"] == "REJECT" and row["actual"] == "ACCEPT"
                          for row in rows),
    "false_rejects": sum(row["expected"] == "ACCEPT" and row["actual"] != "ACCEPT"
                         for row in rows),
    "untyped_errors": sum(row["actual"] == "UNTYPED_ERROR" for row in rows),
    "fd_delta": None if fd_before is None else len(os.listdir("/proc/self/fd")) - fd_before,
    "rows": rows,
}
encoded = (json.dumps(summary, sort_keys=True, separators=(",", ":")) + "\n").encode()
if len(sys.argv) != 2:
    raise SystemExit("usage: fresh_safety.py RECEIPT")
pathlib.Path(sys.argv[1]).write_bytes(encoded)
print(json.dumps({k: summary[k] for k in (
    "cases", "matched", "unsafe_accepts", "false_rejects", "untyped_errors", "fd_delta"
)}, sort_keys=True))
raise SystemExit(0 if summary["matched"] == summary["cases"] else 1)

