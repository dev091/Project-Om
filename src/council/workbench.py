"""Bounded local command workbench. Commands are not independent model agents.

Run only inspected/trusted Python code. This is NOT a security sandbox: processes
share the filesystem, can access the network, and can evade a process group. The
host must provide isolation/CPU/memory controls for untrusted code. The coordinator
limits concurrency, direct task time, retained output and dependency execution.
It never calls a model API, changes platform settings, deploys or performs Git writes.
"""
from __future__ import annotations

from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from typing import Any, Sequence
import json
import math
import os
import re
import selectors
import signal
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import uuid

from .repository_trust import RepositoryAuthority


def _stamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def _canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _hash(value: Any) -> str:
    return sha256(_canonical(value)).hexdigest()


def _id(value: str) -> None:
    if not isinstance(value, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,99}", value):
        raise ValueError("invalid task/role identifier")


@dataclass(frozen=True)
class WorkTask:
    task_id: str
    argv: tuple[str, ...]
    dependencies: tuple[str, ...] = ()
    owner_role: str = "lead-assistant"
    source_path: str | None = None
    artifact_paths: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        _id(self.task_id)
        _id(self.owner_role)
        if not isinstance(self.argv, tuple) or not self.argv or any(
            not isinstance(x, str) or not x or "\x00" in x for x in self.argv
        ):
            raise ValueError("argv must be a nonempty immutable tuple of nonempty strings")
        if not isinstance(self.dependencies, tuple) or len(set(self.dependencies)) != len(self.dependencies):
            raise ValueError("dependencies must be a unique immutable tuple")
        for key in self.dependencies:
            _id(key)
        # No shell strings, executable lookup, or accidental non-Python commands.
        if Path(self.argv[0]).resolve() != Path(sys.executable).resolve():
            raise ValueError("workbench accepts this interpreter only; review Python code before execution")
        if self.source_path is not None and (
            not isinstance(self.source_path, str) or not self.source_path
            or Path(self.source_path).is_absolute() or ".." in Path(self.source_path).parts
        ):
            raise ValueError("source_path must be repository-relative")
        if (not isinstance(self.artifact_paths, tuple)
                or len(set(self.artifact_paths)) != len(self.artifact_paths)):
            raise ValueError("artifact_paths must be a unique immutable tuple")
        for name in self.artifact_paths:
            if (not isinstance(name, str) or not name or Path(name).is_absolute()
                    or ".." in Path(name).parts):
                raise ValueError("artifact_paths must be output-relative")


@dataclass(frozen=True)
class WorkLimits:
    parallel_commands: int = 2
    maximum_tasks: int = 32
    task_timeout_seconds: float = 30.0
    batch_timeout_seconds: float = 120.0
    output_limit_bytes: int = 262144
    python_cache_max_entries: int = 4096
    python_cache_max_bytes: int = 67108864

    def __post_init__(self) -> None:
        for key, low, high in (("parallel_commands", 1, 4), ("maximum_tasks", 1, 128),
                               ("output_limit_bytes", 128, 4194304),
                               ("python_cache_max_entries", 1, 65536),
                               ("python_cache_max_bytes", 1024, 1073741824)):
            value = getattr(self, key)
            if type(value) is not int or not low <= value <= high:
                raise ValueError(f"{key} must be an integer within [{low}, {high}]")
        for key in ("task_timeout_seconds", "batch_timeout_seconds"):
            value = getattr(self, key)
            if type(value) not in (int, float) or not math.isfinite(value) or not .05 <= value <= 600:
                raise ValueError(f"{key} must be finite within [0.05, 600]")


def snapshot(root: Path, paths: Sequence[str]) -> dict[str, str]:
    """Digest explicitly declared files; not an authentication or full Git checkout proof."""
    if not paths or len(set(paths)) != len(paths):
        raise ValueError("source paths must be nonempty and unique")
    result = {}
    for name in paths:
        if not isinstance(name, str) or not name or Path(name).is_absolute() or ".." in Path(name).parts:
            raise ValueError("source paths must be repository-relative")
        p = (root / name).resolve(strict=True)
        if not p.is_relative_to(root) or not p.is_file():
            raise ValueError("source file escapes work root or is not a file")
        result[name] = sha256(p.read_bytes()).hexdigest()
    return result


