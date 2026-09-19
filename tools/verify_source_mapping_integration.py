"""Verify the additive PR86/source-mapping integration without rewriting history.

No network, credentials, authority issuance or canonical-ledger writes.
The optional export is source material for inspection, not execution evidence.
"""
from __future__ import annotations
import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tarfile

BASE = '35475a9b28bc927ce6eaac77b399498294b2215e'
SOURCE = 'b444b09de754964258ed648af2b00657c398377c'
MANIFEST = 'validation/source-mapping-108-selection.json'
MANIFEST_HASH = 'c6e0422ef9f5cb09fb99bce879bca67a9e5c8e0c68a836535dd2489cc2e7b734'
SUPPORT = frozenset((MANIFEST, 'tools/verify_source_mapping_integration.py',
    'tests/test_source_mapping_integration.py', '.github/workflows/source-mapping-integration.yml',
    # Explicit support files from the reconciled PR88 audit, not arbitrary extras.
    'tools/verify_pr88_integration.py', 'tests/test_pr88_integration.py',
    '.github/workflows/pr88-integration-closure.yml', 'docs/pr88-completion-plan.md'))


def git(*args: str) -> bytes:
    return subprocess.check_output(['git', *args], timeout=60)


def tree(ref: str) -> dict[str, tuple[str, str, str]]:
    output = {}
    for row in git('ls-tree', '-rz', '--full-tree', ref).split(b'\0'):
        if row:
            meta, path = row.split(b'\t', 1)
            mode, kind, sha = meta.decode('ascii').split()
            output[path.decode('utf-8')] = (mode, kind, sha)
    return output


def check_layout(base, source, candidate, entries, support=SUPPORT):
    """Pure layout check; selected file bytes are separately authenticated below."""
    if any(candidate.get(p) != record for p, record in base.items()):
        raise ValueError('BASELINE_CHANGED_OR_DELETED')
    selected = {}
    for item in entries:
        path = item['path']
        if (type(path) is not str or path.startswith('/') or '\\' in path
                or any(x in ('', '.', '..') for x in path.split('/'))):
            raise ValueError('INVALID_SELECTED_PATH')
        if path in selected:
            raise ValueError('DUPLICATE_SELECTED_PATH')
        if path in base or any(path.startswith(p + '/') or p.startswith(path + '/') for p in base):
            raise ValueError('SELECTION_COLLISION')
        record = (item['mode'], 'blob', item['git_blob_sha1'])
        if record[0] != '100644' or source.get(path) != record:
            raise ValueError('SOURCE_IDENTITY_MISMATCH')
        if path in candidate and candidate[path] != record:
            raise ValueError('SELECTED_IDENTITY_MISMATCH')
        selected[path] = record
    extras = set(candidate) - set(base) - set(selected) - set(support)
    if extras:
        raise ValueError('UNREVIEWED_EXTRA_PATHS: ' + ', '.join(sorted(extras)))
    return sorted(set(selected) - set(candidate))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--export', action='store_true')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    head = git('rev-parse', 'HEAD').decode().strip()
    raw = git('show', head + ':' + MANIFEST)
    if hashlib.sha256(raw).hexdigest() != MANIFEST_HASH:
        raise ValueError('PINNED_SELECTION_HASH_MISMATCH')
    selection = json.loads(raw)
    entries = selection['entries']
    if len(entries) != 108 or selection['pr70']['head'] != SOURCE:
        raise ValueError('UNEXPECTED_SELECTION')
    base, source, candidate = tree(BASE), tree(SOURCE), tree(head)
    missing = check_layout(base, source, candidate, entries)
    overlay, verified = [], []
    bundle = tarfile.open(args.output / 'selected-sources.tar.gz', 'w:gz') if args.export else None
    try:
        for entry in entries:
            path = entry['path']
            data = git('cat-file', 'blob', entry['git_blob_sha1'])
            digest = hashlib.sha256(data).hexdigest()
            blob = hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
            if len(data) != entry['bytes'] or digest != entry['sha256'] or blob != entry['git_blob_sha1']:
                raise ValueError('SELECTED_BYTES_MISMATCH: ' + path)
            overlay.append({'path': path, 'mode': '100644', 'type': 'blob', 'sha': blob})
            verified.append({'path': path, 'bytes': len(data), 'sha256': digest, 'git_blob_sha1': blob})
            if bundle is not None:
                info = tarfile.TarInfo(path)
                info.size = len(data)
                info.mode = 0o644
                bundle.addfile(info, io.BytesIO(data))
    finally:
        if bundle is not None:
            bundle.close()
    if args.export:
        with (args.output / 'baseline.tar.gz').open('wb') as output:
            subprocess.run(['git', 'archive', '--format=tar.gz', BASE], stdout=output, check=True, timeout=60)
    (args.output / 'selection.json').write_bytes(raw)
    (args.output / 'overlay.json').write_text(json.dumps(overlay, indent=2) + '\n')
    receipt = {
        'schema': 'project-om.additive-integration-audit/v1',
        'head': head, 'tree': git('rev-parse', 'HEAD^{tree}').decode().strip(),
        'base': BASE, 'source': SOURCE, 'manifest_sha256': MANIFEST_HASH,
        'baseline_files_preserved': len(base), 'selected_count': len(entries),
        'selected_present': len(entries) - len(missing), 'missing': missing,
        'selected_bytes_verified': sum(e['bytes'] for e in verified),
        'selected_identities': verified,
        'status': 'PASS_ADDITIVE_INTEGRATION' if not missing else 'INCOMPLETE_PREPARATION_ONLY',
        'independent_review': False, 'phase1_certified': False,
        'external_source_bodies_authenticated_by_this_audit': 0,
    }
    (args.output / 'assembly.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps({k: v for k, v in receipt.items() if k not in ('missing', 'selected_identities')}))
    return 0 if not missing else 1


if __name__ == '__main__':
    raise SystemExit(main())
