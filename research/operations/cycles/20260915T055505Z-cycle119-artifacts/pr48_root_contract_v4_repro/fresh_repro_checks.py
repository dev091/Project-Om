from __future__ import annotations

import json
import os
import pathlib
import subprocess
import sys
import tempfile
import time

import root_contract_v4 as M


def outcome(label, fn, expected):
    try:
        value = fn()
        got = "accept"
        detail = repr(value)[:160]
    except M.PayloadRootError as exc:
        got = "typed_reject"
        detail = str(exc)
    except Exception as exc:
        got = "untyped_error"
        detail = type(exc).__name__ + ": " + str(exc)
    return {"case": label, "expected": expected, "outcome": got, "detail": detail, "passed": got == expected}


def command(size_out=0, size_err=0, sleep=0):
    code = (
        "import os,time;"
        f"os.write(1,b'A'*{size_out});"
        f"os.write(2,b'B'*{size_err});"
        f"time.sleep({sleep})"
    )
    return [sys.executable, "-c", code]


env = {"PATH": "/usr/bin:/bin", "LC_ALL": "C", "LANG": "C"}
rows = []
rows.append(outcome("stdout-exact-limit", lambda: M._bounded_git_capture(command(M.MAX_GIT_STDOUT_BYTES), env), "accept"))
rows.append(outcome("stdout-limit-plus-one", lambda: M._bounded_git_capture(command(M.MAX_GIT_STDOUT_BYTES + 1), env), "typed_reject"))
rows.append(outcome("stderr-exact-limit", lambda: M._bounded_git_capture(command(1, M.MAX_GIT_STDERR_BYTES), env), "accept"))
rows.append(outcome("stderr-limit-plus-one", lambda: M._bounded_git_capture(command(1, M.MAX_GIT_STDERR_BYTES + 1), env), "typed_reject"))
rows.append(outcome("both-streams-exact-limits", lambda: M._bounded_git_capture(command(M.MAX_GIT_STDOUT_BYTES, M.MAX_GIT_STDERR_BYTES), env), "accept"))

repo = str(pathlib.Path.cwd().resolve())
for name, args in [
    ("revision-bool", (repo, True, "a", "0"*40, "0"*64, 0)),
    ("path-subclass", (repo, "0"*40, type("S", (str,), {})("a"), "0"*40, "0"*64, 0)),
    ("blob-bytearray", (repo, "0"*40, "a", bytearray(b"0"*40), "0"*64, 0)),
    ("digest-memoryview", (repo, "0"*40, "a", "0"*40, memoryview(b"0"*64), 0)),
    ("size-float", (repo, "0"*40, "a", "0"*40, "0"*64, 0.0)),
]:
    rows.append(outcome(name, lambda a=args: M.read_exact_git_blob(*a), "typed_reject"))

fd_before = len(os.listdir("/proc/self/fd"))
for _ in range(50):
    try:
        M._bounded_git_capture(command(M.MAX_GIT_STDOUT_BYTES + 1, M.MAX_GIT_STDERR_BYTES + 1), env)
    except M.PayloadRootError:
        pass
fd_after = len(os.listdir("/proc/self/fd"))
rows.append({"case": "mixed-overflow-fd-stability-50", "expected": "accept", "outcome": "accept" if fd_before == fd_after else "fd_drift", "detail": {"before": fd_before, "after": fd_after}, "passed": fd_before == fd_after})

started = time.monotonic()
rows.append(outcome("silent-timeout-typed", lambda: M._bounded_git_capture(command(0, 0, M.GIT_TIMEOUT_SECONDS + 5), env), "typed_reject"))
elapsed = time.monotonic() - started
rows.append({"case": "timeout-wall-bound", "expected": "accept", "outcome": "accept" if M.GIT_TIMEOUT_SECONDS <= elapsed < M.GIT_TIMEOUT_SECONDS + 3 else "drift", "detail": elapsed, "passed": M.GIT_TIMEOUT_SECONDS <= elapsed < M.GIT_TIMEOUT_SECONDS + 3})

print(json.dumps({
    "schema_version": "1.0",
    "target": "root-contract-v4",
    "cases": len(rows),
    "passed": sum(r["passed"] for r in rows),
    "untyped_errors": sum(r["outcome"] == "untyped_error" for r in rows),
    "failures": [r for r in rows if not r["passed"]],
    "rows": rows,
}, sort_keys=True))
