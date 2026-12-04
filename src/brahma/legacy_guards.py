"""Fail-closed guards for the pre-Cycle-51 public Brahma constructors.

PR #3 authenticates the exact schema blob as an integration input.  These
guards preserve that reviewed blob while closing its known constructor bypasses;
the new receipt-derived contract lives in separate typed modules.
"""

from __future__ import annotations

import math
import re


_ID = re.compile(r"^[A-Z][A-Z0-9_]*:[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?(?::[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?)*$")
_LEVELS = {
    "product", "system", "component", "material", "molecular", "elemental",
    "atomic", "quantum_physical_model",
}


def install(schema_module) -> None:
    """Install once before any Brahma submodule consumes the legacy classes."""

    if getattr(schema_module, "_cycle51_guards_installed", False):
        return
    node_original = schema_module.DecompositionNode.__post_init__
    pathway_original = schema_module.CandidatePathway.__post_init__
    blueprint_original = schema_module.BrahmaResearchBlueprint.__post_init__

    def node_guard(self) -> None:
        node_original(self)
        if not isinstance(self.node_id, str) or not self.node_id.startswith("NODE:") or not _ID.fullmatch(self.node_id):
            raise ValueError("node_id must be a stable NODE:... identifier")
        if self.level not in _LEVELS:
            raise ValueError("level must be one of the eight typed scale levels")
        if self.parent_id is not None and (
            not isinstance(self.parent_id, str)
            or not self.parent_id.startswith("NODE:")
            or not _ID.fullmatch(self.parent_id)
        ):
            raise ValueError("parent_id must be a stable NODE:... identifier")

    def pathway_guard(self) -> None:
        pathway_original(self)
        if not isinstance(self.pathway_id, str) or not self.pathway_id.startswith("PATH:") or not _ID.fullmatch(self.pathway_id):
            raise ValueError("pathway_id must be a stable PATH:... identifier")
        if self.estimated_energy_j is not None:
            if not isinstance(self.estimated_energy_j, (int, float)) or not math.isfinite(self.estimated_energy_j):
                raise ValueError("legacy pathway energy must be finite")
            raise ValueError("estimated_energy_j is untyped; use a validated ResourceLedger")
        if self.evidence_state is not schema_module.EvidenceState.SPECULATIVE:
            raise ValueError("legacy bare pathway constructors cannot promote evidence state")

    def blueprint_guard(self) -> None:
        blueprint_original(self)
        if self.provenance_fingerprint == "0" * 64:
            raise ValueError("all-zero provenance fingerprint is a placeholder")
        if self.evidence_state is not schema_module.EvidenceState.SPECULATIVE:
            raise ValueError("legacy bare blueprint constructors cannot promote evidence state")

    schema_module.DecompositionNode.__post_init__ = node_guard
    schema_module.CandidatePathway.__post_init__ = pathway_guard
    schema_module.BrahmaResearchBlueprint.__post_init__ = blueprint_guard
    schema_module._cycle51_guards_installed = True
