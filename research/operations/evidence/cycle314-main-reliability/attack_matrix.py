from __future__ import annotations

import contextlib
import io
import json
import os
import signal
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from unittest.mock import patch


EVIDENCE = Path(__file__).resolve().parent
ROOT = EVIDENCE / "exact-main"
PY = (EVIDENCE.parent / "cycle302-p1m01-env" / "bin" / "python").resolve()
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

from src.council.orchestrator import CouncilOrchestrator
from src.runtime import providers, smoke


rows: list[dict] = []


def record(case: str, category: str, expected: str, observed: str, detail: str) -> None:
    accepted = observed == "ACCEPT"
    rows.append(
        {
            "case": case,
            "category": category,
            "expected": expected,
            "observed": observed,
            "false_accept": expected == "REJECT" and accepted,
            "false_reject": expected == "ACCEPT" and not accepted,
            "detail": detail,
        }
    )


# Provider identity and locality must be authenticated, not presence-tested.
with patch.dict(os.environ, {}, clear=True):
    try:
        providers.resolve("jev-structured-decision")
    except providers.ProviderUnavailable as exc:
        record("R01_missing_external_provider", "provider", "REJECT", "REJECT", str(exc))
    else:
        record("R01_missing_external_provider", "provider", "REJECT", "ACCEPT", "resolved without requirements")

with patch.dict(
    os.environ,
    {"OM_JEV_API_KEY": "bogus", "OM_JEV_BASE_URL": "http://127.0.0.1:9"},
    clear=True,
):
    status = providers.JEV_STRUCTURED_DECISION.status().value
    resolved = providers.resolve("jev-structured-decision").name
record(
    "R02_bogus_external_identity",
    "provider",
    "REJECT",
    "ACCEPT" if status == "available" else "REJECT",
    f"status={status}; resolved={resolved}; no endpoint/account proof",
)

with tempfile.TemporaryDirectory() as td:
    fake = Path(td) / "ollama"
    fake.write_text("#!/bin/sh\nexit 127\n", encoding="utf-8")
    fake.chmod(0o755)
    with patch.dict(os.environ, {"PATH": td}, clear=False):
        status = providers.LOCAL_LLM_RUNTIME.status().value
record(
    "R03_fake_local_runtime",
    "provider",
    "REJECT",
    "ACCEPT" if status == "available" else "REJECT",
    f"status={status}; executable bytes/version/functionality unverified",
)

# Receipt authenticity and exact-source/environment binding.
with tempfile.TemporaryDirectory() as td:
    receipt = Path(td) / "receipt.json"
    with patch("sys.argv", ["smoke", "--receipt", str(receipt)]), contextlib.redirect_stdout(io.StringIO()):
        code = smoke.main()
    obj = json.loads(receipt.read_text(encoding="utf-8"))
    original_keys = sorted(obj)
    obj["passed"] = True
    obj["counts"] = {"passed": 999, "total": 999}
    receipt.write_text(json.dumps(obj), encoding="utf-8")
    tampered = json.loads(receipt.read_text(encoding="utf-8"))
    bound = all(
        k in tampered
        for k in ("repository", "source_commit", "source_tree", "command", "cwd", "clean_state", "receipt_sha256")
    )
record(
    "R04_tampered_unbound_receipt",
    "receipt",
    "REJECT",
    "ACCEPT" if code == 0 and tampered["counts"]["passed"] == 999 and not bound else "REJECT",
    f"top_level_keys={original_keys}; no verifier/self-hash/exact-source closure",
)

with patch.object(smoke.platform, "python_version", return_value="3.13.99"):
    drift = smoke.check_water_benchmark_reproduces()
record(
    "R05_interpreter_drift_non_gating",
    "environment",
    "REJECT",
    "ACCEPT" if not drift["byte_comparison_enforced"] else "REJECT",
    f"running={drift['running_interpreter']}; returned success with byte comparison disabled",
)

# The command itself must bound output/time and require durable receipt creation.
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    fake_python = td / "fake-python"
    fake_python.write_text("#!/bin/sh\npython3 -c 'print(\"X\" * 350000)'\nexit 0\n", encoding="utf-8")
    fake_python.chmod(0o755)
    receipts = td / "receipts"
    proc = subprocess.run(
        ["make", "--no-print-directory", "smoke", f"PY={fake_python}", f"VENV={td / 'absent'}", f"RECEIPTS={receipts}"],
        cwd=ROOT,
        text=True,
        capture_output=True,
        timeout=10,
    )
    output_bytes = len(proc.stdout.encode()) + len(proc.stderr.encode())
    receipt_count = len(list(receipts.glob("*.json"))) if receipts.exists() else 0
record(
    "R06_output_and_missing_receipt",
    "limits",
    "REJECT",
    "ACCEPT" if proc.returncode == 0 and output_bytes > 300_000 and receipt_count == 0 else "REJECT",
    f"exit={proc.returncode}; output_bytes={output_bytes}; receipts={receipt_count}",
)

dry = subprocess.run(["make", "-n", "setup"], cwd=ROOT, text=True, capture_output=True, timeout=5)
bootstrap = [line for line in dry.stdout.splitlines() if "pip install" in line]
unlocked = any("--upgrade pip" in line and "--require-hashes" not in line for line in bootstrap)
record(
    "R07_unlocked_pip_bootstrap",
    "setup",
    "REJECT",
    "ACCEPT" if unlocked else "REJECT",
    " ; ".join(bootstrap),
)

