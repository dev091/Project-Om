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
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
from collections.abc import Mapping

from src.council.source_mapping import strict_json
from src.mahesh.core import GovernanceDecision, MaheshEngine, SafetyDecision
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
AUTHORITY_LAUNCHER = ROOT / 'tools/run_phase1_benchmark.py'


class Phase1InputError(ValueError):
    pass


def repository_bytecode_paths(root: Path = ROOT) -> tuple[str, ...]:
    """Return repository-worktree bytecode/cache paths without following links."""
    root = root.resolve()
    found: set[str] = set()
    for directory, names, files in os.walk(root, followlinks=False):
        here = Path(directory)
        if here == root:
            names[:] = [name for name in names if name != '.git']
        for name in tuple(names):
            if name == '__pycache__':
                found.add((here / name).relative_to(root).as_posix() + '/')
                names.remove(name)
        for name in files:
            if Path(name).suffix.lower() in {'.pyc', '.pyo'}:
                found.add((here / name).relative_to(root).as_posix())
    return tuple(sorted(found))


_CACHE_PREFIX_AT_IMPORT = sys.pycache_prefix


def _require_external_cache_prefix() -> None:
    """Require Python cache lookup/write to be outside the repository tree."""
    if _CACHE_PREFIX_AT_IMPORT is None or sys.pycache_prefix != _CACHE_PREFIX_AT_IMPORT:
        raise Phase1InputError('EXTERNAL_PYTHON_CACHE_PREFIX_REQUIRED')
    root = ROOT.resolve()
    prefix = Path(sys.pycache_prefix).resolve()
    try:
        prefix.relative_to(root)
    except ValueError:
        return
    raise Phase1InputError('PYTHON_CACHE_PREFIX_INSIDE_REPOSITORY')


def _only_untracked_bytecode_status(status: bytes) -> bool:
    """Allow test-created caches only when this process cannot read them."""
    rows = status.decode('utf-8', errors='strict').splitlines()
    if not rows:
        return False
    for row in rows:
        if not row.startswith('?? '):
            return False
        path = row[3:].replace('\\', '/')
        parts = path.rstrip('/').split('/')
        if '__pycache__' not in parts and Path(path).suffix.lower() not in {'.pyc', '.pyo'}:
            return False
    return True


_LEVELS = (
    'product', 'system', 'component', 'material', 'molecular', 'elemental',
    'atomic', 'quantum_physical_model',
)
_ID = re.compile(r'^[A-Z][A-Z0-9_]*:[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?(?::[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?)*$')
_REQUIRED_UNKNOWNS = frozenset({
    'isotopic_composition_and_sample_provenance',
    'immutable_retrieved_source_bytes',
    'minimum_electricity_and_upstream_energy',
    'validated_quantum_kinetic_or_dynamic_solver',
})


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


def _trusted_git_executable() -> Path:
    """Resolve Git from the host default path, never from caller PATH."""
    candidate = shutil.which('git', path=os.defpath)
    if candidate is None:
        raise Phase1InputError('TRUSTED_GIT_UNAVAILABLE')
    try:
        resolved = Path(candidate).resolve(strict=True)
        info = resolved.stat()
    except OSError as exc:
        raise Phase1InputError('TRUSTED_GIT_UNAVAILABLE') from exc
    if not stat.S_ISREG(info.st_mode) or not os.access(resolved, os.X_OK):
        raise Phase1InputError('TRUSTED_GIT_NOT_EXECUTABLE_REGULAR_FILE')
    return resolved


def _git_environment() -> dict[str, str]:
    return {'PATH': os.defpath, 'LC_ALL': 'C', 'LANG': 'C',
            'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': os.devnull}


def _git(*arguments: str, text: bool = False) -> bytes | str:
    return subprocess.check_output(
        [str(_trusted_git_executable()), '-C', str(ROOT), *arguments],
        text=text, timeout=10, env=_git_environment())


