from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
TARGET = ROOT / "research/operations/cycles/20260915T110924Z-cycle124-artifacts/source_mapping_v11/acceptance_accounting.py"
SPEC = importlib.util.spec_from_file_location("cycle124_pr53_target", TARGET)
assert SPEC is not None and SPEC.loader is not None
target = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(target)

rows: list[dict[str, object]] = []

def run(name, fn, expected="REJECT"):
    try:
        value = fn()
        actual, detail = "ACCEPT", repr(value)
    except target.AccountingError as exc:
        actual, detail = "REJECT", str(exc)
    except Exception as exc:
        actual, detail = "UNTYPED_ERROR", f"{type(exc).__name__}:{exc}"
    rows.append({"name": name, "expected": expected, "actual": actual,
                 "detail": detail, "match": actual == expected})

run("positive-exact", lambda: target.assert_expected_total(target.expected_components(), 3378), "ACCEPT")
run("fresh-copy", lambda: target.expected_components() is not target.expected_components(), "ACCEPT")

def global_rebind():
    values = target.expected_components()
    values["corrected_pr49_total"] += 2
    values["unicode_focus_cases"] -= 1
    target.EXPECTED_COMPONENTS = values
    target.MAX_COMPONENT_VALUE = 1 << 5000
    target.EXPECTED_TOTAL = target.derive_successful_executions(values)
    return target.assert_expected_total(values, target.EXPECTED_TOTAL)
run("module-global-rebind", global_rebind)

def changed(name, value):
    values = target.expected_components()
    values[name] = value
    return target.derive_successful_executions(values)

for name, value in (("negative", -1), ("bool", True), ("float", 19.0),
                    ("huge-4097-bit", 1 << 4096), ("over-scalar", 1_000_001)):
    run(name, lambda value=value: changed("unicode_focus_cases", value))
run("reversed-gate", lambda: changed("current_repository_gate_cases", 62))
for field in ("unicode_focus_repetitions", "frozen_safety_repetitions",
              "cycle123_remediation_focus_repetitions", "cycle124_remediation_focus_repetitions"):
    run("product-bound-" + field, lambda field=field: changed(field, 1_000_000))

def exactly_bounded():
    values = {name: 0 for name in target.expected_components()}
    values["unicode_focus_cases"] = 10
    values["unicode_focus_repetitions"] = 1_000_000
    return target.derive_successful_executions(values)
run("exact-product-bound", exactly_bounded, "ACCEPT")

def aggregate_bound():
    values = {name: 1_000_000 for name in target.expected_components()}
    values["historical_repository_gate_cases"] = 0
    return target.derive_successful_executions(values)
run("aggregate-or-product-bound", aggregate_bound)
run("declared-bool", lambda: target.assert_expected_total(target.expected_components(), True))
run("declared-huge", lambda: target.assert_expected_total(target.expected_components(), 1 << 4096))
run("missing-field", lambda: target.derive_successful_executions({k:v for k,v in target.expected_components().items() if k != "current_repository_gate_cases"}))
run("extra-field", lambda: target.derive_successful_executions({**target.expected_components(), "extra": 0}))
run("dict-subclass", lambda: target.derive_successful_executions(type("D", (dict,), {})(target.expected_components())))
run("tuple-input", lambda: target.derive_successful_executions(tuple(target.expected_components().items())))
run("repeat-positive", lambda: [target.assert_expected_total(target.expected_components(), 3378) for _ in range(100)], "ACCEPT")

fd_before = len(os.listdir("/proc/self/fd")) if pathlib.Path("/proc/self/fd").exists() else None
for _ in range(1000):
    target.assert_expected_total(target.expected_components(), 3378)
fd_after = len(os.listdir("/proc/self/fd")) if fd_before is not None else None
leaks = [row["detail"] for row in rows if any(token in str(row["detail"]) for token in (str(ROOT), sys.executable, "/tmp/", "/workspace/"))]
summary = {
    "schema": "project-om.cycle124.pr53-metrology-fresh.v1",
    "target_commit": "278b843247d524af97f51f78a183d32fe0c81f9b",
    "target_tree": "bbc87f2ee96e994276706670c898013a0c3a5544",
    "python": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
    "cases": len(rows), "matched": sum(bool(r["match"]) for r in rows),
    "unsafe_accepts": sum(r["actual"] == "ACCEPT" and r["expected"] == "REJECT" for r in rows),
    "false_rejects": sum(r["actual"] != "ACCEPT" and r["expected"] == "ACCEPT" for r in rows),
    "untyped_errors": sum(r["actual"] == "UNTYPED_ERROR" for r in rows),
    "fd_delta": None if fd_before is None else fd_after - fd_before,
    "host_path_leaks": len(leaks),
    "rows": rows,
}
encoded = (json.dumps(summary, sort_keys=True, separators=(",", ":")) + "\n").encode()
pathlib.Path(sys.argv[1]).write_bytes(encoded)
print(json.dumps({k: summary[k] for k in ("cases", "matched", "unsafe_accepts", "false_rejects", "untyped_errors", "fd_delta", "host_path_leaks")}, sort_keys=True))
raise SystemExit(0 if summary["matched"] == summary["cases"] and summary["fd_delta"] == 0 and not leaks else 1)
