#!/usr/bin/env python3
from __future__ import annotations

import copy
import json
from typing import Any, Callable

from portable_authority_path_v2 import (
    PolicyError, load_repository_selection, resolve_selection, validate_authority_path,
)

results: list[dict[str, Any]] = []


def record(case_id: str, expected: str, expected_code: str | None, fn: Callable[[], None]) -> None:
    observed = "PASS"
    code = None
    diagnostic = None
    try:
        fn()
    except PolicyError as exc:
        observed = "REJECT"
        code = exc.code
        diagnostic = str(exc)
    except Exception as exc:
        observed = "ERROR_UNTYPED"
        diagnostic = f"{type(exc).__name__}: {exc}"
    matched = observed == expected and (expected_code is None or code == expected_code)
    results.append({
        "case_id": case_id, "expected": expected, "expected_code": expected_code,
        "observed": observed, "observed_code": code, "matched": matched,
        "diagnostic": diagnostic,
    })


baseline = load_repository_selection()

# Exactly four append-only replacements bound by the Cycle 104 mapping IDs.
record("PATH-REJECT-001-NONDRIVE-COLON", "REJECT", "AUTH_PATH_COLON_RESERVED",
       lambda: validate_authority_path("folder:name/file.json"))
record("PATH-REJECT-002-DIGIT-COLON", "REJECT", "AUTH_PATH_COLON_RESERVED",
       lambda: validate_authority_path("1:/fixture.json"))
record("PATH-REJECT-003-C1-NEL", "REJECT", "AUTH_PATH_CONTROL",
       lambda: validate_authority_path("safe/name\u0085.json"))
record("PATH-REJECT-004-BIDI-RLO", "REJECT", "AUTH_PATH_BIDI_CONTROL",
       lambda: validate_authority_path("safe/name\u202e.json"))


def mutation(**changes: Any) -> dict[str, Any]:
    row = copy.deepcopy(baseline)
    row.update(changes)
    return row


# Ten resolver cases: two valid and eight distinct fail-closed decisions.
record("RESOLVE-001-EXACT", "PASS", None, lambda: resolve_selection(copy.deepcopy(baseline), baseline))
record("RESOLVE-002-EXACT-DEEPCOPY", "PASS", None, lambda: resolve_selection(json.loads(json.dumps(baseline)), baseline))
record("RESOLVE-003-MISSING", "REJECT", "AUTH_POLICY_SELECTION",
       lambda: resolve_selection({k: v for k, v in baseline.items() if k != "policy_blob"}, baseline))
record("RESOLVE-004-BOOLEAN-EPOCH", "REJECT", "AUTH_POLICY_SELECTION",
       lambda: resolve_selection(mutation(declared_policy_epoch=True), baseline))
record("RESOLVE-005-STRING-EPOCH", "REJECT", "AUTH_POLICY_SELECTION",
       lambda: resolve_selection(mutation(declared_policy_epoch="2"), baseline))
record("RESOLVE-006-DOWNGRADE", "REJECT", "AUTH_POLICY_SELECTION",
       lambda: resolve_selection(mutation(declared_policy_epoch=1), baseline))
record("RESOLVE-007-UNKNOWN-HIGHER", "REJECT", "AUTH_POLICY_SELECTION",
       lambda: resolve_selection(mutation(declared_policy_epoch=3), baseline))
record("RESOLVE-008-UNPINNED-BLOB", "REJECT", "AUTH_POLICY_SELECTION",
       lambda: resolve_selection(mutation(policy_blob="0" * 40), baseline))
record("RESOLVE-009-MUTABLE-REF", "REJECT", "AUTH_POLICY_SELECTION",
       lambda: resolve_selection(mutation(candidate_commit="main"), baseline))
record("RESOLVE-010-BROKEN-DECISION", "REJECT", "AUTH_POLICY_SELECTION",
       lambda: resolve_selection(mutation(decision_commit="0" * 40), baseline))

unsafe = sum(r["expected"] == "REJECT" and r["observed"] == "PASS" for r in results)
false_rejects = sum(r["expected"] == "PASS" and r["observed"] != "PASS" for r in results)
untyped = sum(r["observed"] == "ERROR_UNTYPED" for r in results)
receipt = {
    "schema_version": "project-om.portable-authority-path-v2-cases.v1",
    "candidate_id": "C105-AUTHORITY-PATH-POLICY-V2",
    "summary": {
        "total": len(results), "matched": sum(bool(r["matched"]) for r in results),
        "replacement_regressions": f'{sum(bool(r["matched"]) for r in results[:4])}/4',
        "resolver_tests": f'{sum(bool(r["matched"]) for r in results[4:])}/10',
        "unsafe_accepts": unsafe, "false_rejects": false_rejects, "untyped_errors": untyped,
    },
    "results": results,
    "verdict": "PASS_LOCAL_POLICY_CASES" if len(results) == 14 and not (unsafe or false_rejects or untyped) and all(r["matched"] for r in results) else "FAIL_PRESERVED",
}
print(json.dumps(receipt, indent=2, sort_keys=True))
raise SystemExit(0 if receipt["verdict"] == "PASS_LOCAL_POLICY_CASES" else 1)