def _execution_metadata(revision: str, reported_mode: str) -> dict:
    """Return deterministic content metadata, never execution authority.

    A same-user Python process can reproduce every field in this object.  The
    object therefore describes content and a caller-reported route only; it
    cannot authenticate which process produced the output.  Exact-head
    acceptance remains external to this JSON document.
    """
    if reported_mode not in {'ISOLATED_LAUNCHER_REPORTED',
                             'DIRECT_LIBRARY_REPORTED'}:
        raise Phase1InputError('INVALID_REPORTED_EXECUTION_MODE')
    tree = str(_git('rev-parse', revision + '^{tree}', text=True)).strip()
    body = {
        'schema': 'om-phase1-execution-metadata/v1',
        'authentication': 'NONE_OUTPUT_CANNOT_AUTHENTICATE_PROCESS',
        'reported_mode': reported_mode,
        'reported_mode_is_authoritative': False,
        'external_acceptance_required': True,
        'declared_code_revision': revision,
        'declared_tree': tree,
        'repository_root_binding': 'GIT_TOPLEVEL_EQUALS_TRACKED_LAUNCHER_ROOT',
        'launcher_path': 'tools/run_phase1_benchmark.py',
        'launcher_sha256': sha256(AUTHORITY_LAUNCHER.read_bytes()).hexdigest(),
        'benchmark_path': 'src/brahma/phase1_benchmark.py',
        'benchmark_sha256': sha256(Path(__file__).read_bytes()).hexdigest(),
        'reported_cache_policy': ('PARENT_CREATED_EMPTY_EXTERNAL_PREFIX'
                                  if reported_mode == 'ISOLATED_LAUNCHER_REPORTED'
                                  else 'NOT_PROVEN'),
        'python_isolated': bool(sys.flags.isolated),
    }
    body['metadata_sha256'] = sha256(encode(body)).hexdigest()
    return body


def _current_execution_metadata(revision: str) -> dict:
    supplied = globals().get('_PROJECT_OM_EXECUTION_METADATA')
    if supplied is None:
        return _execution_metadata(revision, 'DIRECT_LIBRARY_REPORTED')
    expected = _execution_metadata(revision, 'ISOLATED_LAUNCHER_REPORTED')
    if supplied != expected:
        raise Phase1InputError('EXECUTION_METADATA_CONTEXT_MISMATCH')
    return expected


def validate_authoritative_launch_receipt(run: dict) -> None:
    """Reject legacy output-contained authority claims without exception.

    Kept as an explicit fail-closed compatibility boundary so no consumer can
    silently interpret a v1 receipt or v1-style reseal as process provenance.
    """
    del run
    raise Phase1InputError('OUTPUT_CONTAINED_PROVENANCE_NOT_AUTHORITY')


def trusted_checkout_revision() -> str:
    """Return the revision authenticated by this clean repository checkout.

    A syntactically valid caller string is not revision authority.  This check
    fails closed outside a clean Git checkout and also binds this executable's
    bytes to the returned commit.
    """
    try:
        _require_external_cache_prefix()
        # The supported launcher uses an isolated child and rejects these paths
        # before import.  Repeat that scan in isolated mode as defense in depth.
        # Non-isolated library tests still require a cache prefix established at
        # interpreter startup, so repository bytecode cannot be a lookup input.
        if sys.flags.isolated:
            caches = repository_bytecode_paths(ROOT)
            if caches:
                raise Phase1InputError(
                    'REPOSITORY_BYTECODE_PRESENT:' + ','.join(caches))
        top = Path(str(_git('rev-parse', '--show-toplevel', text=True)).strip()).resolve()
        if top != ROOT.resolve():
            raise Phase1InputError('TRUSTED_CHECKOUT_ROOT_MISMATCH')
        revision = str(_git('rev-parse', 'HEAD', text=True)).strip()
        if re.fullmatch(r'[0-9a-f]{40}', revision) is None:
            raise Phase1InputError('TRUSTED_CHECKOUT_REVISION_UNAVAILABLE')
        # Porcelain v1 is the complete checkout-authority boundary: tracked
        # staged/unstaged changes and every non-ignored untracked path reject.
        # Git-ignored generated files remain outside this boundary by Git's
        # own ignore policy and cannot mint executable authority.
        status = _git('status', '--porcelain=v1', '--untracked-files=all')
        if status and (sys.flags.isolated or not _only_untracked_bytecode_status(status)):
            raise Phase1InputError('TRUSTED_CHECKOUT_DIRTY')
        for path in (Path('src/brahma/phase1_benchmark.py'),
                     Path('tools/run_phase1_benchmark.py')):
            tracked = _git('show', revision + ':' + path.as_posix())
            if tracked != (ROOT / path).read_bytes():
                raise Phase1InputError('EXECUTABLE_CHECKOUT_MISMATCH:' + path.as_posix())
        return revision
    except Phase1InputError:
        raise
    except (OSError, subprocess.SubprocessError) as exc:
        raise Phase1InputError('TRUSTED_CHECKOUT_REVISION_UNAVAILABLE') from exc


