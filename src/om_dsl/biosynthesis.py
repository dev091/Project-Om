"""From DNA to tissue to anything: what is built, what is not, and why.

The direction set for this module was: DNA is life's fundamental element, so
research how we build DNA, then tissue, then anything.

The first thing to record is that **DNA is not the hard part and has not been
for decades.** Phosphoramidite oligonucleotide synthesis is routine. In 2010
JCVI chemically synthesised a 1.08 Mbp *Mycoplasma mycoides* genome from
digitised sequence and transplanted it into an *M. capricolum* recipient cell,
which then ran on the synthetic chromosome alone. In 2016 they cut it to
JCVI-syn3.0: 531 kb, 473 genes -- of which **149 have unknown function**. A
minimal cell was built and a third of it is not understood.

The second thing is the crux, and it is what the direction actually runs into:
**the recipient cell's cytoplasm was not synthesised.** Ribosomes, metabolic
proteins and membrane all came from a living cell. The genome is information
and information was solvable. The cell is machinery, and it was not.

The same shape appears one rung up. Skin, cornea and cartilage reached the
clinic because they are thin enough for oxygen and nutrients to diffuse in.
Past a few hundred microns from a capillary, cells go hypoxic and die, so
thick tissue and whole organs are blocked on **vascularisation** -- which is
plumbing, not design.

So the honest finding this module encodes:

    Every rung that is solved is an information problem.
    Every rung that is not is a transport problem.

That is not a metaphor here. `src/om_dsl/substrate.py` binds ākāśa to
AMOUNT_OF_SUBSTANCE (counting, information) and vāyu to TIME (rate,
transport). The solved rungs sit at the first binding and the blocked ones at
the second, which is where this project's effort is worth aiming.

## What this module is not

It records what has been published and how well, with grades. It contains no
protocol, no synthesis route and no procedure, and it is not a step toward
performing one. Mahesh is DIGITAL_ONLY and this project performs no
biological work of any kind. A claim here is a bibliographic fact about the
state of the art, nothing more.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, unique
from typing import Any

from src.brahma.schemas import EvidenceState

__all__ = [
    "BUILD_LADDER",
    "BuildRung",
    "Barrier",
    "RungStatus",
    "first_unsolved_rung",
    "ladder_summary",
]


@unique
class BuildRung(Enum):
    """The ladder the direction names: DNA, then tissue, then anything."""

    MOLECULE = "oligonucleotide"
    GENOME = "whole genome"
    CELL = "cell from non-living parts"
    THIN_TISSUE = "avascular tissue"
    THICK_TISSUE = "vascularised tissue"
    ORGAN = "whole organ"
    ARBITRARY_MATTER = "arbitrary specified matter"

    @property
    def rung(self) -> int:
        return _LADDER_ORDER.index(self) + 1


_LADDER_ORDER: tuple[BuildRung, ...] = (
    BuildRung.MOLECULE,
    BuildRung.GENOME,
    BuildRung.CELL,
    BuildRung.THIN_TISSUE,
    BuildRung.THICK_TISSUE,
    BuildRung.ORGAN,
    BuildRung.ARBITRARY_MATTER,
)


@unique
class Barrier(Enum):
    """What actually blocks a rung. The classification is the finding.

    A rung blocked on INFORMATION needs someone to work out what to specify.
    A rung blocked on TRANSPORT needs someone to move matter or energy into
    a place, which is an engineering problem of a different kind and is where
    every unsolved rung below sits.
    """

    NONE = "none"
    INFORMATION = "information"
    TRANSPORT = "transport"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class RungStatus:
    """One rung, its grade, and the barrier if it has one."""

    rung: BuildRung
    grade: EvidenceState
    barrier: Barrier
    finding: str
    source_ids: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        for name, kind in (
            ("rung", BuildRung),
            ("grade", EvidenceState),
            ("barrier", Barrier),
        ):
            if not isinstance(getattr(self, name), kind):
                raise ValueError(f"{name} must be a {kind.__name__} member")
        if not isinstance(self.finding, str) or not self.finding.strip():
            raise ValueError("every rung states its finding")
        object.__setattr__(self, "finding", self.finding.strip())
        if isinstance(self.source_ids, (str, bytes, bytearray)):
            raise ValueError("source_ids must be a sequence")
        object.__setattr__(self, "source_ids", tuple(self.source_ids))

        if self.grade is EvidenceState.DEMONSTRATED:
            if self.barrier is not Barrier.NONE:
                raise ValueError(
                    f"{self.rung.name} is DEMONSTRATED but names barrier "
                    f"{self.barrier.name}; a solved rung has none"
                )
            if not self.source_ids:
                raise ValueError(
                    f"{self.rung.name} is DEMONSTRATED but links no source. "
                    "Failing to reach a grade is fine; claiming it is not."
                )
        elif self.barrier is Barrier.NONE:
            raise ValueError(
                f"{self.rung.name} is {self.grade.name} and names no barrier; "
                "an unsolved rung is unsolved for a reason and the reason is "
                "the useful part"
            )

    @property
    def is_solved(self) -> bool:
        return self.grade is EvidenceState.DEMONSTRATED


#: The ladder, graded. Read top to bottom: the frontier is the first rung
#: that is not DEMONSTRATED, and every rung below it is blocked on transport.
BUILD_LADDER: tuple[RungStatus, ...] = (
    RungStatus(
        rung=BuildRung.MOLECULE,
        grade=EvidenceState.DEMONSTRATED,
        barrier=Barrier.NONE,
        finding="synthesising DNA to order has been routine since the 1980s "
        "and is a commercial industry. It is not the hard part and has not "
        "been for decades",
        source_ids=("SRC:BIO:OLIGO_SYNTHESIS:v1",),
    ),
    RungStatus(
        rung=BuildRung.GENOME,
        grade=EvidenceState.DEMONSTRATED,
        barrier=Barrier.NONE,
        finding="JCVI 2010: a 1.08 Mbp M. mycoides genome chemically "
        "synthesised from digitised sequence and transplanted into an "
        "M. capricolum recipient, which then ran on the synthetic chromosome "
        "alone. JCVI-syn3.0 2016 reduced it to 531 kb and 473 genes, of which "
        "149 have unknown function",
        source_ids=("SRC:BIO:JCVI_SYN1:2010:v1", "SRC:BIO:JCVI_SYN3:2016:v1"),
    ),
    RungStatus(
        rung=BuildRung.CELL,
        grade=EvidenceState.FRONTIER,
        barrier=Barrier.TRANSPORT,
        finding="NOT DEMONSTRATED. The recipient cell's cytoplasm was never "
        "synthesised: ribosomes, metabolic proteins and membrane all came "
        "from a living cell. The genome is information and information was "
        "solvable; the cell is machinery and it was not. Nothing has yet been "
        "booted from non-living parts alone",
        source_ids=("SRC:BIO:JCVI_SYN1:2010:v1",),
    ),
    RungStatus(
        rung=BuildRung.THIN_TISSUE,
        grade=EvidenceState.DEMONSTRATED,
        barrier=Barrier.NONE,
        finding="skin, cornea and cartilage reached the clinic. They "
        "succeeded because they are thin: oxygen and nutrients diffuse in "
        "without a vascular network",
        source_ids=("SRC:BIO:AVASCULAR_TISSUE_CLINICAL:v1",),
    ),
    RungStatus(
        rung=BuildRung.THICK_TISSUE,
        grade=EvidenceState.ENGINEERING_FEASIBLE,
        barrier=Barrier.TRANSPORT,
        finding="blocked on vascularisation. Past roughly a few hundred "
        "microns from the nearest capillary, cells go hypoxic and die, so "
        "thickness is limited by plumbing rather than by design. The same "
        "barrier as the cell rung, one scale up",
        source_ids=("SRC:BIO:VASCULARISATION_LIMIT:v1",),
    ),
    RungStatus(
        rung=BuildRung.ORGAN,
        grade=EvidenceState.FRONTIER,
        barrier=Barrier.TRANSPORT,
        finding="NOT DEMONSTRATED for a whole functional organ. Perfusion "
        "has to be established fast enough and durably enough to keep the "
        "interior alive, which remains unsolved",
        source_ids=("SRC:BIO:WHOLE_ORGAN_BARRIER:v1",),
    ),
    RungStatus(
        rung=BuildRung.ARBITRARY_MATTER,
        grade=EvidenceState.SPECULATIVE,
        barrier=Barrier.UNKNOWN,
        finding="NOT DEMONSTRATED and not on a path anyone has published. "
        "Recorded so the gap between the organ rung and this one stays "
        "visible rather than being crossed by assumption",
    ),
)


def first_unsolved_rung() -> RungStatus:
    """The frontier: the lowest rung not demonstrated. Where effort belongs."""
    for status in BUILD_LADDER:
        if not status.is_solved:
            return status
    raise ValueError("every rung is solved, which would be a remarkable thing")


def ladder_summary() -> dict[str, Any]:
    """The finding in numbers: what blocks the unsolved rungs."""
    unsolved = [s for s in BUILD_LADDER if not s.is_solved]
    return {
        "rungs": len(BUILD_LADDER),
        "solved": sum(1 for s in BUILD_LADDER if s.is_solved),
        "frontier": first_unsolved_rung().rung.name,
        "unsolved_by_barrier": {
            barrier.name: sorted(
                s.rung.name for s in unsolved if s.barrier is barrier
            )
            for barrier in Barrier
            if any(s.barrier is barrier for s in unsolved)
        },
        "every_solved_rung_is_information": all(
            s.barrier is Barrier.NONE for s in BUILD_LADDER if s.is_solved
        ),
    }
