"""Strict, deterministic water thermochemistry transcription benchmark.

Run from the repository root: python -m src.simulation.water_reference
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from copy import deepcopy
from decimal import Decimal, InvalidOperation, localcontext
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
from typing import Any


DEFAULT_MANIFEST = Path(__file__).resolve().parents[2] / "benchmarks" / "water_reference.json"
ROOT_KEYS = {
    "schema_version", "contract_version", "benchmark_id", "model",
    "reference_state", "composition", "reaction", "inputs", "boundary",
    "sources", "claims", "assumptions", "tolerances", "unknowns",
}
MODEL = {
    "id": "standard-state-water-analytical-ledger",
    "version": "1.1.0",
    "kind": "analytical_reference_ledger",
    "decimal_precision": 50,
}
REFERENCE_STATE = {"temperature_K": "298.15", "pressure_bar": "1"}
COMPOSITION = {
    "isotope_status": "UNRESOLVED",
    "mass_basis": "conventional_formula_molar_masses",
    "charge_state": "neutral_species",
}
REACTION = {
    "equation": "H2(g) + 0.5 O2(g) -> H2O(l)",
    "extent_mol": "1",
    "species": [
        {
            "species_id": "hydrogen", "role": "reactant", "formula": "H2", "phase": "gas",
            "coefficient": {"numerator": "-1", "denominator": "1"},
        },
        {
            "species_id": "oxygen", "role": "reactant", "formula": "O2", "phase": "gas",
            "coefficient": {"numerator": "-1", "denominator": "2"},
        },
        {
            "species_id": "water", "role": "product", "formula": "H2O", "phase": "liquid",
            "coefficient": {"numerator": "1", "denominator": "1"},
        },
    ],
}
BOUNDARY = {
    "physical_device_present": False,
    "minimum_electricity_kJ": None,
    "upstream_energy_kJ": None,
}
SOURCE_UNCERTAINTY = {
    "reported_plus_minus_kJ_per_mol": "0.040",
    "coverage": "not_established_from_inspected_record",
    "reference": "Cox, Wagman, et al., 1984; CODATA Review",
}
SOURCES = [
    {
        "source_id": "SRC-WAT-001", "source_type": "evaluated_reference_data",
        "title": "Water condensed-phase thermochemistry", "publisher": "NIST Chemistry WebBook, SRD 69",
        "url": "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2", "accessed_date": "2026-09-10",
        "formula": "H2O", "molar_mass_g_per_mol": "18.0153",
        "formation_enthalpy_kJ_per_mol": "-285.830", "uncertainty": SOURCE_UNCERTAINTY,
    },
    {
        "source_id": "SRC-WAT-002", "source_type": "evaluated_reference_data",
        "title": "Hydrogen formula and molecular weight", "publisher": "NIST Chemistry WebBook, SRD 69",
        "url": "https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740", "accessed_date": "2026-09-10",
        "formula": "H2", "molar_mass_g_per_mol": "2.01588",
    },
    {
        "source_id": "SRC-WAT-003", "source_type": "evaluated_reference_data",
        "title": "Oxygen formula and molecular weight", "publisher": "NIST Chemistry WebBook, SRD 69",
        "url": "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447", "accessed_date": "2026-09-10",
        "formula": "O2", "molar_mass_g_per_mol": "31.9988",
    },
    {
        "source_id": "SRC-WAT-007", "source_type": "primary_experimental_report",
        "title": "The Heat of Formation of Water",
        "publisher": "National Bureau of Standards Journal of Research",
        "url": "https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf", "accessed_date": "2026-09-10",
        "reported_heat_liberated_kJ_per_mol": "285.890", "reported_temperature_C": "25",
        "reported_pressure_atm": "1", "experiment_count": 18,
        "relationship_to_evaluated_value": "supports_reaction_sign_phase_and_scale_not_exact_modern_value",
    },
]
CLAIMS = [
    {
        "claim_id": "CLM-WAT-001",
        "statement": "The evaluated standard formation enthalpy of H2O(l) is -285.830 kJ mol-1 at 298.15 K and 1 bar.",
        "claim_type": "evaluated_reference_value", "source_ids": ["SRC-WAT-001"],
    },
    {
        "claim_id": "CLM-WAT-002",
        "statement": "Primary constant-pressure calorimetry independently supports the reaction sign, liquid-water phase, and approximately 285.9 kJ mol-1 heat-liberation scale.",
        "claim_type": "primary_experimental_support", "source_ids": ["SRC-WAT-007"],
    },
    {
        "claim_id": "CLM-WAT-003",
        "statement": "The conventional formula molar masses used by the arithmetic are H2 2.01588, O2 31.9988, and H2O 18.0153 g mol-1.",
        "claim_type": "evaluated_reference_values",
        "source_ids": ["SRC-WAT-001", "SRC-WAT-002", "SRC-WAT-003"],
    },
]
ASSUMPTIONS = {
    "feedstock": "existing_H2_and_O2",
    "gas_reference": "ideal_gas_standard_state",
    "elemental_formation_enthalpy": "zero_by_reference_state_convention",
    "boundary_work": "constant_pressure_only_pressure_volume_work",
    "endpoint_temperature": "both_endpoints_at_reference_temperature",
    "macroscopic_kinetic_potential_changes": "neglected",
    "conversion": "stipulated_endpoint_not_predicted_yield_or_rate",
    "mass_model": "chemical_precision_with_rounded_conventional_molar_masses",
    "heat_sign": "positive_into_reacting_system",
    "upstream_energy_and_equipment": "not_estimated",
    "physical_experiment": "none",
    "quantum_or_dynamic_solver": "none",
}
TOLERANCES = {
    "mass_rounding_g_per_mol_water": "0.0001",
    "enthalpy_arithmetic_kJ_per_mol_water": "0.000001",
}
UNKNOWNS = [
    "isotopic_composition_and_sample_provenance",
    "uncertainty_coverage_and_covariance",
    "immutable_retrieved_source_bytes",
    "kinetics_conversion_yield_and_purity",
    "device_efficiency_and_heat_recovery",
    "minimum_electricity_and_upstream_energy",
]


class BenchmarkValidationError(ValueError):
    """The request does not satisfy the supported reference benchmark contract."""


def _decimal(value: Any, field: str) -> Decimal:
    if not isinstance(value, str):
        raise BenchmarkValidationError(f"{field} must be an explicit decimal string")
    try:
        number = Decimal(value)
    except InvalidOperation as exc:
        raise BenchmarkValidationError(f"{field} is not a decimal") from exc
    if not number.is_finite():
        raise BenchmarkValidationError(f"{field} must be finite")
    return number


def _mapping(container: dict[str, Any], field: str) -> dict[str, Any]:
    value = container.get(field)
    if not isinstance(value, dict):
        raise BenchmarkValidationError(f"Missing or invalid {field} metadata")
    return value


def _exact_keys(value: dict[str, Any], expected: set[str], field: str) -> None:
    actual = set(value)
    if actual != expected:
        missing = sorted(expected - actual)
        extra = sorted(actual - expected)
        raise BenchmarkValidationError(f"{field} keys differ; missing={missing}, extra={extra}")


def _exact(actual: Any, expected: Any, field: str) -> None:
    """Recursively enforce both exact values and a closed object/array shape."""
    if type(actual) is not type(expected):
        raise BenchmarkValidationError(f"{field} has unsupported type or value")
    if isinstance(expected, dict):
        _exact_keys(actual, set(expected), field)
        for key, expected_value in expected.items():
            _exact(actual[key], expected_value, f"{field}.{key}")
    elif isinstance(expected, list):
        if len(actual) != len(expected):
            raise BenchmarkValidationError(f"{field} has unsupported length")
        for index, (actual_value, expected_value) in enumerate(zip(actual, expected)):
            _exact(actual_value, expected_value, f"{field}[{index}]")
    elif actual != expected:
        raise BenchmarkValidationError(f"Unsupported or missing {field}")


def _parse_formula(formula: str) -> dict[str, int]:
    tokens = re.findall(r"([A-Z][a-z]?)(\d*)", formula)
    if not tokens or "".join(element + count for element, count in tokens) != formula:
        raise BenchmarkValidationError(f"Unsupported formula: {formula}")
    return {element: int(count or "1") for element, count in tokens}


def _reject_nonstandard_json(value: str) -> None:
    raise BenchmarkValidationError(f"Nonfinite JSON constant is forbidden: {value}")


def load_manifest(path: str | Path = DEFAULT_MANIFEST) -> dict[str, Any]:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"), parse_constant=_reject_nonstandard_json)
    except (OSError, json.JSONDecodeError) as exc:
        raise BenchmarkValidationError(f"Cannot load benchmark manifest: {exc}") from exc


def evaluate(manifest: dict[str, Any]) -> dict[str, Any]:
    """Validate and evaluate a closed, one-mole reference-data contract."""
    if not isinstance(manifest, dict):
        raise BenchmarkValidationError("Manifest must be an object")
    _exact_keys(manifest, ROOT_KEYS, "manifest")
    _exact(manifest["schema_version"], "1.1", "schema_version")
    _exact(manifest["contract_version"], "1.1.0", "contract_version")
    _exact(manifest["benchmark_id"], "water-reference-1mol-v1", "benchmark_id")
    for field, expected in (
        ("model", MODEL), ("reference_state", REFERENCE_STATE), ("composition", COMPOSITION),
        ("reaction", REACTION), ("boundary", BOUNDARY), ("sources", SOURCES), ("claims", CLAIMS),
        ("assumptions", ASSUMPTIONS), ("tolerances", TOLERANCES), ("unknowns", UNKNOWNS),
    ):
        _exact(manifest[field], expected, field)

    inputs = _mapping(manifest, "inputs")
    _exact_keys(inputs, {"hydrogen_mol", "oxygen_mol", "target_water_mol"}, "inputs")
    amounts = {key: _decimal(inputs[key], f"inputs.{key}") for key in inputs}
    for key, value in amounts.items():
        if value < 0:
            raise BenchmarkValidationError(f"{key} cannot be negative")
        if value > Decimal("1000000") or len(value.as_tuple().digits) > 24 or value.as_tuple().exponent < -12:
            raise BenchmarkValidationError(f"{key} is outside the reference numerical domain")
    extent = amounts["target_water_mol"]
    if extent != Decimal("1"):
        raise BenchmarkValidationError("Unsupported target_water_mol (this benchmark is exactly one mole)")
    h2, o2 = amounts["hydrogen_mol"], amounts["oxygen_mol"]
    if h2 < extent or o2 < extent / 2:
        raise BenchmarkValidationError("Insufficient existing hydrogen or oxygen feedstock")

    atom_residuals: defaultdict[str, Fraction] = defaultdict(Fraction)
    for species in manifest["reaction"]["species"]:
        coefficient = Fraction(
            int(species["coefficient"]["numerator"]),
            int(species["coefficient"]["denominator"]),
        )
        for element, count in _parse_formula(species["formula"]).items():
            atom_residuals[element] += coefficient * count

    source_by_id = {source["source_id"]: source for source in manifest["sources"]}
    source_ids = set(source_by_id)
    claim_links_valid = all(set(claim["source_ids"]) <= source_ids for claim in manifest["claims"])
    with localcontext() as context:
        context.prec = MODEL["decimal_precision"]
        h_mass = Decimal(source_by_id["SRC-WAT-002"]["molar_mass_g_per_mol"])
        o_mass = Decimal(source_by_id["SRC-WAT-003"]["molar_mass_g_per_mol"])
        w_mass = Decimal(source_by_id["SRC-WAT-001"]["molar_mass_g_per_mol"])
        left_h2, left_o2 = h2 - extent, o2 - extent / 2
        mass_in = h2 * h_mass + o2 * o_mass
        product_mass = extent * w_mass
        leftover_mass = left_h2 * h_mass + left_o2 * o_mass
        residual = product_mass + leftover_mass - mass_in
        enthalpy = extent * Decimal(source_by_id["SRC-WAT-001"]["formation_enthalpy_kJ_per_mol"])
        enthalpy_error = abs(enthalpy - Decimal("-285.830"))
        checks = {
            "hydrogen_atom_balance": atom_residuals["H"] == 0,
            "oxygen_atom_balance": atom_residuals["O"] == 0,
            "rounded_mass_balance": abs(residual) <= Decimal(TOLERANCES["mass_rounding_g_per_mol_water"]),
            "liquid_reference_enthalpy_arithmetic": enthalpy_error <= Decimal(TOLERANCES["enthalpy_arithmetic_kJ_per_mol_water"]),
            "claim_source_links_valid": claim_links_valid,
        }
        if not all(checks.values()):
            raise BenchmarkValidationError(f"Reference accounting failed: {checks}")

        canonical = json.dumps(manifest, sort_keys=True, separators=(",", ":"), allow_nan=False)
        return {
            "schema_version": manifest["schema_version"],
            "contract_version": manifest["contract_version"],
            "benchmark_id": manifest["benchmark_id"],
            "status": "analytical_accounting_passed",
            "claim_scope": "source_transcription_and_analytical_ledger_only",
            "model": deepcopy(MODEL),
            "manifest_sha256": hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
            "reference_state": deepcopy(REFERENCE_STATE),
            "composition": deepcopy(COMPOSITION),
            "reaction": deepcopy(REACTION),
            "inputs": deepcopy(inputs),
            "boundary": deepcopy(BOUNDARY),
            "sources": deepcopy(SOURCES),
            "claims": deepcopy(CLAIMS),
            "assumptions": deepcopy(ASSUMPTIONS),
            "tolerances": deepcopy(TOLERANCES),
            "unknowns": deepcopy(UNKNOWNS),
            "outputs": {
                "water_mol": str(extent),
                "water_mass_g": str(product_mass),
                "hydrogen_remaining_mol": str(left_h2),
                "oxygen_remaining_mol": str(left_o2),
                "total_input_mass_g": str(mass_in),
                "total_output_and_remaining_mass_g": str(product_mass + leftover_mass),
                "mass_residual_g": str(residual),
                "system_enthalpy_change_kJ": str(enthalpy),
                "heat_into_system_kJ": str(enthalpy),
                "heat_into_surroundings_kJ": str(-enthalpy),
                "minimum_electricity_kJ": None,
                "upstream_energy_kJ": None,
            },
            "source_uncertainty": deepcopy(SOURCE_UNCERTAINTY),
            "checks": checks,
            "limitations": [
                "No physical experiment or physical matter creation was performed.",
                "No quantum, kinetic, or dynamic solver was executed.",
                "Reference lookup is not an independent thermochemical prediction.",
                "Primary calorimetry supports sign, phase, and scale, not the exact modern evaluated value.",
                "Heat accounting requires the stated boundary and sign convention.",
                "Enthalpy is not a minimum electricity or total process cost estimate.",
                "Input domain: nonnegative amounts <= 1e6 mol, <= 24 significant digits, exponent >= -12; target exactly 1 mol.",
                "Displayed molar masses are conventional formula values with unresolved isotope composition.",
                "Source URLs and values are pinned; retrieved source bytes and content hashes are unavailable.",
            ],
        }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    args = parser.parse_args()
    try:
        result = evaluate(load_manifest(args.manifest))
    except BenchmarkValidationError as exc:
        parser.exit(2, json.dumps({"status": "rejected", "reason": str(exc)}) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
