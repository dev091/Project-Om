from __future__ import annotations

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
    for pathway in pathways:
        pathway.__post_init__()
    return max((p.evidence_state for p in pathways), key=lambda state: _ORDER[state])


def rank_pathways(pathways: list[CandidatePathway]) -> list[CandidatePathway]:
    """Rank by evidence maturity, then by number of unresolved blockers."""
    for pathway in pathways:
        pathway.__post_init__()
    return sorted(pathways, key=lambda p: (_ORDER[p.evidence_state], len(p.blockers), p.name.lower()))
