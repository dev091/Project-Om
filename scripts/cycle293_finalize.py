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
import sys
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
    "remote-ref-receipt.json",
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
HEX40 = re.compile(r"[0-9a-f]{40}\Z")
HEX64 = re.compile(r"[0-9a-f]{64}\Z")
COMMAND_LABELS = (
    "install", "compile", "startup", "trust-focused", "workbench-focused",
    "pna-evidence-water", "parallel-integration", "water-output",
    "water-golden", "full-suite",
)


def expected_command(label: str, root: Path) -> tuple[str, ...]:
    """The reviewed workflow's exact argv, independent of caller supplied evidence."""
    commands = {
        "install": ("python", "-m", "pip", "install", "--require-hashes", "--only-binary=:all:", "-r", "requirements-cycle296.lock"),
        "compile": ("python", "-m", "compileall", "-q", "src", "examples"),
        "startup": ("python", "-m", "unittest", "tests.test_council_startup", "-v"),
        "trust-focused": ("python", "-m", "unittest", "tests.test_repository_trust", "tests.test_cycle255_controller_cache", "tests.test_cycle255_workflow_identity", "tests.test_cycle256_candidate_only_evidence", "tests.test_cycle258_focused_targets", "-v"),
        "workbench-focused": ("python", "-m", "unittest", "tests.test_protected_evaluation", "tests.test_operations_receipt", "tests.test_workbench", "-v"),
        "pna-evidence-water": ("python", "-m", "unittest", "tests.test_pna_contract", "tests.test_evidence_contract", "tests.test_evidence_redteam_cycle8", "tests.test_operations", "tests.test_water_reference", "-v"),
        "parallel-integration": ("python", "-m", "unittest", "tests.test_parallel_executor", "tests.test_phase1_combined", "tests.test_phase1_parallel_combined", "-v"),
        "water-output": ("python", "-m", "src.simulation.water_reference"),
        "water-golden": ("sha256sum", str(root / "water-output.log"), "research/cycles/2026-09-10-water-reference-output.json"),
        "full-suite": ("python", "-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py", "-v"),
    }
    return commands[label]


COMMAND_TIMEOUTS = {
    "install": 300, "compile": 60, "startup": 30,
    "trust-focused": 120, "workbench-focused": 120,
    "pna-evidence-water": 120, "parallel-integration": 120,
    "water-output": 30, "water-golden": 30, "full-suite": 300,
}

COMMAND_ENVIRONMENT = {
    "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8",
    "PYTHONHASHSEED": "0", "PYTHONNOUSERSITE": "1",
}


def _executable_identity(path: Path) -> dict:
    resolved = path.resolve(strict=True)
    if not resolved.is_file() or not os.access(resolved, os.X_OK):
        raise ValueError("EXECUTABLE_INVALID")
    data = resolved.read_bytes()
    return {"path": str(resolved), "sha256": hashlib.sha256(data).hexdigest(),
            "size_bytes": len(data)}


def _execution_contract(label: str, root: Path, runner_temp: Path) -> tuple[tuple[str, ...], dict, dict]:
    canonical = expected_command(label, root)
    executable = Path(sys.executable if canonical[0] == "python" else "/usr/bin/sha256sum")
    identity = _executable_identity(executable)
    if canonical[0] == "python":
        if platform.python_implementation() != "CPython" or platform.python_version() != "3.12.14":
            raise ValueError("PYTHON_EXECUTABLE_VERSION_INVALID")
    environment = {
        **COMMAND_ENVIRONMENT,
        "PATH": str(Path(identity["path"]).parent) + ":/usr/bin:/bin",
        "HOME": str(runner_temp.resolve(strict=True)),
        "PYTHONPYCACHEPREFIX": str((runner_temp / "cycle293-pycache").resolve(strict=False)),
        "PIP_DISABLE_PIP_VERSION_CHECK": "1",
        "PIP_NO_INPUT": "1",
    }
    return (identity["path"], *canonical[1:]), identity, environment