def _unique_ids(records, key: str, prefix: str) -> set[str]:
    if not isinstance(records, list) or not records:
        raise Phase1InputError(f'{key.upper()}_LEDGER_REQUIRED')
    values = []
    for record in records:
        if not isinstance(record, dict):
            raise Phase1InputError(f'TYPED_{key.upper()}_RECORD_REQUIRED')
        value = record.get(key)
        if not isinstance(value, str) or not value.startswith(prefix + ':') or _ID.fullmatch(value) is None:
            raise Phase1InputError(f'STABLE_{key.upper()}_REQUIRED')
        values.append(value)
    if len(values) != len(set(values)):
        raise Phase1InputError(f'DUPLICATE_{key.upper()}')
    return set(values)


def _canonical_evidence(manifest: dict) -> tuple[list[dict], list[dict], list[dict], list[dict]]:
    """Derive the complete serialized evidence ledger from pinned reference bytes."""
    source_ids = {s['source_id']: s['source_id'].replace('SRC-WAT-', 'SRC:WAT:') + ':v1'
                  for s in manifest['sources']}
    claim_ids = {c['claim_id']: c['claim_id'].replace('CLM-WAT-', 'CLM:WAT:') + ':v1'
                 for c in manifest['claims']}
    sources = [{'source_id': source_ids[s['source_id']], 'legacy_source_id': s['source_id'],
                'title': s['title'], 'url': s['url'], 'source_type': s['source_type'],
                'publisher_body_authenticated': False} for s in manifest['sources']]
    claims = [{'claim_id': claim_ids[c['claim_id']], 'legacy_claim_id': c['claim_id'],
               'statement': c['statement'], 'source_ids': [source_ids[x] for x in c['source_ids']],
               'evidence_kind': 'TRANSCRIBED_REFERENCE_NOT_AUTHENTICATED_BODY'}
              for c in manifest['claims']]
    all_claims, all_sources = tuple(claim_ids.values()), tuple(source_ids.values())
    assumptions = [primitive(ResearchAssumption(
        statement=value, rationale='Declared analytical boundary: ' + key,
        critical=True, assumption_id='ASM:WAT:' + key.upper() + ':v1',
        claim_ids=all_claims, source_ids=all_sources,
    )) for key, value in manifest['assumptions'].items()]
    contradictions = [primitive(ContradictionRecord(
        claim='Reference values are usable only within the stated transcription scope',
        conflicting_claim='Source mapping alone establishes publisher authentication',
        contradiction_id='CTR:WAT:SOURCE_BODY:v1', claim_ids=all_claims,
        source_ids=all_sources, dissent='Mapping 4/4 is not source authentication 4/4.',
    ))]
    return sources, claims, assumptions, contradictions


def _canonical_required_inputs(accounting: dict) -> list[str]:
    inputs = accounting['inputs']
    return [f"{inputs['hydrogen_mol']} mol H2", f"{inputs['oxygen_mol']} mol O2"]


def _canonical_request() -> tuple[dict, str, str]:
    """Return the complete generic request and identities from pinned request bytes."""
    raw = _read(REQUEST, 16384)
    request = parse_request(raw)
    return primitive(request.as_generic()), request.request_id, sha256(raw).hexdigest()


def _canonical_unknowns(manifest: dict) -> tuple[str, ...]:
    return tuple(manifest['unknowns']) + ('validated_quantum_kinetic_or_dynamic_solver',)


def _canonical_uncertainties(unknowns: tuple[str, ...]) -> list[ResearchUncertainty]:
    return [ResearchUncertainty(
        item=value, source='Declared reference limitation',
        impact='Not resolved by arithmetic verification',
    ) for value in unknowns]


