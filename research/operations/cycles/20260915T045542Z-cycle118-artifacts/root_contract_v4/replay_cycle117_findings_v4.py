#!/usr/bin/env python3
"""Deterministic regressions for C117-REP-001 and C117-REP-002."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("root_contract_v4", HERE / "root_contract_v4.py")
assert SPEC and SPEC.loader
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


def classify(fn):
    try:
        value = fn()
    except M.PayloadRootError as exc:
        return "typed_reject", str(exc)
    except BaseException as exc:
        return "untyped_error", type(exc).__name__ + ": " + str(exc)
    return "accept", value


def run():
    rows = []
    def rec(case, expected, fn):
        outcome, detail = classify(fn)
        rows.append({
            "case": case,
            "expected": expected,
            "outcome": outcome,
            "passed": outcome == expected,
            "detail": detail if type(detail) in (str, int, bool, type(None)) else repr(detail),
        })

    git_args = ("0" * 40, "evidence/x", "0" * 40, "0" * 64, 0)
    rec("C117-REP-001-nul-suffix", "typed_reject",
        lambda: M.read_exact_git_blob("/tmp/repo\0suffix", *git_args))
    rec("C117-REP-001-nul-prefix", "typed_reject",
        lambda: M.read_exact_git_blob("\0/tmp/repo", *git_args))

    env = {"PATH": "/usr/bin:/bin", "LC_ALL": "C", "LANG": "C"}
    small = ["/usr/bin/python3", "-c", "import sys;sys.stdout.buffer.write(b'ok')"]
    rec("bounded-small-stdout", "accept",
        lambda: M._bounded_git_capture(small, env) == (0, b"ok", b""))

    large_stdout = ["/usr/bin/python3", "-c",
                    "import sys;sys.stdout.buffer.write(b'x'*(2*1024*1024));sys.stdout.flush()"]
    rec("C117-REP-002-2MiB-stdout", "typed_reject",
        lambda: M._bounded_git_capture(large_stdout, env))
    rows[-1]["retained_bytes"] = M.LAST_GIT_CAPTURE_STATS["stdout_bytes_retained"]
    rows[-1]["limit_bytes"] = M.MAX_GIT_STDOUT_BYTES
    rows[-1]["overflow_rejected"] = M.LAST_GIT_CAPTURE_STATS["overflow_rejected"]

    large_stderr = ["/usr/bin/python3", "-c",
                    "import sys;sys.stderr.buffer.write(b'x'*(2*1024*1024));sys.stderr.flush()"]
    rec("2MiB-stderr", "typed_reject",
        lambda: M._bounded_git_capture(large_stderr, env))
    rows[-1]["retained_bytes"] = M.LAST_GIT_CAPTURE_STATS["stderr_bytes_retained"]
    rows[-1]["limit_bytes"] = M.MAX_GIT_STDERR_BYTES
    rows[-1]["overflow_rejected"] = M.LAST_GIT_CAPTURE_STATS["overflow_rejected"]

    before = len(os.listdir("/proc/self/fd")) if pathlib.Path("/proc/self/fd").is_dir() else None
    for _ in range(20):
        try:
            M._bounded_git_capture(large_stdout, env)
        except M.PayloadRootError:
            pass
    after = len(os.listdir("/proc/self/fd")) if before is not None else None
    rec("overflow-fd-stability-20", "accept", lambda: before is None or before == after)

    return {
        "schema_version": "1.0",
        "target": "root-contract-v4",
        "source_findings": ["C117-REP-001", "C117-REP-002"],
        "cases": len(rows),
        "passed": sum(x["passed"] for x in rows),
        "unsafe_accepts": sum(x["expected"] == "typed_reject" and x["outcome"] == "accept" for x in rows),
        "false_rejects": sum(x["expected"] == "accept" and x["outcome"] != "accept" for x in rows),
        "untyped_errors": sum(x["outcome"] == "untyped_error" for x in rows),
        "max_stdout_retained": max((x.get("retained_bytes", 0) for x in rows if "stdout" in x["case"]), default=0),
        "fd_delta": None if before is None else after - before,
        "rows": rows,
    }


if __name__ == "__main__":
    receipt = run()
    print(json.dumps(receipt, ensure_ascii=True, sort_keys=True, separators=(",", ":")))
    raise SystemExit(0 if (
        receipt["passed"] == receipt["cases"]
        and receipt["unsafe_accepts"] == 0
        and receipt["false_rejects"] == 0
        and receipt["untyped_errors"] == 0
        and receipt["max_stdout_retained"] <= M.MAX_GIT_STDOUT_BYTES
        and receipt["fd_delta"] in (None, 0)
    ) else 1)
