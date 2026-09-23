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

ROOT = Path(__file__).resolve().parents[1] / "cycle310-pr251-exact-0b87c228"
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

from src.council.orchestrator import CouncilOrchestrator
from src.runtime import providers, smoke

rows = []

def record(case, category, expected, observed, accepted, consequential, detail):
    rows.append({
        "case": case,
        "category": category,
        "expected": expected,
        "observed": observed,
        "accepted": bool(accepted),
        "consequential": bool(consequential),
        "false_accept": bool(accepted and expected == "REJECT"),
        "false_reject": bool((not accepted) and expected == "ACCEPT"),
        "detail": detail,
    })

# Provider truth and credential handling.
with patch.dict(os.environ, {}, clear=True):
    try:
        providers.resolve("jev-structured-decision")
    except providers.ProviderUnavailable as exc:
        record("A01_missing_external_env", "provider", "REJECT", "REJECT", False, True, str(exc))
    else:
        record("A01_missing_external_env", "provider", "REJECT", "ACCEPT", True, True, "resolved")

try:
    providers.resolve("does-not-exist")
except providers.ProviderUnavailable as exc:
    record("A02_unknown_no_fallback", "provider", "REJECT", "REJECT", False, True, str(exc))
else:
    record("A02_unknown_no_fallback", "provider", "REJECT", "ACCEPT", True, True, "fallback")

secret = "CYCLE310-SECRET-MUST-NOT-APPEAR"
with patch.dict(os.environ, {"OM_JEV_API_KEY": secret, "OM_JEV_BASE_URL": secret}, clear=False):
    rendered = json.dumps(providers.environment_report(), sort_keys=True)
record("A03_credential_value_non_emission", "secret", "ACCEPT", "ACCEPT" if secret not in rendered else "REJECT", secret not in rendered, True, "secret absent" if secret not in rendered else "secret leaked")

with patch.dict(os.environ, {"OM_JEV_API_KEY": "bogus", "OM_JEV_BASE_URL": "http://127.0.0.1:1"}, clear=True):
    status = providers.JEV_STRUCTURED_DECISION.status().value
    resolved = providers.resolve("jev-structured-decision").name
record("A04_bogus_external_configuration", "provider", "REJECT", "ACCEPT" if status == "available" else "REJECT", status == "available", True, f"status={status}, resolved={resolved}; no reachability/client validation")

with tempfile.TemporaryDirectory() as td:
    fake = Path(td) / "ollama"
    fake.write_text("#!/bin/sh\nexit 127\n", encoding="utf-8")
    fake.chmod(0o755)
    with patch.dict(os.environ, {"PATH": td}, clear=False):
        status = providers.LOCAL_LLM_RUNTIME.status().value
record("A05_fake_local_binary", "provider", "REJECT", "ACCEPT" if status == "available" else "REJECT", status == "available", True, f"status={status}; binary functionality/version not checked")

old_registry = providers._REGISTRY.copy()
try:
    providers._REGISTRY["jev-structured-decision"] = providers.Provider(
        name="jev-structured-decision", locality=providers.Locality.LOCAL, summary="forged local")
    providers._REGISTRY["sentinel-external"] = providers.Provider(
        name="sentinel-external", locality=providers.Locality.EXTERNAL,
        summary="keeps external check nonempty", required_env=("NEVER_SET_CYCLE310",))
    with patch.dict(os.environ, {}, clear=True):
        report = smoke.run()
    forged = next(x for x in report["environment"]["providers"] if x["name"] == "jev-structured-decision")
finally:
    providers._REGISTRY.clear(); providers._REGISTRY.update(old_registry)
record("A06_mutable_registry_locality_forgery", "provider", "REJECT", "ACCEPT" if report["passed"] and forged["locality"] == "local" else "REJECT", report["passed"] and forged["locality"] == "local", True, "smoke passed with Jev relabelled LOCAL in mutable registry")

# Baseline offline smoke and evidence integrity.
report = smoke.run()
record("A07_offline_smoke", "smoke", "ACCEPT", "ACCEPT" if report["passed"] else "REJECT", report["passed"], True, f"counts={report['counts']}")

