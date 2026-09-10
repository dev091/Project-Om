"""Source-pinned analytical accounting benchmark; not a physical/quantum solver.

Run from the repository root: python -m src.simulation.water_reference
"""

from __future__ import annotations

import argparse
from copy import deepcopy
from decimal import Decimal, InvalidOperation, localcontext
import hashlib
import json
from pathlib import Path
import platform
from typing import Any


DEFAULT_MANIFEST = Path(__file__).resolve().parents[2] / "benchmarks" / "water_reference.json"
MODEL = {
    "id": "standard-state-water-analytical-ledger",
    "version": "1.0.0",
    "kind": "analytical_reference_ledger",
    "decimal_precision": 50,
}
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
SOURCE_PINS = {
    "water": ("https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2", "H2O", "18.0153"),
    "hydrogen": ("https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740", "H2", "2.01588"),
    "oxygen": ("https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447", "O2", "31.9988"),
}
SOURCE_UNCERTAINTY = {
    "reported_plus_minus_kJ_per_mol": "0.040",
    "coverage": "not_established_from_inspected_record",
    "reference": "Cox, Wagman, et al., 1984; CODATA Review",
}
TOLERANCES = {
    "mass_rounding_g_per_mol_water": "0.0001",
    "enthalpy_arithmetic_kJ_per_mol_water": "0.000001",
}


class BenchmarkValidationError(ValueError):
    """The request does not satisfy the supported reference benchmark contract."""


def _decimal(value: Any, field: str) -> Decimal:
    # Strings preserve decimal provenance; JSON floats and booleans are rejected.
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


def _same(actual: Any, expected: Any, field: str) -> None:
    if actual != expected:
        raise BenchmarkValidationError(f"Unsupported or missing {field}")


def _reject_nonstandard_json(value: str) -> None:
    raise BenchmarkValidationError(f"Nonfinite JSON constant is forbidden: {value}")


def load_manifest(path: str | Path = DEFAULT_MANIFEST) -> dict[str, Any]:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"), parse_constant=_reject_nonstandard_json)
    except (OSError, json.JSONDecodeError) as exc:
        raise BenchmarkValidationError(f"Cannot load benchmark manifest: {exc}") from exc


def evaluate(manifest: dict[str, Any]) -> dict[str, Any]:
    """Validate and evaluate the one-mole reference, retaining any excess feed."""
    if not isinstance(manifest, dict):
        raise BenchmarkValidationError("Manifest must be an object")
    _same(manifest.get("schema_version"), "1.0", "schema_version")
    _same(manifest.get("benchmark_id"), "water-reference-1mol-v1", "benchmark_id")
    _same(_mapping(manifest, "model"), MODEL, "model")
    _same(_mapping(manifest, "assumptions"), ASSUMPTIONS, "assumptions")
    _same(_mapping(manifest, "tolerances"), TOLERANCES, "tolerances")
    state = _mapping(manifest, "reference_state")
    _same(_decimal(state.get("temperature_K"), "temperature_K"), Decimal("298.15"), "temperature_K")
    _same(_decimal(state.get("pressure_bar"), "pressure_bar"), Decimal("1"), "pressure_bar")
    _same(state.get("product_phase"), "liquid", "product_phase")

    sources = _mapping(manifest, "sources")
    for name, (url, formula, molar_mass) in SOURCE_PINS.items():
        source = _mapping(sources, name)
        for field, expected in {
            "url": url,
            "formula": formula,
            "molar_mass_g_per_mol": molar_mass,
            "publisher": "NIST Chemistry WebBook, SRD 69",
            "accessed_date": "2026-09-10",
        }.items():
            _same(source.get(field), expected, f"sources.{name}.{field}")
    _same(sources["water"].get("formation_enthalpy_kJ_per_mol"), "-285.830", "liquid formation enthalpy")
    _same(sources["water"].get("uncertainty"), SOURCE_UNCERTAINTY, "source uncertainty")

    inputs = _mapping(manifest, "inputs")
    amounts = {key: _decimal(inputs.get(key), key) for key in (
        "hydrogen_mol", "oxygen_mol", "target_water_mol"
    )}
    for key, value in amounts.items():
        if value < 0:
            raise BenchmarkValidationError(f"{key} cannot be negative")
        # Explicit numerical domain protects the fixed-precision reference ledger.
        if value > Decimal("1000000") or len(value.as_tuple().digits) > 24 or value.as_tuple().exponent < -12:
            raise BenchmarkValidationError(f"{key} is outside the reference numerical domain")
    extent = amounts["target_water_mol"]
    _same(extent, Decimal("1"), "target_water_mol (this benchmark is exactly one mole)")
    h2 = amounts["hydrogen_mol"]
    o2 = amounts["oxygen_mol"]
    if h2 < extent or o2 < extent / 2:
        raise BenchmarkValidationError("Insufficient existing hydrogen or oxygen feedstock")

    with localcontext() as context:
        context.prec = MODEL["decimal_precision"]
        h_mass = Decimal(sources["hydrogen"]["molar_mass_g_per_mol"])
        o_mass = Decimal(sources["oxygen"]["molar_mass_g_per_mol"])
        w_mass = Decimal(sources["water"]["molar_mass_g_per_mol"])
        left_h2, left_o2 = h2 - extent, o2 - extent / 2
        mass_in = h2 * h_mass + o2 * o_mass
        product_mass = extent * w_mass
        leftover_mass = left_h2 * h_mass + left_o2 * o_mass
        residual = product_mass + leftover_mass - mass_in
        # Independent sides of the element ledger include all remaining inventory.
        hydrogen_in, hydrogen_out = 2 * h2, 2 * extent + 2 * left_h2
        oxygen_in, oxygen_out = 2 * o2, extent + 2 * left_o2
        enthalpy = extent * Decimal(sources["water"]["formation_enthalpy_kJ_per_mol"])
        # This direct reference cross-check is accounting verification, not prediction.
        enthalpy_error = abs(enthalpy - Decimal("-285.830"))
        checks = {
            "hydrogen_atom_balance": hydrogen_in == hydrogen_out,
            "oxygen_atom_balance": oxygen_in == oxygen_out,
            "rounded_mass_balance": abs(residual) <= Decimal(TOLERANCES["mass_rounding_g_per_mol_water"]),
            "liquid_reference_enthalpy_arithmetic": enthalpy_error <= Decimal(TOLERANCES["enthalpy_arithmetic_kJ_per_mol_water"]),
        }
        if not all(checks.values()):
            raise BenchmarkValidationError(f"Reference accounting failed: {checks}")
        canonical = json.dumps(manifest, sort_keys=True, separators=(",", ":"), allow_nan=False)
        return {
            "benchmark_id": manifest["benchmark_id"],
            "status": "analytical_accounting_passed",
            "claim_scope": "source_lookup_and_analytical_ledger_only",
            "model": deepcopy(MODEL),
            "manifest_sha256": hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
            "runtime": {"language": "Python", "version": platform.python_version(), "arithmetic": "decimal.Decimal"},
            "reference_state": deepcopy(state),
            "inputs": deepcopy(inputs),
            "sources": deepcopy(sources),
            "assumptions": deepcopy(ASSUMPTIONS),
            "tolerances": deepcopy(TOLERANCES),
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
                "Heat accounting requires the stated boundary and sign convention.",
                "Enthalpy is not a minimum electricity or total process cost estimate.",
                "Input domain: nonnegative amounts <= 1e6 mol, <= 24 significant digits, exponent >= -12; target exactly 1 mol.",
                "Displayed molar masses omit relativistic mass-energy corrections at chemical precision.",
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
