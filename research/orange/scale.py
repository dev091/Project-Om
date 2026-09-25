#!/usr/bin/env python3
"""The atom-count scale constraint for ORANGE-P01 §2.

A number in a document that nobody can regenerate is a claim without a
method. This is the method.

It answers one question: how many atoms does the specified target contain,
and what would it cost to place them one at a time? The answer constrains a
*mechanism* -- it prices no route and is not a manufacturing estimate.
"""
from __future__ import annotations

AVOGADRO = 6.02214076e23
MOLAR_MASS_WATER = 18.0153          # g/mol
MOLAR_MASS_CH2O = 30.026            # g/mol, the coarse stand-in for non-water
ATOMS_PER_WATER = 3
ATOMS_PER_CH2O = 6
SECONDS_PER_YEAR = 3.15576e7

#: Stated inputs, not measurements of a particular fruit. ORANGE-P01 §1.2
#: marks both as assumed; replace before any acceptance test uses them.
TARGET_MASS_G = 150.0
WATER_FRACTION = 0.87


def atom_count(mass_g: float = TARGET_MASS_G,
               water_fraction: float = WATER_FRACTION) -> dict[str, float]:
    """Atoms in the target, split by where they come from.

    Non-water is approximated as CH2O. That is deliberately coarse: sugars,
    acids and pectin differ, and the approximation moves the total by under
    15% -- which does not matter for a result reported to one significant
    figure of magnitude.
    """
    if not 0.0 <= water_fraction <= 1.0:
        raise ValueError("water_fraction is a fraction of mass")
    if mass_g <= 0:
        raise ValueError("mass must be positive")
    water_g = mass_g * water_fraction
    other_g = mass_g - water_g
    from_water = (water_g / MOLAR_MASS_WATER) * AVOGADRO * ATOMS_PER_WATER
    from_other = (other_g / MOLAR_MASS_CH2O) * AVOGADRO * ATOMS_PER_CH2O
    return {
        "water_g": water_g,
        "from_water": from_water,
        "from_other": from_other,
        "total": from_water + from_other,
    }


def serial_years(atoms: float, rate_per_second: float) -> float:
    """Years to place `atoms` one at a time at a fixed rate."""
    if rate_per_second <= 0:
        raise ValueError("a placement rate must be positive")
    return atoms / rate_per_second / SECONDS_PER_YEAR


def required_rate(atoms: float, seconds: float) -> float:
    """Serial placements per second needed to finish within `seconds`."""
    if seconds <= 0:
        raise ValueError("a deadline must be positive")
    return atoms / seconds


def main() -> int:
    counts = atom_count()
    total = counts["total"]
    print(f"target: {TARGET_MASS_G:g} g, water fraction {WATER_FRACTION:g} (both assumed)")
    print(f"  atoms from water : {counts['from_water']:.3e}")
    print(f"  atoms from other : {counts['from_other']:.3e}")
    print(f"  TOTAL            : {total:.3e}\n")
    for label, rate in (("1 per nanosecond", 1e9), ("1 THz", 1e12)):
        print(f"  serial at {label:18}: {serial_years(total, rate):.3e} years")
    print()
    for label, seconds in (("1 day", 86400.0), ("1 year", SECONDS_PER_YEAR),
                           ("100 years", SECONDS_PER_YEAR * 100)):
        print(f"  to finish in {label:10}: {required_rate(total, seconds):.3e} placements/second")
    print("\nThis constrains a mechanism: serial placement is not a route to a")
    print("150 g object. A viable bottom-up pathway must be parallel or")
    print("self-assembling. It prices no route.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