def _validate_graph(tasks: Sequence[WorkTask], maximum: int) -> None:
    if not tasks or len(tasks) > maximum or any(not isinstance(t, WorkTask) for t in tasks):
        raise ValueError("empty, invalid or over-budget task batch")
    ids = {t.task_id for t in tasks}
    if len(ids) != len(tasks):
        raise ValueError("duplicate task IDs")
    reserved = {"checkpoint.json", "report.json"}
    reserved.update(name for task in tasks for name in (f"{task.task_id}.json", f"{task.task_id}.log"))
    declared = [name for task in tasks for name in task.artifact_paths]
    if len(set(declared)) != len(declared) or set(declared) & reserved:
        raise ValueError("artifact paths collide with another artifact or workbench record")
    parts = [Path(name).parts for name in declared]
    if any(a != b and (a[:len(b)] == b or b[:len(a)] == a) for a in parts for b in parts):
        raise ValueError("artifact file and directory paths collide")
    for task in tasks:
        if task.task_id in task.dependencies or set(task.dependencies) - ids:
            raise ValueError("unknown or self dependency")
    resolved: set[str] = set()
    while len(resolved) < len(ids):
        ready = {t.task_id for t in tasks if set(t.dependencies) <= resolved} - resolved
        if not ready:
            raise ValueError("cyclic task graph")
        resolved |= ready


def _validate_task_sources(tasks: Sequence[WorkTask], authority: RepositoryAuthority) -> None:
    """Bind each direct Python entry point to an authenticated repository file.

    Inline ``-c`` and module ``-m`` execution are intentionally excluded because
    their command source cannot be identified as one exact repository path. A
    small, reviewed repository script can provide equivalent bounded behavior.
    Imported standard-library code remains part of the trusted interpreter, while
    every repository Python file used by approved entry points is authority-listed.
    """
    for task in tasks:
        if task.source_path is None or task.source_path not in authority.files:
            raise ValueError(f"task {task.task_id} source is not repository-authority bound")
        if len(task.argv) < 2 or task.argv[1] in {"-c", "-m"}:
            raise ValueError(f"task {task.task_id} must execute an authenticated repository script")
        script = Path(task.argv[1])
        if script.is_absolute():
            try:
                actual = str(script.resolve(strict=True).relative_to(authority.root))
            except (ValueError, OSError) as exc:
                raise ValueError(f"task {task.task_id} script escapes repository") from exc
        else:
            actual = str(script)
        if actual != task.source_path or Path(actual).suffix != ".py":
            raise ValueError(f"task {task.task_id} argv/source identity mismatch")


def _terminate(process: subprocess.Popen) -> None:
    # Each child starts its own session. Kill its process group, including ordinary
    # descendants, even when the direct parent already exited with an open pipe.
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    process.wait(timeout=5)



def _new_python_cache(root: Path, task_id: str) -> tuple[Path, tuple[int, int], tuple[int, int]]:
    """Create one non-caller-controlled bytecode cache outside the trusted checkout."""
    parent = Path("/tmp")
    resolved_parent = parent.resolve(strict=True)
    parent_stat = os.lstat(parent)
    if (resolved_parent != parent or not stat.S_ISDIR(parent_stat.st_mode)
            or stat.S_ISLNK(parent_stat.st_mode)):
        raise RuntimeError("fixed Python cache root is not an identity-stable directory")
    cache = Path(tempfile.mkdtemp(prefix=f".project-om-{task_id}-pycache-", dir=parent))
    cache_stat = os.lstat(cache)
    if (not stat.S_ISDIR(cache_stat.st_mode) or stat.S_ISLNK(cache_stat.st_mode)
            or stat.S_IMODE(cache_stat.st_mode) != 0o700 or cache.is_relative_to(root)):
        shutil.rmtree(cache, ignore_errors=True)
        raise RuntimeError("task Python cache is unsafe or inside the trusted checkout")
    return cache, (cache_stat.st_dev, cache_stat.st_ino), (parent_stat.st_dev, parent_stat.st_ino)


