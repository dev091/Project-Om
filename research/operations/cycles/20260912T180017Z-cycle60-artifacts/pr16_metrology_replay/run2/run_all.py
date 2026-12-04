#!/usr/bin/env python3
"""Run one bounded, dependency-ordered replay of the exact PR #16 tree."""

from __future__ import annotations

from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import time


HERE = Path(__file__).resolve().parent
TARGET = HERE / "_work"
LOGS = HERE / "logs"
LOGS.mkdir(exist_ok=True)
ENV = os.environ.copy()
ENV["PYTHONDONTWRITEBYTECODE"] = "1"


def execute(name: str, command: list[str], cwd: Path, timeout: int) -> dict[str, object]:
    started = time.time()
    completed = subprocess.run(
        command,
        cwd=cwd,
        env=ENV,
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    elapsed = round(time.time() - started, 6)
    log = (
        f"command={json.dumps(command)}\n"
        f"cwd={cwd}\n"
        f"timeout_seconds={timeout}\n"
        f"duration_seconds={elapsed}\n"
        f"exit_code={completed.returncode}\n"
        "--- stdout ---\n"
        f"{completed.stdout}"
        "--- stderr ---\n"
        f"{completed.stderr}"
    )
    path = LOGS / f"{name}.log"
    path.write_text(log, encoding="utf-8")
    return {
        "name": name,
        "command": command,
        "timeout_seconds": timeout,
        "duration_seconds": elapsed,
        "exit_code": completed.returncode,
        "log_sha256": sha256(path.read_bytes()).hexdigest(),
    }


steps: list[dict[str, object]] = []
script_steps = (
    ("prior34", "replay_prior34.py"),
    ("implementation18", "replay_implementation_18.py"),
    ("cycle56_8", "replay_cycle56_fresh.py"),
    ("cycle58_19", "replay_cycle58_19.py"),
    ("cycle60_14", "replay_cycle60_fresh.py"),
)
for name, script in script_steps:
    row = execute(name, [sys.executable, script], HERE, 120)
    steps.append(row)
    if row["exit_code"] != 0:
        break
else:
    test_steps = (
        ("focused", [sys.executable, "-m", "unittest", "-q", "tests.test_water_source_package"], 120),
        (
            "affected",
            [
                sys.executable,
                "-m",
                "unittest",
                "-q",
                "tests.test_water_source_package",
                "tests.test_water_reference",
                "tests.test_evidence_contract",
                "tests.test_pna_contract",
            ],
            180,
        ),
        ("full", [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py", "-q"], 240),
    )
    for name, command, limit in test_steps:
        row = execute(name, command, TARGET, limit)
        steps.append(row)
        if row["exit_code"] != 0:
            break

if all(row["exit_code"] == 0 for row in steps) and len(steps) == 8:
    started = time.time()
    completed = subprocess.run(
        [sys.executable, "-m", "src.simulation.water_reference"],
        cwd=TARGET,
        env=ENV,
        capture_output=True,
        timeout=120,
    )
    golden = (TARGET / "research/cycles/2026-09-10-water-reference-output.json").read_bytes()
    runtime = completed.stdout
    equality = completed.returncode == 0 and runtime == golden
    water_result = {
        "exit_code": completed.returncode,
        "duration_seconds": round(time.time() - started, 6),
        "raw_byte_identical": equality,
        "runtime_bytes": len(runtime),
        "golden_bytes": len(golden),
        "runtime_sha256": sha256(runtime).hexdigest(),
        "golden_sha256": sha256(golden).hexdigest(),
        "stderr": completed.stderr.decode("utf-8", errors="replace"),
    }
    (HERE / "water-runtime.bin").write_bytes(runtime)
    (HERE / "water-result.json").write_text(json.dumps(water_result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
else:
    water_result = {"raw_byte_identical": False, "not_run": True}

summary = {
    "schema_version": "project-om-cycle60-pr16-metrology-run-v1",
    "target_remote_revision": "b18d6092d51df80c2e108cd56ee5d414c3dce924",
    "target_remote_tree": "62c9d24910572f83124bf88afef8a90ff6fba9f5",
    "execution_surrogate_revision": "9165f9da06197da014372c3aef9a307d9c7c32a6",
    "steps": steps,
    "water": water_result,
    "decision": "PASS" if len(steps) == 8 and all(row["exit_code"] == 0 for row in steps) and water_result.get("raw_byte_identical") else "FAIL",
}
(HERE / "replay-summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print(json.dumps(summary, sort_keys=True))
raise SystemExit(summary["decision"] != "PASS")
