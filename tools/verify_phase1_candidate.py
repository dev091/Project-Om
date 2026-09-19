"""Read-only successor audit against reviewed PR89, not the original donor.

Historical exact-addition auditors stay unchanged. This checker binds intentional
new changes explicitly and proves all other PR89 files remain byte-identical.
It is a trusted-checkout diagnostic, not review/merge or source authority.
"""
from __future__ import annotations
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

BASE = 'b260c839bbe0c62ef8848c330a44b57a6d221557'
BASE_TREE = 'bcb128c197ee825a3410981167b98f11fdbbc34c'
CHANGED = frozenset({
    'src/brahma/core.py', 'src/vishnu/core.py',
    'tests/test_phase1_parallel_combined.py', 'validation/phase1-status.md',
})
ADDED = frozenset({
    'src/brahma/phase1_benchmark.py', 'src/vishnu/water_accounting.py',
    'benchmarks/phase1_safe_water_request.json', 'docs/phase1-benchmark-route.md',
    'research/cycles/2026-09-17-phase1-physics-review.md',
    'tests/test_phase1_benchmark_route.py', 'tests/test_context_publication.py',
    'tools/validate_context_publication.py', 'tools/verify_phase1_candidate.py',
    'tests/test_phase1_candidate.py', '.github/workflows/phase1-benchmark-closure.yml',
    # Reconciled existing PR90 preview/support paths; shared guard is counted once.
    '.github/workflows/phase1-closure.yml', 'benchmarks/phase1_water_request.json',
    'docs/phase1-closure-candidate.md', 'src/brahma/phase1.py',
    'src/vishnu/water_reference.py', 'tests/test_phase1_preview.py',
    'tests/test_phase1_successor.py', 'tools/verify_phase1_successor.py',
})


def check_delta(base: dict, candidate: dict, changed=CHANGED, added=ADDED) -> dict:
    if not set(changed) <= set(base) or set(added) & set(base):
        raise ValueError('INVALID_DELTA_DECLARATION')
    if set(base) - set(candidate):
        raise ValueError('BASE_FILE_DELETED')
    if set(candidate) - set(base) != set(added):
        raise ValueError('ADDITION_SET_MISMATCH')
    actual = {p for p in base if base[p] != candidate[p]}
    if actual != set(changed):
        raise ValueError('MODIFIED_SET_MISMATCH')
    for path in changed | added:
        mode, kind, oid = candidate[path]
        if mode != '100644' or kind != 'blob' or re.fullmatch('[0-9a-f]{40}', oid) is None:
            raise ValueError('REGULAR_BLOB_REQUIRED')
    return {'preserved_files': len(base) - len(changed),
            'modified_paths': sorted(changed), 'added_paths': sorted(added),
            'deleted_files': 0, 'unexpected_changes': 0}


def git(root: Path, *args: str) -> bytes:
    return subprocess.check_output(['git', '-C', str(root), *args], timeout=30)


def tree(root: Path, ref: str) -> dict:
    result = {}
    for row in git(root, 'ls-tree', '-rz', '--full-tree', ref).split(b'\0'):
        if row:
            metadata, path = row.split(b'\t', 1)
            result[path.decode('utf-8')] = tuple(metadata.decode('ascii').split())
    return result


def audit(root: Path, ref: str) -> dict:
    if type(ref) is not str or re.fullmatch('[0-9a-f]{40}', ref) is None:
        raise ValueError('EXACT_HEAD_REQUIRED')
    if git(root, 'rev-parse', 'HEAD').decode().strip() != ref:
        raise ValueError('CHECKOUT_HEAD_MISMATCH')
    git(root, 'merge-base', '--is-ancestor', BASE, ref)
    if git(root, 'rev-parse', BASE + '^{tree}').decode().strip() != BASE_TREE:
        raise ValueError('BASE_TREE_MISMATCH')
    base, candidate = tree(root, BASE), tree(root, ref)
    result = check_delta(base, candidate)
    paths = []
    for path in sorted(CHANGED | ADDED):
        raw = git(root, 'cat-file', 'blob', candidate[path][2])
        if raw != (root / path).read_bytes():
            raise ValueError('WORKTREE_BYTES_MISMATCH:' + path)
        paths.append({'path': path, 'before_blob': base.get(path, (None,None,None))[2],
                      'after_blob': candidate[path][2], 'bytes': len(raw),
                      'sha256': sha256(raw).hexdigest()})
    git(root, 'diff', '--exit-code', ref)
    git(root, 'diff', '--cached', '--exit-code')
    return {'schema': 'om-phase1-successor-delta/v1', 'head': ref,
            'tree': git(root, 'rev-parse', ref + '^{tree}').decode().strip(),
            'base': BASE, 'base_tree': BASE_TREE, **result, 'changes': paths,
            'status': 'PASS_DECLARED_SUCCESSOR_DELTA', 'independent_review': False,
            'authority_issued': False, 'source_authentication_performed': False}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=Path('.'))
    parser.add_argument('--ref', required=True)
    args = parser.parse_args()
    try:
        result = audit(args.repo, args.ref)
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        print(json.dumps({'status':'FAIL','error':str(exc)}))
        raise SystemExit(2)
    print(json.dumps(result,sort_keys=True,indent=2))
