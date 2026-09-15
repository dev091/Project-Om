from __future__ import annotations

import copy
import json
import pathlib
import sys


HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import acceptance_accounting as target  # noqa: E402


rows: list[dict[str, object]] = []


def record(name: str, function, expected: str) -> None:
    try:
        value = function()
        actual = "ACCEPT"
        detail = str(value)
    except target.AccountingError as exc:
        actual = str(exc)
        detail = str(exc)
    except Exception as exc:
        actual = "UNTYPED_ERROR"
        detail = f"{type(exc).__name__}:{exc}"
    rows.append({"name": name, "expected": expected, "actual": actual,
                 "detail": detail, "match": actual == expected})


record("exact-components", lambda: target.assert_expected_total(
    copy.deepcopy(target.EXPECTED_COMPONENTS), 3276), "ACCEPT")
record("hardcoded-3272", lambda: target.assert_expected_total(
    copy.deepcopy(target.EXPECTED_COMPONENTS), 3272), "AGGREGATE_MISMATCH")
record("bool-total", lambda: target.assert_expected_total(
    copy.deepcopy(target.EXPECTED_COMPONENTS), True), "DECLARED_TOTAL_INTEGER_REQUIRED")
record("dict-subclass", lambda: target.derive_successful_executions(
    type("D", (dict,), {})(target.EXPECTED_COMPONENTS)), "COMPONENTS_DICT_REQUIRED")
record("missing-component", lambda: target.derive_successful_executions({
    key: value for key, value in target.EXPECTED_COMPONENTS.items()
    if key != "current_repository_gate_cases"
}), "COMPONENT_SET_MISMATCH")
record("extra-component", lambda: target.derive_successful_executions({
    **target.EXPECTED_COMPONENTS, "unbound": 1
}), "COMPONENT_SET_MISMATCH")
for name in target.EXPECTED_COMPONENTS:
    changed = copy.deepcopy(target.EXPECTED_COMPONENTS)
    changed[name] += 1
    record(f"mismatch-{name}", lambda changed=changed: target.assert_expected_total(
        changed, 3276), "COMPONENT_VALUE_MISMATCH")
wrong_type = copy.deepcopy(target.EXPECTED_COMPONENTS)
wrong_type["unicode_focus_cases"] = True
record("bool-component", lambda: target.derive_successful_executions(wrong_type),
       "EXACT_COMPONENT_TYPES_REQUIRED")
negative = copy.deepcopy(target.EXPECTED_COMPONENTS)
negative["unicode_focus_cases"] = -1
record("negative-component", lambda: target.derive_successful_executions(negative),
       "NONNEGATIVE_COMPONENT_REQUIRED")

summary = {
    "schema_version": "project-om.cycle121-mapping-v9-accounting-focus.v1",
    "cases": len(rows),
    "matched": sum(row["match"] for row in rows),
    "untyped_errors": sum(row["actual"] == "UNTYPED_ERROR" for row in rows),
    "rows": rows,
}
encoded = (json.dumps(summary, sort_keys=True, separators=(",", ":")) + "\n").encode()
if len(sys.argv) == 2:
    pathlib.Path(sys.argv[1]).write_bytes(encoded)
print(json.dumps({key: summary[key] for key in ("cases", "matched", "untyped_errors")},
                 sort_keys=True, separators=(",", ":")))
raise SystemExit(0 if summary["matched"] == summary["cases"] else 1)
