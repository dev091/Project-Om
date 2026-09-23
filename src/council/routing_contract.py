"""Typed contract for routing one scientific task to a domain specialist.

This module exists because of a specific, measured confusion: `agents/council.yaml`
declares thirteen teams, and it is easy to read that registry as evidence that
thirteen teams are working. It is not. Measured against the operational records,
the eight science-domain teams have roughly seventy runs between them, almost all
from a single initial roster, while the governance and compute teams have several
hundred. Both facts are true at once, and a registry entry cannot tell them apart.

So the central rule here is that the states are ordered but **not** substitutable:

    DECLARED    the team exists in agents/council.yaml
    ROUTABLE    a task for its domain actually selects it
    EXECUTABLE  a runtime exists that could instantiate it
    EXECUTED    a distinct runtime ran it and returned an output
    VALIDATED   that output passed independent review

Nothing in this module lets a lower state be read, compared or coerced as a
higher one. `ExecutionState` deliberately does not subclass `int` or `str`, does
not define ordering operators, and is not truthy-by-membership, so
`if state:` and `state >= EXECUTED` are both errors rather than silent
mis-reads. Ranking, where it is needed, is an explicit function.

`NOT_EXECUTED` and `UNPROVISIONED` are first-class outcomes carrying a mandatory
reason. They are never an absence, never an empty field, and never a default.
A task that did not run says so, and says why.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import Enum, unique
from typing import Any

HEX40 = re.compile(r"\A[0-9a-f]{40}\Z")

# Ordered most-to-least trusted. Position is used only by explicit helpers
# below; the enum itself exposes no comparison.
_STATE_ORDER = (
    "DECLARED",
    "ROUTABLE",
    "EXECUTABLE",
    "EXECUTED",
    "VALIDATED",
)


@unique
class ExecutionState(Enum):
    """What is actually known about a team or a routed task.

    Plain ``Enum``, not ``str``/``IntEnum``: a state must not compare equal to a
    string or an integer, and must not be orderable by accident. Being in the
    registry and having run are different facts and the type says so.
    """

    DECLARED = "declared"
    ROUTABLE = "routable"
    EXECUTABLE = "executable"
    EXECUTED = "executed"
    VALIDATED = "validated"

    # Terminal non-execution. Each carries a reason at the record level.
    NOT_EXECUTED = "not_executed"
    UNPROVISIONED = "unprovisioned"
    FAILED = "failed"

    @property
    def is_evidence_of_execution(self) -> bool:
        """True only where a runtime actually ran and returned something."""
        return self in (ExecutionState.EXECUTED, ExecutionState.VALIDATED)


#: States that require a stated reason, because "nothing happened" is a claim.
REASON_REQUIRED = frozenset(
    {
        ExecutionState.NOT_EXECUTED,
        ExecutionState.UNPROVISIONED,
        ExecutionState.FAILED,
    }
)

#: States that require a runtime identity and an output, because they assert a run.
RUN_REQUIRED = frozenset({ExecutionState.EXECUTED, ExecutionState.VALIDATED})


def rank(state: ExecutionState) -> int:
    """Explicit rank for the ordered states. Raises for the terminal ones.

    Deliberately a function and not ``__lt__``: comparing a non-execution state
    against an execution state is a category error, and silently answering it
    would be the confusion this module exists to prevent.
    """
    try:
        return _STATE_ORDER.index(state.name)
    except ValueError:
        raise ValueError(
            f"{state.name} is a terminal outcome, not a point on the "
            "declared->validated scale; it cannot be ranked against one"
        ) from None


def _text(value: Any, field_name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must be a non-empty string")
    return value.strip()


def _identifier_tuple(value: Any, field_name: str) -> tuple[str, ...]:
    if isinstance(value, (str, bytes, bytearray)):
        raise ValueError(
            f"{field_name} must be a sequence of strings, not a bare string"
        )
    items = tuple(_text(item, f"{field_name} entry") for item in value)
    if len(set(items)) != len(items):
        raise ValueError(f"{field_name} contains duplicates")
    return items


@dataclass(frozen=True)
class RoutedTask:
    """One task routed to one role, with everything needed to audit it later.

    Construction validates. A record that asserts a run without a runtime
    identity, or a non-execution without a reason, cannot be built.
    """

    task_id: str
    source_revision: str
    team_id: str
    role: str
    scope: str
    inputs: tuple[str, ...]
    evidence_requirements: tuple[str, ...]
    state: ExecutionState
    output_artifact: str | None = None
    runtime_identity: str | None = None
    started_at: str | None = None
    finished_at: str | None = None
    reason: str | None = None
    backend: str | None = None
    notes: tuple[str, ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        object.__setattr__(self, "task_id", _text(self.task_id, "task_id"))
        object.__setattr__(self, "team_id", _text(self.team_id, "team_id"))
        object.__setattr__(self, "role", _text(self.role, "role"))
        object.__setattr__(self, "scope", _text(self.scope, "scope"))
        object.__setattr__(
            self, "inputs", _identifier_tuple(self.inputs, "inputs")
        )
        object.__setattr__(
            self,
            "evidence_requirements",
            _identifier_tuple(self.evidence_requirements, "evidence_requirements"),
        )

        revision = _text(self.source_revision, "source_revision")
        if not HEX40.fullmatch(revision):
            raise ValueError(
                "source_revision must be a 40-character lowercase commit sha; "
                f"got {revision!r}"
            )
        object.__setattr__(self, "source_revision", revision)

        if not isinstance(self.state, ExecutionState):
            raise ValueError("state must be an ExecutionState member")

        if self.state in REASON_REQUIRED:
            if self.reason is None or not str(self.reason).strip():
                raise ValueError(
                    f"{self.state.name} requires a reason; an unexplained "
                    "non-execution is not a record"
                )

        if self.state in RUN_REQUIRED:
            if self.runtime_identity is None or not str(self.runtime_identity).strip():
                raise ValueError(
                    f"{self.state.name} asserts a run and requires a distinct "
                    "runtime_identity; a logical role id is not a runtime"
                )
            if self.output_artifact is None or not str(self.output_artifact).strip():
                raise ValueError(
                    f"{self.state.name} asserts a run and requires an "
                    "output_artifact; a run that returned nothing did not run"
                )
            if self.runtime_identity.strip() == self.team_id:
                raise ValueError(
                    "runtime_identity must be distinct from team_id; a team "
                    "name is not evidence that a runtime existed"
                )
        else:
            if self.runtime_identity is not None:
                raise ValueError(
                    f"{self.state.name} does not assert a run, so it must not "
                    "carry a runtime_identity"
                )

    @property
    def ran(self) -> bool:
        return self.state.is_evidence_of_execution

    def describe(self) -> dict[str, Any]:
        return {
            "task_id": self.task_id,
            "source_revision": self.source_revision,
            "team_id": self.team_id,
            "role": self.role,
            "state": self.state.value,
            "ran": self.ran,
            "runtime_identity": self.runtime_identity,
            "output_artifact": self.output_artifact,
            "reason": self.reason,
        }


@dataclass(frozen=True)
class TeamCapability:
    """What is known about one team, kept as separate facts.

    Four independent booleans, not one status field. Collapsing them is exactly
    how a registry entry starts reading as a running agent.
    """

    team_id: str
    declared: bool
    routable: bool
    executable: bool
    completed_runs: int = 0
    distinct_runtimes: int = 0
    validated_runs: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, "team_id", _text(self.team_id, "team_id"))
        for name in ("completed_runs", "distinct_runtimes", "validated_runs"):
            value = getattr(self, name)
            if not isinstance(value, int) or isinstance(value, bool) or value < 0:
                raise ValueError(f"{name} must be a non-negative int")

    def state(self) -> ExecutionState:
        """The highest state the evidence actually supports.

        Evaluated most-demanding first. A team is never credited with execution
        on the strength of being declared, and a run is only counted where a
        distinct runtime is recorded alongside it.
        """
        if self.validated_runs > 0:
            return ExecutionState.VALIDATED
        if self.completed_runs > 0 and self.distinct_runtimes > 0:
            return ExecutionState.EXECUTED
        if self.executable:
            return ExecutionState.EXECUTABLE
        if self.routable:
            return ExecutionState.ROUTABLE
        if self.declared:
            return ExecutionState.DECLARED
        raise ValueError(f"{self.team_id} has no evidence of any kind")


#: Team ids observed executing in `research/operations/state.json` (manifest
#: revision 410) that `agents/council.yaml` does not declare.
#:
#: `systems_control_engineering::principal_investigator` finished at
#: 2026-09-12T11:18:55Z under runtime `/root/c51_brahma_readiness`, and two
#: later tasks (`chemistry_molecular::literature_reviewer` and
#: `ai_for_science::computational_scientist`) list it as a dependency. So the
#: run is real and downstream work is built on it -- yet neither the registry
#: nor the manifest's own 13-team roster declares it. Nothing rejected it.
#:
#: It is recorded here rather than declared as a fourteenth team for two
#: reasons. Its stated domain is already declared: `fabrication_robotics_control`
#: owns `control_systems` and `instrumentation`. And nothing in the evidence
#: establishes which declared team, if any, it was meant to be -- inventing that
#: mapping would replace a known gap with an unverified claim. Retiring the id
#: or declaring the team is a Council decision, not this module's.
UNDECLARED_OBSERVED_TEAMS = frozenset({"systems_control_engineering"})


class UndeclaredTeamError(ValueError):
    """Raised for a team id that is neither declared nor a recorded exception."""


def check_team_id(team_id: str, declared: frozenset[str] | set[str]) -> str:
    """Return ``team_id`` if the registry can account for it, else raise.

    A team id is accountable when the registry declares it, or when it is one
    of the historical ids pinned in :data:`UNDECLARED_OBSERVED_TEAMS`. Anything
    else is a newly minted id, and minting one is how
    `systems_control_engineering` came to execute unregistered in the first
    place. The known gap stays visible; it does not become a licence to add to
    it.
    """
    name = _text(team_id, "team_id")
    if name in declared:
        return name
    if name in UNDECLARED_OBSERVED_TEAMS:
        return name
    raise UndeclaredTeamError(
        f"{name!r} is not declared in the council registry and is not a "
        "recorded historical exception; a task cannot be routed to a team the "
        "registry does not know about"
    )
