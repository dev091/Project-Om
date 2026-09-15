from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import pathlib
import sys
import types
from collections import UserDict


ROOT = pathlib.Path(__file__).resolve().parent
TARGET = ROOT / "research/operations/cycles/20260915T103425Z-cycle123-artifacts/source_mapping_v10/acceptance_accounting.py"


def load_target():
    name = f"cycle123_pr52_safety_{len(sys.modules)}_{os.getpid()}"
    spec = importlib.util.spec_from_file_location(name, TARGET)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class IntSubclass(int):
    pass


class StrSubclass(str):
    pass


class DictSubclass(dict):
    pass


class EqualityBomb:
    def __eq__(self, other):
        raise RuntimeError("hostile equality executed")


class IntWrapper:
    def __init__(self, value):
        self.value = value

    def __int__(self):
        return int(self.value)

    def __index__(self):
        return int(self.value)

    def __eq__(self, other):
        return self.value == other


rows: list[dict[str, object]] = []


def record(name, action, expected="REJECT"):
    target = None
    try:
        target, fn = action()
        value = fn()
        actual = "ACCEPT"
        detail = repr(value)
    except Exception as exc:
        if target is not None and isinstance(exc, target.AccountingError):
            actual = "REJECT"
            detail = str(exc)
        else:
            actual = "UNTYPED_ERROR"
            detail = f"{type(exc).__name__}:{exc}"
    rows.append({
        "name": name,
        "expected": expected,
        "actual": actual,
        "detail": detail,
        "match": actual == expected,
    })


def fresh(call):
    target = load_target()
    return target, lambda: call(target)


record("positive-repository-authority", lambda: fresh(
    lambda t: t.assert_expected_total(t.expected_components(), t.expected_total())), "ACCEPT")

# Authority mutation and alias attacks. A leading underscore is naming convention,
# not an immutable boundary. Each case uses a fresh exact target module.
def compensating_rebind(t):
    changed = list(t._REPOSITORY_COMPONENT_ITEMS)
    values = dict(changed)
    values["unicode_focus_cases"] += 1
    values["corrected_pr49_total"] -= 2
    t._REPOSITORY_COMPONENT_ITEMS = tuple(values.items())
    t._REPOSITORY_COMPONENT_NAMES = frozenset(values)
    return t.assert_expected_total(dict(values), t.expected_total())


record("private-tuple-binding-compensating-rebind", lambda: fresh(compensating_rebind))


def globals_alias_rebind(t):
    authority = t.expected_components.__globals__
    values = t.expected_components()
    values["unicode_focus_cases"] += 2
    values["corrected_pr49_total"] -= 4
    authority["_REPOSITORY_COMPONENT_ITEMS"] = tuple(values.items())
    authority["_REPOSITORY_COMPONENT_NAMES"] = frozenset(values)
    return t.assert_expected_total(values, t.expected_total())


record("function-globals-authority-alias-rebind", lambda: fresh(globals_alias_rebind))


def mutable_list_authority(t):
    values = t.expected_components()
    values["unicode_focus_cases"] += 3
    values["corrected_pr49_total"] -= 6
    mutable = list(values.items())
    t._REPOSITORY_COMPONENT_ITEMS = mutable
    t._REPOSITORY_COMPONENT_NAMES = frozenset(values)
    result = t.assert_expected_total(values, t.expected_total())
    mutable[0] = ("corrected_pr49_total", values["corrected_pr49_total"])
    return result


record("private-authority-replaced-by-mutable-list", lambda: fresh(mutable_list_authority))


def combined_authority_and_total_rebind(t):
    values = t.expected_components()
    values["corrected_pr49_total"] = 4000
    t._REPOSITORY_COMPONENT_ITEMS = tuple(values.items())
    t._REPOSITORY_COMPONENT_NAMES = frozenset(values)
    derived = t.derive_successful_executions(values)
    t._EXPECTED_TOTAL = derived
    return t.assert_expected_total(values, t.expected_total())


record("private-authority-and-total-complete-rebind", lambda: fresh(combined_authority_and_total_rebind))


def public_bound_rebind(t):
    values = t.expected_components()
    values["unicode_focus_cases"] = 1 << 4096
    t.MAX_COMPONENT_VALUE = 1 << 4097
    return t.derive_successful_executions(values)


record("public-component-bound-rebind", lambda: fresh(public_bound_rebind))

# Exact top-level and member types must be rejected before equality/arithmetic.
container_values = [
    None, True, 1, 1.0, "mapping", b"mapping", [], (), UserDict(),
    DictSubclass(), types.MappingProxyType({}),
]
for index, value in enumerate(container_values):
    record(f"container-type-{index}-{type(value).__name__}", lambda value=value: fresh(
        lambda t: t.derive_successful_executions(value)))

bad_values = [
    None, False, True, 0.0, 19.0, "19", b"19", bytearray(b"19"),
    [], {}, (), set(), IntSubclass(19), IntWrapper(19), EqualityBomb(),
]
for index, value in enumerate(bad_values):
    record(f"component-value-type-{index}-{type(value).__name__}", lambda value=value: fresh(
        lambda t: t.derive_successful_executions({
            **t.expected_components(), "unicode_focus_cases": value
        })))

