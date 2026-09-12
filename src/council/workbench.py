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
import subprocess
import sys
import time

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


@dataclass(frozen=True)
class WorkLimits:
    parallel_commands: int = 2
    maximum_tasks: int = 32
    task_timeout_seconds: float = 30.0
    batch_timeout_seconds: float = 120.0
    output_limit_bytes: int = 262144

    def __post_init__(self) -> None:
        for key, low, high in (("parallel_commands", 1, 4), ("maximum_tasks", 1, 128),
                               ("output_limit_bytes", 128, 4194304)):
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


def _execute(task: WorkTask, root: Path, out: Path, limits: WorkLimits,
             batch_deadline: float) -> dict[str, Any]:
    record: dict[str, Any] = {
        **json.loads(_canonical(asdict(task))), "kind": "python_command_not_model_agent", "status": "failed",
        "started_at": _stamp(), "finished_at": None, "pid": None, "returncode": None,
        "error": None, "duration_seconds": None, "output_bytes": 0,
        "stdout_stderr_log": f"{task.task_id}.log", "output_sha256": None,
    }
    begin = time.monotonic()
    deadline = min(batch_deadline, begin + limits.task_timeout_seconds)
    buffer = bytearray()
    process = None
    selector = selectors.DefaultSelector()
    try:
        if begin >= batch_deadline:
            record["status"] = "batch_timeout"
            return record
        # Explicit minimal environment, no inherited API keys or arbitrary PYTHONPATH.
        env = {"PATH": os.defpath, "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8",
               "PYTHONHASHSEED": "0", "PYTHONUNBUFFERED": "1", "PYTHONDONTWRITEBYTECODE": "1"}
        process = subprocess.Popen(task.argv, cwd=root, env=env, stdin=subprocess.DEVNULL,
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
        data = bytes(buffer)
        (out / f"{task.task_id}.log").write_bytes(data)
        record.update(finished_at=_stamp(), duration_seconds=time.monotonic() - begin,
                      output_bytes=len(data), output_sha256=sha256(data).hexdigest())
    return record


def run_batch(tasks: Sequence[WorkTask], *, root: str | Path, output_dir: str | Path,
              authority: RepositoryAuthority,
              limits: WorkLimits | None = None) -> dict[str, Any]:
    """Execute a finite trusted-code DAG and persist per-task receipts/checkpoints.

    POSIX hosts only, because descendant cleanup requires process groups. Output
    directory must be new; old logs are never overwritten. A checkpoint is audit
    data, not permission to skip reruns or proof of independent model execution.
    """
    if os.name != "posix":
        raise RuntimeError("POSIX process groups are required")
    limits = limits or WorkLimits()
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
    out = Path(output_dir).absolute()
    out.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    deadline = start + limits.batch_timeout_seconds
    report: dict[str, Any] = {
        "schema_version": "1.1", "scope": "bounded_trusted_python_commands",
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
                                    "blocked_by": failed, "pid": None}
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
    for name in sorted(required):
        path = out / name
        if not path.is_file():
            raise RuntimeError(f"required workbench artifact missing: {name}")
        data = path.read_bytes()
        artifacts[name] = {"sha256": sha256(data).hexdigest(), "size_bytes": len(data)}
    report["artifact_manifest"] = artifacts
    report["report_sha256"] = _hash(report)
    (out / "report.json").write_bytes(_canonical(report))
    return report


def verify_batch_report(report: dict[str, Any], output_dir: str | Path,
                        authority: RepositoryAuthority) -> bool:
    """Require the exact authority, report, checkpoint, receipts, logs and sources."""
    try:
        if not isinstance(authority, RepositoryAuthority) or not authority.verified:
            return False
        payload = dict(report)
        expected = payload.pop("report_sha256", None)
        if not isinstance(expected, str) or expected != _hash(payload):
            return False
        out = Path(output_dir).resolve(strict=True)
        if json.loads((out / "report.json").read_bytes()) != report:
            return False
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
            if set(item) != {"task_id", "argv", "dependencies", "owner_role", "source_path"}:
                return False
            plan_tasks.append(WorkTask(
                item["task_id"], tuple(item["argv"]), tuple(item["dependencies"]),
                item["owner_role"], item["source_path"],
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
        checkpoint = json.loads((out / "checkpoint.json").read_bytes())
        if checkpoint.get("tasks") != report["tasks"]:
            return False
        artifacts = report["artifact_manifest"]
        if not isinstance(artifacts, dict) or not artifacts:
            return False
        required_artifacts = {"checkpoint.json"}
        for task in report["tasks"]:
            if task["kind"] != "not_executed":
                required_artifacts.update((f"{task['task_id']}.json", task["stdout_stderr_log"]))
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
        for name, identity_record in artifacts.items():
            path = (out / name).resolve(strict=True)
            if not path.is_relative_to(out):
                return False
            data = path.read_bytes()
            if (len(data) != identity_record["size_bytes"]
                    or sha256(data).hexdigest() != identity_record["sha256"]):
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
        return True
    except (ValueError, TypeError, OSError, KeyError):
        return False