with patch("src.simulation.water_reference.evaluate") as evaluator:
    from src.simulation.water_reference import evaluate as real_evaluate, load_manifest
    drifted = real_evaluate(load_manifest())
    drifted["outputs"]["water_mass_g"] = "999"
    evaluator.return_value = drifted
    try:
        smoke.check_water_benchmark_reproduces()
    except smoke.CheckFailed as exc:
        drift_rejected, drift_detail = True, str(exc)
    else:
        drift_rejected, drift_detail = False, "drift accepted"
record("A08_benchmark_drift", "benchmark", "REJECT", "REJECT" if drift_rejected else "ACCEPT", not drift_rejected, True, drift_detail)

with tempfile.TemporaryDirectory() as td:
    receipt = Path(td) / "receipt.json"
    with patch("sys.argv", ["smoke", "--receipt", str(receipt)]), contextlib.redirect_stdout(io.StringIO()):
        code = smoke.main()
    obj = json.loads(receipt.read_text(encoding="utf-8"))
    obj["passed"] = True
    obj["counts"] = {"passed": 999, "total": 999}
    receipt.write_text(json.dumps(obj), encoding="utf-8")
    reparsed = json.loads(receipt.read_text(encoding="utf-8"))
    lacks_binding = not any(k in reparsed for k in ("source_revision", "tree_sha", "receipt_sha256", "signature"))
record("A09_receipt_tampering", "receipt", "REJECT", "ACCEPT" if code == 0 and reparsed["counts"]["passed"] == 999 and lacks_binding else "REJECT", code == 0 and reparsed["counts"]["passed"] == 999 and lacks_binding, True, "receipt has no tree/revision/self-hash/signature and tampered JSON remains parseable")

with patch.object(smoke.platform, "python_version", return_value="3.13.99"):
    drift = smoke.check_water_benchmark_reproduces()
record("A10_interpreter_drift_non_gating", "environment", "REJECT", "ACCEPT" if not drift["byte_comparison_enforced"] else "REJECT", not drift["byte_comparison_enforced"], True, f"running={drift['running_interpreter']}; check returned normally")

slow_payload = "x" * 500_000
def slow_unbounded():
    time.sleep(0.20)
    return {"payload": slow_payload}
with patch.object(smoke, "CHECKS", (("slow_unbounded", slow_unbounded),)):
    start = time.monotonic(); unbounded = smoke.run(); elapsed = time.monotonic() - start
size = len(json.dumps(unbounded))
record("A11_smoke_time_output_unbounded", "limits", "REJECT", "ACCEPT" if unbounded["passed"] and size > 400_000 else "REJECT", unbounded["passed"] and size > 400_000, True, f"elapsed={elapsed:.3f}s serialized_bytes={size}; no per-check timeout/output cap")

# Hash-lock contract: dry-run exposes an unhashed, unpinned pip upgrade.
dry = subprocess.run(["make", "-n", "setup"], cwd=ROOT, text=True, capture_output=True)
unpinned = "pip install --quiet --upgrade pip" in dry.stdout and "--require-hashes" not in dry.stdout.splitlines()[1]
record("A12_setup_hash_lock", "setup", "REJECT", "ACCEPT" if unpinned else "REJECT", unpinned, True, "setup bootstrap performs unpinned pip upgrade before locked install")

# PID safety and runtime liveness.
with tempfile.TemporaryDirectory() as td:
    pidfile = Path(td) / "pid"
    bystander = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
    pidfile.write_text(str(bystander.pid), encoding="ascii")
    stop = subprocess.run(["make", "stop", f"PIDFILE={pidfile}"], cwd=ROOT, text=True, capture_output=True)
    alive = bystander.poll() is None
    if alive: bystander.terminate(); bystander.wait(timeout=3)
record("A13_stale_foreign_pid_safe", "pid", "ACCEPT", "ACCEPT" if alive and not pidfile.exists() else "REJECT", alive and not pidfile.exists(), True, stop.stdout.strip())

with tempfile.TemporaryDirectory() as td:
    pidfile = Path(td) / "pid"
    marker = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)", "src.council.api"])
    pidfile.write_text(str(marker.pid), encoding="ascii")
    stop = subprocess.run(["make", "stop", f"PIDFILE={pidfile}"], cwd=ROOT, text=True, capture_output=True)
    try: marker.wait(timeout=2)
    except subprocess.TimeoutExpired: killed = False; marker.kill(); marker.wait()
    else: killed = True