def _close_python_cache(cache: Path, cache_identity: tuple[int, int],
                        parent_identity: tuple[int, int], limits: WorkLimits) -> tuple[int, int]:
    """Bound, identity-check and remove a task cache without following aliases."""
    parent_stat = os.lstat(cache.parent)
    cache_stat = os.lstat(cache)
    if ((parent_stat.st_dev, parent_stat.st_ino) != parent_identity
            or (cache_stat.st_dev, cache_stat.st_ino) != cache_identity
            or not stat.S_ISDIR(cache_stat.st_mode) or stat.S_ISLNK(cache_stat.st_mode)):
        raise RuntimeError("task Python cache identity changed")
    entries = 0
    total_bytes = 0
    stack = [cache]
    while stack:
        directory = stack.pop()
        with os.scandir(directory) as children:
            for entry in children:
                entries += 1
                if entries > limits.python_cache_max_entries:
                    raise OverflowError("task Python cache entry limit exceeded")
                info = entry.stat(follow_symlinks=False)
                if stat.S_ISLNK(info.st_mode):
                    raise RuntimeError("task Python cache contains a symlink")
                if stat.S_ISDIR(info.st_mode):
                    stack.append(Path(entry.path))
                elif stat.S_ISREG(info.st_mode) and info.st_nlink == 1:
                    total_bytes += info.st_size
                    if total_bytes > limits.python_cache_max_bytes:
                        raise OverflowError("task Python cache byte limit exceeded")
                else:
                    raise RuntimeError("task Python cache contains an unsafe entry")
    shutil.rmtree(cache)
    if cache.exists() or cache.is_symlink():
        raise RuntimeError("task Python cache cleanup did not complete")
    return entries, total_bytes


def _execute(task: WorkTask, root: Path, out: Path, limits: WorkLimits,
             batch_deadline: float) -> dict[str, Any]:
    record: dict[str, Any] = {
        **json.loads(_canonical(asdict(task))), "kind": "python_command_not_model_agent", "status": "failed",
        "started_at": _stamp(), "finished_at": None, "pid": None, "returncode": None,
        "error": None, "duration_seconds": None, "output_bytes": 0,
        "stdout_stderr_log": f"{task.task_id}.log", "output_sha256": None,
        "artifacts": {},
        "python_cache": {
            "scope": "task", "root": "/tmp", "external_to_checkout": True,
            "maximum_entries": limits.python_cache_max_entries,
            "maximum_bytes": limits.python_cache_max_bytes,
            "entries": None, "bytes": None, "cleaned": False,
        },
    }
    begin = time.monotonic()
    deadline = min(batch_deadline, begin + limits.task_timeout_seconds)
    buffer = bytearray()
    process = None
    cache: Path | None = None
    cache_identity: tuple[int, int] | None = None
    cache_parent_identity: tuple[int, int] | None = None
    selector = selectors.DefaultSelector()
    try:
        if begin >= batch_deadline:
            record["status"] = "batch_timeout"
            return record
        # Explicit minimal environment, no inherited API keys, arbitrary PYTHONPATH,
        # or caller-selected bytecode location. compileall ignores DONTWRITEBYTECODE,
        # so every command receives a fresh external cache with bounded cleanup.
        cache, cache_identity, cache_parent_identity = _new_python_cache(root, task.task_id)
        env = {"PATH": os.defpath, "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8",
               "PYTHONHASHSEED": "0", "PYTHONUNBUFFERED": "1", "PYTHONDONTWRITEBYTECODE": "1",
               "PYTHONPYCACHEPREFIX": str(cache)}
        argv = tuple(value.replace("{workbench_output}", str(out)) for value in task.argv)
        process = subprocess.Popen(argv, cwd=root, env=env, stdin=subprocess.DEVNULL,
                                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                   start_new_session=True, shell=False)
        record["pid"] = process.pid
        assert process.stdout is not None
        os.set_blocking(process.stdout.fileno(), False)
        selector.register(process.stdout, selectors.EVENT_READ)
        reason = None
        while selector.get_map() or process.poll() is None:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                reason = "batch_timeout" if batch_deadline <= deadline else "timed_out"
                break
            for key, _ in selector.select(timeout=min(.02, remaining)):
                chunk = os.read(key.fd, 65536)
                if not chunk:
                    selector.unregister(key.fileobj)
                    continue
                capacity = limits.output_limit_bytes - len(buffer)
                buffer.extend(chunk[:capacity])
                if len(chunk) > capacity:
                    reason = "output_limit"
                    break
            if reason is not None:
                break
        if reason is not None:
            record["status"] = reason
        else:
            record["status"] = "succeeded" if process.wait(timeout=5) == 0 else "failed"
    except Exception as exc:
        record["status"] = "failed"
        record["error"] = type(exc).__name__  # avoid exception messages containing secret data
    finally:
        if process is not None:
            try:
                _terminate(process)
            except Exception as exc:
                record["status"] = "cleanup_failed"
                record["error"] = type(exc).__name__
            record["returncode"] = process.returncode
            if process.stdout is not None:
                process.stdout.close()
        selector.close()
        if cache is not None:
            try:
                assert cache_identity is not None and cache_parent_identity is not None
                entries, cache_bytes = _close_python_cache(
                    cache, cache_identity, cache_parent_identity, limits
                )
                record["python_cache"].update(
                    entries=entries, bytes=cache_bytes, cleaned=True
                )
            except OverflowError as exc:
                record["status"] = "cache_limit"
                record["error"] = type(exc).__name__
                if cache.exists() and not cache.is_symlink():
                    shutil.rmtree(cache, ignore_errors=True)
                record["python_cache"]["cleaned"] = not cache.exists()
            except Exception as exc:
                record["status"] = "cleanup_failed"
                record["error"] = type(exc).__name__
        data = bytes(buffer)
        (out / f"{task.task_id}.log").write_bytes(data)
        record.update(finished_at=_stamp(), duration_seconds=time.monotonic() - begin,
                      output_bytes=len(data), output_sha256=sha256(data).hexdigest())
        declared: dict[str, dict[str, Any]] = {}
        missing = False
        for name in task.artifact_paths:
            path = (out / name).resolve()
            if not path.is_relative_to(out) or not path.is_file():
                missing = True
                continue
            artifact = path.read_bytes()
            declared[name] = {"sha256": sha256(artifact).hexdigest(), "size_bytes": len(artifact)}
        record["artifacts"] = declared
        if record["status"] == "succeeded" and missing:
            record["status"] = "artifact_missing"
            record["error"] = "MissingDeclaredArtifact"
    return record


