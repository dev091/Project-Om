#!/usr/bin/env python3
"""Run one command with fixed time/output limits and preserve exact output."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import time
from pathlib import Path


def identity(data: bytes) -> dict[str, object]:
    return {
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cwd", required=True)
    parser.add_argument("--stdout", required=True)
    parser.add_argument("--stderr", required=True)
    parser.add_argument("--meta", required=True)
    parser.add_argument("--timeout", type=float, default=30.0)
    parser.add_argument("--stdout-limit", type=int, default=262144)
    parser.add_argument("--stderr-limit", type=int, default=65536)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not command:
        parser.error("missing command")

    started_ns = time.monotonic_ns()
    timed_out = False
    try:
        completed = subprocess.run(
            command,
            cwd=args.cwd,
            env={
                "PATH": "/usr/local/bin:/usr/bin:/bin",
                "PYTHONDONTWRITEBYTECODE": "1",
                "LC_ALL": "C.UTF-8",
            },
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=args.timeout,
            check=False,
        )
        returncode = completed.returncode
        stdout = completed.stdout
        stderr = completed.stderr
    except subprocess.TimeoutExpired as exc:
        timed_out = True
        returncode = 124
        stdout = exc.stdout or b""
        stderr = exc.stderr or b""
    elapsed_ns = time.monotonic_ns() - started_ns

    Path(args.stdout).write_bytes(stdout)
    Path(args.stderr).write_bytes(stderr)
    within_limits = (
        not timed_out
        and elapsed_ns <= int(args.timeout * 1_000_000_000)
        and len(stdout) <= args.stdout_limit
        and len(stderr) <= args.stderr_limit
    )
    meta = {
        "schema_version": "project-om.bounded-command-receipt.v1",
        "command": command,
        "cwd": os.path.abspath(args.cwd),
        "environment": {
            "LC_ALL": "C.UTF-8",
            "PATH": "/usr/local/bin:/usr/bin:/bin",
            "PYTHONDONTWRITEBYTECODE": "1",
        },
        "elapsed_ns": elapsed_ns,
        "exit_code": returncode,
        "limits": {
            "stderr_bytes": args.stderr_limit,
            "stdout_bytes": args.stdout_limit,
            "timeout_seconds": args.timeout,
        },
        "stderr": identity(stderr),
        "stdout": identity(stdout),
        "timed_out": timed_out,
        "within_limits": within_limits,
    }
    Path(args.meta).write_text(
        json.dumps(meta, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return 0 if returncode == 0 and within_limits else 1


if __name__ == "__main__":
    raise SystemExit(main())


