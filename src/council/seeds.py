"""Council domain teams supply Brahma's seeds from evidence they declare they own.

Brahma generated only from seeds a caller handed it, so "the system proposed a
pathway" was still something the caller did. This connects the thirteen domain
teams to it: a team derives seeds from claims in the Council evidence index,
and `CouncilRouter` decides which teams are asked.

Two rules keep this from being a plausible-looking pipeline.

**Ownership is declared, never inferred.** A team states which `CLM:` ids it
is responsible for, in a `SeedCharter`. Nothing here reads a claim's
`statement` to guess whose domain it belongs to. A claim whose prose contains
"quantum" is not thereby the quantum team's claim -- that is exactly the
promotion-from-unstructured-text failure `src/council/evidence.py` exists to
prevent, and repeating it here would undo it from the other end.

**A claim with no substantive support yields no seed.** A seed carries an
assumption that links a source, so a claim the index cannot resolve to a
source cannot become one. Absence of evidence produces absence of seeds, and
each absence is reported with the team and the claim that produced it.

What this does not do: invent chemistry. Every seed traces to a claim someone
registered and a source the index resolves. Resolving a `SRC:` id proves
somebody registered a record under that name -- nothing about the source's
existence, retrieval, authenticity or correctness.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence

from src.brahma.generation import PathwaySeed
from src.brahma.schemas import ResearchAssumption
from src.council.evidence import EvidenceIndex
from src.council.identifiers import parse_identifier
from src.council.registry import CouncilRegistry
from src.council.router import CouncilRouter
from src.council.routing_contract import check_team_id

__all__ = ["CouncilSeedRegistry", "SeedCharter", "TeamSeedSource"]


@dataclass(frozen=True)
class SeedCharter:
    """What one team declares it owns, and the shape of pathway it proposes.

    `claim_ids` is the whole of the team's ownership claim. It is deliberately
    an explicit list rather than a predicate over claim text: a predicate over
    text is inference, and inference over a statement is the rule this module
    is built to keep.
    """

    team_id: str
    claim_ids: tuple[str, ...]
    shape: str

    def __post_init__(self) -> None:
        declared = {team["id"] for team in CouncilRegistry().teams}
        # Reuses the routing contract's accountability check, so a charter
        # cannot mint a team id any more than a routed task can.
        object.__setattr__(self, "team_id", check_team_id(self.team_id, declared))
        if not isinstance(self.shape, str) or not self.shape.strip():
            raise ValueError("a charter declares the shape of pathway it proposes")
        object.__setattr__(self, "shape", self.shape.strip())
        if isinstance(self.claim_ids, (str, bytes, bytearray)):
            raise ValueError("claim_ids must be a sequence of identifiers")
        parsed = tuple(
            parse_identifier(claim_id, "CLM", "claim_id")
            for claim_id in self.claim_ids
        )
        if len(set(parsed)) != len(parsed):
            raise ValueError(f"{self.team_id} charters a claim more than once")
        object.__setattr__(self, "claim_ids", parsed)


class TeamSeedSource:
    """Derives one team's seeds from the evidence index, or says why it did not."""

    def __init__(self, charter: SeedCharter) -> None:
        if not isinstance(charter, SeedCharter):
            raise ValueError("a seed source is built from a SeedCharter")
        self.charter = charter

    @property
    def team_id(self) -> str:
        return self.charter.team_id

    def seeds_for(
        self, index: EvidenceIndex
    ) -> tuple[tuple[PathwaySeed, ...], tuple[str, ...]]:
        """Return (seeds, reasons). Every claim that yielded nothing is named."""
        team = self.charter.team_id
        if not self.charter.claim_ids:
            return (), (f"{team}: charters no claim, so proposes nothing",)

        seeds: list[PathwaySeed] = []
        reasons: list[str] = []
        for claim_id in self.charter.claim_ids:
            if not index.has_claim(claim_id):
                reasons.append(f"{team}: {claim_id} is not in the index")
                continue
            edges = index.substantive_edges(claim_id)
            if not edges:
                reasons.append(
                    f"{team}: {claim_id} has no substantive support, so it "
                    "cannot back a pathway"
                )
                continue
            source_ids = sorted({edge.source_id for edge in edges})
            claim = index.claim(claim_id)
            seeds.append(
                PathwaySeed(
                    seed_id=claim_id,
                    name=f"{team} pathway from {claim_id}",
                    # The claim's own statement, carried verbatim as
                    # description. It is never parsed, only quoted.
                    description=claim.statement,
                    assumption=ResearchAssumption(
                        statement=claim.statement,
                        rationale=f"claimed by {team} under {claim_id}",
                        source_ids=list(source_ids),
                    ),
                    shape=self.charter.shape,
                )
            )
        return tuple(seeds), tuple(reasons)


