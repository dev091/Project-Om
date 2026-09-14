#!/usr/bin/env python3
"""Local developer regression only; this is not an independent Safety review."""

from __future__ import annotations

import copy
import json
from typing import Any, Callable

import validate_authority_join_v4 as candidate


def main() -> int:
    index = candidate.load_json(candidate.INDEX_PATH)
    state = candidate.production_authority_state(index["repository_objects"])
    base = {
        "index": index,
        "authority": candidate.load_json(candidate.AUTH_PATH),
        "rights": candidate.load_json(candidate.RIGHTS_PATH),
    }
    before = candidate.fd_count()
    results = candidate.v4_regression_results(base, state)

    td, git_dir, good_spec, _ = candidate.make_synthetic_git()
    try:
        def record(case_id: str, expected: str, fn: Callable[[], None]) -> None:
            observed = "PASS"
            diagnostic = None
            try:
                fn()
            except candidate.ContractError as exc:
                observed = "REJECT"
                diagnostic = str(exc)
            except Exception as exc:
                observed = "ERROR_UNTYPED"
                diagnostic = f"{type(exc).__name__}: {exc}"
            results.append({"case_id": case_id, "expected": expected, "observed": observed,
                            "matched": observed == expected, "diagnostic": diagnostic})

        def mutated(field: str, value: str) -> None:
            spec = copy.deepcopy(good_spec)
            spec[field] = value
            candidate.git_object_read(git_dir, spec, synthetic=True)

        record("DEV-HEX-CTRL-001-LOWERCASE", "PASS",
               lambda: candidate.git_object_read(git_dir, copy.deepcopy(good_spec), synthetic=True))
        record("DEV-HEX-NEG-001-COMMIT-UPPER", "REJECT",
               lambda: mutated("commit", good_spec["commit"].upper()))
        record("DEV-HEX-NEG-002-BLOB-UPPER", "REJECT",
               lambda: mutated("git_blob", good_spec["git_blob"].upper()))
        record("DEV-HEX-NEG-003-SHA-UPPER", "REJECT",
               lambda: mutated("sha256", good_spec["sha256"].upper()))
        record("DEV-HEX-NEG-004-COMMIT-NONHEX", "REJECT",
               lambda: mutated("commit", "g" * 40))
        record("DEV-HEX-NEG-005-BLOB-NONHEX", "REJECT",
               lambda: mutated("git_blob", "g" * 40))
        record("DEV-HEX-NEG-006-SHA-NONHEX", "REJECT",
               lambda: mutated("sha256", "g" * 64))
    finally:
        td.cleanup()

    after = candidate.fd_count()
    matched = sum(row["matched"] for row in results)
    unsafe = sum(row["expected"] == "REJECT" and row["observed"] == "PASS" for row in results)
    false_rejects = sum(row["expected"] == "PASS" and row["observed"] != "PASS" for row in results)
    untyped = sum(row["observed"] == "ERROR_UNTYPED" for row in results)
    receipt: dict[str, Any] = {
        "schema_version": "project-om.local-developer-safety-regression.v1",
        "candidate_id": "C99-AUTHORITY-JOIN-V4",
        "review_independence": "NOT_INDEPENDENT_DEVELOPER_REGRESSION_ONLY",
        "source_attacks": "Exact Cycle97 constructions for duplicate members, mutable ref, Windows-drive path and NUL path; plus lowercase-hex controls.",
        "total": len(results),
        "matched": matched,
        "unsafe_accepts": unsafe,
        "false_rejects": false_rejects,
        "untyped_errors": untyped,
        "fd_before": before,
        "fd_after": after,
        "fd_delta": after - before if before >= 0 and after >= 0 else None,
        "results": results,
        "gate_promotions": 0,
        "verdict": "PASS_LOCAL_DEVELOPER_REGRESSION_ONLY" if matched == len(results) and unsafe == false_rejects == untyped == 0 and after == before else "FAIL_PRESERVED",
    }
    print(json.dumps(receipt, indent=2, sort_keys=True))
    return 0 if receipt["verdict"] == "PASS_LOCAL_DEVELOPER_REGRESSION_ONLY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
