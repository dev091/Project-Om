"""Bounded process interface that withholds reference answers from callbacks.

This is logical evaluator/callback separation for inspected trusted code, not an
untrusted-code sandbox.  The callback process receives only candidate ID and input
values.  Expected answers and scoring stay in the parent evaluator.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Sequence
import json
import math
import os
import subprocess
import sys

from .self_improvement import NumericalCase
from .execution_authority import ExecutionAuthority, authenticate_execution_files


@dataclass(frozen=True)
class IsolatedLimits:
    timeout_seconds: float = 2.0
    stdout_limit_bytes: int = 4096
    stderr_limit_bytes: int = 4096

    def __post_init__(self) -> None:
        if (type(self.timeout_seconds) not in (int, float) or not math.isfinite(self.timeout_seconds)
                or not 0.05 <= self.timeout_seconds <= 30):
            raise ValueError("timeout_seconds outside bounded range")
        for name in ("stdout_limit_bytes", "stderr_limit_bytes"):
            value = getattr(self, name)
            if type(value) is not int or not 128 <= value <= 65536:
                raise ValueError(f"{name} outside bounded range")


def evaluate_candidate_process(*, root: str | Path, worker_path: str,
                               candidate_id: str, cases: Sequence[NumericalCase],
                               repetitions: int, limits: IsolatedLimits | None = None,
                               execution_authority: ExecutionAuthority | None = None) -> dict:
    """Evaluate candidate predictions without placing expected values in child input."""
    limits = limits or IsolatedLimits()
    root = Path(root).resolve(strict=True)
    worker = (root / worker_path).resolve(strict=True)
    if not worker.is_relative_to(root) or not worker.is_file() or worker.suffix != ".py":
        raise ValueError("worker must be one repository-relative Python file")
    if type(repetitions) is not int or not 2 <= repetitions <= 10:
        raise ValueError("repetitions outside bounded range")
    requests = [
        {"case_id": case.case_id, "inputs": list(case.inputs), "repetition": repetition}
        for case in cases for repetition in range(repetitions)
    ]
    request_bytes = (json.dumps({"candidate_id": candidate_id, "requests": requests},
                                sort_keys=True, separators=(",", ":")) + "\n").encode()
    source_identities = None
    if execution_authority is not None:
        if execution_authority.root != root:
            raise ValueError("execution authority repository root mismatch")
        source_identities = authenticate_execution_files(execution_authority)
        if worker_path not in {row["path"] for row in source_identities}:
            raise ValueError("worker is not bound by execution authority")
    env = {"PATH": os.defpath, "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8",
           "PYTHONHASHSEED": "0", "PYTHONDONTWRITEBYTECODE": "1"}
    try:
        completed = subprocess.run(
            [sys.executable, "-I", "-S", str(worker)], cwd=root, env=env, input=request_bytes,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=limits.timeout_seconds,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError("candidate worker timed out") from exc
    if len(completed.stdout) > limits.stdout_limit_bytes:
        raise ValueError("candidate worker stdout limit exceeded")
    if len(completed.stderr) > limits.stderr_limit_bytes:
        raise ValueError("candidate worker stderr limit exceeded")
    if completed.returncode != 0:
        raise RuntimeError("candidate worker failed")
    try:
        response = json.loads(completed.stdout)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("candidate worker returned invalid JSON") from exc
    if set(response) != {"candidate_id", "predictions"} or response["candidate_id"] != candidate_id \
            or not isinstance(response["predictions"], list) or len(response["predictions"]) != len(requests):
        raise ValueError("candidate worker response shape mismatch")
    grouped: dict[str, list[float]] = {case.case_id: [] for case in cases}
    for request, prediction in zip(requests, response["predictions"]):
        if isinstance(prediction, bool) or not isinstance(prediction, (int, float)) \
                or not math.isfinite(float(prediction)):
            raise ValueError("candidate worker produced nonfinite/non-numeric output")
        grouped[request["case_id"]].append(float(prediction))
    rows, errors = [], []
    for case in cases:
        predictions = grouped[case.case_id]
        scale = max(1.0, abs(case.expected))
        losses = [abs(value / scale - case.expected / scale) for value in predictions]
        replay = all(abs(value - predictions[0]) <= 1e-12 * max(1.0, abs(predictions[0]))
                     for value in predictions)
        if not replay:
            errors.append({"case_id": case.case_id, "error_type": "ReplayMismatch"})
        rows.append({"case_id": case.case_id, "predictions": predictions,
                     "loss": math.fsum(losses) / len(losses), "replay_passed": replay})
    return {
        "candidate_id": candidate_id, "valid": not errors,
        "mean_normalized_absolute_error": math.fsum(row["loss"] for row in rows) / len(rows),
        "cases": rows, "errors": errors, "prediction_calls": len(requests),
        "callback_process_received_reference_answers": False,
        "security_sandbox_provided": False,
        "stdout_bytes": len(completed.stdout), "stderr_bytes": len(completed.stderr),
        "stdout_limit_bytes": limits.stdout_limit_bytes,
        "stderr_limit_bytes": limits.stderr_limit_bytes,
        "execution_source_authenticated": execution_authority is not None,
        "execution_source_revision": execution_authority.revision if execution_authority else None,
        "execution_source_identities": source_identities,
    }
