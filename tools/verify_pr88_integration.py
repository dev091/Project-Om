#!/usr/bin/env python3
"""Read-only, exact-Git integration audit. Not release or publisher authority.

Run from an inspected, trusted checkout. This is not an untrusted-code sandbox.
No network requests, canonical ledger writes, physical actions or promotions.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict
from hashlib import sha1, sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys

BASE = '35475a9b28bc927ce6eaac77b399498294b2215e'
SOURCE = 'b444b09de754964258ed648af2b00657c398377c'
SELECTION = '6ea2fa2a1c8563a19e5ba20d1b55cc6c02eb227f'
SELECTION_SHA256 = 'c6e0422ef9f5cb09fb99bce879bca67a9e5c8e0c68a836535dd2489cc2e7b734'
HELPER_PATHS = frozenset({
    'tools/verify_pr88_integration.py', 'tests/test_pr88_integration.py',
    '.github/workflows/pr88-integration-closure.yml', 'docs/pr88-completion-plan.md',
    # Preserve the parallel PR87 audit lineage in this one review candidate.
    '.github/workflows/source-mapping-integration.yml',
    'tools/verify_source_mapping_integration.py',
    'tests/test_source_mapping_integration.py',
    'validation/source-mapping-108-selection.json',
})
GOLDEN = 'research/cycles/2026-09-10-water-reference-output.json'
WATER = 'benchmarks/water_reference.json'
RIGHTS = ('research/operations/cycles/20260914T215606Z-cycle111-artifacts/'
          'source_mapping/source-rights-ledger.snapshot.json')
ENVELOPE = ('research/operations/cycles/20260914T024049Z-cycle93-artifacts/'
            'archive_free_remediation/envelope.json')
MAPPING = ('research/operations/cycles/20260915T090428Z-cycle121-artifacts/'
           'source_mapping_v9/shared-key-mapping.v9.json')
MAX_BLOB = 4 * 1024 * 1024


class IntegrationError(ValueError):
    """A failed check, never converted into an approval."""


def require_sha(value: object) -> str:
    if type(value) is not str or re.fullmatch(r'[0-9a-f]{40}', value) is None:
        raise IntegrationError('IMMUTABLE_GIT_ID_REQUIRED')
    return value


def require_path(value: object) -> str:
    if (type(value) is not str or not value or value.startswith('/')
            or '\\' in value or any(p in ('', '.', '..') for p in value.split('/'))
            or any(ord(c) < 32 or ord(c) == 127 for c in value)):
        raise IntegrationError('INVALID_REPOSITORY_PATH')
    return value


def git(repo: Path, *args: str) -> bytes:
    env = {**os.environ, 'GIT_NO_REPLACE_OBJECTS': '1'}
    try:
        return subprocess.run(['git', '-C', str(repo), *args], env=env,
                              check=True, capture_output=True, timeout=60).stdout
    except (OSError, subprocess.SubprocessError) as exc:
        raise IntegrationError('GIT_READ_FAILED') from exc


def strict_json(raw: bytes) -> dict:
    if type(raw) is not bytes or not 0 < len(raw) <= MAX_BLOB:
        raise IntegrationError('INVALID_JSON_BYTES')
    def pairs(items):
        out = {}
        for k, v in items:
            if k in out:
                raise IntegrationError('DUPLICATE_JSON_KEY')
            out[k] = v
        return out
    def reject(_):
        raise IntegrationError('NON_INTEGER_JSON_NUMBER')
    try:
        obj = json.loads(raw.decode('utf-8'), object_pairs_hook=pairs,
                         parse_constant=reject, parse_float=reject)
    except (UnicodeError, ValueError, RecursionError) as exc:
        if isinstance(exc, IntegrationError):
            raise
        raise IntegrationError('INVALID_JSON') from exc
    if type(obj) is not dict:
        raise IntegrationError('JSON_OBJECT_REQUIRED')
    return obj


def blob_digest(raw: bytes) -> str:
    return sha1(b'blob ' + str(len(raw)).encode('ascii') + b'\0' + raw).hexdigest()


def read_blob(repo: Path, oid: str) -> bytes:
    require_sha(oid)
    if git(repo, 'cat-file', '-t', oid).strip() != b'blob':
        raise IntegrationError('BLOB_REQUIRED')
    size = int(git(repo, 'cat-file', '-s', oid))
    if size < 0 or size > MAX_BLOB:
        raise IntegrationError('BLOB_TOO_LARGE')
    raw = git(repo, 'cat-file', 'blob', oid)
    if len(raw) != size or blob_digest(raw) != oid:
        raise IntegrationError('BLOB_IDENTITY_MISMATCH')
    return raw


def tree(repo: Path, commit: str) -> dict[str, tuple[str, str]]:
    require_sha(commit)
    if git(repo, 'cat-file', '-t', commit).strip() != b'commit':
        raise IntegrationError('COMMIT_REQUIRED')
    entries = {}
    for line in git(repo, 'ls-tree', '-r', '-z', '--full-tree', commit).split(b'\0'):
        if not line:
            continue
        meta, raw_path = line.split(b'\t', 1)
        mode, kind, oid = meta.decode('ascii').split()
        path = require_path(raw_path.decode('utf-8'))
        require_sha(oid)
        if path in entries or kind != 'blob' or mode not in ('100644', '100755'):
            raise IntegrationError('REGULAR_UNIQUE_BLOBS_REQUIRED')
        entries[path] = (mode, oid)
    return entries


def selected_entries(document: dict, expected_count: int = 108) -> dict[str, dict]:
    if type(document) is not dict or type(document.get('entries')) is not list:
        raise IntegrationError('SELECTION_ENTRIES_REQUIRED')
    entries = document['entries']
    if type(expected_count) is not int or expected_count < 1 or len(entries) != expected_count:
        raise IntegrationError('SELECTION_COUNT_MISMATCH')
    result = {}
    keys = {'path', 'mode', 'bytes', 'git_blob_sha1', 'sha256'}
    for entry in entries:
        if type(entry) is not dict or any(type(k) is not str for k in entry):
            raise IntegrationError('INVALID_SELECTION_ENTRY')
        if set(entry) != keys:
            raise IntegrationError('SELECTION_SCHEMA_MISMATCH')
        path = require_path(entry['path'])
        require_sha(entry['git_blob_sha1'])
        if (type(entry['mode']) is not str or entry['mode'] != '100644'
                or type(entry['bytes']) is not int or not 0 <= entry['bytes'] <= MAX_BLOB
                or type(entry['sha256']) is not str
                or re.fullmatch(r'[0-9a-f]{64}', entry['sha256']) is None):
            raise IntegrationError('INVALID_SELECTION_METADATA')
        if path in result:
            raise IntegrationError('DUPLICATE_SELECTION_PATH')
        result[path] = entry
    return result


def check_trees(base: dict, source: dict, target: dict, selected: dict,
                allowed_additions: frozenset[str] = frozenset()) -> dict:
    if set(base) & set(selected):
        raise IntegrationError('SELECTED_PATH_COLLIDES_WITH_BASE')
    changed = [p for p, identity in base.items() if target.get(p) != identity]
    if changed:
        raise IntegrationError('BASE_FILE_CHANGED_OR_DELETED: ' + changed[0])
    additions = set(target) - set(base)
    if set(selected) - additions:
        raise IntegrationError('SELECTED_PATH_MISSING')
    if additions - set(selected) - allowed_additions:
        raise IntegrationError('UNEXPECTED_ADDITION')
    for path, e in selected.items():
        expected = (e['mode'], e['git_blob_sha1'])
        if source.get(path) != expected:
            raise IntegrationError('DONOR_IDENTITY_MISMATCH: ' + path)
        if target.get(path) != expected:
            raise IntegrationError('TARGET_IDENTITY_MISMATCH: ' + path)
    return {'preserved_base_files': len(base), 'selected_additions': len(selected),
            'additional_audit_files': sorted(additions - set(selected)),
            'modified_or_deleted_base_files': 0, 'unexpected_additions': 0}


def verify(repo: Path, target: str) -> dict:
    require_sha(target)
    base, donor, actual = tree(repo, BASE), tree(repo, SOURCE), tree(repo, target)
    git(repo, 'merge-base', '--is-ancestor', BASE, target)
    raw_selection = read_blob(repo, SELECTION)
    if sha256(raw_selection).hexdigest() != SELECTION_SHA256:
        raise IntegrationError('SELECTION_SHA256_MISMATCH')
    doc = strict_json(raw_selection)
    if doc.get('pr70', {}).get('head') != SOURCE:
        raise IntegrationError('SELECTION_DONOR_MISMATCH')
    entries = selected_entries(doc)
    results = check_trees(base, donor, actual, entries, HELPER_PATHS)
    verified = []
    for path in sorted(entries):
        e = entries[path]
        raw = read_blob(repo, actual[path][1])
        if len(raw) != e['bytes'] or sha256(raw).hexdigest() != e['sha256']:
            raise IntegrationError('SELECTED_CONTENT_MISMATCH: ' + path)
        verified.append(e)
    return {
        'schema': 'om-pr88-integration-audit/v1', 'target_commit': target,
        'target_tree': git(repo, 'rev-parse', target + '^{tree}').decode().strip(),
        'base_commit': BASE, 'donor_commit': SOURCE, 'selection_blob': SELECTION,
        'selection_sha256': SELECTION_SHA256, **results,
        'selected_full_bytes_verified': sum(e['bytes'] for e in verified),
        'selection_receipts_sha256': sha256(json.dumps(verified, sort_keys=True,
                                       separators=(',', ':')).encode()).hexdigest(),
        'result': 'PASS_EXACT_ADDITIONS_AND_BASE_PRESERVATION',
        'independent_review': False, 'release_authority': False,
    }


def operational_checks(repo: Path, target: str) -> dict:
    """Execute the inspected existing mapping and water code on this exact tree."""
    if git(repo, 'rev-parse', 'HEAD').decode().strip() != target:
        raise IntegrationError('CHECKOUT_HEAD_MISMATCH')
    git(repo, 'diff', '--exit-code', '--quiet', target)
    git(repo, 'diff', '--cached', '--exit-code', target)
    t = tree(repo, target)
    def read(path):
        if path not in t:
            raise IntegrationError('REQUIRED_PATH_MISSING: ' + path)
        return read_blob(repo, t[path][1])
    # Import only after byte-level verification of all selected files and base.
    sys.path.insert(0, str(repo.resolve()))
    from src.council.source_mapping import validate_mapping
    decision = asdict(validate_mapping(read(MAPPING), water_reference_raw=read(WATER),
                                       envelope_raw=read(ENVELOPE), rights_raw=read(RIGHTS)))
    if decision['accepted_mappings'] != 4 or decision['source_bodies_authenticated'] != 0:
        raise IntegrationError('MAPPING_BOUNDARY_CHANGED')
    water_runs = []
    golden = read(GOLDEN)
    for seed in (0, 1):
        result = subprocess.run([sys.executable, '-m', 'src.simulation.water_reference',
                                 '--manifest', WATER], cwd=repo,
                                env={**os.environ, 'PYTHONHASHSEED': str(seed)},
                                capture_output=True, timeout=60, check=False)
        if result.returncode != 0 or result.stderr or result.stdout != golden:
            raise IntegrationError('WATER_REPLAY_MISMATCH')
        water_runs.append({'seed': seed, 'bytes': len(result.stdout),
                           'sha256': sha256(result.stdout).hexdigest(), 'golden_match': True})
    rights = strict_json(read(RIGHTS))
    blockers = [{'source_id': s['source_id'], 'url': s['canonical_url'],
                 'stored_retention_disposition': s['private_repository_full_body_retention'],
                 'stored_authentication_disposition': s['disposition']}
                for s in rights['sources']]
    git(repo, 'diff', '--exit-code', '--quiet', target)
    git(repo, 'diff', '--cached', '--exit-code', target)
    return {'mapping_execution': decision, 'water_replays': water_runs,
            'source_blockers_from_historical_rights_snapshot': blockers,
            'rights_rechecked_live': False, 'tracked_checkout_unchanged': True,
            'physical_execution': False}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=Path('.'))
    parser.add_argument('--ref', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--operational-checks', action='store_true')
    args = parser.parse_args()
    # Reports must never overwrite tracked files, even on a failing audit.
    args.output = args.output.resolve()
    if args.output == args.repo.resolve() or args.repo.resolve() in args.output.parents:
        parser.error('output must be outside the repository checkout')
    try:
        report = verify(args.repo, args.ref)
        if args.operational_checks:
            report.update(operational_checks(args.repo, args.ref))
    except (IntegrationError, OSError, ValueError, subprocess.SubprocessError) as exc:
        report = {'result': 'FAIL', 'error': str(exc), 'release_authority': False}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(report, ensure_ascii=True, sort_keys=True, indent=2, allow_nan=False) + '\n'
    args.output.write_text(text, encoding='utf-8')
    print(text, end='')
    return 0 if report['result'].startswith('PASS_') else 1


if __name__ == '__main__':
    raise SystemExit(main())
