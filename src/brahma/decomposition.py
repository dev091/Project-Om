"""The eight-level multiscale graph, resolved from evidence where there is any.

Seven of the eight levels were the literal string "UNRESOLVED" with
`status: RESEARCH_REQUIRED`. That was correct and inert: the graph could never
say anything about a target however much evidence the Council held, and the
council audit recorded it as `PASS_STRUCTURE_ONLY_0/8_EVIDENCE`.

A level is resolved when a team declares which `CLM:` id describes it and the
index supports that claim substantively. **Declared, never inferred** — a
claim whose statement mentions "molecular" does not thereby describe the
molecular level, for the same reason `src/council/seeds.py` refuses to read
ownership out of prose. Doing it here would undo that rule from the other end.

Resolving a level is linkage, not proof. A resolved node stays SPECULATIVE:
it now cites a claim and a source, which is a different and lesser thing than
having been demonstrated.

With no index attached the graph is byte-for-byte what it was, so the
provenance fingerprint of an unevidenced blueprint does not move.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence

from .schemas import BrahmaResearchRequest, DecompositionNode, EvidenceState

__all__ = [
    "LEVELS",
    "LevelCharter",
    "build_multiscale_graph",
    "graph_levels",
    "resolved_levels",
]


LEVELS = (
    "product",
    "system",
    "component",
    "material",
    "molecular",
    "elemental",
    "atomic",
    "quantum_physical_model",
)

#: The root is the request's own intent, so nothing may claim to have found it.
ROOT_LEVEL = LEVELS[0]


@dataclass(frozen=True)
class LevelCharter:
    """A team's declaration that one claim describes one level."""

    level: str
    claim_id: str
    team_id: str

    def __post_init__(self) -> None:
        from src.council.identifiers import parse_identifier

        if self.level == ROOT_LEVEL:
            raise ValueError(
                f"{ROOT_LEVEL!r} is the request's own intent and is not a "
                "finding, so no claim may resolve it"
            )
        if self.level not in LEVELS:
            raise ValueError(
                f"{self.level!r} is not a decomposition level; the levels are "
                f"{list(LEVELS)}"
            )
        if not isinstance(self.team_id, str) or not self.team_id.strip():
            raise ValueError("a charter names the team that claims the level")
        object.__setattr__(self, "team_id", self.team_id.strip())
        object.__setattr__(
            self, "claim_id", parse_identifier(self.claim_id, "CLM", "claim_id")
        )


def build_multiscale_graph(
    request: BrahmaResearchRequest,
    index=None,
    charters: Sequence[LevelCharter] = (),
) -> list[DecompositionNode]:
    """Build the graph, resolving any level a charter and the index support.

    Phase 1 still does not invent composition. A level with no charter, or a
    chartered claim the index cannot support, stays UNRESOLVED and records
    which of the two it was.
    """
    if isinstance(charters, (str, bytes, bytearray)):
        raise ValueError("charters must be a sequence of LevelCharter records")
    charters = tuple(charters)
    if charters and index is None:
        raise ValueError(
            "charters were supplied with no index to resolve them against; "
            "they would silently resolve nothing, which is worse than being "
            "told they cannot be used"
        )
    by_level: dict[str, LevelCharter] = {}
    for charter in charters:
        if not isinstance(charter, LevelCharter):
            raise ValueError("every charter must be a LevelCharter record")
        if charter.level in by_level:
            raise ValueError(
                f"{charter.level!r} is chartered more than once; a level has "
                "one description or the graph cannot say whose it is"
            )
        by_level[charter.level] = charter

    root = DecompositionNode(
        node_id="product:root",
        level=ROOT_LEVEL,
        name=request.target_name,
        properties={"intent": request.intent, **request.required_properties},
        # A user-supplied target name is an intent, not demonstrated evidence.
        evidence_state=EvidenceState.SPECULATIVE,
    )
    nodes = [root]
    parent = root.node_id
    for level in LEVELS[1:]:
        node_id = f"{level}:unknown"
        name = "UNRESOLVED"
        properties = {"status": "RESEARCH_REQUIRED"}

        charter = by_level.get(level)
        if charter is not None:
            if not index.has_claim(charter.claim_id):
                properties = {
                    "status": f"{charter.claim_id} is not in the index",
                    "team_id": charter.team_id,
                }
            else:
                edges = index.substantive_edges(charter.claim_id)
                if not edges:
                    properties = {
                        "status": f"{charter.claim_id} has no substantive support",
                        "team_id": charter.team_id,
                    }
                else:
                    claim = index.claim(charter.claim_id)
                    # The statement is carried verbatim and never parsed.
                    name = claim.statement
                    properties = {
                        "status": "RESOLVED",
                        "claim_id": charter.claim_id,
                        "team_id": charter.team_id,
                        "source_ids": ",".join(
                            sorted({edge.source_id for edge in edges})
                        ),
                    }

        nodes.append(
            DecompositionNode(
                node_id=node_id,
                level=level,
                name=name,
                parent_id=parent,
                properties=properties,
                # Resolved is linkage, not proof. A node that cites a claim
                # and a source has not been demonstrated, and promoting it
                # here would be the over-claim CandidatePathway refuses.
                evidence_state=EvidenceState.SPECULATIVE,
            )
        )
        parent = node_id
    return nodes


def graph_levels(nodes: list[DecompositionNode]) -> list[str]:
    return [node.level for node in nodes]


def resolved_levels(nodes: Iterable[DecompositionNode]) -> tuple[str, ...]:
    """Levels backed by a supported claim. The audit's `n/8` honestly."""
    return tuple(
        node.level
        for node in nodes
        if node.properties.get("status") == "RESOLVED"
    )
