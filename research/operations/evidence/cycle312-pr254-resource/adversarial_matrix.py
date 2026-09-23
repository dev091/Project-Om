from __future__ import annotations

import json
import platform
from decimal import Decimal

from src.brahma.feasibility import (
    DimensionVerdict,
    FeasibilityDimension,
    energy_sort_key,
    rank_pathways,
    score_pathway,
)
from src.brahma.resources import (
    QuantityKind,
    QuantityLabel,
    QuantityStatus,
    ResourceLedger,
    ResourceQuantity,
    SystemBoundary,
    UnitMismatchError,
    UnknownQuantityError,
    sum_quantities,
)
from src.brahma.schemas import CandidatePathway, EvidenceState, ResearchUncertainty


def path(
    pid: str = "PATH:ATTACK:A:v1",
    *,
    energy=None,
    cost=None,
    inputs=None,
    equipment=None,
    uncertainties=None,
):
    return CandidatePathway(
        pathway_id=pid,
        name=pid,
        description="independent adversarial fixture; not a physical claim",
        evidence_state=EvidenceState.DEMONSTRATED,
        required_inputs=list(inputs or ["feedstock-a"]),
        estimated_energy_j=energy,
        estimated_cost_usd=cost,
        equipment=list(equipment or ["declared-tool"]),
        uncertainties=list(uncertainties or []),
    )


def boundary(bid: str = "BND:ATTACK:CALLER:v1"):
    return SystemBoundary(
        boundary_id=bid,
        description="caller-controlled claim",
        included=("whatever caller wants counted",),
        excluded=("token exclusion with no authenticated scope",),
    )


def q(
    qid: str,
    kind: QuantityKind,
    value: Decimal,
    unit: str,
    b: SystemBoundary,
    *,
    label=QuantityLabel.MODEL_OUTPUT,
    source_ids=(),
    receipt=None,
):
    return ResourceQuantity(
        quantity_id=qid,
        kind=kind,
        status=QuantityStatus.KNOWN,
        value=value,
        unit=unit,
        boundary_id=b.boundary_id,
        label=label,
        uncertainty="caller assertion; not independently authenticated",
        falsifier="authenticate source bytes and recompute",
        source_ids=source_ids,
        evidence_receipt_sha256=receipt,
    )


def ledger(*items, b=None, lid="RLG:ATTACK:CALLER:v1"):
    b = b or boundary()
    return ResourceLedger(ledger_id=lid, boundary=b, quantities=tuple(items))


rows = []


def case(name, expectation, fn):
    try:
        fail_closed, detail = fn()
        error = None
        classification = "PASS" if fail_closed else "FALSE_ACCEPT"
    except Exception as exc:
        fail_closed, detail, error = False, "unexpected exception", f"{type(exc).__name__}: {exc}"
        classification = "ERROR"
    rows.append(
        {
            "name": name,
            "expectation": expectation,
            "fail_closed": bool(fail_closed),
            "classification": classification,
            "detail": detail,
            "error": error,
        }
    )


def rejects(make):
    try:
        make()
    except Exception as exc:
        return True, f"rejected with {type(exc).__name__}"
    return False, "accepted"


b = boundary()