def _run_batch_to_directory(tasks: Sequence[WorkTask], *, root: str | Path, output_dir: Path,
                            authority: RepositoryAuthority, limits: WorkLimits,
                            run_id: str) -> dict[str, Any]:
    """Execute a finite trusted-code DAG and persist per-task receipts/checkpoints.

    POSIX hosts only, because descendant cleanup requires process groups. Output
    directory must be new; old logs are never overwritten. A checkpoint is audit
    data, not permission to skip reruns or proof of independent model execution.
    """
    if os.name != "posix":
        raise RuntimeError("POSIX process groups are required")
    _validate_graph(tasks, limits.maximum_tasks)
    root = Path(root).resolve(strict=True)
    if not root.is_dir():
        raise ValueError("root must be a directory")
    if not isinstance(authority, RepositoryAuthority) or not authority.verified or authority.root != root:
        raise ValueError("repository-backed authority for this exact root is required")
    _validate_task_sources(tasks, authority)
    source_revision = authority.source_revision
    source_paths = tuple(authority.files)
    before = snapshot(root, source_paths)
    if before != {path: entry.sha256 for path, entry in authority.files.items()}:
        raise ValueError("current source bytes do not match repository authority")
    out = output_dir
    out.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    deadline = start + limits.batch_timeout_seconds
    report: dict[str, Any] = {
        "schema_version": "1.2", "scope": "bounded_trusted_python_commands",
        "run_id": run_id, "package_state": "building",
        "source_revision": source_revision, "source_files_before": before,
        "source_files_after": None, "source_snapshot_unchanged": None,
        "limits": asdict(limits), "started_at": _stamp(), "finished_at": None,
        "task_plan": [json.loads(_canonical(asdict(t))) for t in tasks], "tasks": [], "all_succeeded": False,
        "independent_model_agents_started": 0, "native_chatgpt_settings_changed": False,
        "research_quality_certified": False,
        "repository_authority": {
            "authority_id": authority.authority_id,
            "manifest_path": authority.manifest_path,
            "manifest_git_blob_sha": authority.manifest_git_blob_sha,
            "manifest_sha256": authority.manifest_sha256,
            "policy_sha256": authority.policy_sha256,
        },
        "command_source_authentication": {
            task.task_id: {
                "source_path": task.source_path,
                "git_blob_sha": authority.files[task.source_path].git_blob_sha,
                "sha256": authority.files[task.source_path].sha256,
            }
            for task in tasks
        },
        "artifact_manifest": None,
    }
    results: dict[str, dict[str, Any]] = {}
    pending = {t.task_id: t for t in tasks}
    running = {}

    def checkpoint() -> None:
        report["tasks"] = [results[t.task_id] for t in tasks if t.task_id in results]
        partial = out / "checkpoint.tmp"
        partial.write_bytes(_canonical(report))
        os.replace(partial, out / "checkpoint.json")

    checkpoint()
    with ThreadPoolExecutor(max_workers=limits.parallel_commands) as pool:
        while pending or running:
            for key, task in list(pending.items()):
                failed = [d for d in task.dependencies if d in results and results[d]["status"] != "succeeded"]
                if failed or time.monotonic() >= deadline:
                    results[key] = {**json.loads(_canonical(asdict(task))), "kind": "not_executed",
                                    "status": "blocked_dependency" if failed else "blocked_budget",
                                    "blocked_by": failed, "pid": None, "artifacts": {}}
                    del pending[key]
                    checkpoint()
                elif all(d in results for d in task.dependencies) and len(running) < limits.parallel_commands:
                    future = pool.submit(_execute, task, root, out, limits, deadline)
                    running[future] = key
                    del pending[key]
            if running:
                done, _ = wait(running, timeout=.02, return_when=FIRST_COMPLETED)
                for future in done:
                    key = running.pop(future)
                    results[key] = future.result()
                    (out / f"{key}.json").write_bytes(_canonical(results[key]))
                    checkpoint()
    try:
        after = snapshot(root, source_paths)
        report["source_files_after"] = after
        report["source_snapshot_unchanged"] = before == after
    except (ValueError, OSError):
        report["source_snapshot_unchanged"] = False
    report["finished_at"] = _stamp()
    report["duration_seconds"] = time.monotonic() - start
    report["all_succeeded"] = bool(report["source_snapshot_unchanged"]) and all(
        results[t.task_id]["status"] == "succeeded" for t in tasks
    )
    checkpoint()
    artifacts: dict[str, dict[str, Any]] = {}
    required = {"checkpoint.json"}
    for task in report["tasks"]:
        if task["kind"] != "not_executed":
            required.update((f"{task['task_id']}.json", task["stdout_stderr_log"]))
        required.update(task.get("artifacts", {}))
    for name in sorted(required):
        path = out / name
        if not path.is_file():
            raise RuntimeError(f"required workbench artifact missing: {name}")
        data = path.read_bytes()
        artifacts[name] = {"sha256": sha256(data).hexdigest(), "size_bytes": len(data)}
    report["artifact_manifest"] = artifacts
    report["package_state"] = "complete"
    report["report_sha256"] = _hash(report)
    (out / "report.json").write_bytes(_canonical(report))
    return report