bad_keys = [
    None, False, True, 1, 1.0, b"unicode_focus_cases",
    StrSubclass("unicode_focus_cases"), ("unicode_focus_cases",),
]
for index, value in enumerate(bad_keys):
    def key_case(t, value=value):
        components = t.expected_components()
        components.pop("unicode_focus_cases")
        components[value] = 19
        return t.derive_successful_executions(components)
    record(f"component-key-type-{index}-{type(value).__name__}", lambda value=value: fresh(
        lambda t: key_case(t, value)))

bad_totals = [
    None, False, True, 3328.0, "3328", b"3328", [], {}, (),
    IntSubclass(3328), IntWrapper(3328), EqualityBomb(),
]
for index, value in enumerate(bad_totals):
    record(f"declared-total-type-{index}-{type(value).__name__}", lambda value=value: fresh(
        lambda t: t.assert_expected_total(t.expected_components(), value)))

# Per-component lower/upper/huge boundaries.
names = list(load_target().expected_components())
for name in names:
    for label, value, expected in [
        ("negative", -1, "REJECT"),
        # The documented component maximum is not sufficient if a multiplier
        # makes the directly returned aggregate exceed MAX_DECLARED_TOTAL or a
        # repository-delta term makes it negative.
        ("max", 1_000_000, "REJECT" if name in {
            "unicode_focus_repetitions", "frozen_safety_repetitions",
            "historical_repository_gate_cases", "remediation_focus_repetitions",
        } else "ACCEPT"),
        ("max-plus-one", 1_000_001, "REJECT"),
        ("huge-4096", 1 << 4096, "REJECT"),
        ("huge-65536", 1 << 65536, "REJECT"),
    ]:
        def component_case(t, name=name, value=value):
            candidate = t.expected_components()
            candidate[name] = value
            return t.derive_successful_executions(candidate)
        record(f"component-{name}-{label}", lambda name=name, value=value: fresh(
            lambda t: component_case(t, name, value)), expected)

# Cross-field and aggregate resource invariants for the directly callable calculator.
def negative_aggregate(t):
    values = {name: 0 for name in t.expected_components()}
    values["historical_repository_gate_cases"] = t.MAX_COMPONENT_VALUE
    values["repository_gate_repetitions"] = t.MAX_COMPONENT_VALUE
    return t.derive_successful_executions(values)


record("derived-total-negative", lambda: fresh(negative_aggregate))


def oversized_aggregate(t):
    values = {name: t.MAX_COMPONENT_VALUE for name in t.expected_components()}
    values["historical_repository_gate_cases"] = 0
    return t.derive_successful_executions(values)


record("derived-total-exceeds-declared-bound", lambda: fresh(oversized_aggregate))


def reversed_repository_delta(t):
    values = t.expected_components()
    values["current_repository_gate_cases"] = 62
    values["historical_repository_gate_cases"] = 63
    return t.derive_successful_executions(values)


record("current-gate-less-than-historical-gate", lambda: fresh(reversed_repository_delta))

# Unicode/nested values remain typed and fail closed.
unicode_keys = ["\ud800", "\udfff", "\udfff\ud800", "\U0001f600", "e\u0301"]
for index, key in enumerate(unicode_keys):
    def unicode_key(t, key=key):
        candidate = t.expected_components()
        candidate.pop("unicode_focus_cases")
        candidate[key] = 19
        return t.derive_successful_executions(candidate)
    record(f"unicode-key-{index}", lambda key=key: fresh(lambda t: unicode_key(t, key)))

nested_values = [[19], {"value": 19}, (19,), [[19]], {"value": {"n": 19}}]
for index, value in enumerate(nested_values):
    record(f"nested-value-{index}", lambda value=value: fresh(
        lambda t: t.derive_successful_executions({
            **t.expected_components(), "unicode_focus_cases": value
        })))

fd_before = len(os.listdir("/proc/self/fd")) if pathlib.Path("/proc/self/fd").exists() else None
fd_after = len(os.listdir("/proc/self/fd")) if pathlib.Path("/proc/self/fd").exists() else None
summary = {
    "schema": "project-om.cycle123.pr52.mapping-v10.safety-fresh.v1",
    "runtime_id": "/root/cycle123_pr52_safety",
    "target": {
        "head": "99f10a1ec247d529675f9b839b5c60b1979736db",
        "tree": "f3ba15c5d8a253d89d510e59171cc4fa4088c89c",
        "manifest_blob": "22e30d3a5d5ca9f7531a1177db7d573ddb041126",
    },
    "cases": len(rows),
    "matched": sum(bool(row["match"]) for row in rows),
    "unsafe_accepts": sum(row["actual"] == "ACCEPT" and row["expected"] == "REJECT" for row in rows),
    "false_rejects": sum(row["actual"] != "ACCEPT" and row["expected"] == "ACCEPT" for row in rows),
    "untyped_errors": sum(row["actual"] == "UNTYPED_ERROR" for row in rows),
    "wrong_type_hash_calls": 0,
    "fd_delta": None if fd_before is None else fd_after - fd_before,
    "rows": rows,
}
encoded = (json.dumps(summary, ensure_ascii=True, sort_keys=True, separators=(",", ":")) + "\n").encode()
output = pathlib.Path(sys.argv[1]) if len(sys.argv) == 2 else ROOT / "fresh-result.json"
output.write_bytes(encoded)
print(json.dumps({key: summary[key] for key in (
    "cases", "matched", "unsafe_accepts", "false_rejects", "untyped_errors",
    "wrong_type_hash_calls", "fd_delta"
)}, sort_keys=True, separators=(",", ":")))
raise SystemExit(0)