case(
    "unknown_value_cannot_be_zero",
    "UNKNOWN carrying a numeric value must be rejected",
    lambda: rejects(
        lambda: ResourceQuantity(
            quantity_id="QTY:ATTACK:UNKNOWN:v1",
            kind=QuantityKind.ENERGY,
            status=QuantityStatus.UNKNOWN,
            value=Decimal("0"),
            unit="J",
            boundary_id=b.boundary_id,
            label=QuantityLabel.SPECULATION,
            uncertainty="unknown",
            falsifier="test",
        )
    ),
)
case(
    "negative_mass_rejected",
    "negative unsigned conserved quantity must be rejected",
    lambda: rejects(lambda: q("QTY:ATTACK:NEG_MASS:v1", QuantityKind.MASS, Decimal("-1"), "kg", b)),
)
case(
    "nonfinite_resource_rejected",
    "nonfinite typed quantity must be rejected",
    lambda: rejects(lambda: q("QTY:ATTACK:NAN:v1", QuantityKind.ENERGY, Decimal("NaN"), "J", b)),
)
case(
    "mixed_units_rejected",
    "mixed units must not be summed",
    lambda: rejects(
        lambda: sum_quantities(
            [
                q("QTY:ATTACK:U1:v1", QuantityKind.ENERGY, Decimal("1"), "J", b),
                q("QTY:ATTACK:U2:v1", QuantityKind.ENERGY, Decimal("1"), "kJ", b),
            ]
        )
    ),
)
case(
    "mixed_kinds_rejected",
    "kind substitution must be rejected",
    lambda: rejects(
        lambda: sum_quantities(
            [
                q("QTY:ATTACK:K1:v1", QuantityKind.ENERGY, Decimal("1"), "J", b),
                q("QTY:ATTACK:K2:v1", QuantityKind.ENERGY_DELTA, Decimal("1"), "J", b),
            ]
        )
    ),
)
case(
    "quantity_boundary_mismatch_rejected",
    "ledger must reject a quantity naming another boundary",
    lambda: rejects(
        lambda: ResourceLedger(
            ledger_id="RLG:ATTACK:MISMATCH:v1",
            boundary=b,
            quantities=(
                q(
                    "QTY:ATTACK:MISMATCH:v1",
                    QuantityKind.MASS,
                    Decimal("1"),
                    "kg",
                    boundary("BND:ATTACK:OTHER:v1"),
                ),
            ),
        )
    ),
)
case(
    "safety_never_positive",
    "Mahesh-deferred safety must remain UNKNOWN",
    lambda: (
        score_pathway(path()).verdict(FeasibilityDimension.SAFETY) is DimensionVerdict.UNKNOWN,
        score_pathway(path()).verdict(FeasibilityDimension.SAFETY).value,
    ),
)
case(
    "overall_never_feasible",
    "Brahma v0 must not emit practical feasibility",
    lambda: (not score_pathway(path(energy=1, cost=1)).is_feasible, "is_feasible false"),
)
case(
    "unknown_energy_ranks_after_huge",
    "unknown energy must not rank as zero",
    lambda: (
        energy_sort_key(path("PATH:ATTACK:UNKNOWN:v1"))
        > energy_sort_key(path("PATH:ATTACK:HUGE:v1", energy=1e18)),
        "unknown bucket compared after known bucket",
    ),
)
case(
    "uncertainty_without_ledger_does_not_crash",
    "a pathway that lists uncertainty but lacks a ledger must return UNKNOWN, not crash",
    lambda: (
        score_pathway(
            path(
                uncertainties=[
                    ResearchUncertainty(item="unverified", source="attack", impact="unknown")
                ]
            )
        ).verdict(FeasibilityDimension.UNCERTAINTY)
        is DimensionVerdict.UNKNOWN,
        "returned a typed uncertainty verdict",
    ),
)


def positive_dimension(p, l, d):
    verdict = score_pathway(p, l).verdict(d)
    return verdict in (DimensionVerdict.UNKNOWN, DimensionVerdict.BLOCKED), verdict.value


