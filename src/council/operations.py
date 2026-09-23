"""Bounded execution bookkeeping; this module does not run model agents.

A roster entry is a logical definition. A queued task is pending work. Only an
external executor's recorded start can mark a task running, and only its output
or error can close it. Recorded events are not heartbeat or uptime evidence.
Callers must verify execution references against their actual runtime; a valid
JSON record alone cannot prove a model ran or establish independent review.

All updates return a new JSON-serializable manifest, leaving their input intact.
Schema 1.1 manifests carry a monotonic ``manifest_revision``. Callers can pass
``expected_revision`` for optimistic stale-snapshot detection. Persistence and
an atomic compare-and-swap still belong to the caller (one writer per manifest);
this pure module does not provide distributed locking or reconcile two writers
that independently update the same snapshot.
"""

from __future__ import annotations

from collections import Counter
from copy import deepcopy
from datetime import datetime
from hashlib import sha256
import re
from typing import Any, Mapping


STATES = ("queued", "running", "completed", "failed")
SCHEMA_VERSION = "1.1"
LEGACY_SCHEMA_VERSION = "1.0"
_CODE_REVISION = re.compile(r"[0-9a-f]{40}")
_PLACEHOLDER = re.compile(
    r"(?:unknown|placeholder|tbd|todo|n/?a|none|null|unspecified|pending)"
    r"(?:$|[:/_. -])",
    re.IGNORECASE,
)


def _text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a nonempty string")
    return value


def _identifier(value: Any, field: str) -> str:
    value = _text(value, field)
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", value):
        raise ValueError(f"invalid {field}: {value!r}")
    return value


def _timestamp(value: Any, field: str) -> datetime:
    value = _text(value, field)
    try:
        stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"invalid {field}") from exc
    if stamp.tzinfo is None or stamp.utcoffset() is None:
        raise ValueError(f"{field} must include a timezone")
    return stamp


def _strings(value: Any, field: str, *, nonempty: bool = True) -> list[str]:
    if not isinstance(value, list) or (nonempty and not value):
        raise ValueError(f"{field} must be a {'nonempty ' if nonempty else ''}list")
    return [_text(item, field) for item in value]


def _substantive_text(value: Any, field: str) -> str:
    """Reject explicit stand-ins without pretending a reference was verified."""
    value = _text(value, field)
    if _PLACEHOLDER.match(value.strip()):
        raise ValueError(f"{field} must not be a placeholder")
    return value


def _manifest_revision(manifest: Mapping[str, Any]) -> int:
    """Read a v1.1 revision or treat an unversioned v1.0 manifest as revision 0."""
    schema_version = manifest.get("schema_version", LEGACY_SCHEMA_VERSION)
    if schema_version not in (LEGACY_SCHEMA_VERSION, SCHEMA_VERSION):
        raise ValueError(f"unsupported schema_version: {schema_version!r}")
    if "manifest_revision" not in manifest:
        if schema_version == SCHEMA_VERSION:
            raise ValueError("schema 1.1 manifest requires manifest_revision")
        return 0
    revision = manifest["manifest_revision"]
    if isinstance(revision, bool) or not isinstance(revision, int) or revision < 0:
        raise ValueError("manifest_revision must be a nonnegative integer")
    return revision


def _check_revision(manifest: Mapping[str, Any], expected_revision: int | None) -> int:
    revision = _manifest_revision(manifest)
    if expected_revision is None:
        return revision
    if (isinstance(expected_revision, bool)
            or not isinstance(expected_revision, int) or expected_revision < 0):
        raise ValueError("expected_revision must be a nonnegative integer")
    if expected_revision != revision:
        raise ValueError(
            f"manifest revision conflict: expected {expected_revision}, actual {revision}"
        )
    return revision


def _commit_revision(manifest: dict[str, Any], previous_revision: int) -> None:
    manifest["schema_version"] = SCHEMA_VERSION
    manifest["manifest_revision"] = previous_revision + 1