def run_batch(tasks: Sequence[WorkTask], *, root: str | Path, output_dir: str | Path,
              authority: RepositoryAuthority, limits: WorkLimits | None = None,
              run_id: str | None = None) -> dict[str, Any]:
    """Build and verify a complete package before publishing its final path.

    Task failures are evidence and are published with their receipts and logs. An
    internal packaging error leaves no partial final directory and never replaces
    an earlier package.
    """
    limits = limits or WorkLimits()
    run_id = run_id or f"workbench-{uuid.uuid4().hex}"
    _id(run_id)
    out = Path(output_dir).absolute()
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        raise FileExistsError(str(out))
    lock = out.with_name(f".{out.name}.package.lock")
    lock_fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    staging: Path | None = None
    try:
        os.close(lock_fd)
        staging = Path(tempfile.mkdtemp(prefix=f".{out.name}.staging-", dir=out.parent))
        staging.rmdir()  # the internal builder retains create-new semantics
        report = _run_batch_to_directory(
            tasks, root=root, output_dir=staging, authority=authority,
            limits=limits, run_id=run_id,
        )
        if not _verify_package_bytes(report, staging):
            raise RuntimeError("workbench package failed internal verification")
        if out.exists():
            raise FileExistsError(str(out))
        os.rename(staging, out)
        staging = None
        try:
            parent_fd = os.open(out.parent, os.O_RDONLY)
            try:
                os.fsync(parent_fd)
            finally:
                os.close(parent_fd)
        except OSError:
            pass
        return report
    finally:
        if staging is not None:
            shutil.rmtree(staging, ignore_errors=True)
        try:
            lock.unlink()
        except FileNotFoundError:
            pass