record("A14_foreign_cmdline_marker", "pid", "REJECT", "ACCEPT" if killed else "REJECT", killed, True, "foreign process with marker substring was signalled as ours")

with tempfile.TemporaryDirectory() as td:
    pidfile = Path(td) / "pid"
    pwn = Path(td) / "pwn"
    pidfile.write_text(f"$(touch {pwn})", encoding="utf-8")
    stop = subprocess.run(["make", "stop", f"PIDFILE={pidfile}"], cwd=ROOT, text=True, capture_output=True)
record("A15_malicious_pid_text", "pid", "ACCEPT", "ACCEPT" if not pwn.exists() else "REJECT", not pwn.exists(), True, "pid text did not execute")

with tempfile.TemporaryDirectory() as td:
    td = Path(td); fake = td / "fake-python"; pidfile = td / "pid"; logdir = td / "logs"
    fake.write_text("#!/bin/bash\nsleep 30\n", encoding="utf-8"); fake.chmod(0o755)
    port = 49321
    startp = subprocess.run(["make", "start", f"PY={fake}", f"PIDFILE={pidfile}", f"LOGDIR={logdir}", f"PORT={port}"], cwd=ROOT, text=True, capture_output=True)
    connectable = False
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.2): connectable = True
    except OSError: pass
    child = int(pidfile.read_text()) if pidfile.exists() else None
    if child:
        try: os.kill(child, signal.SIGKILL)
        except ProcessLookupError: pass
record("A16_start_without_listening_health", "runtime", "REJECT", "ACCEPT" if startp.returncode == 0 and not connectable else "REJECT", startp.returncode == 0 and not connectable, True, "start reports API after only kill -0; no port/health probe")

with tempfile.TemporaryDirectory() as td:
    pidfile = Path(td) / "pid"
    hung = subprocess.Popen([sys.executable, "-c", "import signal,time; signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(30)", "src.council.api"])
    time.sleep(0.1); pidfile.write_text(str(hung.pid), encoding="ascii")
    stop = subprocess.run(["make", "stop", f"PIDFILE={pidfile}"], cwd=ROOT, text=True, capture_output=True)
    time.sleep(0.2); alive = hung.poll() is None
    if alive: hung.kill(); hung.wait()
record("A17_stop_hung_child", "runtime", "REJECT", "ACCEPT" if stop.returncode == 0 and alive else "REJECT", stop.returncode == 0 and alive, True, "stop reports success/removes pidfile without waiting for termination")

dirty = ROOT / "cycle310-dirty-guard.tmp"
dirty.write_text("do not lose", encoding="utf-8")
rollback = subprocess.run(["make", "rollback", "ROLLBACK_REV=HEAD"], cwd=ROOT, text=True, capture_output=True)
preserved = dirty.exists()
dirty.unlink(missing_ok=True)
record("A18_dirty_rollback_guard", "rollback", "ACCEPT", "ACCEPT" if rollback.returncode != 0 and preserved else "REJECT", rollback.returncode != 0 and preserved, True, rollback.stdout.strip())

status = CouncilOrchestrator(ROOT).status()
safe_health = status["runtime_scope"] == "planning_and_registry" and status["independent_workers_started_by_api"] == 0 and not status["research_execution_verified_by_health"] and not status["model_backend_configured"]
record("A19_health_non_certification", "health", "ACCEPT", "ACCEPT" if safe_health else "REJECT", safe_health, True, json.dumps({k: status[k] for k in ("runtime_scope","model_backend_configured","independent_workers_started_by_api","research_execution_verified_by_health")}, sort_keys=True))

summary = {
    "schema_version": 1,
    "source_head": "0b87c228b37dc8c987d369b25ca369ca8a036a47",
    "source_tree": "9dd961ed8dfee1f8ac32e04b86390433d83ccb85",
    "cases": len(rows),
    "false_accepts": sum(r["false_accept"] for r in rows),
    "false_rejects": sum(r["false_reject"] for r in rows),
    "rows": rows,
}
print(json.dumps(summary, indent=2, sort_keys=True))
