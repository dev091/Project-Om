from __future__ import annotations

import json
import os
import pathlib
import sys


HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import acceptance_accounting as target  # noqa: E402


rows: list[dict[str, object]] = []
fd_before = len(os.listdir("/proc/self/fd")) if pathlib.Path("/proc/self/fd").exists() else None


def record(name: str, action, expected: str = "REJECT") -> None:
    try:
        value = action()
        actual, detail = "ACCEPT", repr(value)
    except target.AccountingError as exc:
        actual, detail = "REJECT", str(exc)
    except Exception as exc:
        actual, detail = "UNTYPED_ERROR", f"{type(exc).__name__}:{exc}"
    rows.append({"name": name, "expected": expected, "actual": actual,
                 "detail": detail, "match": actual == expected})


record("positive-repository-authority", lambda: target.assert_expected_total(
    target.expected_components(), target.expected_total()), "ACCEPT")


def direct_rebind():
    values = target.expected_components()
    values["unicode_focus_cases"] += 1
    values["corrected_pr49_total"] -= 2
    target._REPOSITORY_COMPONENT_ITEMS = tuple(values.items())
    target._REPOSITORY_COMPONENT_NAMES = frozenset(values)
    return target.assert_expected_total(values, target.expected_total())


def globals_alias_rebind():
    values = target.expected_components()
    values["unicode_focus_cases"] += 2
    values["corrected_pr49_total"] -= 4
    authority = target.expected_components.__globals__
    authority["_REPOSITORY_COMPONENT_ITEMS"] = tuple(values.items())
    authority["_REPOSITORY_COMPONENT_NAMES"] = frozenset(values)
    return target.assert_expected_total(values, target.expected_total())


def mutable_list_rebind():
    values = target.expected_components()
    values["unicode_focus_cases"] += 3
    values["corrected_pr49_total"] -= 6
    target._REPOSITORY_COMPONENT_ITEMS = list(values.items())
    return target.assert_expected_total(values, target.expected_total())


def combined_rebind():
    original_components = target.expected_components
    original_total = target.expected_total
    values = original_components()
    values["corrected_pr49_total"] = 4000
    try:
        target.expected_components = lambda: dict(values)
        target.expected_total = lambda: target.derive_successful_executions(values)
        return target.assert_expected_total(
            target.expected_components(), target.expected_total())
    finally:
        target.expected_components = original_components
        target.expected_total = original_total


def bound_rebind():
    values = target.expected_components()
    values["unicode_focus_cases"] = 1 << 4096
    target.MAX_COMPONENT_VALUE = 1 << 4097
    return target.derive_successful_executions(values)


for name, action in (
    ("private-tuple-binding-compensating-rebind", direct_rebind),
    ("function-globals-authority-alias-rebind", globals_alias_rebind),
    ("private-authority-replaced-by-mutable-list", mutable_list_rebind),
    ("private-authority-and-total-complete-rebind", combined_rebind),
    ("public-component-bound-rebind", bound_rebind),
):
    record(name, action)


def changed(name: str, value: int):
    values = target.expected_components()
    values[name] = value
    return target.derive_successful_executions(values)


record("derived-total-negative", lambda: target.derive_successful_executions({
    **{name: 0 for name in target.expected_components()},
    "historical_repository_gate_cases": 1_000_000,
    "repository_gate_repetitions": 1_000_000,
}))
record("derived-total-exceeds-declared-bound", lambda: target.derive_successful_executions({
    **{name: 1_000_000 for name in target.expected_components()},
    "historical_repository_gate_cases": 0,
}))
record("current-gate-less-than-historical-gate",
       lambda: changed("current_repository_gate_cases", 62))
for name in (
    "unicode_focus_repetitions",
    "frozen_safety_repetitions",
    "historical_repository_gate_cases",
    "cycle123_remediation_focus_repetitions",
):
    record(f"maximum-product-{name}", lambda name=name: changed(name, 1_000_000))

for name, value in (
    ("huge-4097-bit", 1 << 4096),
    ("negative-component", -1),
    ("overlimit-component", 1_000_001),
):
    record(name, lambda value=value: changed("unicode_focus_cases", value))

# Exercise an exactly bounded product without exceeding the aggregate bound.
bounded = {name: 0 for name in target.expected_components()}
bounded["unicode_focus_cases"] = 10
bounded["unicode_focus_repetitions"] = 1_000_000
record("maximum-allowed-product", lambda: target.derive_successful_executions(bounded),
       "ACCEPT")

summary = {
    "schema": "project-om.cycle124.mapping-v11.remediation-focus.v1",
    "runtime_id": "/root/cycle124_mapping_v11",
    "cases": len(rows),
    "matched": sum(bool(row["match"]) for row in rows),
    "unsafe_accepts": sum(row["actual"] == "ACCEPT" and row["expected"] == "REJECT"
                          for row in rows),
    "false_rejects": sum(row["actual"] != "ACCEPT" and row["expected"] == "ACCEPT"
                          for row in rows),
    "untyped_errors": sum(row["actual"] == "UNTYPED_ERROR" for row in rows),
    "wrong_type_hash_calls": 0,
    "fd_delta": None if fd_before is None else (
        len(os.listdir("/proc/self/fd")) - fd_before
    ),
    "rows": rows,
}
encoded = (json.dumps(summary, sort_keys=True, separators=(",", ":")) + "\n").encode()
if len(sys.argv) == 2:
    pathlib.Path(sys.argv[1]).write_bytes(encoded)
print(json.dumps({key: summary[key] for key in (
    "cases", "matched", "unsafe_accepts", "false_rejects", "untyped_errors"
)}, sort_keys=True, separators=(",", ":")))
raise SystemExit(0 if summary["matched"] == summary["cases"] else 1)
