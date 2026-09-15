from __future__ import annotations

import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys
import time


if len(sys.argv) != 6:
    raise SystemExit(
        "usage: run_replays.py ENV_ID REPOSITORY_ROOT HISTORICAL_ROOT INTERPRETER OUTPUT_DIR"
    )

env_id, root_arg, historical_arg, interpreter, output_arg = sys.argv[1:]
root = pathlib.Path(root_arg).resolve()
historical = pathlib.Path(historical_arg).resolve()
output = pathlib.Path(output_arg).resolve()
output.mkdir(parents=True, exist_ok=True)
variables = {
    "A": {
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONHASHSEED": "131",
        "TZ": "UTC",
        "LC_ALL": "C.UTF-8",
    },
    "B": {
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONHASHSEED": "997",
        "TZ": "Pacific/Chatham",
        "LC_ALL": "C.UTF-8",
    },
}[env_id]
env = os.environ.copy()
env.update(variables)

work = root / (
    "research/operations/cycles/20260915T200940Z-cycle131-artifacts/"
    "source_mapping_v18"
)
boundary = output / f"cycle127-boundary-{env_id.lower()}.json"
safety339 = output / f"retained-safety339-{env_id.lower()}.json"
safety470 = output / f"cycle130-safety470-{env_id.lower()}.json"
metrology104 = output / f"cycle130-metrology104-{env_id.lower()}.json"
fresh = output / f"fresh-v18-{env_id.lower()}.json"
fresh_harness = pathlib.Path(__file__).resolve().parent / "fresh_v18_safety.py"

commands = [
    (
        "v18",
        root,
        [interpreter, "-m", "unittest", "-q", "tests.test_count_provenance_v18"],
    ),
    (
        "focus100",
        root,
        [
            interpreter, "-m", "unittest", "-q",
            "tests.test_evidence_root_v12", "tests.test_evidence_root_v13",
            "tests.test_evidence_root_v14", "tests.test_evidence_root_v15",
            "tests.test_count_provenance_v16", "tests.test_count_provenance_v17",
            "tests.test_count_provenance_v18",
        ],
    ),
    (
        "cycle127-boundary192",
        root,
        [
            interpreter,
            "research/operations/cycles/20260915T155556Z-cycle128-artifacts/"
            "source_mapping_v15/retained-cycle127-safety.py",
            str(boundary),
        ],
    ),
    (
        "retained-safety339",
        root,
        [
            interpreter,
            "research/operations/cycles/20260915T155556Z-cycle128-artifacts/"
            "source_mapping_v15/retained-safety339.py",
            str(safety339),
        ],
    ),
    (
        "cycle130-safety470",
        root,
        [interpreter, str(work / "retained-cycle130-safety470.py"), str(root), str(safety470)],
    ),
    (
        "cycle130-metrology104",
        root,
        [
            interpreter, str(work / "retained-cycle130-metrology104.py"),
            str(root), str(historical / "tests"), str(metrology104),
        ],
    ),
    (
        "accounting",
        root,
        [interpreter, str(work / "verify_accounting.py")],
    ),
    (
        "full-repository179",
        root,
        [interpreter, "-m", "unittest", "discover", "-s", "tests", "-q"],
    ),
    (
        "historical-gate143",
        historical,
        [interpreter, "-m", "unittest", "discover", "-s", "tests", "-q"],
    ),
    (
        "compileall",
        root,
        [interpreter, "-m", "compileall", "-q", "research", "tests"],
    ),
    (
        "fresh-v18-safety",
        root,
        [interpreter, str(fresh_harness), str(root), str(fresh)],
    ),
]


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


runs: list[dict[str, object]] = []
for label, cwd, argv in commands:
    command = " ".join(str(item) for item in argv)
    started = time.perf_counter_ns()
    proc = subprocess.run(
        argv,
        cwd=cwd,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    elapsed = time.perf_counter_ns() - started
    raw = proc.stdout
    (output / f"{env_id.lower()}-{label}.log").write_bytes(raw)
    match = re.search(rb"Ran ([0-9]+) tests", raw)
    runs.append({
        "label": label,
        "command": command,
        "command_sha256": hashlib.sha256(command.encode("utf-8")).hexdigest(),
        "cwd_role": "historical" if cwd == historical else "candidate",
        "exit_code": proc.returncode,
        "elapsed_ns": elapsed,
        "output_bytes": len(raw),
        "output_sha256": hashlib.sha256(raw).hexdigest(),
        "output_git_blob_sha1": git_blob(raw),
        "tests": int(match.group(1)) if match else None,
    })

receipts: dict[str, object] = {}
for name, path in (
    ("cycle127_boundary", boundary),
    ("retained_safety339", safety339),
    ("cycle130_safety470", safety470),
    ("cycle130_metrology104", metrology104),
    ("fresh_v18", fresh),
):
    raw = path.read_bytes() if path.exists() else b""
    value = json.loads(raw) if raw else {}
    receipts[name] = {
        "path": path.name,
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "git_blob_sha1": git_blob(raw),
        "counters": {
            key: value.get(key)
            for key in (
                "cases", "matched", "unsafe_accepts", "unexpected_acceptance",
                "false_rejects", "false_rejection", "untyped_errors",
                "prevalidation_callbacks", "wrong_type_hash_calls",
                "unexpected_hash_rows", "unexpected_callback_rows",
                "unexpected_protocol_rows", "classification_drift",
                "classification_or_output_drift", "fd_delta", "mismatches",
            )
            if key in value
        },
    }

summary = {
    "schema": "project-om.cycle131.mapping-v18.safety-replay.v1",
    "environment": env_id,
    "variables": variables,
    "interpreter": interpreter,
    "interpreter_version": subprocess.run(
        [interpreter, "--version"],
        cwd=root,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    ).stdout.decode("utf-8", "strict").strip(),
    "candidate_root": str(root),
    "historical_root": str(historical),
    "runs": runs,
    "receipts": receipts,
}
(output / f"replay-{env_id.lower()}.json").write_bytes(
    (json.dumps(summary, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
)
terminal = {
    "environment": env_id,
    "exits": {run["label"]: run["exit_code"] for run in runs},
    "tests": {run["label"]: run["tests"] for run in runs},
    "receipts": {key: value["counters"] for key, value in receipts.items()},
}
print(json.dumps(terminal, sort_keys=True))
raise SystemExit(0 if all(run["exit_code"] == 0 for run in runs) else 1)