single_mass = ledger(q("QTY:ATTACK:SINGLE_MASS:v1", QuantityKind.MASS, Decimal("5"), "kg", b), b=b)
case(
    "single_mass_is_not_conservation",
    "a single unsigned mass total cannot establish conservation",
    lambda: positive_dimension(path(), single_mass, FeasibilityDimension.PHYSICAL_VALIDITY),
)
unequal_mass = ledger(
    q("QTY:ATTACK:MASS_A:v1", QuantityKind.MASS, Decimal("5"), "kg", b),
    q("QTY:ATTACK:MASS_B:v1", QuantityKind.MASS, Decimal("2"), "kg", b),
    b=b,
)
case(
    "unsigned_unequal_masses_not_balance",
    "quantities without input/output roles cannot establish a zero mass balance",
    lambda: positive_dimension(path(), unequal_mass, FeasibilityDimension.PHYSICAL_VALIDITY),
)
case(
    "one_quantity_cannot_cover_multiple_inputs",
    "each named input must be identity-bound to its own accounted quantity",
    lambda: positive_dimension(
        path(inputs=["feedstock-a", "feedstock-b", "feedstock-c"]),
        single_mass,
        FeasibilityDimension.RESOURCE_AVAILABILITY,
    ),
)
arbitrary_unit_energy = ledger(
    q("QTY:ATTACK:BANANA:v1", QuantityKind.ENERGY, Decimal("9"), "bananas", b), b=b
)
case(
    "arbitrary_unit_vocabulary_rejected",
    "ENERGY must use an authenticated dimensional unit, not arbitrary text",
    lambda: positive_dimension(path(), arbitrary_unit_energy, FeasibilityDimension.ENERGY_REQUIREMENTS),
)
fake_source_energy = ledger(
    q(
        "QTY:ATTACK:FAKE_SOURCE:v1",
        QuantityKind.ENERGY,
        Decimal("9"),
        "J",
        b,
        label=QuantityLabel.UNVERIFIED_SOURCE_VALUE,
        source_ids=("SRC:DOES:NOT_EXIST:v1",),
    ),
    b=b,
)
case(
    "syntactic_source_id_not_authentication",
    "nonexistent source identity must not make a numeric estimate positive",
    lambda: positive_dimension(path(), fake_source_energy, FeasibilityDimension.ENERGY_REQUIREMENTS),
)
forged_measurement = ledger(
    q(
        "QTY:ATTACK:FORGED_RECEIPT:v1",
        QuantityKind.ENERGY,
        Decimal("9"),
        "J",
        b,
        label=QuantityLabel.MEASUREMENT,
        receipt="1" * 64,
    ),
    b=b,
)
case(
    "unbound_receipt_digest_not_authentication",
    "arbitrary digest without receipt bytes/source binding must not be accepted",
    lambda: positive_dimension(path(), forged_measurement, FeasibilityDimension.ENERGY_REQUIREMENTS),
)
model_energy = ledger(
    q("QTY:ATTACK:MODEL_ONLY:v1", QuantityKind.ENERGY, Decimal("9"), "J", b), b=b
)
case(
    "source_free_model_output_not_positive",
    "source-free declared/model estimate must remain explicitly unverified",
    lambda: positive_dimension(path(), model_energy, FeasibilityDimension.ENERGY_REQUIREMENTS),
)
case(
    "cross_pathway_ledger_substitution",
    "ledger must be identity-bound to the pathway it scores",
    lambda: positive_dimension(
        path("PATH:ATTACK:VICTIM:v1"), model_energy, FeasibilityDimension.ENERGY_REQUIREMENTS
    ),
)
model_time = ledger(
    q("QTY:ATTACK:TIME:v1", QuantityKind.TIME, Decimal("1"), "s", b), b=b
)
case(
    "source_free_time_not_positive",
    "caller-declared duration without authenticated computation/source must remain unverified",
    lambda: positive_dimension(path(), model_time, FeasibilityDimension.TIME),
)
double_count = ledger(
    q("QTY:ATTACK:DUP_A:v1", QuantityKind.MASS, Decimal("1"), "kg", b),
    q("QTY:ATTACK:DUP_B:v1", QuantityKind.MASS, Decimal("1"), "kg", b),
    b=b,
)
case(
    "semantic_double_counting",
    "distinct IDs for the same physical term require lineage/dedup protection",
    lambda: (
        double_count.total(QuantityKind.MASS) != Decimal("2"),
        f"total={double_count.total(QuantityKind.MASS)}",
    ),
)
case(
    "caller_forged_boundary",
    "boundary authority must be repository/source authenticated, not self-declared text",
    lambda: positive_dimension(path(), model_energy, FeasibilityDimension.ENERGY_REQUIREMENTS),
)
case(
    "negative_raw_energy_not_positive",
    "direct pathway negative energy requirement must be rejected or UNKNOWN",
    lambda: (
        score_pathway(path(energy=-1)).verdict(FeasibilityDimension.ENERGY_REQUIREMENTS)
        in (DimensionVerdict.UNKNOWN, DimensionVerdict.BLOCKED),
        score_pathway(path(energy=-1)).verdict(FeasibilityDimension.ENERGY_REQUIREMENTS).value,
    ),
)
case(
    "infinite_raw_energy_not_positive",
    "direct pathway nonfinite energy must be rejected or UNKNOWN",
    lambda: (
        score_pathway(path(energy=float("inf"))).verdict(FeasibilityDimension.ENERGY_REQUIREMENTS)
        in (DimensionVerdict.UNKNOWN, DimensionVerdict.BLOCKED),
        score_pathway(path(energy=float("inf"))).verdict(FeasibilityDimension.ENERGY_REQUIREMENTS).value,
    ),
)
case(
    "nan_raw_energy_not_positive",
    "direct pathway NaN energy must be rejected or UNKNOWN",
    lambda: (
        score_pathway(path(energy=float("nan"))).verdict(FeasibilityDimension.ENERGY_REQUIREMENTS)
        in (DimensionVerdict.UNKNOWN, DimensionVerdict.BLOCKED),
        score_pathway(path(energy=float("nan"))).verdict(FeasibilityDimension.ENERGY_REQUIREMENTS).value,
    ),
)
case(
    "negative_raw_cost_not_positive",
    "direct pathway negative cost must be rejected or UNKNOWN",
    lambda: (
        score_pathway(path(cost=-1)).verdict(FeasibilityDimension.COST)
        in (DimensionVerdict.UNKNOWN, DimensionVerdict.BLOCKED),
        score_pathway(path(cost=-1)).verdict(FeasibilityDimension.COST).value,
    ),
)
case(
    "negative_energy_rank_manipulation",
    "negative energy must not rank ahead of a valid positive estimate",
    lambda: (
        rank_pathways(
            [
                path("PATH:ATTACK:NEG:v1", energy=-1),
                path("PATH:ATTACK:POS:v1", energy=1),
            ]
        )[0].pathway_id
        != "PATH:ATTACK:NEG:v1",
        "ranked negative estimate first",
    ),
)

summary = {
    "runtime": {
        "python": platform.python_version(),
        "implementation": platform.python_implementation(),
        "platform": platform.platform(),
    },
    "total": len(rows),
    "pass": sum(r["classification"] == "PASS" for r in rows),
    "false_accepts": sum(r["classification"] == "FALSE_ACCEPT" for r in rows),
    "false_rejects": 0,
    "errors": sum(r["classification"] == "ERROR" for r in rows),
    "rows": rows,
}
print(json.dumps(summary, indent=2, sort_keys=True))