def _verify_package_bytes(report: dict[str, Any], output_dir: str | Path) -> bool:
    """Verify package completeness without reclassifying a source-mutation failure."""
    try:
        if (report.get("schema_version") != "1.2" or report.get("package_state") != "complete"
                or not isinstance(report.get("run_id"), str)):
            return False
        payload = dict(report)
        expected = payload.pop("report_sha256", None)
        if not isinstance(expected, str) or expected != _hash(payload):
            return False
        out = Path(output_dir).resolve(strict=True)
        if json.loads((out / "report.json").read_bytes()) != report:
            return False
        checkpoint = json.loads((out / "checkpoint.json").read_bytes())
        if checkpoint.get("tasks") != report["tasks"]:
            return False
        artifacts = report["artifact_manifest"]
        if not isinstance(artifacts, dict) or not artifacts:
            return False
        required_artifacts = {"checkpoint.json"}
        plans = {item["task_id"]: item for item in report["task_plan"]}
        for task in report["tasks"]:
            if task["kind"] != "not_executed":
                required_artifacts.update((f"{task['task_id']}.json", task["stdout_stderr_log"]))
            declared = task.get("artifacts")
            if not isinstance(declared, dict):
                return False
            planned = set(plans[task["task_id"]]["artifact_paths"])
            if task["status"] == "succeeded" and set(declared) != planned:
                return False
            if not set(declared) <= planned:
                return False
            required_artifacts.update(declared)
        if set(artifacts) != required_artifacts:
            return False
        for name, identity_record in artifacts.items():
            path = (out / name).resolve(strict=True)
            if not path.is_relative_to(out):
                return False
            data = path.read_bytes()
            if (len(data) != identity_record["size_bytes"]
                    or sha256(data).hexdigest() != identity_record["sha256"]):
                return False
        for task in report["tasks"]:
            for name, identity_record in task["artifacts"].items():
                if artifacts.get(name) != identity_record:
                    return False
            if task["kind"] == "not_executed":
                continue
            receipt_name = f"{task['task_id']}.json"
            if json.loads((out / receipt_name).read_bytes()) != task:
                return False
            data = (out / task["stdout_stderr_log"]).read_bytes()
            if len(data) != task["output_bytes"] or sha256(data).hexdigest() != task["output_sha256"]:
                return False
        return True
    except (ValueError, TypeError, OSError, KeyError):
        return False


_IMPROVEMENT_EVIDENCE_PATHS = {
    "numerical/evaluation.json",
    "development-learning-ledger.jsonl",
    "numerical/ledger-entry.json",
    "numerical/ledger-head.json",
}


def _argument(argv: Sequence[str], name: str) -> str:
    """Return one required option value from a recorded direct-command argv."""
    positions = [index for index, value in enumerate(argv) if value == name]
    if len(positions) != 1 or positions[0] + 1 >= len(argv):
        raise ValueError(f"missing or repeated evidence option: {name}")
    return argv[positions[0] + 1]


def _candidate_identity(authority: RepositoryAuthority, candidate_id: str) -> str:
    """Reconstruct the identity committed by RepositoryAuthority.bind_candidate."""
    spec = authority.candidate_specs[candidate_id]
    source = authority.files[spec["source_path"]]
    return _hash({
        "authority_id": authority.authority_id,
        "repository_revision": authority.source_revision,
        "source_path": spec["source_path"],
        "source_git_blob_sha": source.git_blob_sha,
        "source_sha256": source.sha256,
        "callable_qualname": spec["callable_qualname"],
        "config_sha256": spec["config_sha256"],
        "dependencies_sha256": spec["dependencies_sha256"],
        "candidate_id": candidate_id,
        "version": spec["version"],
    })


