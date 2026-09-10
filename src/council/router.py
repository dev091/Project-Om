from __future__ import annotations

from .registry import CouncilRegistry


class CouncilRouter:
    """Simple transparent domain router for the v0 council runtime.

    This intentionally favors explainability over opaque classification.
    A future version can add embedding/model routing while retaining this
    deterministic fallback for reproducibility.
    """

    KEYWORDS = {
        "quantum_foundations_qft": ["quantum", "qft", "field", "wavefunction", "decoherence", "particle creation"],
        "particle_nuclear_atomic": ["particle", "proton", "neutron", "nucleus", "isotope", "atom", "atomic"],
        "quantum_information": ["quantum computer", "qubit", "quantum algorithm", "hamiltonian simulation"],
        "chemistry_molecular": ["chemistry", "molecule", "reaction", "catalyst", "bond", "compound", "water", "h2o"],
        "materials_condensed_matter": ["material", "semiconductor", "metal", "ceramic", "polymer", "crystal", "solid"],
        "thermo_energy_statistical": ["energy", "entropy", "thermodynamic", "heat", "free energy", "efficiency", "water", "h2o"],
        "biophysics_biosystems": ["biology", "biological", "food", "protein", "cell", "biomolecule"],
        "ai_for_science": ["ai", "machine learning", "model", "inverse design", "agent"],
        "scientific_computing": ["simulation", "numerical", "hpc", "dft", "molecular dynamics", "finite element"],
        "fabrication_robotics_control": ["fabricate", "manufacture", "robot", "control", "printer", "assembly"],
        "metrology_verification": ["measure", "verify", "metrology", "calibration", "spectroscopy", "uncertainty"],
        "safety_ethics_governance": ["safety", "hazard", "legal", "ethics", "misuse", "risk"],
        "epistemology_frontier": ["speculative", "hypothesis", "metaphysics", "falsifiable", "frontier", "unknown"],
    }

    def __init__(self, registry: CouncilRegistry) -> None:
        self.registry = registry

    def route(self, question: str) -> list[str]:
        q = question.lower()
        selected = []
        for team_id, terms in self.KEYWORDS.items():
            if any(term in q for term in terms):
                selected.append(team_id)

        # An unrecognized question needs broad intake before mandatory gate
        # teams are added; otherwise those teams make this fallback unreachable.
        if not selected:
            selected = [team["id"] for team in self.registry.teams]

        # Scientific integrity and verification are mandatory for material claims.
        for required in ("metrology_verification", "safety_ethics_governance"):
            if required not in selected:
                selected.append(required)

        return selected