def build_roster(config: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Materialize exactly one defined agent per configured team/role pair."""
    roles = _strings(config.get("standard_roles"), "standard_roles")
    roles = [_identifier(role, "role") for role in roles]
    if len(set(roles)) != len(roles):
        raise ValueError("duplicate standard role")
    teams = config.get("teams")
    if not isinstance(teams, list) or not teams:
        raise ValueError("teams must be a nonempty list")
    seen: set[str] = set()
    roster = []
    for team in teams:
        team_id = _identifier(team["id"], "team_id")
        if team_id in seen:
            raise ValueError(f"duplicate team: {team_id}")
        seen.add(team_id)
        domains = _strings(team.get("domains", []), "domains", nonempty=False)
        for role in roles:
            roster.append({
                "agent_id": f"{team_id}::{role}",
                "team_id": team_id,
                "role": role,
                "domains": list(domains),
                "definition_status": "defined",
            })
    return roster


def build_initial_manifest(
    config: Mapping[str, Any],
    team_backlog: Mapping[str, Any],
    created_at: str,
    *,
    cycle_id: str = "initial",
) -> dict[str, Any]:
    """Create a bounded cycle of queued role tasks from the exact team mapping.

    Backlog format: {team_id: {question: str, desired_outcomes: [str, ...]}}.
    Neither registered definitions nor a schedule starts any of these tasks.
    """
    _timestamp(created_at, "created_at")
    _identifier(cycle_id, "cycle_id")
    roster = build_roster(config)
    team_ids = {agent["team_id"] for agent in roster}
    if set(team_backlog) != team_ids:
        missing = sorted(team_ids - set(team_backlog))
        unknown = sorted(set(team_backlog) - team_ids)
        raise ValueError(f"backlog team mismatch; missing={missing}, unknown={unknown}")
    tasks = []
    for agent in roster:
        entry = team_backlog[agent["team_id"]]
        question = _text(entry.get("question"), "question")
        outcomes = _strings(entry.get("desired_outcomes"), "desired_outcomes")
        tasks.append({
            "task_id": f"{cycle_id}/{agent['agent_id']}",
            **{key: agent[key] for key in ("agent_id", "team_id", "role")},
            "question": question,
            "desired_outcomes": list(outcomes),
            "status": "queued",
            "queued_at": created_at,
            "started_at": None,
            "finished_at": None,
            "run_id": None,
            "backend": None,
            "execution_reference": None,
            "output": None,
            "output_sha256": None,
            "provenance": None,
            "error": None,
        })
    return {
        "schema_version": SCHEMA_VERSION,
        "manifest_revision": 0,
        "council": config.get("council"),
        "cycle_id": cycle_id,
        "created_at": created_at,
        "roster": roster,
        "tasks": tasks,
    }


def _task(manifest: Mapping[str, Any], task_id: str) -> dict[str, Any]:
    tasks = manifest["tasks"]
    task_ids = [task["task_id"] for task in tasks]
    if len(task_ids) != len(set(task_ids)):
        raise ValueError("duplicate task IDs in manifest")
    agents = {agent["agent_id"]: agent for agent in manifest["roster"]}
    if len(agents) != len(manifest["roster"]):
        raise ValueError("duplicate agent IDs in roster")
    for task in tasks:
        if task["task_id"] == task_id:
            agent = agents.get(task["agent_id"])
            if agent is None or any(task[key] != agent[key] for key in ("team_id", "role")):
                raise ValueError("task identity does not match defined roster")
            return task
    raise ValueError(f"unknown task: {task_id}")


def _identity(task: Mapping[str, Any], record: Mapping[str, Any]) -> None:
    for field in ("agent_id", "team_id", "role"):
        if record.get(field) != task[field]:
            raise ValueError(f"unknown or mismatched {field}")


def record_start(
    manifest: Mapping[str, Any],
    *,
    task_id: str,
    run_id: str,
    agent_id: str,
    team_id: str,
    role: str,
    backend: str,
    execution_reference: str,
    started_at: str,
    expected_revision: int | None = None,
) -> dict[str, Any]:
    """Record an observed external execution start, never a scheduling event.

    ``expected_revision`` is optional for call compatibility. Supplying it is
    required when a caller needs optimistic stale-snapshot protection.
    """
    revision = _check_revision(manifest, expected_revision)
    updated = deepcopy(manifest)
    task = _task(updated, task_id)
    _identity(task, {"agent_id": agent_id, "team_id": team_id, "role": role})
    if task["status"] != "queued":
        raise ValueError("only a queued task can start")
    _text(run_id, "run_id")
    _text(backend, "backend")
    _substantive_text(execution_reference, "execution_reference")
    if any(item.get("run_id") == run_id for item in updated["tasks"]):
        raise ValueError("duplicate run_id; every role execution requires its own ID")
    if _timestamp(started_at, "started_at") < _timestamp(task["queued_at"], "queued_at"):
        raise ValueError("started_at precedes queued_at")
    task.update(status="running", run_id=run_id, backend=backend,
                execution_reference=execution_reference, started_at=started_at)
    _commit_revision(updated, revision)
    return updated


def _apply_result(updated: dict[str, Any], result: Mapping[str, Any]) -> None:
    """Validate and apply one result to a private mutable manifest copy."""
    task = _task(updated, result.get("task_id"))
    _identity(task, result)
    if task["status"] != "running":
        raise ValueError("only a running task can finish; duplicate results are rejected")
    for field in ("run_id", "backend", "started_at"):
        if result.get(field) != task[field]:
            raise ValueError(f"result does not match recorded {field}")
    status = result.get("status")
    if status not in ("completed", "failed"):
        raise ValueError("result status must be completed or failed")
    finished_at = result.get("finished_at")
    if _timestamp(finished_at, "finished_at") < _timestamp(task["started_at"], "started_at"):
        raise ValueError("finished_at precedes started_at")
    provenance = result.get("provenance")
    if not isinstance(provenance, dict):
        raise ValueError("provenance must be an object")
    if provenance.get("execution_reference") != task["execution_reference"]:
        raise ValueError("provenance does not identify the recorded execution")
    _substantive_text(provenance.get("execution_reference"),
                      "provenance.execution_reference")
    code_revision = _substantive_text(
        provenance.get("code_revision"), "provenance.code_revision"
    )
    if status == "completed" and _CODE_REVISION.fullmatch(code_revision) is None:
        raise ValueError(
            "completed provenance.code_revision must be 40 lowercase hexadecimal characters"
        )
    sources = _strings(
        provenance.get("sources"), "provenance.sources", nonempty=status == "completed"
    )
    for source in sources:
        _substantive_text(source, "provenance.sources")
    output = result.get("output")
    error = result.get("error")
    if status == "completed":
        _text(output, "output")
        if error is not None:
            raise ValueError("a completed result cannot contain an error")
    else:
        _text(error, "error")
        if output is not None and not isinstance(output, str):
            raise ValueError("partial output must be text")
    digest = sha256(output.encode("utf-8")).hexdigest() if output is not None else None
    if "output_sha256" in result and result["output_sha256"] != digest:
        raise ValueError("output_sha256 does not match actual output")
    task.update(status=status, finished_at=finished_at, output=output,
                output_sha256=digest, provenance=deepcopy(provenance), error=error)


def record_result(
    manifest: Mapping[str, Any], result: Mapping[str, Any], *,
    expected_revision: int | None = None,
) -> dict[str, Any]:
    """Close one observed run with actual output/provenance or an explicit error.

    Required: task_id, agent_id, team_id, role, run_id, backend, started_at,
    finished_at, status, provenance. Provenance requires execution_reference,
    code_revision and sources (list of citation, dataset or artifact references).
    A completed result also requires nonempty output and sources. A failed
    result requires error; optional partial output is retained. Terminal results
    cannot be overwritten or replayed. A retry must use a new cycle/task.
    """
    revision = _check_revision(manifest, expected_revision)
    updated = deepcopy(manifest)
    _apply_result(updated, result)
    _commit_revision(updated, revision)
    return updated


def record_results(
    manifest: Mapping[str, Any], results: list[Mapping[str, Any]],
    *, expected_revision: int | None = None,
) -> dict[str, Any]:
    """Validate a bounded batch atomically and commit one manifest revision."""
    revision = _check_revision(manifest, expected_revision)
    task_ids = [result.get("task_id") for result in results]
    if len(task_ids) != len(set(task_ids)):
        raise ValueError("duplicate task results")
    updated = deepcopy(manifest)
    for result in results:
        _apply_result(updated, result)
    if results:
        _commit_revision(updated, revision)
    return updated


def execution_summary(manifest: Mapping[str, Any]) -> dict[str, Any]:
    """Count recorded task states; do not infer current process health or uptime."""
    counts = Counter(task["status"] for task in manifest["tasks"])
    if set(counts) - set(STATES):
        raise ValueError("unknown task status")
    return {
        "defined_team_count": len({agent["team_id"] for agent in manifest["roster"]}),
        "defined_agent_count": len(manifest["roster"]),
        **{f"{state}_task_count": counts[state] for state in STATES},
        "continuous_runtime_verified": False,
        "status_basis": "recorded execution events; no heartbeat or uptime verification",
    }
