from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import os
import platform
import re
import signal
import subprocess
import tempfile
import time
from pathlib import Path


FINALIZATION = "finalization.json"
CHECKSUMS = "checksums.json"
LOCK_PATH = Path("requirements-cycle296.lock")
ENVIRONMENT_LOCK_PATH = Path("validation/cycle296-environment-lock.json")
LABEL = re.compile(r"[a-z][a-z0-9-]{0,47}\Z")
HARD_TIMEOUT_SECONDS = 300
HARD_COMMAND_OUTPUT_BYTES = 262_144
HARD_AGGREGATE_OUTPUT_BYTES = 2_097_152
OPERATIONAL_REQUIRED = (
    "dispatcher-authority-proof.json",
    "candidate-authority-proof.json",
    "requested-revision.txt",
    "authenticated-tree.txt",
    "operations-head.txt",
    "environment.json",
    "pre-status.txt",
    "dirty-input.txt",
    "install.log",
    "install.json",
    "compile.log",
    "compile.json",
    "startup.log",
    "startup.json",
    "trust-focused.log",
    "trust-focused.json",
    "workbench-focused.log",
    "workbench-focused.json",
    "pna-evidence-water.log",
    "pna-evidence-water.json",
    "parallel-integration.log",
    "parallel-integration.json",
    "water-output.log",
    "water-output.json",
    "water-golden.log",
    "water-golden.json",
    "full-suite.log",
    "full-suite.json",
)


def _fixed_root(runner_temp: Path, supplied: Path) -> Path:
    expected = (runner_temp / "cycle293-evidence").resolve(strict=False)
    actual = supplied.resolve(strict=False)
    if actual != expected:
        raise ValueError("EVIDENCE_ROOT_MISMATCH")
    return actual


