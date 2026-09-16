"""Bounded execution of an explicitly independent work wave.

This is an execution primitive, not a ChatGPT setting or a model backend.
A fresh backend object is required per task. Backends must also isolate model
conversation state and enforce their own network timeout; separate objects alone
do not provide process/security isolation. Active Python threads cannot be killed.
"""
from __future__ import annotations

import math
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
from typing import Callable
from uuid import uuid4

from .executor import AgentBackend, AgentResult, AgentTask


@dataclass(frozen=True)
class TaskExecution:
    execution_id: str
    agent_id: str
    status: str
    result: AgentResult | None = None
    error_code: str | None = None


@dataclass(frozen=True)
class ParallelRun:
    run_id: str
    backend_label: str
    tasks: tuple[TaskExecution, ...]

    @property
    def succeeded(self) -> bool:
        return bool(self.tasks) and all(t.status == "succeeded" for t in self.tasks)

    def audit(self) -> dict:
        return {
            "run_id": self.run_id,
            "backend_label": self.backend_label,
            "succeeded": self.succeeded,
            "task_count": len(self.tasks),
            "succeeded_count": sum(t.status == "succeeded" for t in self.tasks),
            "failed_count": sum(t.status == "failed" for t in self.tasks),
            # An adapter label/local UUID is never proof of a model API run.
            "model_execution_verified": False,
            "tasks": [asdict(t) for t in self.tasks],
        }


class BoundedParallelExecutor:
    """Run one independent wave with finite limits and per-task receipts.

    No automatic retry, recursion, background scheduling or tool permissions are
    provided. Caller must pass only independent tasks, preserve approval gates,
    and inspect failures before starting dependent stages. Audit may contain
    sensitive result text; persist it only in an authorized store.
    """

    def __init__(self, backend_factory: Callable[[], AgentBackend], *,
                 backend_label: str, max_workers: int = 2, max_tasks: int = 8):
        if not callable(backend_factory):
            raise TypeError("backend_factory must be callable")
        if not isinstance(backend_label, str) or not backend_label.strip():
            raise ValueError("backend_label is required")
        if type(max_workers) is not int or not 1 <= max_workers <= 8:
            raise ValueError("max_workers must be an integer in [1, 8]")
        if type(max_tasks) is not int or not 1 <= max_tasks <= 32:
            raise ValueError("max_tasks must be an integer in [1, 32]")
        self._factory = backend_factory
        self._label = backend_label
        self._workers = max_workers
        self._max_tasks = max_tasks
        # Reject concurrent run() calls on the same instance: no silent cap bypass.
        self._run_lock = threading.Lock()

    @staticmethod
    def _check_task(task: AgentTask) -> None:
        if not isinstance(task, AgentTask):
            raise TypeError("every task must be an AgentTask")
        for name in ("agent_id", "team_id", "role", "question", "instructions"):
            value = getattr(task, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"task {name} must be nonempty text")
            if len(value) > 10000:
                raise ValueError(f"task {name} exceeds the character limit")

    @staticmethod
    def _check_result(task: AgentTask, result: AgentResult) -> None:
        if not isinstance(result, AgentResult):
            raise TypeError("backend did not return AgentResult")
        if (result.agent_id, result.team_id, result.role) != (
                task.agent_id, task.team_id, task.role):
            raise ValueError("result identity does not match the assigned task")
        if not isinstance(result.output, str) or not result.output.strip():
            raise ValueError("empty result output")
        if (type(result.confidence) not in (int, float)
                or not math.isfinite(result.confidence)
                or not 0 <= result.confidence <= 1):
            raise ValueError("invalid confidence")
        for values in (result.citations, result.assumptions, result.dissent):
            if not isinstance(values, list) or any(not isinstance(v, str) for v in values):
                raise ValueError("result annotations must be lists of text")

    def run(self, tasks: list[AgentTask]) -> ParallelRun:
        # Freeze caller's collection; dataclass task fields are immutable strings.
        work = tuple(tasks)
        if not 1 <= len(work) <= self._max_tasks:
            raise ValueError("task count is outside the configured limit")
        for task in work:
            self._check_task(task)
        if len({t.agent_id for t in work}) != len(work):
            raise ValueError("agent_id must be unique within the wave")
        if not self._run_lock.acquire(blocking=False):
            raise RuntimeError("an execution wave is already active")
        try:
            # Create and validate every adapter BEFORE any task runs. Keep strong
            # references so object-id reuse cannot hide shared instances.
            backends = [self._factory() for _ in work]
            if len({id(b) for b in backends}) != len(backends):
                raise ValueError("backend_factory reused an instance")
            if any(not callable(getattr(b, "run", None)) for b in backends):
                raise TypeError("backend must implement run(task)")

            def execute(pair: tuple[AgentTask, AgentBackend]) -> TaskExecution:
                task, backend = pair
                execution_id = str(uuid4())
                try:
                    result = backend.run(task)
                    self._check_result(task, result)
                    return TaskExecution(execution_id, task.agent_id, "succeeded", result)
                except Exception as exc:
                    # Raw exceptions may contain credentials/prompts: never copy
                    # their message or traceback into a receipt.
                    return TaskExecution(execution_id, task.agent_id, "failed",
                                         error_code=type(exc).__name__)

            with ThreadPoolExecutor(max_workers=min(self._workers, len(work)),
                                    thread_name_prefix="om-workbench") as pool:
                receipts = tuple(pool.map(execute, zip(work, backends)))
            return ParallelRun(str(uuid4()), self._label, receipts)
        finally:
            self._run_lock.release()
