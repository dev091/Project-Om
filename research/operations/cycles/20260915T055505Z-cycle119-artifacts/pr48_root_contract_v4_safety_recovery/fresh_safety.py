#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import pathlib
import signal
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
S = importlib.util.spec_from_file_location("root_v4_fresh", HERE / "root_contract_v4.py")
assert S and S.loader
M = importlib.util.module_from_spec(S)
S.loader.exec_module(M)

rows = []

def classify(fn):
    try:
        value = fn()
    except M.PayloadRootError as exc:
        return "typed_reject", str(exc)
    except BaseException as exc:
        return "untyped_error", type(exc).__name__ + ": " + str(exc)
    return "accept", value

def rec(case, expected, fn):
    outcome, detail = classify(fn)
    if type(detail) not in (str, int, bool, type(None)):
        if isinstance(detail, tuple):
            detail = [type(x).__name__ if not isinstance(x, (str,int,bool,type(None))) else x for x in detail]
        else:
            detail = repr(detail)[:300]
    rows.append({"case": case, "expected": expected, "outcome": outcome,
                 "passed": outcome == expected, "detail": detail})

ENV = {"PATH": "/usr/bin:/bin", "LC_ALL": "C", "LANG": "C"}
PY = sys.executable

# Exact return type and independent stdout/stderr behavior.
rec("small-exact-result-types", "accept", lambda:
    (lambda r: type(r) is tuple and len(r) == 3 and type(r[0]) is int
     and type(r[1]) is bytes and type(r[2]) is bytes and r == (0,b"out",b"err"))(
        M._bounded_git_capture([PY, "-c",
            "import sys;sys.stdout.buffer.write(b'out');sys.stderr.buffer.write(b'err')"], ENV)))
rec("exact-dual-stream-limits", "accept", lambda:
    (lambda r: len(r[1]) == M.MAX_GIT_STDOUT_BYTES and
               len(r[2]) == M.MAX_GIT_STDERR_BYTES)(
        M._bounded_git_capture([PY, "-c",
            "import os;os.write(1,b'x'*16384);os.write(2,b'y'*16384)"], ENV)))
rec("stdout-one-byte-over", "typed_reject", lambda:
    M._bounded_git_capture([PY, "-c", "import os;os.write(1,b'x'*16385)"], ENV))
rec("stderr-one-byte-over", "typed_reject", lambda:
    M._bounded_git_capture([PY, "-c", "import os;os.write(2,b'x'*16385)"], ENV))
rec("dual-stream-overflow", "typed_reject", lambda:
    M._bounded_git_capture([PY, "-c",
        "import os;os.write(1,b'x'*2000000);os.write(2,b'y'*2000000)"], ENV))
rec("early-nonzero-is-exact-result", "accept", lambda:
    M._bounded_git_capture([PY, "-c",
        "import os;os.write(1,b'o');os.write(2,b'e');raise SystemExit(7)"], ENV) == (7,b"o",b"e"))

# Public malformed path/type boundary.
gitargs = ("0"*40, "evidence/x", "0"*40, "0"*64, 0)
for label, value in [
    ("repo-nul-prefix", "\0/tmp/x"), ("repo-nul-suffix", "/tmp/x\0z"),
    ("repo-bytes", b"/tmp/x"), ("repo-pathlib", pathlib.Path("/tmp/x")),
    ("repo-str-subclass", type("S",(str,),{})("/tmp/x")),
    ("repo-relative", "tmp/x"), ("repo-double-slash", "//tmp"),
]:
    rec(label, "typed_reject", lambda value=value: M.read_exact_git_blob(value, *gitargs))
for label, index, value in [
    ("revision-bytes",0,b"0"*40), ("revision-nul",0,"0"*39+"\0"),
    ("path-bytes",1,b"evidence/x"), ("path-nul",1,"evidence/\0x"),
    ("blob-memoryview",2,memoryview(b"0"*40)),
    ("sha-bytearray",3,bytearray(b"0"*64)), ("size-bool",4,False),
    ("size-float",4,0.0), ("size-over-limit",4,M.MAX_DOCUMENT_BYTES+1),
]:
    args=list(gitargs); args[index]=value
    rec(label, "typed_reject", lambda args=args: M.read_exact_git_blob("/tmp", *args))

