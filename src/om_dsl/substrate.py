"""The vocabulary in which matter is described, and life's origin is not asserted.

This module exists because of a question the project has to be able to hold
without deceiving itself: *mūla tattva kaise banāoge jisse jīvan kā ārambha
hotā hai* -- how do you build the fundamental substrates from which life
begins?

**Nobody has done it.** Abiogenesis -- life from non-life -- has never been
demonstrated, by this project or by anyone. So this module does not attempt
it. What it provides is the language in which the question can be stated
strictly enough that the system cannot later mistake a plausible story for a
result. The grading below is the whole point: a claim about life's origin
that cannot cite a source cannot be written down as more than SPECULATIVE,
and `ORIGIN_OF_LIFE_ACHIEVED` is pinned as unreachable.

## The Pañca Mahābhūta as an ordered substrate

Sāṃkhya derives five gross elements from five subtle essences (*tanmātra*),
in order: **ākāśa → vāyu → agni → jala → pṛthvī**. Two properties of that
scheme are load-bearing here, and neither is decoration.

**Qualities accumulate.** Ākāśa carries one quality, vāyu two, agni three,
jala four, pṛthvī five: each level inherits everything before it and adds
one. So a substrate level cannot be described without the levels beneath it,
and a claim pinned at pṛthvī implicitly rests on four others. The eight-level
decomposition in `src/brahma/decomposition.py` has the same shape.

**The subtle precedes the gross.** A tanmātra is not a smaller element; it is
what the element is derived *from*. Read as a rule: the measurable property
precedes the material assertion. That is the same discipline `VishnuEngine`
enforces by measuring before it judges, and it is why each level here binds to
a `QuantityKind` that already exists in the resource ledger rather than to a
new vocabulary invented for the occasion.

## What is deliberately absent

No mapping from an element name to a physical substance. Ākāśa is not "the
vacuum", pṛthvī is not "soil". Those identifications are interpretive claims,
and writing them into a type would smuggle an unsourced assertion into the
type system. Each level binds to what it *measures*, which is checkable.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, unique
from typing import Any

from src.brahma.resources import QuantityKind
from src.brahma.schemas import EvidenceState

__all__ = [
    "LIFE_PRECONDITIONS",
    "Mahabhuta",
    "OriginClaim",
    "SubstrateLevel",
    "preconditions_summary",
]


@unique
class Mahabhuta(Enum):
    """The five gross elements, in Sāṃkhya's derivation order.

    Plain `Enum`: a level must not compare equal to its name as a string, and
    must not be orderable by accident. Order here is a derivation, not a
    ranking, and `depth` states it explicitly.
    """

    AKASHA = "akasha"
    VAYU = "vayu"
    AGNI = "agni"
    JALA = "jala"
    PRITHVI = "prithvi"

    @property
    def depth(self) -> int:
        """1-based position in the derivation, which is also its quality count."""
        return _ORDER.index(self) + 1

    @property
    def inherits(self) -> tuple["Mahabhuta", ...]:
        """Every level this one is derived through. Qualities accumulate."""
        return tuple(_ORDER[: self.depth - 1])


_ORDER: tuple[Mahabhuta, ...] = (
    Mahabhuta.AKASHA,
    Mahabhuta.VAYU,
    Mahabhuta.AGNI,
    Mahabhuta.JALA,
    Mahabhuta.PRITHVI,
)


@dataclass(frozen=True)
class SubstrateLevel:
    """One element, bound to what it measures rather than to what it "is".

    `tanmatra` is recorded because the subtle essence is what the element is
    derived from, and `measures` is the modern quantity that derivation
    corresponds to. The binding is to a measurement, never to a substance: an
    identification like "ākāśa is the vacuum" is an interpretive claim and does
    not belong in a type.
    """

    element: Mahabhuta
    tanmatra: str
    measures: QuantityKind
    note: str

    def __post_init__(self) -> None:
        if not isinstance(self.element, Mahabhuta):
            raise ValueError("element must be a Mahabhuta member")
        if not isinstance(self.measures, QuantityKind):
            raise ValueError(
                f"{self.element.value} must bind to a QuantityKind the resource "
                "ledger already accounts for; a new vocabulary invented here "
                "would not be measurable by anything"
            )
        for name in ("tanmatra", "note"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string")
            object.__setattr__(self, name, value.strip())


#: The five levels. Each binds to a quantity the ledger can already account
#: for, so a substrate claim is answerable by the same arithmetic as any other.
SUBSTRATE: tuple[SubstrateLevel, ...] = (
    SubstrateLevel(
        Mahabhuta.AKASHA,
        tanmatra="shabda",
        measures=QuantityKind.AMOUNT_OF_SUBSTANCE,
        note="extent in which anything can be counted at all; nothing is "
        "asserted about vacuum or spacetime",
    ),
    SubstrateLevel(
        Mahabhuta.VAYU,
        tanmatra="sparsha",
        measures=QuantityKind.TIME,
        note="motion, and therefore rate; bound to duration because a rate is "
        "the only part of motion this project can account for",
    ),
    SubstrateLevel(
        Mahabhuta.AGNI,
        tanmatra="rupa",
        measures=QuantityKind.ENERGY,
        note="transformation; the level at which a change costs something",
    ),
    SubstrateLevel(
        Mahabhuta.JALA,
        tanmatra="rasa",
        measures=QuantityKind.ENERGY_DELTA,
        note="the one signed quantity: a solvent's role is to move enthalpy "
        "without itself being consumed",
    ),
    SubstrateLevel(
        Mahabhuta.PRITHVI,
        tanmatra="gandha",
        measures=QuantityKind.MASS,
        note="what finally has mass; the only level with a conserved quantity "
        "a balance can close on",
    ),
)


@dataclass(frozen=True)
class OriginClaim:
    """A stated precondition for life's origin, with its evidence grade.

    The grade is mandatory and is not defaulted. A claim about abiogenesis
    that no one can source is SPECULATIVE, and saying so in the type is the
    only thing that stops it being repeated later as though it were settled.
    """

    claim_id: str
    statement: str
    grade: EvidenceState
    basis: str
    source_ids: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        for name in ("claim_id", "statement", "basis"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string")
            object.__setattr__(self, name, value.strip())
        if not isinstance(self.grade, EvidenceState):
            raise ValueError(
                f"{self.claim_id}: grade must be an EvidenceState member; a "
                "string that looks like one is not one"
            )
        if isinstance(self.source_ids, (str, bytes, bytearray)):
            raise ValueError("source_ids must be a sequence of identifiers")
        object.__setattr__(self, "source_ids", tuple(self.source_ids))
        if self.grade is not EvidenceState.SPECULATIVE and not self.source_ids:
            raise ValueError(
                f"{self.claim_id} is graded {self.grade.name} but links no "
                "source. The same rule as CandidatePathway: failing to reach a "
                "grade is fine, claiming it is not."
            )


#: What is actually known, graded. This list is the honest answer to "how do
#: you build the substrates from which life begins": four things are observed,
#: two are contested, and the one that would matter most has never been done.
LIFE_PRECONDITIONS: tuple[OriginClaim, ...] = (
    OriginClaim(
        claim_id="CLM:LIFE:CHNOPS:v1",
        statement="all known life is built from carbon, hydrogen, nitrogen, "
        "oxygen, phosphorus and sulfur",
        grade=EvidenceState.DEMONSTRATED,
        basis="observed in every organism examined; a statement about known "
        "life, not about life in general",
        source_ids=("SRC:LIFE:CHNOPS:COMPOSITION:v1",),
    ),
    OriginClaim(
        claim_id="CLM:LIFE:SOLVENT:v1",
        statement="all known life uses liquid water as its solvent",
        grade=EvidenceState.DEMONSTRATED,
        basis="observed; says nothing about whether another solvent could serve",
        source_ids=("SRC:LIFE:SOLVENT:WATER:v1",),
    ),
    OriginClaim(
        claim_id="CLM:LIFE:DISEQUILIBRIUM:v1",
        statement="a living system must be maintained away from thermodynamic "
        "equilibrium and therefore requires a free-energy gradient",
        grade=EvidenceState.DEMONSTRATED,
        basis="follows from the second law together with the observation that "
        "organisms maintain internal order",
        source_ids=("SRC:THERMO:SECOND_LAW:v1",),
    ),
    OriginClaim(
        claim_id="CLM:LIFE:PREBIOTIC_SYNTHESIS:v1",
        statement="amino acids form abiotically from simple gases under "
        "electrical discharge",
        grade=EvidenceState.DEMONSTRATED,
        basis="Miller-Urey, 1953, reproduced many times. Amino acids are not "
        "life, and this demonstrates a step, not a path",
        source_ids=("SRC:LIFE:MILLER_UREY:1953:v1",),
    ),
    OriginClaim(
        claim_id="CLM:LIFE:RNA_WORLD:v1",
        statement="self-replicating RNA preceded DNA and protein",
        grade=EvidenceState.FRONTIER,
        basis="contested; no self-replicating RNA capable of open-ended "
        "evolution has been produced",
        source_ids=("SRC:LIFE:RNA_WORLD:HYPOTHESIS:v1",),
    ),
    OriginClaim(
        claim_id="CLM:LIFE:COMPARTMENT:v1",
        statement="a membrane-bounded compartment is required before "
        "heredity can be selected on",
        grade=EvidenceState.FRONTIER,
        basis="contested; the ordering of compartment, metabolism and "
        "heredity is exactly what is unresolved",
        source_ids=("SRC:LIFE:COMPARTMENT:HYPOTHESIS:v1",),
    ),
    OriginClaim(
        claim_id="CLM:LIFE:ABIOGENESIS_ACHIEVED:v1",
        statement="life has been produced from non-living matter",
        grade=EvidenceState.SPECULATIVE,
        basis="NOT DEMONSTRATED by anyone. Recorded here precisely so the "
        "system holds the negative result explicitly rather than leaving a "
        "silence a later cycle could fill with a guess",
    ),
)


def preconditions_summary() -> dict[str, Any]:
    """What the system claims to know, by grade. Read before proposing work."""
    by_grade: dict[str, list[str]] = {}
    for claim in LIFE_PRECONDITIONS:
        by_grade.setdefault(claim.grade.name, []).append(claim.claim_id)
    return {
        "total": len(LIFE_PRECONDITIONS),
        "by_grade": {k: sorted(v) for k, v in sorted(by_grade.items())},
        "abiogenesis_demonstrated": False,
    }