def _verify_improvement_evidence(report: dict[str, Any], out: Path,
                                 authority: RepositoryAuthority) -> bool:
    """Bind a successful numerical package across every retained evidence view.

    Artifact SHA-256 values establish byte integrity only.  This check additionally
    requires the evaluation, exact ledger row/JSONL bytes, ledger-head receipt,
    batch report, recorded argv and repository authority to describe one run.
    """
    evidence_tasks = [
        task for task in report["tasks"]
        if set(task.get("artifact_paths", ())) == _IMPROVEMENT_EVIDENCE_PATHS
    ]
    if not evidence_tasks:
        return True
    if len(evidence_tasks) != 1:
        return False
    task = evidence_tasks[0]
    if task.get("status") != "succeeded":
        # An unsuccessful task may legitimately have no complete nested package.
        return not (_IMPROVEMENT_EVIDENCE_PATHS <= set(task.get("artifacts", ())))

    evaluation_bytes = (out / "numerical/evaluation.json").read_bytes()
    ledger_bytes = (out / "development-learning-ledger.jsonl").read_bytes()
    entry_bytes = (out / "numerical/ledger-entry.json").read_bytes()
    head_bytes = (out / "numerical/ledger-head.json").read_bytes()
    if ledger_bytes != entry_bytes:
        return False
    evaluation = json.loads(evaluation_bytes)
    row = json.loads(entry_bytes)
    head = json.loads(head_bytes)

    evaluation_unsigned = dict(evaluation)
    evaluation_hash = evaluation_unsigned.pop("report_sha256", None)
    row_unsigned = dict(row)
    row_hash = row_unsigned.pop("entry_sha256", None)
    if (not isinstance(evaluation_hash, str) or evaluation_hash != _hash(evaluation_unsigned)
            or not isinstance(row_hash, str) or row_hash != _hash(row_unsigned)
            or row.get("kind") != "evaluation" or row.get("payload") != evaluation):
        return False

    plan = next(item for item in report["task_plan"] if item["task_id"] == task["task_id"])
    expected_run = _argument(plan["argv"], "--run-id")
    expected_revision = _argument(plan["argv"], "--source-revision")
    expected_previous_head = _argument(plan["argv"], "--expected-ledger-head")
    if (_argument(plan["argv"], "--output") != "{workbench_output}/numerical"
            or _argument(plan["argv"], "--ledger")
            != "{workbench_output}/development-learning-ledger.jsonl"):
        return False

    authority_identity = {
        "authority_id": authority.authority_id,
        "source_revision": authority.source_revision,
        "manifest_path": authority.manifest_path,
        "manifest_git_blob_sha": authority.manifest_git_blob_sha,
        "manifest_sha256": authority.manifest_sha256,
        "policy_sha256": authority.policy_sha256,
    }
    if (expected_run != report["run_id"] or expected_revision != report["source_revision"]
            or expected_revision != authority.source_revision
            or evaluation.get("run_id") != expected_run or head.get("run_id") != expected_run
            or evaluation.get("source_revision") != expected_revision
            or head.get("source_revision") != expected_revision
            or evaluation.get("repository_authority") != authority_identity
            or report.get("repository_authority") != {
                key: authority_identity[key] for key in authority_identity if key != "source_revision"
            }):
        return False

    baseline_id = _candidate_identity(authority, evaluation["baseline_version"])
    recommended_id = _candidate_identity(authority, evaluation["recommended_version"])
    candidates = {
        candidate["version"]: candidate for candidate in evaluation["candidate_development"]
    }
    if (evaluation["baseline_development"]["identity_sha256"] != baseline_id
            or evaluation["baseline_validation"]["identity_sha256"] != baseline_id
            or evaluation["candidate_validation"]["identity_sha256"] != recommended_id
            or candidates[evaluation["recommended_version"]]["identity_sha256"] != recommended_id):
        return False

    return (
        head.get("schema_version") == "1.0"
        and head.get("authority_id") == authority.authority_id
        and head.get("manifest_git_blob_sha") == authority.manifest_git_blob_sha
        and head.get("development_digest") == evaluation.get("development_digest")
        and head.get("validation_digest") == evaluation.get("validation_digest")
        and head.get("baseline_identity_sha256") == baseline_id
        and head.get("recommended_identity_sha256") == recommended_id
        and head.get("evaluation_report_sha256") == evaluation_hash
        and head.get("ledger_sequence") == row.get("sequence")
        and head.get("previous_ledger_head") == expected_previous_head
        and row.get("previous_sha256") == expected_previous_head
        and head.get("ledger_entry_sha256") == row_hash
        and head.get("ledger_head") == row_hash
        and evaluation.get("evidence_identity_authenticated") is True
        and evaluation.get("source_revision_authenticated") is True
        and evaluation.get("public_fixture_development_only") is True
        and evaluation.get("production_promotion_performed") is False
        and evaluation.get("scientific_capability_certified") is False
        and evaluation.get("policy") == dict(authority.policy)
    )