class CouncilSeedRegistry:
    """Asks the routed teams for seeds. Unrouted teams are not consulted."""

    def __init__(
        self, router: CouncilRouter, sources: Iterable[TeamSeedSource]
    ) -> None:
        self.router = router
        self._sources: dict[str, TeamSeedSource] = {}
        for source in sources:
            if not isinstance(source, TeamSeedSource):
                raise ValueError("sources must be TeamSeedSource records")
            if source.team_id in self._sources:
                raise ValueError(
                    f"{source.team_id} has more than one seed source; a team "
                    "speaks with one voice or its seeds cannot be attributed"
                )
            self._sources[source.team_id] = source

    @property
    def team_ids(self) -> tuple[str, ...]:
        return tuple(sorted(self._sources))

    def owner_of(self, claim_id: str) -> str | None:
        """The team that declared it owns this claim, or None.

        Looked up in the charters, never read out of the claim's text. A
        claim nobody declared is unowned, and an unowned claim cannot
        charter anything -- which is the same rule `seeds_for` applies when
        it refuses to infer ownership from prose.
        """
        owners = sorted(
            team
            for team, source in self._sources.items()
            if claim_id in source.charter.claim_ids
        )
        if not owners:
            return None
        if len(owners) > 1:
            raise ValueError(
                f"{claim_id} is claimed by {', '.join(owners)}; one claim has "
                "one owner or a finding cannot be attributed"
            )
        return owners[0]

    def seeds_for(
        self, question: str, index: EvidenceIndex
    ) -> tuple[tuple[PathwaySeed, ...], tuple[str, ...]]:
        """Route the question, then collect from the selected teams only."""
        selected = list(self.router.route(question))
        seeds: list[PathwaySeed] = []
        reasons: list[str] = []
        seen: set[str] = set()

        for team_id in selected:
            source = self._sources.get(team_id)
            if source is None:
                continue
            produced, why = source.seeds_for(index)
            reasons.extend(why)
            for seed in produced:
                if seed.seed_id in seen:
                    # Two teams chartering one claim would otherwise produce
                    # colliding seed ids, and the generator refuses duplicates.
                    reasons.append(
                        f"{team_id}: {seed.seed_id} already supplied by another "
                        "routed team; a claim has one owner"
                    )
                    continue
                seen.add(seed.seed_id)
                seeds.append(seed)

        for team_id in sorted(set(self._sources) - set(selected)):
            reasons.append(f"{team_id}: not routed for this question")

        if not seeds and not reasons:
            reasons.append("no team was routed and no reason was produced")
        return tuple(seeds), tuple(reasons)


def level_charters_for(registry: "CouncilSeedRegistry", levels) -> tuple:
    """Charters for declared level->claim pairs, attributed to their owner.

    The mapping is an input, because which claim describes which level is a
    declaration nobody can derive. Ownership is the part that *is* derivable,
    and it is looked up rather than guessed: a claim no declared team owns
    cannot charter a level, for the same reason `TeamSeedSource` refuses to
    read ownership out of a statement.
    """
    from src.brahma.decomposition import LevelCharter

    if isinstance(levels, (str, bytes, bytearray)):
        raise ValueError("levels must be a mapping of level -> claim id")
    charters = []
    for level, claim_id in dict(levels).items():
        owner = registry.owner_of(claim_id)
        if owner is None:
            raise ValueError(
                f"no declared team owns {claim_id!r}, so no team can charter "
                f"{level!r} with it"
            )
        charters.append(LevelCharter(level=level, claim_id=claim_id, team_id=owner))
    return tuple(charters)
