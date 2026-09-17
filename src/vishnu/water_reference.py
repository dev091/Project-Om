"""Bounded analytical checks, NOT publisher authentication or release authority.

Uses exact rational arithmetic as a second implementation of the existing
reference ledger. This is an algorithmic cross-check, not independent research.
"""
from __future__ import annotations
from fractions import Fraction
from typing import Any


def verify_reference(manifest: dict, observed: dict) -> dict[str, Any]:
    checks: dict[str, bool] = {}
    try:
        if type(manifest) is not dict or type(observed) is not dict:
            raise TypeError("REFERENCE_OBJECTS_REQUIRED")
        source = {s["source_id"]: s for s in manifest["sources"]}
        inputs = manifest["inputs"]
        h, o, w = (Fraction(inputs[k]) for k in
                   ("hydrogen_mol", "oxygen_mol", "target_water_mol"))
        hm = Fraction(source["SRC-WAT-002"]["molar_mass_g_per_mol"])
        om = Fraction(source["SRC-WAT-003"]["molar_mass_g_per_mol"])
        wm = Fraction(source["SRC-WAT-001"]["molar_mass_g_per_mol"])
        dh = w * Fraction(source["SRC-WAT-001"]["formation_enthalpy_kJ_per_mol"])
        mass_in, mass_out = h * hm + o * om, w * wm + (h-w)*hm + (o-w/2)*om
        expected = {
            "water_mol": w, "water_mass_g": w * wm,
            "hydrogen_remaining_mol": h-w, "oxygen_remaining_mol": o-w/2,
            "total_input_mass_g": mass_in,
            "total_output_and_remaining_mass_g": mass_out,
            "mass_residual_g": mass_out-mass_in,
            "system_enthalpy_change_kJ": dh, "heat_into_system_kJ": dh,
            "heat_into_surroundings_kJ": -dh,
        }
        outputs = observed["outputs"]
        if type(outputs) is not dict:
            raise TypeError("OUTPUT_OBJECT_REQUIRED")
        checks["closed_output_fields"] = set(outputs) == set(expected) | {
            "minimum_electricity_kJ", "upstream_energy_kJ"}
        for key, value in expected.items():
            # Bound conversion before parsing arbitrary strings; no nonfinite values.
            text = outputs.get(key)
            checks[key] = (type(text) is str and len(text) <= 128
                           and Fraction(text) == value)
        checks["feedstock_and_atom_balance"] = (w == 1 and h >= w and o >= w/2
            and 2*h == 2*w+2*(h-w) and 2*o == w+2*(o-w/2))
        checks["mass_rounding_tolerance"] = abs(mass_out-mass_in) <= Fraction(
            manifest["tolerances"]["mass_rounding_g_per_mol_water"])
        checks["unknown_energy_not_zero"] = (
            outputs.get("minimum_electricity_kJ", "missing") is None
            and outputs.get("upstream_energy_kJ", "missing") is None)
        checks["reference_boundary_and_metadata"] = all(
            observed.get(key) == manifest[key] for key in (
                "model", "reference_state", "composition", "reaction", "inputs",
                "boundary", "sources", "claims", "assumptions", "tolerances", "unknowns"))
        checks["no_physical_device"] = manifest["boundary"]["physical_device_present"] is False
        checks["claim_traceability"] = all(
            type(c["source_ids"]) is list and c["source_ids"]
            and set(c["source_ids"]) <= set(source) for c in manifest["claims"])
        checks["limited_claim_scope"] = observed.get("claim_scope") == "source_transcription_and_analytical_ledger_only"
    except (KeyError, TypeError, ValueError, ZeroDivisionError, OverflowError):
        checks["well_formed_reference_result"] = False
    return {"schema": "om-vishnu-bounded-reference/v1",
            "result": "PASS_NUMERICAL_CONSISTENCY" if checks and all(checks.values()) else "REJECT",
            "checks": checks, "scientific_acceptance": False,
            "publisher_authentication": False, "physical_execution": False,
            "independent_reviewer": False,
            "scope": "EXACT_RATIONAL_CROSSCHECK_OF_DECLARED_REFERENCE_LEDGER"}
