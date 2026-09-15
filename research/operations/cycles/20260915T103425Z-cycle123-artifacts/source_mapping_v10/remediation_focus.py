from __future__ import annotations

import json
import pathlib
import sys


HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import acceptance_accounting as target  # noqa: E402


class EqualityBomb:
    def __eq__(self, other):
        raise RuntimeError("equality must not run")


rows: list[dict[str, object]] = []


def record(name: str, function, expected: str) -> None:
    try:
        detail = str(function())
        actual = "ACCEPT"
    except target.AccountingError as exc:
        actual = str(exc)
        detail = str(exc)
    except AttributeError as exc:
        actual = "PUBLIC_AUTHORITY_ABSENT"
        detail = str(exc)
    except Exception as exc:
        actual = "UNTYPED_ERROR"
        detail = f"{type(exc).__name__}:{exc}"
    rows.append({
        "name": name,
        "expected": expected,
        "actual": actual,
        "detail": detail,
        "match": actual == expected,
    })


baseline = target.expected_components()
record("repository-authority-positive", lambda: target.assert_expected_total(
    target.expected_components(), target.expected_total()), "ACCEPT")
record("public-mutable-authority-absent", lambda: getattr(
    target, "EXPECTED_COMPONENTS"), "PUBLIC_AUTHORITY_ABSENT")

# C122-SAF-REC-001: both a retained accessor result (alias-style use) and a
# separate copy receive compensating changes that keep the arithmetic total at
# 3328.  Neither can change the private repository-bound authority.
for label, candidate in (
    ("accessor-result", baseline),
    ("copy", dict(target.expected_components())),
):
    candidate["unicode_focus_cases"] += 1
    candidate["corrected_pr49_total"] -= 2
    record(f"compensating-drift-{label}", lambda candidate=candidate:
           target.assert_expected_total(candidate, target.expected_total()),
           "COMPONENT_VALUE_MISMATCH")

# C122-SAF-REC-002: hostile equality must never run.  Exact-value type checks
# happen before any caller-controlled equality or arithmetic.
for name in target.expected_components():
    candidate = target.expected_components()
    candidate[name] = EqualityBomb()  # type: ignore[assignment]
    record(f"equality-bomb-{name}", lambda candidate=candidate:
           target.assert_expected_total(candidate, target.expected_total()),
           "EXACT_COMPONENT_TYPES_REQUIRED")

# C122-SAF-REC-003: direct calculator rejects huge integers at the typed
# resource boundary, before multiplication or aggregate arithmetic.
for bit_length in (4096, 65536, 1_000_000):
    candidate = target.expected_components()
    candidate["unicode_focus_cases"] = 1 << bit_length
    record(f"huge-int-{bit_length}-bits", lambda candidate=candidate:
           target.derive_successful_executions(candidate),
           "COMPONENT_VALUE_OUT_OF_RANGE")

for declared in (-1, target.MAX_DECLARED_TOTAL + 1, 1 << 1_000_000):
    record(f"declared-total-bound-{declared.bit_length()}", lambda declared=declared:
           target.assert_expected_total(target.expected_components(), declared),
           "DECLARED_TOTAL_OUT_OF_RANGE")

summary = {
    "schema_version": "project-om.cycle123-mapping-v10-remediation-focus.v1",
    "cases": len(rows),
    "matched": sum(bool(row["match"]) for row in rows),
    "unsafe_accepts": sum(
        row["actual"] == "ACCEPT" and row["expected"] != "ACCEPT" for row in rows
    ),
    "false_rejects": sum(
        row["actual"] != "ACCEPT" and row["expected"] == "ACCEPT" for row in rows
    ),
    "untyped_errors": sum(row["actual"] == "UNTYPED_ERROR" for row in rows),
    "rows": rows,
}
encoded = (json.dumps(summary, sort_keys=True, separators=(",", ":")) + "\n").encode()
if len(sys.argv) == 2:
    pathlib.Path(sys.argv[1]).write_bytes(encoded)
print(json.dumps({key: summary[key] for key in (
    "cases", "matched", "unsafe_accepts", "false_rejects", "untyped_errors"
)}, sort_keys=True, separators=(",", ":")))
raise SystemExit(0 if summary["matched"] == summary["cases"] else 1)
