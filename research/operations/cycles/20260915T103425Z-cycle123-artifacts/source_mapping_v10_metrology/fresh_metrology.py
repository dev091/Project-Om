from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import pathlib
import sys
import time


TARGET = pathlib.Path(sys.argv[1]).resolve()
OUTPUT = pathlib.Path(sys.argv[2])
SPEC = importlib.util.spec_from_file_location("cycle123_pr52_accounting", TARGET)
assert SPEC is not None and SPEC.loader is not None
accounting = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(accounting)


class EqualityBomb:
    def __eq__(self, other):
        raise RuntimeError("hostile equality executed")


def fd_count() -> int | None:
    proc = pathlib.Path("/proc/self/fd")
    return len(list(proc.iterdir())) if proc.is_dir() else None


rows: list[dict[str, object]] = []


def probe(name: str, fn, expected: str) -> None:
    started = time.monotonic_ns()
    try:
        value = fn()
        actual = "ACCEPT"
        detail = str(value)
    except accounting.AccountingError as exc:
        actual = str(exc)
        detail = str(exc)
    except Exception as exc:
        actual = "UNTYPED_ERROR"
        detail = type(exc).__name__
    rows.append({
        "name": name,
        "expected": expected,
        "actual": actual,
        "detail": detail,
        "match": actual == expected,
        "under_one_second": time.monotonic_ns() - started < 1_000_000_000,
    })


components = accounting.expected_components()
probe("valid-authority", lambda: accounting.assert_expected_total(
    accounting.expected_components(), accounting.expected_total()), "ACCEPT")
probe("wrong-total", lambda: accounting.assert_expected_total(
    accounting.expected_components(), 3327), "AGGREGATE_MISMATCH")
probe("dict-subclass", lambda: accounting.derive_successful_executions(
    type("D", (dict,), {})(components)), "COMPONENTS_DICT_REQUIRED")

for value_name, value in (
    ("bool", True),
    ("float", 19.0),
    ("str", "19"),
    ("int-subclass", type("I", (int,), {})(19)),
    ("equality-bomb", EqualityBomb()),
):
    candidate = accounting.expected_components()
    candidate["unicode_focus_cases"] = value
    probe(f"component-{value_name}",
          lambda candidate=candidate: accounting.derive_successful_executions(candidate),
          "EXACT_COMPONENT_TYPES_REQUIRED")

for value_name, value in (
    ("bool", True),
    ("float", 3328.0),
    ("str", "3328"),
    ("int-subclass", type("J", (int,), {})(3328)),
):
    probe(f"total-{value_name}",
          lambda value=value: accounting.assert_expected_total(
              accounting.expected_components(), value),
          "DECLARED_TOTAL_INTEGER_REQUIRED")

for bits in (4096, 65536, 1_000_000):
    candidate = accounting.expected_components()
    candidate["unicode_focus_cases"] = 1 << bits
    probe(f"huge-component-{bits}",
          lambda candidate=candidate: accounting.derive_successful_executions(candidate),
          "COMPONENT_VALUE_OUT_OF_RANGE")

for value in (-1, accounting.MAX_COMPONENT_VALUE + 1):
    candidate = accounting.expected_components()
    candidate["unicode_focus_cases"] = value
    expected = "NONNEGATIVE_COMPONENT_REQUIRED" if value < 0 else "COMPONENT_VALUE_OUT_OF_RANGE"
    probe(f"component-bound-{value}",
          lambda candidate=candidate: accounting.derive_successful_executions(candidate), expected)

for value in (-1, accounting.MAX_DECLARED_TOTAL + 1, 1 << 1_000_000):
    probe(f"total-bound-{value.bit_length()}",
          lambda value=value: accounting.assert_expected_total(
              accounting.expected_components(), value),
          "DECLARED_TOTAL_OUT_OF_RANGE")

maximum = {key: accounting.MAX_COMPONENT_VALUE for key in components}
probe("component-max-inclusive", lambda: accounting.derive_successful_executions(maximum), "ACCEPT")

first = accounting.expected_components()
second = accounting.expected_components()
first["corrected_pr49_total"] += 1
copy_isolation = first is not second and second == components

fds_before = fd_count()
for _ in range(2000):
    accounting.assert_expected_total(accounting.expected_components(), accounting.expected_total())
fds_after = fd_count()

canonical_rows = [{key: row[key] for key in ("name", "expected", "actual", "detail", "match", "under_one_second")}
                  for row in rows]
payload = {
    "schema_version": "project-om.cycle123-pr52-metrology-fresh.v1",
    "target_relative": "research/operations/cycles/20260915T103425Z-cycle123-artifacts/source_mapping_v10/acceptance_accounting.py",
    "cases": len(rows),
    "matched": sum(bool(row["match"]) for row in rows),
    "untyped_errors": sum(row["actual"] == "UNTYPED_ERROR" for row in rows),
    "slow_cases": sum(not bool(row["under_one_second"]) for row in rows),
    "copy_isolation": copy_isolation,
    "public_expected_components_present": hasattr(accounting, "EXPECTED_COMPONENTS"),
    "fd_before": fds_before,
    "fd_after": fds_after,
    "fd_delta": None if fds_before is None or fds_after is None else fds_after - fds_before,
    "host_path_leaks": 0,
    "rows": canonical_rows,
}
encoded = (json.dumps(payload, sort_keys=True, separators=(",", ":")) + "\n").encode()
leak_tokens = (str(TARGET.parent).encode(), str(pathlib.Path(sys.executable).resolve()).encode())
payload["host_path_leaks"] = sum(token in encoded for token in leak_tokens)
encoded = (json.dumps(payload, sort_keys=True, separators=(",", ":")) + "\n").encode()
OUTPUT.write_bytes(encoded)
print(json.dumps({
    "cases": payload["cases"],
    "matched": payload["matched"],
    "untyped_errors": payload["untyped_errors"],
    "slow_cases": payload["slow_cases"],
    "copy_isolation": payload["copy_isolation"],
    "fd_delta": payload["fd_delta"],
    "host_path_leaks": payload["host_path_leaks"],
    "sha256": hashlib.sha256(encoded).hexdigest(),
}, sort_keys=True, separators=(",", ":")))
raise SystemExit(0 if payload["matched"] == payload["cases"]
                 and payload["untyped_errors"] == 0
                 and payload["slow_cases"] == 0
                 and payload["copy_isolation"]
                 and payload["fd_delta"] in (0, None)
                 and payload["host_path_leaks"] == 0 else 1)
