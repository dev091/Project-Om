#!/usr/bin/env python3
"""Replay the frozen 34-case historical matrix by exact unittest names."""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import time


HERE = Path(__file__).resolve().parent
TARGET = HERE / "_work"
MATRIX = json.loads((HERE / "prior-34-conformance-matrix.json").read_text(encoding="utf-8"))
names = [
    f"tests.test_water_source_package.WaterSourcePackageTests.{row['case']}"
    for row in MATRIX["rows"]
]
started = time.time()
environment = os.environ.copy()
environment["PYTHONDONTWRITEBYTECODE"] = "1"
completed = subprocess.run(
    [sys.executable, "-m", "unittest", "-q", *names],
    cwd=TARGET,
    env=environment,
    capture_output=True,
    text=True,
    timeout=120,
)
result = {
    "schema_version": "project-om-cycle60-pr16-metrology-prior34-v1",
    "target_remote_revision": "b18d6092d51df80c2e108cd56ee5d414c3dce924",
    "target_remote_tree": "62c9d24910572f83124bf88afef8a90ff6fba9f5",
    "execution_surrogate_revision": "9165f9da06197da014372c3aef9a307d9c7c32a6",
    "case_count": len(names),
    "exit_code": completed.returncode,
    "duration_seconds": round(time.time() - started, 6),
    "stdout": completed.stdout,
    "stderr": completed.stderr,
    "decision": "PASS" if completed.returncode == 0 and len(names) == 34 else "FAIL",
}
(HERE / "prior34-results.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print(completed.stdout, end="")
print(completed.stderr, end="", file=sys.stderr)
print(f"PRIOR34={len(names)}/34 {result['decision']}")
raise SystemExit(completed.returncode or (len(names) != 34))
