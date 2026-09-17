"""Supported Phase 1 digital-reference request -> canonical blueprint candidate.

Uses the existing reference evaluator, canonical object classes, stable ledgers
and a separate Vishnu arithmetic checker. It grants no source/physical/release
approval and does not mint the historical PR22 EvidencePackageReceipt.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, fields, is_dataclass
from decimal import Decimal
from enum import Enum
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
from collections.abc import Mapping

from src.council.source_mapping import strict_json
from src.simulation import water_reference
from src.vishnu.core import VishnuEngine
from .safe_water import SafeWaterRequest
from .schemas import (
    BrahmaResearchBlueprint, CandidatePathway, ContradictionRecord,
    DecompositionNode, EvidenceState, ResearchAssumption, ResearchUncertainty,
)

ROOT = Path(__file__).resolve().parents[2]
REFERENCE = ROOT / 'benchmarks/water_reference.json'
REFERENCE_SHA256 = 'a129fed47b37e03553ec113423fb279302d7e70c5d676d64d6ffa5594560256e'
REQUEST = ROOT / 'benchmarks/phase1_safe_water_request.json'


class Phase1InputError(ValueError):
    pass


def primitive(value):
    """Serialize only the internally constructed canonical records."""
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, Decimal):
        return str(value)
    if is_dataclass(value):
        return {f.name: primitive(getattr(value, f.name)) for f in fields(value)}
    if isinstance(value, Mapping):
        return {k: primitive(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [primitive(v) for v in value]
    return value


def encode(value) -> bytes:
    return (json.dumps(primitive(value), ensure_ascii=True, sort_keys=True,
                       separators=(',', ':'), allow_nan=False) + '\n').encode('utf-8')


def _read(path: Path, limit: int = 65536) -> bytes:
    if path.is_symlink() or not path.is_file():
        raise Phase1InputError('REGULAR_INPUT_FILE_REQUIRED')
    with path.open('rb') as stream:
        raw = stream.read(limit + 1)
    if not raw or len(raw) > limit:
        raise Phase1InputError('INPUT_SIZE_LIMIT')
    return raw


def parse_request(raw: bytes) -> SafeWaterRequest:
    doc = strict_json(raw, max_bytes=16384)
    expected = {
        'schema_version': 'om-phase1-water-request/v1',
        'intent': 'Build a digital analytical blueprint for one mole of liquid water',
        'target_name': 'water', 'formula': 'H2O', 'phase': 'liquid',
        'amount_mol': '1', 'temperature_k': '298.15', 'pressure_bar': '1',
        'feedstocks': ['H2', 'O2'], 'isotope_status': 'UNRESOLVED',
        'physical_execution': False,
    }
    if set(doc) != set(expected) | {'request_id'}:
        raise Phase1InputError('CLOSED_REQUEST_SCHEMA')
    if encode({k: doc[k] for k in expected}) != encode(expected):
        raise Phase1InputError('UNSUPPORTED_BENCHMARK_REQUEST')
    rid = doc['request_id']
    if type(rid) is not str or len(rid) > 96 or re.fullmatch(r'REQ:[A-Za-z0-9][A-Za-z0-9:._-]*', rid) is None:
        raise Phase1InputError('STABLE_REQUEST_ID_REQUIRED')
    return SafeWaterRequest(request_id=rid)


def build(request_raw: bytes, *, code_revision: str,
          reference_raw: bytes | None = None) -> dict:
    """Build an unprivileged candidate; code_revision is provenance, not authority.

    CLI binds this field to its clean Git checkout. API callers supply a declared
    identity, which must never be treated as independently authenticated evidence.
    """
    if type(code_revision) is not str or re.fullmatch(r'[0-9a-f]{40}', code_revision) is None or code_revision == '0' * 40:
        raise Phase1InputError('EXACT_CODE_REVISION_REQUIRED')
    request = parse_request(request_raw)
    raw = _read(REFERENCE) if reference_raw is None else reference_raw
    if type(raw) is not bytes or sha256(raw).hexdigest() != REFERENCE_SHA256:
        raise Phase1InputError('REFERENCE_BYTES_MISMATCH')
    manifest = strict_json(raw, max_bytes=65536)
    accounting = water_reference.evaluate(manifest)
    verification = VishnuEngine().verify_water_accounting(raw, encode(accounting))
    if not verification.passed:
        raise Phase1InputError('ACCOUNTING_REJECTED:' + ';'.join(verification.errors))
    source_ids = {s['source_id']: s['source_id'].replace('SRC-WAT-', 'SRC:WAT:') + ':v1'
                  for s in manifest['sources']}
    claim_ids = {c['claim_id']: c['claim_id'].replace('CLM-WAT-', 'CLM:WAT:') + ':v1'
                 for c in manifest['claims']}
    claims = [{'claim_id': claim_ids[c['claim_id']], 'legacy_claim_id': c['claim_id'],
               'statement': c['statement'], 'source_ids': [source_ids[x] for x in c['source_ids']],
               'evidence_kind': 'TRANSCRIBED_REFERENCE_NOT_AUTHENTICATED_BODY'}
              for c in manifest['claims']]
    sources = [{'source_id': source_ids[s['source_id']], 'legacy_source_id': s['source_id'],
                'title': s['title'], 'url': s['url'], 'source_type': s['source_type'],
                'publisher_body_authenticated': False} for s in manifest['sources']]
    all_claims, all_sources = tuple(claim_ids.values()), tuple(source_ids.values())
    assumptions = [ResearchAssumption(
        statement=value, rationale='Declared analytical boundary: ' + key,
        critical=True, assumption_id='ASM:WAT:' + key.upper() + ':v1',
        claim_ids=all_claims, source_ids=all_sources,
    ) for key, value in manifest['assumptions'].items()]
    contradictions = [ContradictionRecord(
        claim='Reference values are usable only within the stated transcription scope',
        conflicting_claim='Source mapping alone establishes publisher authentication',
        contradiction_id='CTR:WAT:SOURCE_BODY:v1', claim_ids=all_claims,
        source_ids=all_sources, dissent='Mapping 4/4 is not source authentication 4/4.',
    )]
    uncertainties = [ResearchUncertainty(item=u, source='Declared reference limitation',
                                        impact='Not resolved by arithmetic verification')
                     for u in manifest['unknowns']]
    levels = (
        ('product', 'one mole liquid water analytical target', 'APPLICABLE'),
        ('system', 'no physical system', 'NOT_APPLICABLE'),
        ('component', 'no fabricated apparatus', 'NOT_APPLICABLE'),
        ('material', 'liquid water reference material', 'APPLICABLE'),
        ('molecular', 'neutral H2O molecular identity', 'APPLICABLE'),
        ('elemental', 'hydrogen and oxygen inventory', 'APPLICABLE'),
        ('atomic', 'hydrogen and oxygen identities; sample isotopes unresolved', 'APPLICABLE'),
        ('quantum_physical_model', 'no quantum, kinetic or dynamic solver', 'UNKNOWN'),
    )
    graph = []
    parent = None
    for level, name, applicability in levels:
        node_id = 'NODE:WAT:' + level.upper() + ':v1'
        graph.append(DecompositionNode(node_id, level, name, parent, {
            'applicability': applicability, 'claim_ids': all_claims,
            'source_ids': all_sources, 'assumption_ids': tuple(a.assumption_id for a in assumptions),
            'contradiction_ids': ('CTR:WAT:SOURCE_BODY:v1',),
            'evidence_kind': 'REFERENCE_TRANSCRIPTION_ONLY',
            'publisher_body_authenticated': False,
        }, EvidenceState.SPECULATIVE))
        parent = node_id
    pathway = CandidatePathway(
        pathway_id='PATH:WAT:ANALYTICAL:v1', name='Existing-feedstock analytical endpoint',
        description='Reference accounting only; not a synthesis protocol or predicted reaction rate.',
        evidence_state=EvidenceState.SPECULATIVE,
        required_inputs=('1 mol H2', '0.5 mol O2'),
        estimated_energy_j=None, estimated_cost_usd=None, equipment=(),
        assumptions=tuple(assumptions), uncertainties=tuple(uncertainties),
        blockers=tuple(manifest['unknowns']),
    )
    resource_ledger = {
        'ledger_id': 'LEDGER:WAT:ACCOUNTING:v1',
        'boundary': manifest['boundary'], 'outputs': accounting['outputs'],
        'units': {'mass': 'g', 'amount': 'mol', 'heat': 'kJ per 1 mol reaction extent'},
        'source_uncertainty': accounting['source_uncertainty'],
        'energy_kind': 'REFERENCE_ENTHALPY_NOT_MINIMUM_ELECTRICITY',
        'quantity_evidence': 'MODEL_OUTPUT_OR_UNAUTHENTICATED_REFERENCE_TRANSCRIPTION',
    }
    payload = {
        'schema_version': 'om-phase1-benchmark-run/v1',
        'scope': 'DIGITAL_REFERENCE_BLUEPRINT_CANDIDATE',
        'declared_code_revision': code_revision,
        'reference_raw_sha256': sha256(raw).hexdigest(),
        'request_raw_sha256': sha256(request_raw).hexdigest(),
        'request_id': request.request_id,
        'source_ledger': sources, 'claim_ledger': claims,
        'resource_ledger': resource_ledger, 'reference_accounting': accounting,
        'verification': asdict(verification),
        'gates': {'phase1': 'IN_PROGRESS', 'source_bodies_authenticated': '0/4',
                  'vishnu_acceptance': 'NOT_GRANTED', 'mahesh': 'DIGITAL_ONLY',
                  'independent_review': 'REQUIRED', 'promotions': 0,
                  'physical_execution': False, 'main_merge_authorized': False},
    }
    # Bind ALL canonical fields before constructing the validated object.
    fields_for_blueprint = dict(
        request=request.as_generic(), decomposition_graph=graph, pathways=[pathway],
        assumptions=assumptions, uncertainties=uncertainties, contradictions=contradictions,
        missing_knowledge=list(manifest['unknowns']), evidence_state=EvidenceState.SPECULATIVE)
    body = primitive(fields_for_blueprint)
    fingerprint = sha256(encode({'run': payload, 'blueprint': body})).hexdigest()
    blueprint = BrahmaResearchBlueprint(**fields_for_blueprint,
                                        provenance_fingerprint=fingerprint)
    payload['blueprint'] = primitive(blueprint)
    payload['run_sha256'] = sha256(encode(payload)).hexdigest()
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--request', type=Path, default=REQUEST)
    args = parser.parse_args()
    try:
        revision = subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'],
                                            text=True, timeout=10).strip()
        for command in (['diff', '--exit-code', 'HEAD'], ['diff', '--cached', '--exit-code']):
            subprocess.run(['git', '-C', str(ROOT), *command], check=True,
                           capture_output=True, timeout=10)
        # Require this entry point to be tracked at the declared revision.
        tracked = subprocess.check_output(['git', '-C', str(ROOT), 'show',
            revision + ':src/brahma/phase1_benchmark.py'], timeout=10)
        if tracked != Path(__file__).read_bytes():
            raise Phase1InputError('EXECUTABLE_CHECKOUT_MISMATCH')
        from .core import BrahmaEngine
        run = BrahmaEngine(code_revision=revision).plan_benchmark(_read(args.request, 16384))
        print(encode(run).decode('utf-8'), end='')
        return 0
    except (OSError, ValueError, TypeError, subprocess.SubprocessError) as exc:
        print(json.dumps({'status': 'REJECT', 'reason': str(exc)}), file=__import__('sys').stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