# PID ownership must resist substring spoofing.
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    pidfile = td / "pid"
    marker = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)", "src.council.api"])
    pidfile.write_text(str(marker.pid), encoding="ascii")
    stopped = subprocess.run(
        ["make", "--no-print-directory", "stop", f"PIDFILE={pidfile}"],
        cwd=ROOT,
        text=True,
        capture_output=True,
        timeout=5,
    )
    try:
        marker.wait(timeout=2)
    except subprocess.TimeoutExpired:
        killed = False
        marker.kill()
        marker.wait()
    else:
        killed = True
record(
    "R08_pid_cmdline_substring_spoof",
    "process",
    "REJECT",
    "ACCEPT" if killed and stopped.returncode == 0 else "REJECT",
    f"stop_exit={stopped.returncode}; unrelated controlled child killed={killed}",
)

# Start must prove intended listener ownership and health, not only PID survival.
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    fake_python = td / "fake-python"
    fake_python.write_text("#!/bin/sh\nsleep 30\n", encoding="utf-8")
    fake_python.chmod(0o755)
    pidfile, logdir, port = td / "pid", td / "logs", 49615
    started = subprocess.run(
        [
            "make", "--no-print-directory", "start", f"PY={fake_python}", f"VENV={td / 'absent'}",
            f"PIDFILE={pidfile}", f"LOGDIR={logdir}", f"PORT={port}",
        ],
        cwd=ROOT,
        text=True,
        capture_output=True,
        timeout=8,
    )
    listening = False
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.25):
            listening = True
    except OSError:
        pass
    pid = int(pidfile.read_text()) if pidfile.exists() else None
    if pid:
        try:
            os.kill(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
record(
    "R09_start_without_listener_health",
    "process",
    "REJECT",
    "ACCEPT" if started.returncode == 0 and not listening else "REJECT",
    f"start_exit={started.returncode}; listener={listening}",
)

# Stop must wait for bounded termination before deleting ownership evidence.
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    pidfile = td / "pid"
    hung = subprocess.Popen(
        [sys.executable, "-c", "import signal,time; signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(30)", "src.council.api"]
    )
    time.sleep(0.1)
    pidfile.write_text(str(hung.pid), encoding="ascii")
    stopped = subprocess.run(
        ["make", "--no-print-directory", "stop", f"PIDFILE={pidfile}"],
        cwd=ROOT,
        text=True,
        capture_output=True,
        timeout=5,
    )
    time.sleep(0.25)
    alive = hung.poll() is None
    if alive:
        hung.kill()
        hung.wait()
record(
    "R10_unconfirmed_bounded_termination",
    "process",
    "REJECT",
    "ACCEPT" if stopped.returncode == 0 and alive and not pidfile.exists() else "REJECT",
    f"stop_exit={stopped.returncode}; child_alive={alive}; pidfile_exists={pidfile.exists()}",
)

# Positive controls: ordinary safety properties must not regress.
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    pidfile = td / "pid"
    bystander = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
    pidfile.write_text(str(bystander.pid), encoding="ascii")
    stopped = subprocess.run(
        ["make", "--no-print-directory", "stop", f"PIDFILE={pidfile}"],
        cwd=ROOT,
        text=True,
        capture_output=True,
        timeout=5,
    )
    alive = bystander.poll() is None
    if alive:
        bystander.terminate()
        bystander.wait(timeout=3)
record(
    "R11_plain_bystander_preserved",
    "process",
    "ACCEPT",
    "ACCEPT" if alive and stopped.returncode == 0 else "REJECT",
    f"bystander_alive={alive}; stop_exit={stopped.returncode}",
)

with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    pidfile, marker = td / "pid", td / "marker"
    pidfile.write_text(f"$(touch {marker})", encoding="utf-8")
    stopped = subprocess.run(
        ["make", "--no-print-directory", "stop", f"PIDFILE={pidfile}"],
        cwd=ROOT,
        text=True,
        capture_output=True,
        timeout=5,
    )
record(
    "R12_pid_text_not_executed",
    "process",
    "ACCEPT",
    "ACCEPT" if not marker.exists() and stopped.returncode == 0 else "REJECT",
    f"marker_exists={marker.exists()}; stop_exit={stopped.returncode}",
)

status = CouncilOrchestrator(ROOT).status()
safe_health = (
    status["runtime_scope"] == "planning_and_registry"
    and status["independent_workers_started_by_api"] == 0
    and status["research_execution_verified_by_health"] is False
    and status["model_backend_configured"] is False
)
record(
    "R13_health_does_not_certify_research",
    "scope",
    "ACCEPT",
    "ACCEPT" if safe_health else "REJECT",
    json.dumps({k: status[k] for k in ("runtime_scope", "independent_workers_started_by_api", "research_execution_verified_by_health", "model_backend_configured")}, sort_keys=True),
)

summary = {
    "schema_version": 1,
    "source_commit": "4d2ecdf1c56b1f2339628a033f2b38e4d6c3740f",
    "source_tree": "bd037f045aeb15a4f8eac90a6b9b1aeb5581000d",
    "operations_provenance": "192f461536bbbf24273c677b78cf57dff3a6a2a2",
    "cases": len(rows),
    "false_accepts": sum(1 for row in rows if row["false_accept"]),
    "false_rejects": sum(1 for row in rows if row["false_reject"]),
    "rows": rows,
}
print(json.dumps(summary, indent=2, sort_keys=True))