# Timeout with the direct process still in its group.
old_timeout = M.GIT_TIMEOUT_SECONDS
M.GIT_TIMEOUT_SECONDS = 0.20
rec("direct-timeout-typed", "typed_reject", lambda:
    M._bounded_git_capture([PY, "-c", "import time;time.sleep(2)"], ENV))

# A benign child remains in the isolated process group while retaining both
# pipes. Timeout cleanup must leave no live descendant.
with tempfile.TemporaryDirectory() as td:
    pidfile = pathlib.Path(td) / "child.pid"
    code = (
        "import pathlib,subprocess,sys,time;"
        "p=subprocess.Popen([sys.executable,'-c','import time;time.sleep(2)']);"
        "pathlib.Path(" + repr(str(pidfile)) + ").write_text(str(p.pid));"
        "time.sleep(2)"
    )
    outcome, detail = classify(lambda:
        M._bounded_git_capture([PY, "-c", code], ENV))
    deadline = time.monotonic() + 1.0
    while not pidfile.exists() and time.monotonic() < deadline:
        time.sleep(0.01)
    child_pid = int(pidfile.read_text()) if pidfile.exists() else None
    child_alive = False
    if child_pid is not None:
        reap_deadline = time.monotonic() + 1.0
        while time.monotonic() < reap_deadline:
            try:
                os.kill(child_pid, 0)
            except ProcessLookupError:
                break
            time.sleep(0.02)
        else:
            child_alive = True
    rows.append({
        "case": "same-group-child-cleanup",
        "expected": "typed_reject_and_no_live_descendant",
        "outcome": outcome + ("_live_descendant" if child_alive else "_clean"),
        "passed": outcome == "typed_reject" and not child_alive,
        "detail": str(detail),
        "child_pid_observed": child_pid is not None,
        "child_alive_after_capture": child_alive,
    })
    if child_alive:
        try:
            os.kill(child_pid, signal.SIGKILL)
        except ProcessLookupError:
            pass

M.GIT_TIMEOUT_SECONDS = old_timeout

# Repetition preserves descriptors and stable typed outputs.
before = len(os.listdir("/proc/self/fd")) if pathlib.Path("/proc/self/fd").is_dir() else None
for _ in range(50):
    classify(lambda: M._bounded_git_capture([PY, "-c", "import os;os.write(1,b'x'*16385)"], ENV))
after = len(os.listdir("/proc/self/fd")) if before is not None else None
rec("fd-stability-50-overflows", "accept", lambda: before is None or before == after)

summary = {
    "schema_version": "1.0",
    "target_pr": 48,
    "target_head": "60e92f7e88773319335c8875dd365c355a317f9b",
    "cases": len(rows),
    "passed": sum(bool(x["passed"]) for x in rows),
    "unsafe_accepts": sum(x["expected"] == "typed_reject" and x["outcome"] == "accept" for x in rows),
    "false_rejects": sum(x["expected"] == "accept" and x["outcome"] != "accept" for x in rows),
    "untyped_errors": sum(x["outcome"] == "untyped_error" for x in rows),
    "cleanup_failures": sum(x["case"] == "same-group-child-cleanup" and not x["passed"] for x in rows),
    "fd_delta": None if before is None else after-before,
    "max_stdout_retained": M.LAST_GIT_CAPTURE_STATS.get("stdout_bytes_retained"),
    "max_stderr_retained": M.LAST_GIT_CAPTURE_STATS.get("stderr_bytes_retained"),
    "rows": rows,
}
print(json.dumps(summary, sort_keys=True, separators=(",",":")))
raise SystemExit(0 if summary["passed"] == summary["cases"] else 1)