def _canonical_decomposition(
        expected_claims: list[dict], expected_sources: list[dict],
        expected_assumptions: list[dict], expected_contradictions: list[dict],
) -> list[DecompositionNode]:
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
    links = {
        'claim_ids': tuple(x['claim_id'] for x in expected_claims),
        'source_ids': tuple(x['source_id'] for x in expected_sources),
        'assumption_ids': tuple(x['assumption_id'] for x in expected_assumptions),
        'contradiction_ids': tuple(x['contradiction_id'] for x in expected_contradictions),
    }
    graph = []
    parent = None
    for level, name, applicability in levels:
        node_id = 'NODE:WAT:' + level.upper() + ':v1'
        graph.append(DecompositionNode(node_id, level, name, parent, {
            'applicability': applicability, **links,
            'evidence_kind': 'REFERENCE_TRANSCRIPTION_ONLY',
            'publisher_body_authenticated': False,
        }, EvidenceState.SPECULATIVE))
        parent = node_id
    return graph


def _canonical_pathway(
        accounting: dict, assumptions: list[ResearchAssumption],
        uncertainties: list[ResearchUncertainty], unknowns: tuple[str, ...],
) -> CandidatePathway:
    return CandidatePathway(
        pathway_id='PATH:WAT:ANALYTICAL:v1',
        name='Existing-feedstock analytical endpoint',
        description='Reference accounting only; not a synthesis protocol or predicted reaction rate.',
        evidence_state=EvidenceState.SPECULATIVE,
        required_inputs=tuple(_canonical_required_inputs(accounting)),
        estimated_energy_j=None, estimated_cost_usd=None, equipment=(),
        assumptions=tuple(assumptions), uncertainties=tuple(uncertainties),
        blockers=unknowns,
    )


