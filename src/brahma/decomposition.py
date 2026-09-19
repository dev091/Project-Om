from __future__ import annotations

from .schemas import BrahmaResearchRequest, DecompositionNode, EvidenceState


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


def build_multiscale_graph(request: BrahmaResearchRequest) -> list[DecompositionNode]:
    """Create a conservative multiscale graph shell for a target.

    Phase 1 intentionally does not invent composition. Unknown levels remain
    explicit placeholders until evidence or a validated domain model populates them.
    """
    root = DecompositionNode(
        node_id="NODE:BRAHMA:PRODUCT:ROOT",
        level="product",
        name=request.target_name,
        properties={"intent": request.intent, **request.required_properties},
        # A user-supplied target name is an intent, not demonstrated evidence.
        evidence_state=EvidenceState.SPECULATIVE,
    )
    nodes = [root]
    parent = root.node_id
    for level in LEVELS[1:]:
        node_id = f"NODE:BRAHMA:{level.upper()}:UNKNOWN"
        nodes.append(
            DecompositionNode(
                node_id=node_id,
                level=level,
                name="UNRESOLVED",
                parent_id=parent,
                properties={"status": "RESEARCH_REQUIRED"},
                evidence_state=EvidenceState.SPECULATIVE,
            )
        )
        parent = node_id
    return nodes


def graph_levels(nodes: list[DecompositionNode]) -> list[str]:
    return [node.level for node in nodes]