def _actual_candidate_cwd() -> str:
    cwd = Path.cwd().resolve(strict=True)
    git = subprocess.run(["/usr/bin/git", "rev-parse", "--show-toplevel"],
                         cwd=cwd, env={"PATH": "/usr/bin:/bin", "LANG": "C"},
                         check=True, capture_output=True, text=True).stdout.strip()
    if cwd != Path(git).resolve(strict=True) or cwd != Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True):
        raise ValueError("CANDIDATE_CWD_INVALID")
    return str(cwd)


def _repository_context():
    # When staged, Python imports from the immutable trusted directory first.
    if Path(__file__).name == "finalize.py":
        from authority import GitRepository, REPOSITORY, MAIN_REF
    else:
        from scripts.cycle293_authority import GitRepository, REPOSITORY, MAIN_REF

    def revision(ref: str) -> str:
        result = subprocess.run(
            ["/usr/bin/git", "rev-parse", "--verify", ref], check=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            env={"PATH": "/usr/bin:/bin", "LANG": "C", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null"},
        ).stdout.strip()
        if HEX40.fullmatch(result) is None:
            raise ValueError("REPOSITORY_REF_INVALID")
        return result

    return GitRepository(), {
        "candidate": revision("HEAD"),
        "dispatcher": revision("refs/remotes/origin/main"),
        "operations": revision("refs/remotes/origin/om-research-operations"),
        "repository": os.environ.get("GITHUB_REPOSITORY"),
        "ref": os.environ.get("GITHUB_REF"),
        "workflow_sha": os.environ.get("GITHUB_WORKFLOW_SHA"),
        "expected_repository": REPOSITORY,
        "expected_ref": MAIN_REF,
    }


def _authenticate_repository(root: Path) -> tuple[dict, dict]:
    if Path(__file__).name == "finalize.py":
        from authority import CandidateContext, DispatchContext, verify_candidate, verify_dispatcher
    else:
        from scripts.cycle293_authority import CandidateContext, DispatchContext, verify_candidate, verify_dispatcher
    repo, refs = _repository_context()
    receipt_bytes = (root.parent / "cycle293-run-start-receipt.json").read_bytes()
    if (root / "remote-ref-receipt.json").read_bytes() != receipt_bytes:
        raise ValueError("REMOTE_REF_RECEIPT_MISMATCH")
    receipt = json.loads(receipt_bytes)
    if type(receipt) is not dict or set(receipt) != {
        "schema_version", "repository", "remote", "main", "operations",
        "candidate_revision", "candidate_branch", "candidate_branch_head", "semantics",
    } or receipt["schema_version"] != 1 or receipt["repository"] != refs["expected_repository"] or (
        receipt["remote"] not in ("https://github.com/dev091/Project-Om", "https://github.com/dev091/Project-Om.git")
    ) or receipt["semantics"] != "run-start-snapshot; later branch moves permitted" or (
        type(receipt["candidate_branch"]) is not str or
        re.fullmatch(r"refs/heads/[A-Za-z0-9._/-]+", receipt["candidate_branch"]) is None
    ) or any(HEX40.fullmatch(str(receipt[key])) is None for key in (
        "main", "operations", "candidate_revision", "candidate_branch_head"
    )) or receipt["candidate_branch_head"] != receipt["candidate_revision"]:
        raise ValueError("REMOTE_REF_RECEIPT_INVALID")
    requested = _single_hex(root / "requested-revision.txt")
    operations = _single_hex(root / "operations-head.txt")
    tree = _single_hex(root / "authenticated-tree.txt")
    if (
        requested != refs["candidate"] or operations != refs["operations"]
        or receipt["candidate_revision"] != requested
        or receipt["operations"] != operations
        or receipt["main"] != refs["dispatcher"]
        or refs["dispatcher"] != refs["workflow_sha"]
        or refs["repository"] != refs["expected_repository"]
        or refs["ref"] != refs["expected_ref"]
    ):
        raise ValueError("REPOSITORY_CONTEXT_MISMATCH")
    dispatch = dict(verify_dispatcher(repo, operations, DispatchContext(
        refs["repository"], refs["ref"], refs["dispatcher"],
        refs["dispatcher"], refs["dispatcher"], repo.tree_at(refs["dispatcher"]),
    )))
    candidate = dict(verify_candidate(repo, operations, CandidateContext(
        requested, requested, tree,
    ), dispatch))
    if _json_object(root / "dispatcher-authority-proof.json", set(dispatch)) != dispatch:
        raise ValueError("DISPATCHER_PROOF_REAUTHENTICATION_FAILED")
    if _json_object(root / "candidate-authority-proof.json", set(candidate)) != candidate:
        raise ValueError("CANDIDATE_PROOF_REAUTHENTICATION_FAILED")
    return dispatch, candidate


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
    if label in COMMAND_LABELS and (
        command != expected_command(label, root)
        or timeout_seconds != COMMAND_TIMEOUTS[label]
        or max_output_bytes != HARD_COMMAND_OUTPUT_BYTES
        or aggregate_max_bytes != HARD_AGGREGATE_OUTPUT_BYTES
    ):
        raise ValueError("COMMAND_SPEC_MISMATCH")
    if label in COMMAND_LABELS and any(
        not (root / f"{previous}.json").is_file()
        for previous in COMMAND_LABELS[:COMMAND_LABELS.index(label)]
    ):
        raise ValueError("COMMAND_ORDER_MISMATCH")
    observed_before = _read_budget(root)
    if observed_before >= aggregate_max_bytes:
        raise ValueError("AGGREGATE_OUTPUT_LIMIT_EXHAUSTED")

    if label in COMMAND_LABELS:
        actual_cwd = _actual_candidate_cwd()
        executed_command, executable_identity, child_environment = _execution_contract(label, root, runner_temp)
    else:
        actual_cwd = str(Path.cwd().resolve(strict=True))
        executed_command = command
        executable_identity = _executable_identity(Path(command[0]))
        child_environment = {**COMMAND_ENVIRONMENT, "PATH": "/usr/bin:/bin",
                             "HOME": str(runner_temp.resolve(strict=True))}

    process = subprocess.Popen(
        list(executed_command), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        start_new_session=True, cwd=actual_cwd, env=child_environment,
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
        "ordinal": COMMAND_LABELS.index(label) if label in COMMAND_LABELS else None,
        "command": list(command),
        "cwd": actual_cwd,
        "executed_command": list(executed_command),
        "executable_identity": executable_identity,
        "execution_environment": {
            key: os.environ.get(key, "") for key in (
                "GITHUB_REPOSITORY", "GITHUB_REF", "GITHUB_WORKFLOW_SHA",
                "GITHUB_WORKSPACE", "RUNNER_TEMP", "PYTHONPYCACHEPREFIX",
            )
        },
        "command_environment": child_environment,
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
        "schema_version", "runner", "python_implementation", "python_version",
        "requirements_lock", "actions", "artifacts",
    }
    if type(lock) is not dict or set(lock) != required_keys or lock.get("schema_version") != 2:
        return 2
    requirement = lock.get("requirements_lock")
    if type(requirement) is not dict or set(requirement) != {
        "path", "sha256", "size_bytes", "installer_flags",
    }:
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
    if requirement["installer_flags"] != ["--require-hashes", "--only-binary=:all:"]:
        return 2
    artifacts = lock.get("artifacts")
    if type(artifacts) is not dict or not artifacts:
        return 2
    lock_entries: dict[str, tuple[str, str]] = {}
    lock_pattern = re.compile(
        r"([A-Za-z0-9_.-]+)==([^\s]+) --hash=sha256:([0-9a-f]{64})\Z"
    )
    for raw in data.decode("utf-8").splitlines():
        match = lock_pattern.fullmatch(raw)
        if match is None:
            return 2
        name = match.group(1).lower().replace("_", "-")
        if name in lock_entries:
            return 2
        lock_entries[name] = (match.group(2), match.group(3))
    if set(lock_entries) != set(artifacts):
        return 2
    for name, artifact in artifacts.items():
        if type(artifact) is not dict or set(artifact) != {
            "filename", "sha256", "size_bytes", "version",
        }:
            return 2
        if (
            lock_entries[name] != (artifact["version"], artifact["sha256"])
            or HEX64.fullmatch(str(artifact["sha256"])) is None
            or type(artifact["size_bytes"]) is not int
            or artifact["size_bytes"] <= 0
            or type(artifact["filename"]) is not str
            or not artifact["filename"].endswith(".whl")
        ):
            return 2
    runner = lock.get("runner")
    if type(runner) is not dict or set(runner) != {"label", "required_environment"}:
        return 2
    required_environment = runner.get("required_environment")
    if (
        runner.get("label") != "ubuntu-24.04"
        or type(required_environment) is not dict
        or set(required_environment) != {"ImageOS", "ImageVersion", "RUNNER_ARCH", "RUNNER_OS"}
    ):
        return 2
    observed_runner: dict[str, str] = {}
    runner_mismatches: dict[str, dict[str, str]] = {}
    for name, pattern in required_environment.items():
        value = os.environ.get(name, "")
        observed_runner[name] = value
        if type(pattern) is not str or not value or re.fullmatch(pattern, value) is None:
            runner_mismatches[name] = {"expected_pattern": str(pattern), "actual": value}
    installed_versions: dict[str, set[str]] = {}
    for dist in importlib.metadata.distributions():
        raw_name = dist.metadata.get("Name")
        if raw_name:
            installed_versions.setdefault(raw_name.lower().replace("_", "-"), set()).add(dist.version)
    package_mismatches = {
        name: {"expected": version, "actual": sorted(installed_versions.get(name, set()))}
        for name, (version, _digest) in lock_entries.items()
        if type(name) is not str or type(version) is not str or version not in installed_versions.get(name, set())
    }
    python_ok = (
        platform.python_implementation() == lock.get("python_implementation")
        and platform.python_version() == lock.get("python_version")
    )
    payload = {
        "schema_version": 1,
        "runner_label": runner.get("label"),
        "runner_identity": observed_runner,
        "runner_mismatches": runner_mismatches,
        "platform": platform.platform(),
        "python_implementation": platform.python_implementation(),
        "python_version": platform.python_version(),
        "requirements_lock_sha256": hashlib.sha256(data).hexdigest(),
        "requirements_lock_size_bytes": len(data),
        "installer_flags": requirement["installer_flags"],
        "actions": lock.get("actions"),
        "artifacts": artifacts,
        "packages": {
            name: lock_entries[name][0] if lock_entries[name][0] in installed_versions.get(name, set())
            else sorted(installed_versions.get(name, set()))
            for name in sorted(lock_entries)
        },
        "package_mismatches": package_mismatches,
        "verdict": "PASS" if python_ok and not package_mismatches and not runner_mismatches else "FAIL",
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


def _json_object(path: Path, keys: set[str]) -> dict:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"EVIDENCE_JSON_INVALID:{path.name}") from exc
    if type(value) is not dict or set(value) != keys:
        raise ValueError(f"EVIDENCE_SCHEMA_INVALID:{path.name}")
    return value


def _identity(value: object) -> dict:
    if type(value) is not dict or set(value) != {"path", "git_blob_sha", "sha256", "size_bytes"}:
        raise ValueError("EVIDENCE_IDENTITY_INVALID")
    if (
        type(value["path"]) is not str
        or not value["path"]
        or Path(value["path"]).is_absolute()
        or ".." in Path(value["path"]).parts
        or HEX40.fullmatch(str(value["git_blob_sha"])) is None
        or HEX64.fullmatch(str(value["sha256"])) is None
        or type(value["size_bytes"]) is not int
        or value["size_bytes"] < 1
    ):
        raise ValueError("EVIDENCE_IDENTITY_INVALID")
    return value


def _single_hex(path: Path) -> str:
    try:
        value = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ValueError(f"EVIDENCE_TEXT_INVALID:{path.name}") from exc
    if not value.endswith("\n") or value.count("\n") != 1 or HEX40.fullmatch(value[:-1]) is None:
        raise ValueError(f"EVIDENCE_TEXT_INVALID:{path.name}")
    return value[:-1]


def _semantic_evidence(root: Path) -> dict:
    try:
        authenticated_dispatcher, authenticated_candidate = _authenticate_repository(root)
    except (ImportError, KeyError, OSError, subprocess.CalledProcessError, RuntimeError) as exc:
        raise ValueError("REPOSITORY_REAUTHENTICATION_FAILED") from exc
    requested = _single_hex(root / "requested-revision.txt")
    tree = _single_hex(root / "authenticated-tree.txt")
    operations_head = _single_hex(root / "operations-head.txt")
    dispatcher = _json_object(root / "dispatcher-authority-proof.json", {
        "schema_version", "authority_path", "dispatcher_revision", "dispatcher_tree_sha",
        "workflow", "verifier_module", "finalizer_module", "validator_module",
    })
    if (
        dispatcher["schema_version"] != 1
        or HEX40.fullmatch(str(dispatcher["dispatcher_revision"])) is None
        or HEX40.fullmatch(str(dispatcher["dispatcher_tree_sha"])) is None
        or dispatcher["authority_path"] != (
            "research/operations/dispatcher-authority/by-revision/"
            + dispatcher["dispatcher_revision"] + ".json"
        )
    ):
        raise ValueError("DISPATCHER_PROOF_INVALID")
    identities = {
        name: _identity(dispatcher[name])
        for name in ("workflow", "verifier_module", "finalizer_module", "validator_module")
    }
    expected_paths = {
        "workflow": ".github/workflows/cycle293-exact-revision-dispatch.yml",
        "verifier_module": "scripts/cycle293_authority.py",
        "finalizer_module": "scripts/cycle293_finalize.py",
        "validator_module": "scripts/validate_cycle293_dispatcher.py",
    }
    if any(identities[name]["path"] != path for name, path in expected_paths.items()):
        raise ValueError("DISPATCHER_IDENTITY_PATH_INVALID")
    if dispatcher != authenticated_dispatcher:
        raise ValueError("DISPATCHER_AUTHORITY_MISMATCH")
    candidate = _json_object(root / "candidate-authority-proof.json", {
        "candidate_revision", "candidate_tree_sha", "operations_head", "records_revision",
        "readiness_path", "required_file_count", "trusted_dispatcher_revision",
    })
    if (
        candidate["candidate_revision"] != requested
        or candidate["candidate_tree_sha"] != tree
        or candidate["operations_head"] != operations_head
        or candidate["trusted_dispatcher_revision"] != dispatcher["dispatcher_revision"]
        or candidate["readiness_path"] != (
            "research/operations/readiness/by-revision/" + requested + ".json"
        )
        or HEX40.fullmatch(str(candidate["records_revision"])) is None
        or type(candidate["required_file_count"]) is not int
        or candidate["required_file_count"] < 1
    ):
        raise ValueError("CANDIDATE_PROOF_CROSS_BINDING_INVALID")
    if candidate != authenticated_candidate:
        raise ValueError("CANDIDATE_AUTHORITY_MISMATCH")
    if (root / "pre-status.txt").read_bytes() != b"" or (root / "dirty-input.txt").read_bytes() != b"":
        raise ValueError("CANDIDATE_STATE_DIRTY")

    environment = _json_object(root / "environment.json", {
        "schema_version", "runner_label", "runner_identity", "runner_mismatches",
        "platform", "python_implementation", "python_version",
        "requirements_lock_sha256", "requirements_lock_size_bytes", "installer_flags",
        "actions", "artifacts", "packages", "package_mismatches", "verdict",
    })
    environment_lock = _json_object(ENVIRONMENT_LOCK_PATH, {
        "schema_version", "runner", "python_implementation", "python_version",
        "requirements_lock", "actions", "artifacts",
    })
    runner = environment_lock["runner"]
    requirement = environment_lock["requirements_lock"]
    if (
        environment["schema_version"] != 1
        or environment["verdict"] != "PASS"
        or environment["runner_label"] != runner["label"]
        or environment["runner_mismatches"] != {}
        or environment["package_mismatches"] != {}
        or environment["python_implementation"] != environment_lock["python_implementation"]
        or environment["python_version"] != environment_lock["python_version"]
        or environment["requirements_lock_sha256"] != requirement["sha256"]
        or environment["requirements_lock_size_bytes"] != requirement["size_bytes"]
        or environment["installer_flags"] != requirement["installer_flags"]
        or environment["actions"] != environment_lock["actions"]
        or environment["artifacts"] != environment_lock["artifacts"]
    ):
        raise ValueError("ENVIRONMENT_EVIDENCE_INVALID")
    if type(environment["runner_identity"]) is not dict:
        raise ValueError("RUNNER_IDENTITY_INVALID")
    for name, pattern in runner["required_environment"].items():
        value = environment["runner_identity"].get(name)
        if type(value) is not str or not value or re.fullmatch(pattern, value) is None:
            raise ValueError("RUNNER_IDENTITY_INVALID")
    expected_packages = {
        name: artifact["version"] for name, artifact in environment_lock["artifacts"].items()
    }
    if environment["packages"] != expected_packages:
        raise ValueError("PACKAGE_CLOSURE_INVALID")

    command_summary = {}
    total_observed = 0
    for label in COMMAND_LABELS:
        metadata = _json_object(root / f"{label}.json", {
            "schema_version", "label", "ordinal", "command", "cwd", "execution_environment",
            "executed_command", "executable_identity",
            "command_environment",
            "timeout_seconds", "max_output_bytes",
            "aggregate_max_bytes", "observed_bytes", "observed_sha256", "retained_bytes",
            "truncated", "process_returncode", "status",
        })
        try:
            log = (root / f"{label}.log").read_bytes()
        except OSError as exc:
            raise ValueError("COMMAND_LOG_MISSING") from exc
        executed, executable_identity, child_environment = _execution_contract(label, root, root.parent)
        if (
            metadata["schema_version"] != 1
            or metadata["label"] != label
            or metadata["ordinal"] != COMMAND_LABELS.index(label)
            or type(metadata["command"]) is not list
            or not metadata["command"]
            or any(type(item) is not str or not item for item in metadata["command"])
            or metadata["command"] != list(expected_command(label, root))
            or metadata["executed_command"] != list(executed)
            or metadata["executable_identity"] != executable_identity
            or metadata["timeout_seconds"] != COMMAND_TIMEOUTS[label]
            or metadata["max_output_bytes"] != HARD_COMMAND_OUTPUT_BYTES
            or metadata["cwd"] != _actual_candidate_cwd()
            or metadata["execution_environment"] != {
                key: os.environ.get(key, "") for key in (
                    "GITHUB_REPOSITORY", "GITHUB_REF", "GITHUB_WORKFLOW_SHA",
                    "GITHUB_WORKSPACE", "RUNNER_TEMP", "PYTHONPYCACHEPREFIX",
                )
            }
            or not all(metadata["execution_environment"].values())
            or metadata["execution_environment"]["GITHUB_WORKSPACE"] != metadata["cwd"]
            or metadata["execution_environment"]["RUNNER_TEMP"] != str(root.parent)
            or metadata["command_environment"] != child_environment
            or type(metadata["timeout_seconds"]) is not int
            or not 1 <= metadata["timeout_seconds"] <= HARD_TIMEOUT_SECONDS
            or type(metadata["max_output_bytes"]) is not int
            or not 1 <= metadata["max_output_bytes"] <= HARD_COMMAND_OUTPUT_BYTES
            or metadata["aggregate_max_bytes"] != HARD_AGGREGATE_OUTPUT_BYTES
            or metadata["status"] != "PASS"
            or metadata["process_returncode"] != 0
            or metadata["truncated"] is not False
            or metadata["observed_bytes"] != len(log)
            or metadata["retained_bytes"] != len(log)
            or metadata["observed_bytes"] > metadata["max_output_bytes"]
            or hashlib.sha256(log).hexdigest() != metadata["observed_sha256"]
        ):
            raise ValueError(f"COMMAND_EVIDENCE_INVALID:{label}")
        total_observed += metadata["observed_bytes"]
        if total_observed > HARD_AGGREGATE_OUTPUT_BYTES:
            raise ValueError("COMMAND_AGGREGATE_INVALID")
        command_summary[label] = {
            "command": metadata["command"],
            "log_sha256": metadata["observed_sha256"],
            "bytes": metadata["observed_bytes"],
        }
    budget = _json_object(root / ".output-budget.json", {"schema_version", "observed_bytes"})
    if budget != {"schema_version": 1, "observed_bytes": total_observed}:
        raise ValueError("COMMAND_BUDGET_INVALID")
    return {
        "candidate_revision": requested,
        "candidate_tree_sha": tree,
        "operations_head": operations_head,
        "dispatcher_revision": dispatcher["dispatcher_revision"],
        "dispatcher_tree_sha": dispatcher["dispatcher_tree_sha"],
        "dispatcher_identities": identities,
        "environment_sha256": hashlib.sha256((root / "environment.json").read_bytes()).hexdigest(),
        "commands": command_summary,
    }


def _semantic_digest(root: Path) -> str:
    value = _semantic_evidence(root)
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def verify(evidence: Path) -> bool:
    try:
        checksums = json.loads((evidence / CHECKSUMS).read_text(encoding="utf-8"))
        final = json.loads((evidence / FINALIZATION).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    if type(checksums) is not dict or type(final) is not dict:
        return False
    if set(final) != {
        "schema_version", "verdict", "prior_status", "dirty", "missing",
        "evidence_graph_sha256",
    }:
        return False
    if type(final["schema_version"]) is not int or final["schema_version"] != 2:
        return False
    if type(final["verdict"]) is not str or type(final["prior_status"]) is not str:
        return False
    if type(final["dirty"]) is not bool or type(final["missing"]) is not list:
        return False
    if any(type(item) is not str for item in final["missing"]):
        return False
    if final["verdict"] == "PASS":
        try:
            semantic_digest = _semantic_digest(evidence)
        except (OSError, ValueError, json.JSONDecodeError, subprocess.CalledProcessError):
            return False
        if final["evidence_graph_sha256"] != semantic_digest:
            return False
    elif final["evidence_graph_sha256"] is not None:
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
    evidence_graph_sha256 = None
    semantic_error = None
    if strict_operational_contract and not missing:
        try:
            evidence_graph_sha256 = _semantic_digest(root)
        except (OSError, ValueError, json.JSONDecodeError, subprocess.CalledProcessError) as exc:
            semantic_error = str(exc)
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
    elif not strict_operational_contract:
        verdict = "FAIL_EVIDENCE_CONTRACT"
    elif semantic_error is not None:
        verdict = "FAIL_INVALID_EVIDENCE"
    elif oversized or aggregate_bytes > HARD_AGGREGATE_OUTPUT_BYTES:
        verdict = "FAIL_EVIDENCE_BUDGET"
    else:
        verdict = "PASS"
    atomic_write(root / "post-status.txt", dirty_text.encode())
    payload = {
        "schema_version": 2,
        "verdict": verdict,
        "prior_status": recorded_prior_status,
        "dirty": bool(dirty_text),
        "missing": missing,
        "evidence_graph_sha256": evidence_graph_sha256 if verdict == "PASS" else None,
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