def validate_candidate_run(run: dict) -> None:
    """Recompute the closed Phase-1 candidate contract before publication.

    This validates a serialized run, not caller authority.  It intentionally
    cannot upgrade source authentication, scientific acceptance, or execution.
    """
    if not isinstance(run, dict):
        raise Phase1InputError('RUN_OBJECT_REQUIRED')
    closed_run = json.loads(encode(run))
    candidate = json.loads(encode(closed_run))
    digest = candidate.pop('run_sha256', None)
    if not isinstance(digest, str) or digest != sha256(encode(candidate)).hexdigest():
        raise Phase1InputError('RUN_PROVENANCE_MISMATCH')
    blueprint = candidate.pop('blueprint', None)
    if not isinstance(blueprint, dict):
        raise Phase1InputError('BLUEPRINT_REQUIRED')
    fingerprint = blueprint.pop('provenance_fingerprint', None)
    if not isinstance(fingerprint, str) or fingerprint != sha256(
            encode({'run': candidate, 'blueprint': blueprint})).hexdigest():
        raise Phase1InputError('BLUEPRINT_PROVENANCE_MISMATCH')
    if candidate.get('reference_raw_sha256') != REFERENCE_SHA256:
        raise Phase1InputError('REFERENCE_PROVENANCE_MISMATCH')
    trusted_revision = trusted_checkout_revision()
    if candidate.get('declared_code_revision') != trusted_revision:
        raise Phase1InputError('DECLARED_CODE_REVISION_NOT_TRUSTED_CHECKOUT')
    metadata = candidate.get('execution_metadata')
    direct = _execution_metadata(trusted_revision, 'DIRECT_LIBRARY_REPORTED')
    launcher = _execution_metadata(trusted_revision, 'ISOLATED_LAUNCHER_REPORTED')
    if metadata not in (direct, launcher):
        raise Phase1InputError('CANONICAL_EXECUTION_METADATA_MISMATCH')
    if 'launch_receipt' in candidate or 'authority' in metadata:
        raise Phase1InputError('LEGACY_OUTPUT_AUTHORITY_FORBIDDEN')

    reference_raw = _read(REFERENCE)
    if sha256(reference_raw).hexdigest() != REFERENCE_SHA256:
        raise Phase1InputError('CHECKED_REFERENCE_BYTES_MISMATCH')
    manifest = strict_json(reference_raw, max_bytes=65536)
    expected_sources, expected_claims, expected_assumptions, expected_contradictions = \
        _canonical_evidence(manifest)
    expected_request, expected_request_id, expected_request_sha256 = _canonical_request()
    if blueprint.get('request') != expected_request:
        raise Phase1InputError('CANONICAL_PINNED_REQUEST_MISMATCH')
    if candidate.get('request_id') != expected_request_id or \
            candidate.get('request_raw_sha256') != expected_request_sha256:
        raise Phase1InputError('PINNED_REQUEST_PROVENANCE_MISMATCH')

    sources = _unique_ids(candidate.get('source_ledger'), 'source_id', 'SRC')
    claims = _unique_ids(candidate.get('claim_ledger'), 'claim_id', 'CLM')
    if candidate['source_ledger'] != expected_sources:
        raise Phase1InputError('CANONICAL_SOURCE_LEDGER_MISMATCH')
    if candidate['claim_ledger'] != expected_claims:
        raise Phase1InputError('CANONICAL_CLAIM_LEDGER_MISMATCH')

    assumptions = _unique_ids(blueprint.get('assumptions'), 'assumption_id', 'ASM')
    contradictions = _unique_ids(blueprint.get('contradictions'), 'contradiction_id', 'CTR')
    if blueprint['assumptions'] != expected_assumptions:
        raise Phase1InputError('CANONICAL_ASSUMPTION_LEDGER_MISMATCH')
    if blueprint['contradictions'] != expected_contradictions:
        raise Phase1InputError('CANONICAL_CONTRADICTION_LEDGER_MISMATCH')

    graph = blueprint.get('decomposition_graph')
    if not isinstance(graph, list) or [n.get('level') for n in graph] != list(_LEVELS):
        raise Phase1InputError('EIGHT_TYPED_SCALE_LEVELS_REQUIRED')
    _unique_ids(graph, 'node_id', 'NODE')
    expected_graph = primitive(_canonical_decomposition(
        expected_claims, expected_sources, expected_assumptions, expected_contradictions))
    if graph != expected_graph:
        raise Phase1InputError('CANONICAL_DECOMPOSITION_GRAPH_MISMATCH')

    pathways = blueprint.get('pathways')
    path_ids = _unique_ids(pathways, 'pathway_id', 'PATH')
    if len(path_ids) != 1:
        raise Phase1InputError('ONE_BOUNDED_PATHWAY_REQUIRED')
    pathway = pathways[0]
    expected_unknowns = _canonical_unknowns(manifest)
    expected_uncertainties = _canonical_uncertainties(expected_unknowns)
    canonical_assumption_objects = [ResearchAssumption(**record) for record in expected_assumptions]
    expected_pathway = primitive(_canonical_pathway(
        candidate.get('reference_accounting'), canonical_assumption_objects,
        expected_uncertainties, expected_unknowns))
    if pathway != expected_pathway:
        raise Phase1InputError('CANONICAL_PATHWAY_MISMATCH')
    if blueprint.get('uncertainties') != primitive(expected_uncertainties) or \
            blueprint.get('missing_knowledge') != list(expected_unknowns) or \
            blueprint.get('evidence_state') != 'SPECULATIVE':
        raise Phase1InputError('CANONICAL_BLUEPRINT_UNKNOWNS_MISMATCH')

    ledger = candidate.get('resource_ledger')
    accounting = candidate.get('reference_accounting')
    if not isinstance(ledger, dict) or not isinstance(accounting, dict) or ledger.get('outputs') != accounting.get('outputs'):
        raise Phase1InputError('RESOURCE_ACCOUNTING_BINDING_MISMATCH')
    outputs = ledger['outputs']
    if ledger.get('units') != {'mass': 'g', 'amount': 'mol', 'heat': 'kJ per 1 mol reaction extent'}:
        raise Phase1InputError('RESOURCE_UNITS_MISMATCH')
    if ledger.get('boundary') != {'physical_device_present': False, 'minimum_electricity_kJ': None,
                                  'upstream_energy_kJ': None}:
        raise Phase1InputError('RESOURCE_BOUNDARY_MISMATCH')
    if outputs.get('minimum_electricity_kJ') is not None or outputs.get('upstream_energy_kJ') is not None:
        raise Phase1InputError('UNKNOWN_ENERGY_MUST_REMAIN_NULL')
    for key in ('water_mol', 'water_mass_g', 'total_input_mass_g',
                'total_output_and_remaining_mass_g', 'mass_residual_g',
                'heat_into_surroundings_kJ'):
        try:
            value = Decimal(outputs[key])
        except (KeyError, TypeError, ValueError):
            raise Phase1InputError('TYPED_FINITE_RESOURCE_REQUIRED:' + key) from None
        if not value.is_finite() or value < 0:
            raise Phase1InputError('NONFINITE_OR_NEGATIVE_RESOURCE:' + key)
    inputs = accounting.get('inputs')
    if not isinstance(inputs, dict):
        raise Phase1InputError('FEEDSTOCK_ACCOUNTING_REQUIRED')
    for key in ('hydrogen_mol', 'oxygen_mol', 'target_water_mol'):
        try:
            value = Decimal(inputs[key])
        except (KeyError, TypeError, ValueError):
            raise Phase1InputError('TYPED_FINITE_FEEDSTOCK_REQUIRED:' + key) from None
        if not value.is_finite() or value <= 0:
            raise Phase1InputError('NONFINITE_OR_NONPOSITIVE_FEEDSTOCK:' + key)
    if pathway.get('required_inputs') != _canonical_required_inputs(accounting):
        raise Phase1InputError('PATHWAY_INPUT_ACCOUNTING_BINDING_MISMATCH')
    replay = VishnuEngine().verify_water_accounting(reference_raw, encode(accounting))
    if not replay.passed:
        raise Phase1InputError('REPLAYED_ACCOUNTING_REJECTED:' + ';'.join(replay.errors))

    verification = candidate.get('verification')
    mahesh = candidate.get('mahesh_verification')
    gates = candidate.get('gates')
    if verification != primitive(asdict(replay)):
        raise Phase1InputError('VISHNU_REPLAY_MISMATCH')
    if not isinstance(mahesh, dict) or mahesh.get('decision') != 'ALLOW_SIMULATION' \
            or mahesh.get('physical_execution') is not False or not isinstance(mahesh.get('reason'), str) \
            or not mahesh['reason'].strip():
        raise Phase1InputError('BOUNDED_MAHESH_OUTCOME_REQUIRED')
    replay_mahesh = MaheshEngine().evaluate({
        'scope': candidate.get('scope'), 'request_id': candidate.get('request_id'),
        'physical_execution': False,
    })
    if not isinstance(replay_mahesh, SafetyDecision) or replay_mahesh.decision is not GovernanceDecision.ALLOW_SIMULATION \
            or replay_mahesh.reason != mahesh['reason']:
        raise Phase1InputError('MAHESH_REPLAY_MISMATCH')
    required_gates = {'phase1': 'IN_PROGRESS', 'source_bodies_authenticated': '0/4',
                      'vishnu_acceptance': 'NOT_GRANTED', 'mahesh': 'DIGITAL_ONLY',
                      'acceptance_state': 'NOT_ACCEPTED', 'independent_review': 'REQUIRED',
                      'promotions': 0, 'physical_execution': False,
                      'main_merge_authorized': False}
    if gates != required_gates:
        raise Phase1InputError('CLOSED_NON_ACCEPTANCE_GATES_REQUIRED')

    # One final canonical equality closes every container and nested schema.
    # This prevents a newly added key from silently becoming an authority even
    # when it is not yet known to one of the defense-in-depth checks above.
    expected_run = json.loads(encode(_build_unvalidated(
        _read(REQUEST, 16384), code_revision=trusted_revision,
        reference_raw=reference_raw)))
    if closed_run != expected_run:
        raise Phase1InputError('COMPLETE_CANONICAL_RUN_MISMATCH')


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


