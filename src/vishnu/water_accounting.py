"""Independent arithmetic recomputation of the closed water reference ledger.

This is a computational check, NOT independent model peer review, a scientific
source authentication receipt, experimental evidence, or release authority.
No evaluator function, external process or network is called by this verifier.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, localcontext
from fractions import Fraction
from hashlib import sha256
import json
import re

from src.council.source_mapping import strict_json

MANIFEST_CANONICAL_SHA256 = '6ff6a7af3ad3e07c394ba25b7cfb6d2fd63ba2db4ac13a545b3d3dfcddc65d65'
REPORT_KEYS = frozenset({
    'schema_version', 'contract_version', 'benchmark_id', 'status', 'claim_scope',
    'model', 'manifest_sha256', 'reference_state', 'composition', 'reaction',
    'inputs', 'boundary', 'sources', 'claims', 'assumptions', 'tolerances',
    'unknowns', 'outputs', 'source_uncertainty', 'checks', 'limitations',
})
LIMITATIONS = ('No physical experiment or physical matter creation was performed.', 'No quantum, kinetic, or dynamic solver was executed.', 'Reference lookup is not an independent thermochemical prediction.', 'Primary calorimetry supports sign, phase, and scale, not the exact modern evaluated value.', 'Heat accounting requires the stated boundary and sign convention.', 'Enthalpy is not a minimum electricity or total process cost estimate.', 'Input domain: nonnegative amounts <= 1e6 mol, <= 24 significant digits, exponent >= -12; target exactly 1 mol.', 'Displayed molar masses are conventional formula values with unresolved isotope composition.', 'Source URLs and values are pinned; retrieved source bytes and content hashes are unavailable.')


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=True, sort_keys=True,
                      separators=(',', ':'), allow_nan=False).encode('utf-8')


@dataclass(frozen=True)
class AccountingResult:
    passed: bool
    checks: tuple[str, ...]
    errors: tuple[str, ...]
    scope: str = 'BOUNDED_ANALYTICAL_ACCOUNTING_ONLY'
    source_authentication_performed: bool = False
    scientific_acceptance: bool = False
    release_authorized: bool = False
    physical_execution: bool = False


def _number(value: object) -> Decimal:
    if type(value) is not str or len(value) > 64 or re.fullmatch(
            r'-?\d{1,24}(?:\.\d{1,24})?(?:[eE][+-]?\d{1,2})?', value) is None:
        raise ValueError('INVALID_NUMERIC_OUTPUT')
    result = Decimal(value)
    if not result.is_finite():
        raise ValueError('NONFINITE_OUTPUT')
    return result


def verify_reference_accounting(manifest_raw: bytes, report_raw: bytes) -> AccountingResult:
    """Recompute conservation, rounded mass and heat signs from a fixed manifest.

    The bounded verifier deliberately supports the stored one-mole/no-excess
    manifest only. Other workloads require their own reviewed reference contract.
    Transport authenticity and source copyright are outside this function.
    """
    checks: list[str] = []
    try:
        manifest = strict_json(manifest_raw, max_bytes=65536)
        report = strict_json(report_raw, max_bytes=65536)
        if sha256(canonical(manifest)).hexdigest() != MANIFEST_CANONICAL_SHA256:
            raise ValueError('REFERENCE_MANIFEST_MISMATCH')
        checks.append('REFERENCE_CONTENT_BINDING')
        if set(report) != REPORT_KEYS:
            raise ValueError('REPORT_SCHEMA_MISMATCH')
        if report['manifest_sha256'] != MANIFEST_CANONICAL_SHA256:
            raise ValueError('REPORT_MANIFEST_BINDING_MISMATCH')
        for field in ('schema_version', 'contract_version', 'benchmark_id', 'model',
                      'reference_state', 'composition', 'reaction', 'inputs',
                      'boundary', 'sources', 'claims', 'assumptions', 'tolerances', 'unknowns'):
            # Canonical byte comparison distinguishes bools from integers.
            if canonical(report[field]) != canonical(manifest[field]):
                raise ValueError('REPORT_METADATA_MISMATCH:' + field)
        if (report['status'] != 'analytical_accounting_passed'
                or report['claim_scope'] != 'source_transcription_and_analytical_ledger_only'
                or report['limitations'] != list(LIMITATIONS)
                or canonical(report['source_uncertainty']) != canonical(manifest['sources'][0]['uncertainty'])):
            raise ValueError('SCOPE_OR_UNCERTAINTY_CHANGED')
        checks.append('METADATA_SCOPE_AND_UNCERTAINTY')
        # This second algorithm does not import the producer's formula parser.
        atoms = {'H2': {'H': 2}, 'O2': {'O': 2}, 'H2O': {'H': 2, 'O': 1}}
        residuals = {'H': Fraction(0), 'O': Fraction(0)}
        for species in manifest['reaction']['species']:
            coefficient = species['coefficient']
            nu = Fraction(int(coefficient['numerator']), int(coefficient['denominator']))
            for element, count in atoms[species['formula']].items():
                residuals[element] += nu * count
        if any(residuals.values()):
            raise ValueError('ATOM_CONSERVATION_FAILED')
        checks.append('ATOM_CONSERVATION_EXACT_RATIONAL')
        src = {s['source_id']: s for s in manifest['sources']}
        if any(not set(c['source_ids']) <= set(src) for c in manifest['claims']):
            raise ValueError('DANGLING_SOURCE_LINK')
        checks.append('CLAIM_SOURCE_LINKS_NOT_AUTHENTICATION')
        with localcontext() as ctx:
            ctx.prec = 50
            h2 = _number(manifest['inputs']['hydrogen_mol'])
            o2 = _number(manifest['inputs']['oxygen_mol'])
            extent = _number(manifest['reaction']['extent_mol'])
            mass_in = h2 * _number(src['SRC-WAT-002']['molar_mass_g_per_mol']) + o2 * _number(src['SRC-WAT-003']['molar_mass_g_per_mol'])
            water_mass = extent * _number(src['SRC-WAT-001']['molar_mass_g_per_mol'])
            h_left, o_left = h2 - extent, o2 - extent / 2
            mass_out = water_mass + h_left * _number(src['SRC-WAT-002']['molar_mass_g_per_mol']) + o_left * _number(src['SRC-WAT-003']['molar_mass_g_per_mol'])
            delta_h = extent * _number(src['SRC-WAT-001']['formation_enthalpy_kJ_per_mol'])
            expected = {
                'water_mol': extent, 'water_mass_g': water_mass,
                'hydrogen_remaining_mol': h_left, 'oxygen_remaining_mol': o_left,
                'total_input_mass_g': mass_in,
                'total_output_and_remaining_mass_g': mass_out,
                'mass_residual_g': mass_out - mass_in,
                'system_enthalpy_change_kJ': delta_h,
                'heat_into_system_kJ': delta_h,
                'heat_into_surroundings_kJ': -delta_h,
            }
            outputs = report['outputs']
            if type(outputs) is not dict or set(outputs) != set(expected) | {'minimum_electricity_kJ', 'upstream_energy_kJ'}:
                raise ValueError('OUTPUT_SCHEMA_MISMATCH')
            for key, number in expected.items():
                if _number(outputs[key]) != number:
                    raise ValueError('ARITHMETIC_MISMATCH:' + key)
            if abs(mass_out - mass_in) > _number(manifest['tolerances']['mass_rounding_g_per_mol_water']):
                raise ValueError('MASS_ROUNDING_TOLERANCE_FAILED')
            if outputs['minimum_electricity_kJ'] is not None or outputs['upstream_energy_kJ'] is not None:
                raise ValueError('UNKNOWN_ENERGY_MUST_REMAIN_NULL')
        checks.extend(('ROUNDED_MASS_BALANCE', 'ENTHALPY_AND_HEAT_SIGN', 'UNKNOWN_NOT_ZERO'))
        expected_checks = {'hydrogen_atom_balance', 'oxygen_atom_balance',
                           'rounded_mass_balance', 'liquid_reference_enthalpy_arithmetic',
                           'claim_source_links_valid'}
        reported = report['checks']
        if type(reported) is not dict or set(reported) != expected_checks or any(v is not True for v in reported.values()):
            raise ValueError('REPORTED_CHECKS_INVALID')
        checks.append('REPORTED_CHECKS_RECOMPUTED')
    except (ValueError, TypeError, KeyError, OverflowError, RecursionError) as exc:
        return AccountingResult(False, tuple(checks), (str(exc),))
    return AccountingResult(True, tuple(checks), ())
