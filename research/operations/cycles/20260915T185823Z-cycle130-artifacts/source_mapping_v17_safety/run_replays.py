from __future__ import annotations

import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys
import time


if len(sys.argv) != 5:
    raise SystemExit("usage: run_replays.py ENV_ID REPOSITORY_ROOT INTERPRETER OUTPUT_DIR")

env_id, root_arg, interpreter, output_arg = sys.argv[1:]
root = pathlib.Path(root_arg).resolve()
output = pathlib.Path(output_arg).resolve()
output.mkdir(parents=True, exist_ok=True)
variables = {
    "A": {"PYTHONDONTWRITEBYTECODE": "1", "PYTHONHASHSEED": "17", "TZ": "UTC", "LC_ALL": "C.UTF-8"},
    "B": {"PYTHONDONTWRITEBYTECODE": "1", "PYTHONHASHSEED": "991", "TZ": "Pacific/Chatham", "LC_ALL": "C.UTF-8"},
}[env_id]
env = os.environ.copy()
env.update(variables)

boundary = output / f"cycle127-boundary-{env_id.lower()}.json"
safety = output / f"retained-safety339-{env_id.lower()}.json"
fresh = output / f"fresh-v17-{env_id.lower()}.json"
harness = pathlib.Path(__file__).resolve().parent / "fresh_v17_safety.py"
commands = [
    ("v17", [interpreter, "-m", "unittest", "-q", "tests.test_count_provenance_v17"]),
    ("focused83", [interpreter, "-m", "unittest", "-q", "tests.test_evidence_root_v12", "tests.test_evidence_root_v13", "tests.test_evidence_root_v14", "tests.test_evidence_root_v15", "tests.test_count_provenance_v16", "tests.test_count_provenance_v17"]),
    ("cycle127-boundary192", [interpreter, "research/operations/cycles/20260915T155556Z-cycle128-artifacts/source_mapping_v15/retained-cycle127-safety.py", str(boundary)]),
    ("retained-safety339", [interpreter, "research/operations/cycles/20260915T155556Z-cycle128-artifacts/source_mapping_v15/retained-safety339.py", str(safety)]),
    ("accounting", [interpreter, "research/operations/cycles/20260915T185823Z-cycle130-artifacts/source_mapping_v17/verify_accounting.py"]),
    ("full-repository162", [interpreter, "-m", "unittest", "discover", "-s", "tests", "-q"]),
    ("compileall", [interpreter, "-m", "compileall", "-q", "research", "tests"]),
    ("fresh-v17-safety", [interpreter, str(harness), str(root), str(fresh)]),
]


def blob(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


runs = []
for label, argv in commands:
    command = " ".join(argv)
    started = time.perf_counter_ns()
    proc = subprocess.run(argv, cwd=root, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)
    elapsed = time.perf_counter_ns() - started
    raw = proc.stdout
    (output / f"{env_id.lower()}-{label}.log").write_bytes(raw)
    match = re.search(rb"Ran ([0-9]+) tests", raw)
    runs.append({
        "label": label,
        "command": command,
        "command_sha256": hashlib.sha256(command.encode()).hexdigest(),
        "exit_code": proc.returncode,
        "elapsed_ns": elapsed,
        "output_bytes": len(raw),
        "output_sha256": hashlib.sha256(raw).hexdigest(),
        "output_git_blob_sha1": blob(raw),
        "tests": int(match.group(1)) if match else None,
    })

receipts = {}
for name, path in (("cycle127_boundary", boundary), ("retained_safety339", safety), ("fresh_v17", fresh)):
    raw = path.read_bytes() if path.exists() else b""
    value = json.loads(raw) if raw else {}
    receipts[name] = {
        "path": path.name,
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "git_blob_sha1": blob(raw),
        "counters": {key: value.get(key) for key in (
            "cases", "matched", "unsafe_accepts", "unexpected_acceptance", "false_rejects",
            "false_rejection", "untyped_errors", "prevalidation_callbacks", "wrong_type_hash_calls",
            "unexpected_hash_rows", "unexpected_callback_rows", "classification_drift", "fd_delta",
        ) if key in value},
    }

summary = {
    "schema": "project-om.cycle130.mapping-v17.safety-replay.v1",
    "environment": env_id,
    "variables": variables,
    "interpreter": interpreter,
    "interpreter_version": subprocess.run([interpreter, "--version"], cwd=root, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT).stdout.decode().strip(),
    "runs": runs,
    "receipts": receipts,
}
raw = (json.dumps(summary, sort_keys=True, separators=(",", ":")) + "\n").encode()
(output / f"replay-{env_id.lower()}.json").write_bytes(raw)
print(json.dumps({"environment": env_id, "exits": {run["label"]: run["exit_code"] for run in runs}, "receipts": {key: value["counters"] for key, value in receipts.items()}}, sort_keys=True))
raise SystemExit(0 if all(run["exit_code"] == 0 for run in runs) else 1)