def verify_batch_report(report: dict[str, Any], output_dir: str | Path,
                        authority: RepositoryAuthority) -> bool:
    """Require the exact authority, report, checkpoint, receipts, logs and sources."""
    try:
        if (not isinstance(authority, RepositoryAuthority) or not authority.verified
                or not _verify_package_bytes(report, output_dir)):
            return False
        out = Path(output_dir).resolve(strict=True)
        identity = report["repository_authority"]
        if (report["source_revision"] != authority.source_revision
                or identity["authority_id"] != authority.authority_id
                or identity["manifest_sha256"] != authority.manifest_sha256
                or identity["manifest_git_blob_sha"] != authority.manifest_git_blob_sha
                or identity["policy_sha256"] != authority.policy_sha256):
            return False
        raw_plan = report["task_plan"]
        if not isinstance(raw_plan, list) or not raw_plan:
            return False
        plan_tasks = []
        for item in raw_plan:
            if set(item) != {
                "task_id", "argv", "dependencies", "owner_role", "source_path", "artifact_paths"
            }:
                return False
            plan_tasks.append(WorkTask(
                item["task_id"], tuple(item["argv"]), tuple(item["dependencies"]),
                item["owner_role"], item["source_path"], tuple(item["artifact_paths"]),
            ))
        _validate_graph(plan_tasks, report["limits"]["maximum_tasks"])
        _validate_task_sources(plan_tasks, authority)
        plans = {task.task_id: json.loads(_canonical(asdict(task))) for task in plan_tasks}
        if set(plans) != {task["task_id"] for task in report["tasks"]}:
            return False
        for task in report["tasks"]:
            plan = plans[task["task_id"]]
            if any(task.get(key) != plan[key] for key in plan):
                return False
        expected_sources = {path: entry.sha256 for path, entry in authority.files.items()}
        if (report["source_files_before"] != expected_sources
                or report["source_files_after"] != expected_sources
                or snapshot(authority.root, tuple(authority.files)) != expected_sources):
            return False
        artifacts = report["artifact_manifest"]
        required_artifacts = {"checkpoint.json"}
        for task in report["tasks"]:
            if task["kind"] != "not_executed":
                required_artifacts.update((f"{task['task_id']}.json", task["stdout_stderr_log"]))
            declared = task.get("artifacts")
            if not isinstance(declared, dict):
                return False
            planned = set(plans[task["task_id"]]["artifact_paths"])
            if task["status"] == "succeeded" and set(declared) != planned:
                return False
            if not set(declared) <= planned:
                return False
            required_artifacts.update(declared)
        if set(artifacts) != required_artifacts:
            return False
        expected_commands = {
            task["task_id"]: {
                "source_path": task["source_path"],
                "git_blob_sha": authority.files[task["source_path"]].git_blob_sha,
                "sha256": authority.files[task["source_path"]].sha256,
            }
            for task in raw_plan
        }
        if report.get("command_source_authentication") != expected_commands:
            return False
        for task in report["tasks"]:
            for name, identity_record in task["artifacts"].items():
                if artifacts.get(name) != identity_record:
                    return False
        for task in report["tasks"]:
            if task["kind"] == "not_executed":
                continue
            receipt_name = f"{task['task_id']}.json"
            if receipt_name not in artifacts or json.loads((out / receipt_name).read_bytes()) != task:
                return False
            name = task["stdout_stderr_log"]
            if name not in artifacts:
                return False
            path = (out / name).resolve(strict=True)
            if not path.is_relative_to(out):
                return False
            data = path.read_bytes()
            if len(data) != task["output_bytes"] or sha256(data).hexdigest() != task["output_sha256"]:
                return False
        return _verify_improvement_evidence(report, out, authority)
    except (ValueError, TypeError, OSError, KeyError):
        return False