def _build_unvalidated(request_raw: bytes, *, code_revision: str,
                       reference_raw: bytes | None = None) -> dict:
    """Construct canonical bytes; callers must use :func:`build`."""
    if type(code_revision) is not str or re.fullmatch(r'[0-9a-f]{40}', code_revision) is None or code_revision == '0' * 40:
        raise Phase1InputError('EXACT_CODE_REVISION_REQUIRED')
    request = parse_request(request_raw)
    pinned_request_raw = _read(REQUEST, 16384)
    if sha256(request_raw).digest() != sha256(pinned_request_raw).digest():
        raise Phase1InputError('PINNED_REQUEST_BYTES_REQUIRED')
    raw = _read(REFERENCE) if reference_raw is None else reference_raw
    if type(raw) is not bytes or sha256(raw).hexdigest() != REFERENCE_SHA256:
        raise Phase1InputError('REFERENCE_BYTES_MISMATCH')
    manifest = strict_json(raw, max_bytes=65536)
    accounting = water_reference.evaluate(manifest)
    verification = VishnuEngine().verify_water_accounting(raw, encode(accounting))
    if not verification.passed:
        raise Phase1InputError('ACCOUNTING_REJECTED:' + ';'.join(verification.errors))
    mahesh_decision = MaheshEngine().evaluate({
        'scope': 'DIGITAL_REFERENCE_BLUEPRINT_CANDIDATE',
        'request_id': request.request_id,
        'physical_execution': False,
    })
    if not isinstance(mahesh_decision, SafetyDecision) or \
            mahesh_decision.decision is not GovernanceDecision.ALLOW_SIMULATION or \
            not isinstance(mahesh_decision.reason, str) or not mahesh_decision.reason.strip():
        raise Phase1InputError('MAHESH_SIMULATION_ONLY_DECISION_REQUIRED')
    sources, claims, canonical_assumptions, canonical_contradictions = _canonical_evidence(manifest)
    assumptions = [ResearchAssumption(**record) for record in canonical_assumptions]
    contradictions = [ContradictionRecord(**record) for record in canonical_contradictions]
    unknowns = _canonical_unknowns(manifest)
    uncertainties = _canonical_uncertainties(unknowns)
    graph = _canonical_decomposition(
        claims, sources, canonical_assumptions, canonical_contradictions)
    pathway = _canonical_pathway(accounting, assumptions, uncertainties, unknowns)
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
        'execution_metadata': _current_execution_metadata(code_revision),
        'reference_raw_sha256': sha256(raw).hexdigest(),
        'request_raw_sha256': sha256(request_raw).hexdigest(),
        'request_id': request.request_id,
        'source_ledger': sources, 'claim_ledger': claims,
        'resource_ledger': resource_ledger, 'reference_accounting': accounting,
        'verification': asdict(verification),
        'mahesh_verification': {
            'decision': mahesh_decision.decision.value,
            'reason': mahesh_decision.reason,
            'physical_execution': False,
        },
        'gates': {'phase1': 'IN_PROGRESS', 'source_bodies_authenticated': '0/4',
                  'vishnu_acceptance': 'NOT_GRANTED', 'mahesh': 'DIGITAL_ONLY',
                  'acceptance_state': 'NOT_ACCEPTED',
                  'independent_review': 'REQUIRED', 'promotions': 0,
                  'physical_execution': False, 'main_merge_authorized': False},
    }
    # Bind ALL canonical fields before constructing the validated object.
    fields_for_blueprint = dict(
        request=request.as_generic(), decomposition_graph=graph, pathways=[pathway],
        assumptions=assumptions, uncertainties=uncertainties, contradictions=contradictions,
        missing_knowledge=list(unknowns), evidence_state=EvidenceState.SPECULATIVE)
    body = primitive(fields_for_blueprint)
    fingerprint = sha256(encode({'run': payload, 'blueprint': body})).hexdigest()
    blueprint = BrahmaResearchBlueprint(**fields_for_blueprint,
                                        provenance_fingerprint=fingerprint)
    payload['blueprint'] = primitive(blueprint)
    payload['run_sha256'] = sha256(encode(payload)).hexdigest()
    return payload


def build(request_raw: bytes, *, code_revision: str,
          reference_raw: bytes | None = None) -> dict:
    """Build only when caller provenance matches the clean trusted checkout."""
    trusted_revision = trusted_checkout_revision()
    if code_revision != trusted_revision:
        raise Phase1InputError('CODE_REVISION_NOT_TRUSTED_CHECKOUT')
    payload = _build_unvalidated(
        request_raw, code_revision=trusted_revision, reference_raw=reference_raw)
    validate_candidate_run(payload)
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--request', type=Path, default=REQUEST)
    args = parser.parse_args()
    try:
        revision = trusted_checkout_revision()
        run = build(_read(args.request, 16384), code_revision=revision)
        print(encode(run).decode('utf-8'), end='')
        return 0
    except (OSError, ValueError, TypeError, subprocess.SubprocessError) as exc:
        print(json.dumps({'status': 'REJECT', 'reason': str(exc)}), file=__import__('sys').stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