def atomic_write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_name, path)
        directory_fd = os.open(path.parent, os.O_DIRECTORY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
    finally:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass


def _read_budget(root: Path) -> int:
    path = root / ".output-budget.json"
    if not path.exists():
        return 0
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError("OUTPUT_BUDGET_INVALID") from exc
    if type(value) is not dict or set(value) != {"schema_version", "observed_bytes"}:
        raise ValueError("OUTPUT_BUDGET_INVALID")
    if value["schema_version"] != 1 or type(value["observed_bytes"]) is not int:
        raise ValueError("OUTPUT_BUDGET_INVALID")
    if value["observed_bytes"] < 0:
        raise ValueError("OUTPUT_BUDGET_INVALID")
    return value["observed_bytes"]


def bounded_run(
    evidence: Path,
    runner_temp: Path,
    label: str,
    command: tuple[str, ...],
    timeout_seconds: int,
    max_output_bytes: int,
    aggregate_max_bytes: int,
) -> int:
    root = _fixed_root(runner_temp, evidence)
    root.mkdir(parents=True, exist_ok=True)
    if not LABEL.fullmatch(label) or not command or any(type(item) is not str or not item for item in command):
        raise ValueError("COMMAND_SCHEMA_INVALID")
    if type(timeout_seconds) is not int or not 1 <= timeout_seconds <= HARD_TIMEOUT_SECONDS:
        raise ValueError("COMMAND_TIMEOUT_INVALID")
    if type(max_output_bytes) is not int or not 1 <= max_output_bytes <= HARD_COMMAND_OUTPUT_BYTES:
        raise ValueError("COMMAND_OUTPUT_LIMIT_INVALID")
    if type(aggregate_max_bytes) is not int or not 1 <= aggregate_max_bytes <= HARD_AGGREGATE_OUTPUT_BYTES:
        raise ValueError("AGGREGATE_OUTPUT_LIMIT_INVALID")
    if (root / f"{label}.json").exists() or (root / f"{label}.log").exists():
        raise ValueError("COMMAND_LABEL_REUSED")
    observed_before = _read_budget(root)
    if observed_before >= aggregate_max_bytes:
        raise ValueError("AGGREGATE_OUTPUT_LIMIT_EXHAUSTED")

    process = subprocess.Popen(
        list(command), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True
    )
    assert process.stdout is not None
    os.set_blocking(process.stdout.fileno(), False)
    retained = bytearray()
    digest = hashlib.sha256()
    observed = 0
    timed_out = False
    output_limited = False
    aggregate_limited = False
    started = time.monotonic()
    while True:
        if time.monotonic() - started > timeout_seconds and process.poll() is None:
            timed_out = True
            os.killpg(process.pid, signal.SIGKILL)
        try:
            chunk = os.read(process.stdout.fileno(), 65_536)
        except BlockingIOError:
            chunk = b""
        if chunk:
            digest.update(chunk)
            observed += len(chunk)
            remaining = max_output_bytes - len(retained)
            if remaining > 0:
                retained.extend(chunk[:remaining])
            if observed > max_output_bytes and process.poll() is None:
                output_limited = True
                os.killpg(process.pid, signal.SIGKILL)
            if observed_before + observed > aggregate_max_bytes and process.poll() is None:
                aggregate_limited = True
                os.killpg(process.pid, signal.SIGKILL)
        if process.poll() is not None:
            # A final non-blocking drain captures bytes already emitted before termination.
            while True:
                try:
                    tail = os.read(process.stdout.fileno(), 65_536)
                except BlockingIOError:
                    tail = b""
                if not tail:
                    break
                digest.update(tail)
                observed += len(tail)
                remaining = max_output_bytes - len(retained)
                if remaining > 0:
                    retained.extend(tail[:remaining])
                output_limited = output_limited or observed > max_output_bytes
                aggregate_limited = aggregate_limited or observed_before + observed > aggregate_max_bytes
            break
        time.sleep(0.01)
    returncode = int(process.returncode)
    process.stdout.close()
    output_limited = output_limited or observed > max_output_bytes
    aggregate_limited = aggregate_limited or observed_before + observed > aggregate_max_bytes
    atomic_write(root / f"{label}.log", bytes(retained))
    status = (
        "TIMEOUT" if timed_out else
        "OUTPUT_LIMIT" if output_limited else
        "AGGREGATE_LIMIT" if aggregate_limited else
        "PASS" if returncode == 0 else "COMMAND_FAILED"
    )
    metadata = {
        "schema_version": 1,
        "label": label,
        "command": list(command),
        "timeout_seconds": timeout_seconds,
        "max_output_bytes": max_output_bytes,
        "aggregate_max_bytes": aggregate_max_bytes,
        "observed_bytes": observed,
        "observed_sha256": digest.hexdigest(),
        "retained_bytes": len(retained),
        "truncated": observed > len(retained),
        "process_returncode": returncode,
        "status": status,
    }
    atomic_write(root / f"{label}.json", (json.dumps(metadata, sort_keys=True) + "\n").encode())
    atomic_write(root / ".output-budget.json", (json.dumps({
        "schema_version": 1,
        "observed_bytes": observed_before + observed,
    }, sort_keys=True) + "\n").encode())
    if status == "PASS":
        return 0
    return {"TIMEOUT": 124, "OUTPUT_LIMIT": 125, "AGGREGATE_LIMIT": 126}.get(status, returncode or 1)


def verify_environment(lock_path: Path, output_path: Path) -> int:
    try:
        lock = json.loads(lock_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return 2
    required_keys = {
        "schema_version", "runner_label", "python_implementation", "python_version",
        "requirements_lock", "actions", "packages",
    }
    if type(lock) is not dict or set(lock) != required_keys or lock.get("schema_version") != 1:
        return 2
    requirement = lock.get("requirements_lock")
    if type(requirement) is not dict or set(requirement) != {"path", "sha256", "size_bytes"}:
        return 2
    path = Path(str(requirement["path"]))
    if path != LOCK_PATH or path.is_absolute() or ".." in path.parts:
        return 2
    try:
        data = path.read_bytes()
    except OSError:
        return 2
    if len(data) != requirement["size_bytes"] or hashlib.sha256(data).hexdigest() != requirement["sha256"]:
        return 2
    expected_packages = lock.get("packages")
    if type(expected_packages) is not dict or not expected_packages:
        return 2
    installed_versions: dict[str, set[str]] = {}
    for dist in importlib.metadata.distributions():
        raw_name = dist.metadata.get("Name")
        if raw_name:
            installed_versions.setdefault(raw_name.lower().replace("_", "-"), set()).add(dist.version)
    package_mismatches = {
        name: {"expected": version, "actual": sorted(installed_versions.get(name, set()))}
        for name, version in expected_packages.items()
        if type(name) is not str or type(version) is not str or version not in installed_versions.get(name, set())
    }
    python_ok = (
        platform.python_implementation() == lock.get("python_implementation")
        and platform.python_version() == lock.get("python_version")
    )
    payload = {
        "schema_version": 1,
        "runner_label": lock.get("runner_label"),
        "runner_image_os": os.environ.get("ImageOS", "LOCAL_UNSET"),
        "runner_image_version": os.environ.get("ImageVersion", "LOCAL_UNSET"),
        "platform": platform.platform(),
        "python_implementation": platform.python_implementation(),
        "python_version": platform.python_version(),
        "requirements_lock_sha256": hashlib.sha256(data).hexdigest(),
        "actions": lock.get("actions"),
        "packages": {
            name: expected_packages[name] if expected_packages[name] in installed_versions.get(name, set())
            else sorted(installed_versions.get(name, set()))
            for name in sorted(expected_packages)
        },
        "package_mismatches": package_mismatches,
        "verdict": "PASS" if python_ok and not package_mismatches else "FAIL",
    }
    atomic_write(output_path, (json.dumps(payload, indent=2, sort_keys=True) + "\n").encode())
    return 0 if payload["verdict"] == "PASS" else 1


def ledger(evidence: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    for path in sorted(item for item in evidence.rglob("*") if item.is_file()):
        relative = path.relative_to(evidence).as_posix()
        if relative == CHECKSUMS or relative.endswith(".tmp"):
            continue
        result[relative] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


def verify(evidence: Path) -> bool:
    try:
        checksums = json.loads((evidence / CHECKSUMS).read_text(encoding="utf-8"))
        final = json.loads((evidence / FINALIZATION).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    if type(checksums) is not dict or type(final) is not dict:
        return False
    if set(final) != {"schema_version", "verdict", "prior_status", "dirty", "missing"}:
        return False
    if type(final["schema_version"]) is not int or final["schema_version"] != 1:
        return False
    if type(final["verdict"]) is not str or type(final["prior_status"]) is not str:
        return False
    if type(final["dirty"]) is not bool or type(final["missing"]) is not list:
        return False
    if any(type(item) is not str for item in final["missing"]):
        return False
    if FINALIZATION not in checksums or "post-status.txt" not in checksums:
        return False
    for name, digest in checksums.items():
        if type(name) is not str or type(digest) is not str or len(digest) != 64:
            return False
        relative = Path(name)
        if relative.is_absolute() or ".." in relative.parts:
            return False
        path = evidence / relative
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            return False
    return set(checksums) == set(ledger(evidence))


def finalize(
    evidence: Path,
    runner_temp: Path,
    prior_status: str,
    dirty_text: str,
    required: tuple[str, ...],
    strict_operational_contract: bool = False,
) -> int:
    root = _fixed_root(runner_temp, evidence)
    root.mkdir(parents=True, exist_ok=True)
    if strict_operational_contract and tuple(sorted(required)) != tuple(sorted(OPERATIONAL_REQUIRED)):
        required = OPERATIONAL_REQUIRED
        contract_invalid = True
    else:
        contract_invalid = False
    missing = sorted(name for name in required if not (root / name).is_file())
    valid_prior_status = type(prior_status) is str and prior_status in {"success", "failure", "cancelled"}
    recorded_prior_status = prior_status if type(prior_status) is str else f"<invalid:{type(prior_status).__name__}>"
    aggregate_bytes = sum(path.stat().st_size for path in root.rglob("*") if path.is_file())
    oversized = sorted(
        path.relative_to(root).as_posix()
        for path in root.rglob("*.log")
        if path.is_file() and path.stat().st_size > HARD_COMMAND_OUTPUT_BYTES
    )
    if contract_invalid:
        verdict = "FAIL_EVIDENCE_CONTRACT"
    elif not valid_prior_status:
        verdict = "FAIL_INVALID_PRIOR_STATUS"
    elif prior_status != "success":
        verdict = "FAIL_PREVIOUS_STEP"
    elif dirty_text:
        verdict = "FAIL_DIRTY"
    elif missing:
        verdict = "FAIL_MISSING_EVIDENCE"
    elif oversized or aggregate_bytes > HARD_AGGREGATE_OUTPUT_BYTES:
        verdict = "FAIL_EVIDENCE_BUDGET"
    else:
        verdict = "PASS"
    atomic_write(root / "post-status.txt", dirty_text.encode())
    payload = {
        "schema_version": 1,
        "verdict": verdict,
        "prior_status": recorded_prior_status,
        "dirty": bool(dirty_text),
        "missing": missing,
    }
    atomic_write(root / FINALIZATION, (json.dumps(payload, sort_keys=True) + "\n").encode())
    atomic_write(root / CHECKSUMS, (json.dumps(ledger(root), indent=2, sort_keys=True) + "\n").encode())
    if not verify(root):
        return 2
    return 0 if verdict == "PASS" else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="mode", required=True)
    run_parser = subparsers.add_parser("run")
    run_parser.add_argument("--evidence", required=True)
    run_parser.add_argument("--runner-temp", required=True)
    run_parser.add_argument("--label", required=True)
    run_parser.add_argument("--timeout-seconds", required=True, type=int)
    run_parser.add_argument("--max-output-bytes", required=True, type=int)
    run_parser.add_argument("--aggregate-max-bytes", required=True, type=int)
    run_parser.add_argument("command", nargs=argparse.REMAINDER)

    environment_parser = subparsers.add_parser("environment")
    environment_parser.add_argument("--lock", required=True)
    environment_parser.add_argument("--output", required=True)

    finalize_parser = subparsers.add_parser("finalize")
    finalize_parser.add_argument("--evidence", required=True)
    finalize_parser.add_argument("--runner-temp", required=True)
    finalize_parser.add_argument("--prior-status", required=True)
    finalize_parser.add_argument("--dirty-file", required=True)
    finalize_parser.add_argument("--required", action="append", default=[])
    finalize_parser.add_argument("--contract", choices=("cycle296-exact-operational",), required=True)
    args = parser.parse_args(argv)
    try:
        if args.mode == "run":
            command = tuple(args.command[1:] if args.command[:1] == ["--"] else args.command)
            return bounded_run(
                Path(args.evidence), Path(args.runner_temp), args.label, command,
                args.timeout_seconds, args.max_output_bytes, args.aggregate_max_bytes,
            )
        if args.mode == "environment":
            return verify_environment(Path(args.lock), Path(args.output))
        try:
            dirty = Path(args.dirty_file).read_text(encoding="utf-8")
        except OSError:
            dirty = "DIRTY_STATUS_UNAVAILABLE\n"
        return finalize(
            Path(args.evidence), Path(args.runner_temp), args.prior_status, dirty,
            tuple(args.required), strict_operational_contract=True,
        )
    except (OSError, ValueError) as exc:
        print(str(exc), file=os.sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
