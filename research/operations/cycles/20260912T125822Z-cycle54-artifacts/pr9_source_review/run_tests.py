#!/usr/bin/env python3
"""Run and hash the exact-head focused, affected, and full test gates."""

from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE / "_work" / "exact"
LOGS = HERE / "logs"
LOGS.mkdir(exist_ok=True)

COMMANDS = {
    "focused": ["python", "-m", "unittest", "-v", "tests.test_water_source_package"],
    "affected": [
        "python", "-m", "unittest", "-v",
        "tests.test_water_source_package", "tests.test_water_reference",
        "tests.test_evidence_contract", "tests.test_pna_contract",
    ],
    "full": ["python", "-m", "unittest", "discover", "-s", "tests", "-v"],
}


def main() -> int:
    rows = []
    for name, command in COMMANDS.items():
        started = datetime.now(timezone.utc)
        completed = subprocess.run(
            command, cwd=ROOT, capture_output=True, text=True, timeout=180
        )
        finished = datetime.now(timezone.utc)
        output = completed.stdout + completed.stderr
        log_path = LOGS / f"{name}.log"
        log_path.write_text(output, encoding="utf-8")
        match = re.search(r"Ran (\d+) tests?", output)
        rows.append(
            {
                "name": name,
                "command": command,
                "cwd": str(ROOT),
                "started_at": started.isoformat().replace("+00:00", "Z"),
                "finished_at": finished.isoformat().replace("+00:00", "Z"),
                "return_code": completed.returncode,
                "tests_run": int(match.group(1)) if match else None,
                "outcome": "PASS" if completed.returncode == 0 else "FAIL",
                "log": str(log_path.relative_to(HERE)),
                "log_sha256": sha256(output.encode("utf-8")).hexdigest(),
                "output_bytes": len(output.encode("utf-8")),
            }
        )
    output = {
        "schema": "project-om-independent-pr9-tests-v1",
        "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "target_head": "7793188bc49f7382dd6df85460940969430733b0",
        "target_tree": "10426611482b8d05121f0d444a863e75536f3f9e",
        "results": rows,
    }
    (HERE / "tests.json").write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2, sort_keys=True))
    return 1 if any(row["return_code"] != 0 for row in rows) else 0


if __name__ == "__main__":
    raise SystemExit(main())
