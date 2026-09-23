"""Feasibility Engine (architecture section 2.6).

Scores a pathway across nine dimensions and keeps them separate. There is
deliberately no aggregate feasibility number: a single score hides which
dimension failed, and the whole purpose of this engine is to be able to answer
"why is this infeasible" with a dimension and a reason.

Two properties are non-negotiable and are pinned by tests:

* **Unknown never reads as zero.** A pathway with no energy estimate must not
  score better than one with a large estimate. ``estimated_energy_j = None``
  means "not estimated" and is never coerced to ``0.0`` in any comparison, sum
  or ranking.
* **Absence never reads as feasible.** A report is feasible only when all nine
  dimensions are positively assessed. Any UNKNOWN dimension makes it not
  feasible, and every dimension is always present with a reason.

Simulation and analysis only. Nothing here is a physical claim or a capability
claim. In particular the SAFETY dimension is always UNKNOWN by design: the
Mahesh Safety Gate (architecture section 2.7) is the sole safety authority and
this engine must never issue a safety verdict that could be mistaken for one.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, Inexact
from enum import Enum
from typing import Sequence

from .resources import (
    DECLARED_BOUNDARY,
    RECORD_BOUNDARY,
    InexactSumError,
    QuantityKind,
    ResourceEstimator,
    ResourceLedger,
    UnknownQuantityError,
    exact_arithmetic,
)
from .schemas import CandidatePathway, EvidenceState


_ORDER = {
    EvidenceState.DEMONSTRATED: 0,
    EvidenceState.ENGINEERING_FEASIBLE: 1,
    EvidenceState.FRONTIER: 2,
    EvidenceState.SPECULATIVE: 3,
}


def classify_blueprint(pathways: list[CandidatePathway]) -> EvidenceState:
    """Return the most conservative evidence state across proposed pathways.

    An empty pathway set is speculative by construction. This prevents Brahma
    from treating absence of evidence as feasibility.
    """
    if not pathways:
        return EvidenceState.SPECULATIVE
    return max((p.evidence_state for p in pathways), key=lambda state: _ORDER[state])


# ---------------------------------------------------------------------------
# Dimensions
# ---------------------------------------------------------------------------


class FeasibilityDimension(str, Enum):
    """The nine dimensions of architecture section 2.6, in that order."""

    PHYSICAL_VALIDITY = "physical_validity"
    RESOURCE_AVAILABILITY = "resource_availability"
    ENERGY_REQUIREMENTS = "energy_requirements"
    EQUIPMENT_REQUIREMENTS = "equipment_requirements"
    MATURITY_READINESS = "maturity_readiness"
    UNCERTAINTY = "uncertainty"
    COST = "cost"
    TIME = "time"
    SAFETY = "safety"


DIMENSIONS: tuple[FeasibilityDimension, ...] = tuple(FeasibilityDimension)


class DimensionVerdict(str, Enum):
    SUPPORTED = "SUPPORTED"
    CONSTRAINED = "CONSTRAINED"
    UNKNOWN = "UNKNOWN"
    BLOCKED = "BLOCKED"


#: Conservatism order. UNKNOWN ranks worse than CONSTRAINED on purpose: not
#: knowing is not better than knowing about a constraint. BLOCKED is worst
#: because it is a known failure.
VERDICT_ORDER = {
    DimensionVerdict.SUPPORTED: 0,
    DimensionVerdict.CONSTRAINED: 1,
    DimensionVerdict.UNKNOWN: 2,
    DimensionVerdict.BLOCKED: 3,
}

#: Only these verdicts permit a dimension to count towards feasibility.
_POSITIVE = (DimensionVerdict.SUPPORTED, DimensionVerdict.CONSTRAINED)


@dataclass(frozen=True)
class DimensionAssessment:
    """One dimension's verdict, its reason, and the boundary it rests on.

    A positive verdict (SUPPORTED or CONSTRAINED) must name the
    ``SystemBoundary`` it was drawn in. An assessment without a declared
    boundary is not an estimate, so it cannot be positive.
    """

    dimension: FeasibilityDimension
    verdict: DimensionVerdict
    reason: str
    boundary_id: str | None = None
    evidence_quantity_ids: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not isinstance(self.dimension, FeasibilityDimension):
            raise ValueError("dimension must be a FeasibilityDimension")
        if not isinstance(self.verdict, DimensionVerdict):
            raise ValueError("verdict must be a DimensionVerdict")
        if not isinstance(self.reason, str) or not self.reason.strip():
            raise ValueError(
                f"{self.dimension.value} assessment requires a nonblank reason; "
                "a dimension is never reported without one"
            )
        object.__setattr__(self, "reason", self.reason.strip())
        if self.verdict in _POSITIVE and not self.boundary_id:
            raise ValueError(
                f"{self.dimension.value} cannot be {self.verdict.value} without a "
                "declared system boundary; an estimate without a boundary is not "
                "an estimate"
            )
        object.__setattr__(self, "evidence_quantity_ids", tuple(self.evidence_quantity_ids))

    @property
    def is_positive(self) -> bool:
        return self.verdict in _POSITIVE

    @property
    def rank(self) -> int:
        return VERDICT_ORDER[self.verdict]


@dataclass(frozen=True)
class FeasibilityReport:
    """Nine separate dimension assessments for one pathway.

    There is no ``score`` attribute and no ``__float__``. Callers ask which
    dimensions are unknown or blocking; they are not handed one number that
    hides the answer.
    """

    pathway_id: str
    assessments: tuple[DimensionAssessment, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.pathway_id, str) or not self.pathway_id.strip():
            raise ValueError("pathway_id must be a nonblank string")
        object.__setattr__(self, "pathway_id", self.pathway_id.strip())
        assessments = tuple(self.assessments)
        for item in assessments:
            if not isinstance(item, DimensionAssessment):
                raise ValueError("assessments must be DimensionAssessment records")
        seen = [item.dimension for item in assessments]
        missing = [d for d in DIMENSIONS if d not in seen]
        if missing:
            raise ValueError(
                "feasibility report omits dimensions: "
                + ", ".join(d.value for d in missing)
                + "; an unestimated dimension is reported UNKNOWN, never omitted"
            )
        duplicates = sorted({d.value for d in seen if seen.count(d) > 1})
        if duplicates:
            raise ValueError(
                "feasibility report has duplicate dimensions: " + ", ".join(duplicates)
            )
        # Canonical order, so two reports are comparable field by field.
        order = {d: i for i, d in enumerate(DIMENSIONS)}
        object.__setattr__(
            self, "assessments", tuple(sorted(assessments, key=lambda a: order[a.dimension]))
        )

    def assessment(self, dimension: FeasibilityDimension) -> DimensionAssessment:
        for item in self.assessments:
            if item.dimension is dimension:
                return item
        raise KeyError(dimension)

    def verdict(self, dimension: FeasibilityDimension) -> DimensionVerdict:
        return self.assessment(dimension).verdict

    @property
    def is_feasible(self) -> bool:
        """True only when every one of the nine dimensions is positively assessed."""
        return all(item.is_positive for item in self.assessments)

    def unknown_dimensions(self) -> tuple[FeasibilityDimension, ...]:
        return tuple(
            item.dimension
            for item in self.assessments
            if item.verdict is DimensionVerdict.UNKNOWN
        )

    def blocking_dimensions(self) -> tuple[FeasibilityDimension, ...]:
        return tuple(
            item.dimension
            for item in self.assessments
            if item.verdict is DimensionVerdict.BLOCKED
        )

    def limiting_dimensions(self) -> tuple[FeasibilityDimension, ...]:
        """The dimensions sitting at the worst verdict. Names them, never hides them."""
        worst = max(item.rank for item in self.assessments)
        return tuple(item.dimension for item in self.assessments if item.rank == worst)

    def why_not_feasible(self) -> tuple[tuple[FeasibilityDimension, DimensionVerdict, str], ...]:
        """Every dimension that stops this pathway being feasible, with its reason."""
        return tuple(
            (item.dimension, item.verdict, item.reason)
            for item in self.assessments
            if not item.is_positive
        )

    def unknown_count(self) -> int:
        return len(self.unknown_dimensions())


# ---------------------------------------------------------------------------
# Energy ordering: the "unknown is not zero" enforcement point
# ---------------------------------------------------------------------------

#: Sort bucket for a known energy figure.
_ENERGY_KNOWN = 0
#: Sort bucket for an unestimated energy figure. Strictly worse than any known
#: value, however large, because "not estimated" is not "cheap".
_ENERGY_UNKNOWN = 1


def energy_sort_key(pathway: CandidatePathway) -> tuple[int, Decimal]:
    """Ordering key for energy that never treats an absent estimate as small.

    Returns ``(_ENERGY_KNOWN, value)`` for a declared figure and
    ``(_ENERGY_UNKNOWN, Decimal(0))`` for ``None``. Because the bucket is the
    primary component, an unestimated pathway sorts after every estimated one
    no matter how large the estimate. The trailing ``Decimal(0)`` is padding to
    keep the tuple shape uniform; it is never compared against a known value.
    """
    raw = pathway.estimated_energy_j
    if raw is None:
        return (_ENERGY_UNKNOWN, Decimal(0))
    return (_ENERGY_KNOWN, Decimal(str(raw)))


def known_energy_total(pathways: Sequence[CandidatePathway]) -> Decimal:
    """Exact Decimal total of declared energy. Refuses if any is unestimated.

    There is no variant of this function that skips or zeroes an unestimated
    pathway, because the total would then understate the requirement.
    """
    missing = [p.pathway_id for p in pathways if p.estimated_energy_j is None]
    if missing:
        raise UnknownQuantityError(
            "cannot total energy: no estimate for " + ", ".join(missing)
        )
    if not pathways:
        raise UnknownQuantityError(
            "cannot total energy over an empty pathway set; absence is not zero"
        )
    terms = [Decimal(str(p.estimated_energy_j)) for p in pathways]
    try:
        with exact_arithmetic():
            total = Decimal(0)
            for term in terms:
                total += term
            return total
    except Inexact as exc:
        # Rounding here would understate the requirement, which is the failure
        # this function's own docstring refuses.
        raise InexactSumError(
            "energy total is not exactly representable; refusing to round"
        ) from exc


# ---------------------------------------------------------------------------
# Per-dimension scoring
# ---------------------------------------------------------------------------

_MATURITY_VERDICT = {
    EvidenceState.DEMONSTRATED: DimensionVerdict.SUPPORTED,
    EvidenceState.ENGINEERING_FEASIBLE: DimensionVerdict.CONSTRAINED,
    EvidenceState.FRONTIER: DimensionVerdict.UNKNOWN,
    EvidenceState.SPECULATIVE: DimensionVerdict.UNKNOWN,
}

#: Boundaries the record-only and declared-value dimensions are drawn in.
_RECORD_BOUNDARY = RECORD_BOUNDARY.boundary_id
_DECLARED_BOUNDARY = DECLARED_BOUNDARY.boundary_id


def _maturity(pathway: CandidatePathway) -> DimensionAssessment:
    state = pathway.evidence_state
    verdict = _MATURITY_VERDICT[state]
    if verdict is DimensionVerdict.UNKNOWN:
        reason = (
            f"evidence_state is {state.value}; readiness is not established. "
            "An unestablished readiness is not a low readiness, it is no reading."
        )
        return DimensionAssessment(
            FeasibilityDimension.MATURITY_READINESS, verdict, reason
        )
    return DimensionAssessment(
        FeasibilityDimension.MATURITY_READINESS,
        verdict,
        f"evidence_state is {state.value}",
        boundary_id=_RECORD_BOUNDARY,
    )


def _from_ledger(
    dimension: FeasibilityDimension,
    ledger: ResourceLedger | None,
    kind: QuantityKind,
    absent_reason: str,
) -> DimensionAssessment:
    """Score one dimension off one ledger kind, conservatively."""
    if ledger is None:
        return DimensionAssessment(dimension, DimensionVerdict.UNKNOWN, absent_reason)
    items = ledger.by_kind(kind)
    if not items:
        return DimensionAssessment(
            dimension,
            DimensionVerdict.UNKNOWN,
            f"{kind.value} is not accounted in {ledger.ledger_id}; an unaccounted "
            "kind is not zero",
            evidence_quantity_ids=(),
        )
    unknown = [item for item in items if not item.is_known]
    ids = tuple(item.quantity_id for item in items)
    if unknown:
        reasons = "; ".join(f"{item.quantity_id}: {item.reason}" for item in unknown)
        return DimensionAssessment(
            dimension,
            DimensionVerdict.UNKNOWN,
            f"{len(unknown)} of {len(items)} {kind.value} quantities are UNKNOWN "
            f"({reasons})",
            evidence_quantity_ids=ids,
        )
    total = ledger.total(kind)
    return DimensionAssessment(
        dimension,
        DimensionVerdict.CONSTRAINED,
        f"{kind.value} totals {total} {items[0].unit} within "
        f"{ledger.boundary.boundary_id}, which excludes "
        f"{', '.join(ledger.boundary.excluded)}",
        boundary_id=ledger.boundary.boundary_id,
        evidence_quantity_ids=ids,
    )


def _physical_validity(
    pathway: CandidatePathway, ledger: ResourceLedger | None
) -> DimensionAssessment:
    dimension = FeasibilityDimension.PHYSICAL_VALIDITY
    if ledger is None:
        return DimensionAssessment(
            dimension,
            DimensionVerdict.UNKNOWN,
            "no resource ledger, so no conservation check could be attempted; "
            "no validated physical model is applied at Brahma v0",
        )
    mass = ledger.by_kind(QuantityKind.MASS)
    if not mass or any(not item.is_known for item in mass):
        return DimensionAssessment(
            dimension,
            DimensionVerdict.UNKNOWN,
            "mass is not fully accounted, so no conservation check is possible; "
            "an unchecked balance is not a satisfied balance",
            evidence_quantity_ids=tuple(item.quantity_id for item in mass),
        )
    try:
        total = ledger.mass_balance()
    except UnknownQuantityError as exc:
        return DimensionAssessment(dimension, DimensionVerdict.UNKNOWN, str(exc))
    return DimensionAssessment(
        dimension,
        DimensionVerdict.CONSTRAINED,
        f"mass is exactly accounted at {total} {mass[0].unit} within "
        f"{ledger.boundary.boundary_id}. This is an arithmetic conservation "
        "check only, not a validated physical model, kinetic result or "
        "controllability claim.",
        boundary_id=ledger.boundary.boundary_id,
        evidence_quantity_ids=tuple(item.quantity_id for item in mass),
    )


def _resource_availability(
    pathway: CandidatePathway, ledger: ResourceLedger | None
) -> DimensionAssessment:
    dimension = FeasibilityDimension.RESOURCE_AVAILABILITY
    if not pathway.required_inputs:
        return DimensionAssessment(
            dimension,
            DimensionVerdict.UNKNOWN,
            "pathway declares no required_inputs; an empty input list is an "
            "unwritten bill of materials, not a pathway that needs nothing",
        )
    if ledger is None:
        return DimensionAssessment(
            dimension,
            DimensionVerdict.UNKNOWN,
            f"{len(pathway.required_inputs)} inputs are named "
            f"({', '.join(pathway.required_inputs)}) but no ledger accounts their "
            "quantity or availability",
        )
    amounts = ledger.by_kind(QuantityKind.AMOUNT_OF_SUBSTANCE)
    masses = ledger.by_kind(QuantityKind.MASS)
    accounted = amounts + masses
    if not accounted or any(not item.is_known for item in accounted):
        return DimensionAssessment(
            dimension,
            DimensionVerdict.UNKNOWN,
            f"{len(pathway.required_inputs)} inputs are named but their amounts "
            "are not fully accounted; availability is not established",
            evidence_quantity_ids=tuple(item.quantity_id for item in accounted),
        )
    return DimensionAssessment(
        dimension,
        DimensionVerdict.CONSTRAINED,
        f"{len(pathway.required_inputs)} inputs are named and their amounts are "
        f"accounted within {ledger.boundary.boundary_id}. Quantity accounted is "
        "not procurement, supply or availability; that remains unestablished.",
        boundary_id=ledger.boundary.boundary_id,
        evidence_quantity_ids=tuple(item.quantity_id for item in accounted),
    )


def _energy(
    pathway: CandidatePathway, ledger: ResourceLedger | None
) -> DimensionAssessment:
    dimension = FeasibilityDimension.ENERGY_REQUIREMENTS
    if ledger is not None:
        assessment = _from_ledger(
            dimension,
            ledger,
            QuantityKind.ENERGY,
            "no ledger",
        )
        if assessment.verdict is not DimensionVerdict.UNKNOWN:
            return assessment
        deltas = ledger.by_kind(QuantityKind.ENERGY_DELTA)
        if deltas and all(item.is_known for item in deltas):
            return DimensionAssessment(
                dimension,
                DimensionVerdict.UNKNOWN,
                "only a state-function ENERGY_DELTA is accounted. A reaction "
                "enthalpy is not a required energy input: it excludes device "
                "efficiency, losses and upstream production. Substitution is "
                "refused.",
                evidence_quantity_ids=tuple(item.quantity_id for item in deltas),
            )
        return assessment
    if pathway.estimated_energy_j is None:
        return DimensionAssessment(
            dimension,
            DimensionVerdict.UNKNOWN,
            "estimated_energy_j is None, meaning not estimated. This is not an "
            "estimate of zero and must not rank better than a large estimate.",
        )
    declared = Decimal(str(pathway.estimated_energy_j))
    if declared < 0:
        # `resources.py` already refuses this: SIGNED_KINDS is {ENERGY_DELTA}
        # alone, so a negative ENERGY quantity cannot be constructed there. A
        # required energy *input* below zero is a claim that the pathway
        # produces energy from nothing, and accepting it here while the
        # resource layer rejects it left the two halves of the engine
        # disagreeing about whether the figure was representable.
        #
        # Ranking made that concrete: energy_sort_key orders ascending, so
        # -5.0 J sorted ahead of a real 1e18 J estimate and the free-energy
        # claim ranked best. Same failure as reading None as zero.
        return DimensionAssessment(
            dimension,
            DimensionVerdict.UNKNOWN,
            f"pathway asserts a negative estimated_energy_j={declared} J. A "
            "required energy input cannot be negative; only a state-function "
            "ENERGY_DELTA may be signed. The figure is refused rather than "
            "ranked, since a negative value would sort ahead of every real "
            "estimate.",
        )
    return DimensionAssessment(
        dimension,
        DimensionVerdict.CONSTRAINED,
        f"pathway asserts estimated_energy_j={declared} J. "
        "Asserted by the record, not validated, and carries no boundary of its "
        "own beyond the pathway-declared one.",
        boundary_id=_DECLARED_BOUNDARY,
    )


def _equipment(
    pathway: CandidatePathway, ledger: ResourceLedger | None
) -> DimensionAssessment:
    dimension = FeasibilityDimension.EQUIPMENT_REQUIREMENTS
    if not pathway.equipment:
        return DimensionAssessment(
            dimension,
            DimensionVerdict.UNKNOWN,
            "pathway declares no equipment; an empty equipment list means the "
            "requirement was never enumerated, not that no equipment is needed",
        )
    return DimensionAssessment(
        dimension,
        DimensionVerdict.CONSTRAINED,
        f"{len(pathway.equipment)} equipment items are named "
        f"({', '.join(pathway.equipment)}). Naming them is not access to them; "
        "availability, calibration and operation remain unestablished.",
        boundary_id=_RECORD_BOUNDARY,
    )


def _uncertainty(
    pathway: CandidatePathway, ledger: ResourceLedger | None
) -> DimensionAssessment:
    dimension = FeasibilityDimension.UNCERTAINTY
    unknown_quantities = ledger.unknown_quantities() if ledger is not None else ()
    if not pathway.uncertainties:
        return DimensionAssessment(
            dimension,
            DimensionVerdict.UNKNOWN,
            "pathway records no uncertainties; an empty uncertainty list is an "
            "unperformed analysis, not a low-uncertainty pathway"
            + (
                f" ({len(unknown_quantities)} ledger quantities are also UNKNOWN)"
                if unknown_quantities
                else ""
            ),
            evidence_quantity_ids=tuple(q.quantity_id for q in unknown_quantities),
        )
    if unknown_quantities:
        return DimensionAssessment(
            dimension,
            DimensionVerdict.UNKNOWN,
            f"{len(pathway.uncertainties)} uncertainties are recorded but "
            f"{len(unknown_quantities)} ledger quantities remain UNKNOWN, so the "
            "uncertainty budget is incomplete",
            evidence_quantity_ids=tuple(q.quantity_id for q in unknown_quantities),
        )
    if ledger is None:
        # Uncertainties recorded against no ledger at all. The positive branch
        # below would read this as CONSTRAINED -- absence of an accounting
        # standing in for a complete one -- and would dereference a None
        # boundary doing it.
        return DimensionAssessment(
            dimension,
            DimensionVerdict.UNKNOWN,
            f"{len(pathway.uncertainties)} uncertainties are recorded but no "
            "resource ledger is declared, so there is no boundary against which "
            "the uncertainty budget could be complete",
        )
    return DimensionAssessment(
        dimension,
        DimensionVerdict.CONSTRAINED,
        f"{len(pathway.uncertainties)} uncertainties are recorded and every "
        f"ledger quantity in {ledger.boundary.boundary_id} is known. Enumerated "
        "is not bounded: no interval is asserted.",
        boundary_id=ledger.boundary.boundary_id,
    )


def _cost(pathway: CandidatePathway, ledger: ResourceLedger | None) -> DimensionAssessment:
    dimension = FeasibilityDimension.COST
    if ledger is not None:
        return _from_ledger(dimension, ledger, QuantityKind.COST, "no ledger")
    if pathway.estimated_cost_usd is None:
        return DimensionAssessment(
            dimension,
            DimensionVerdict.UNKNOWN,
            "estimated_cost_usd is None, meaning not estimated; this is not an "
            "estimate of zero cost",
        )
    return DimensionAssessment(
        dimension,
        DimensionVerdict.CONSTRAINED,
        f"pathway asserts estimated_cost_usd="
        f"{Decimal(str(pathway.estimated_cost_usd))}. Asserted, not validated, "
        "and excludes equipment, facilities, labour and disposal.",
        boundary_id=_DECLARED_BOUNDARY,
    )


def _time(pathway: CandidatePathway, ledger: ResourceLedger | None) -> DimensionAssessment:
    return _from_ledger(
        FeasibilityDimension.TIME,
        ledger,
        QuantityKind.TIME,
        "no duration or schedule is carried by the pathway record and no ledger "
        "accounts TIME; absence of a duration is not a short duration",
    )


#: The safety dimension is never scored here. See the module docstring.
_SAFETY_REASON = (
    "the Feasibility Engine does not issue safety verdicts. Safety is "
    "determined solely by the Mahesh Safety Gate (architecture section 2.7), "
    "which no execution path may bypass. Absence of a known hazard here must "
    "never be read as safe."
)


def _safety(pathway: CandidatePathway, ledger: ResourceLedger | None) -> DimensionAssessment:
    return DimensionAssessment(
        FeasibilityDimension.SAFETY, DimensionVerdict.UNKNOWN, _SAFETY_REASON
    )


def _blockers(pathway: CandidatePathway) -> tuple[DimensionAssessment, ...]:
    """Declared blockers override the maturity dimension to BLOCKED."""
    if not pathway.blockers:
        return ()
    return (
        DimensionAssessment(
            FeasibilityDimension.MATURITY_READINESS,
            DimensionVerdict.BLOCKED,
            f"{len(pathway.blockers)} unresolved blockers: "
            + "; ".join(pathway.blockers),
        ),
    )


def score_pathway(
    pathway: CandidatePathway, ledger: ResourceLedger | None = None
) -> FeasibilityReport:
    """Assess one pathway across all nine dimensions, keeping them separate.

    ``ledger`` is the resource/energy accounting for this pathway. When it is
    omitted the engine falls back to ``pathway.resource_ledger`` and then to the
    pathway's own declared figures; dimensions it cannot reach are reported
    UNKNOWN with a reason, never omitted and never defaulted to zero.
    """
    if ledger is None:
        ledger = getattr(pathway, "resource_ledger", None)
    if ledger is not None and not isinstance(ledger, ResourceLedger):
        raise ValueError("ledger must be a ResourceLedger")

    assessments = [
        _physical_validity(pathway, ledger),
        _resource_availability(pathway, ledger),
        _energy(pathway, ledger),
        _equipment(pathway, ledger),
        _maturity(pathway),
        _uncertainty(pathway, ledger),
        _cost(pathway, ledger),
        _time(pathway, ledger),
        _safety(pathway, ledger),
    ]
    override = _blockers(pathway)
    if override:
        overridden = {item.dimension for item in override}
        assessments = [a for a in assessments if a.dimension not in overridden]
        assessments.extend(override)
    return FeasibilityReport(pathway_id=pathway.pathway_id, assessments=tuple(assessments))


def score_pathways(
    pathways: Sequence[CandidatePathway], estimator: ResourceEstimator | None = None
) -> tuple[FeasibilityReport, ...]:
    """Score every pathway. With an estimator, each pathway gets its ledger from it."""
    reports = []
    for pathway in pathways:
        ledger = estimator.estimate(pathway) if estimator is not None else None
        reports.append(score_pathway(pathway, ledger))
    return tuple(reports)


def rank_pathways(pathways: list[CandidatePathway]) -> list[CandidatePathway]:
    """Rank by evidence maturity, then by number of unresolved blockers.

    The two leading keys are unchanged from the original engine. Two further
    keys refine what was previously an alphabetical tiebreak: among pathways
    with the same maturity and the same blocker count, more UNKNOWN dimensions
    ranks worse, and an unestimated energy figure ranks after every estimated
    one however large. Name remains the final tiebreak, so ordering stays
    deterministic.
    """
    return sorted(
        pathways,
        key=lambda p: (
            _ORDER[p.evidence_state],
            len(p.blockers),
            score_pathway(p).unknown_count(),
            energy_sort_key(p),
            p.name.lower(),
        ),
    )
