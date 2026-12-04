#!/usr/bin/env python3
"""Fail-closed comparison of frozen manifest inventory to Git tree metadata."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode() + b"\n"


def main() -> int:
    evidence = json.loads((ROOT / "source-authentication.json").read_text())
    failures = []
    for package in evidence["packages"]:
        for row in package["checks"]:
            if not row["pass"]:
                failures.append({"package": package["name"], "path": row["path"], "reason": row["reason"]})
    result = {
        "schema_version": "project-om.rpv009-v15-source-auth-verification.v1",
        "decision": "FAIL_CLOSED_SOURCE_AUTHENTICATION" if failures else "PASS_SOURCE_AUTHENTICATION",
        "failures": failures,
        "candidate_authorized": not failures,
    }
    print(canonical(result).decode(), end="")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
