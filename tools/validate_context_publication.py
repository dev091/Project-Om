"""Validate a complete generated lookup bundle before publication.

Read-only. Does not repair data by relabelling old receipts, fetch credentials,
certify live agents, or authorize a release. Regenerate a failed bundle with the
existing om_context_reader audit against one immutable source snapshot.

Usage: python tools/validate_context_publication.py --bundle /tmp/context \
    --source-commit <40-character-snapshot>
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
from typing import Any

if __package__:
    from . import om_context_reader as reader
else:
    import om_context_reader as reader


class PublicationError(ValueError):
    def __init__(self, code: str, path: str = '') -> None:
        self.code, self.path = code, path
        super().__init__(code if not path else f'{code}: {path}')


def _read(root: Path, relative: str, limit: int) -> bytes:
    # Relative names are fixed by this module, not taken from the index.
    path = root
    for part in Path(relative).parts:
        path = path / part
        if path.is_symlink():
            raise PublicationError('BUNDLE_SYMLINK_REJECTED', relative)
    try:
        if not path.is_file():
            raise PublicationError('BUNDLE_FILE_UNAVAILABLE', relative)
        with path.open('rb') as stream:
            raw = stream.read(limit + 1)
    except OSError as exc:
        raise PublicationError('BUNDLE_FILE_UNAVAILABLE', relative) from exc
    if len(raw) > limit:
        raise PublicationError('BUNDLE_FILE_TOO_LARGE', relative)
    return raw


def _object(raw: bytes, name: str) -> dict[str, Any]:
    try:
        # The self-computed hash here is for strict parsing, not provenance.
        return reader.validate_blob(raw, len(raw), reader.blob_sha(raw))
    except reader.LookupFailure as exc:
        raise PublicationError(exc.code, name) from exc


def validate_bundle(bundle: Path, source_commit: str) -> dict[str, Any]:
    """Check snapshot coherence, complete source bytes and regenerated summaries.

    source_commit must come from a separately verified immutable Git read.
    This function checks the bundle itself; it does not contact GitHub and cannot
    prove the commit/path binding or that a moving branch is still current.
    """
    try:
        reader.require_ref(source_commit)
    except reader.LookupFailure as exc:
        raise PublicationError(exc.code, 'source_commit') from exc
    root = Path(bundle)
    if root.is_symlink():
        raise PublicationError('BUNDLE_SYMLINK_REJECTED', str(root))
    index_raw = _read(root, 'index.json', reader.MAX_RESPONSE_BYTES)
    index = _object(index_raw, 'index.json')
    if (index.get('schema') != 'om-context-index/v1'
            or index.get('repository') != reader.REPOSITORY):
        raise PublicationError('INVALID_INDEX', 'index.json')
    if index.get('source_commit') != source_commit:
        raise PublicationError('PUBLICATION_SNAPSHOT_MISMATCH', 'index.json')
    if index.get('all_passed') is not True:
        raise PublicationError('INDEX_NOT_VALIDATED', 'index.json')
    sources = index.get('sources')
    if type(sources) is not list or len(sources) != len(reader.STATE_PATHS):
        raise PublicationError('INCOMPLETE_SOURCE_SET', 'index.json')
    by_path = {}
    for item in sources:
        if type(item) is not dict or type(item.get('path')) is not str:
            raise PublicationError('INVALID_SOURCE_ENTRY', 'index.json')
        path = item['path']
        if path not in reader.STATE_PATHS or path in by_path:
            raise PublicationError('INCOMPLETE_OR_DUPLICATE_SOURCE_SET', path)
        by_path[path] = item
    verified = []
    for path in reader.STATE_PATHS:
        entry = by_path[path]
        name = Path(path).name
        summary_name = name + '.summary.json'
        if entry.get('source_commit') != source_commit:
            raise PublicationError('PUBLICATION_SNAPSHOT_MISMATCH', path)
        if (entry.get('integrity') != 'PASS' or entry.get('strict_json') != 'PASS'):
            raise PublicationError('SOURCE_NOT_VALIDATED', path)
        if entry.get('summary_file') != summary_name:
            raise PublicationError('SUMMARY_PATH_MISMATCH', path)
        digest = entry.get('sha256')
        if type(digest) is not str or re.fullmatch(r'[0-9a-f]{64}', digest) is None:
            raise PublicationError('INVALID_SOURCE_DIGEST', path)
        raw = _read(root, 'sources/' + name, reader.MAX_SOURCE_BYTES)
        try:
            obj = reader.validate_blob(raw, entry.get('bytes'), entry.get('git_blob_sha'))
        except reader.LookupFailure as exc:
            raise PublicationError(exc.code, path) from exc
        if hashlib.sha256(raw).hexdigest() != digest:
            raise PublicationError('SOURCE_SHA256_MISMATCH', path)
        receipt = {key: entry[key] for key in (
            'path', 'source_commit', 'git_blob_sha', 'bytes', 'sha256',
            'integrity', 'strict_json')}
        expected_summary = {**receipt, **reader.summary(obj)}
        summary_raw = _read(root, summary_name, reader.MAX_RESPONSE_BYTES)
        summary_obj = _object(summary_raw, summary_name)
        if summary_obj != expected_summary:
            raise PublicationError('SUMMARY_CONTENT_MISMATCH', summary_name)
        if summary_raw != reader.encode_bounded(expected_summary):
            raise PublicationError('SUMMARY_ENCODING_MISMATCH', summary_name)
        verified.append(receipt)
    return {
        'schema': 'om-context-publication-validation/v1',
        'status': 'PASS_BUNDLE_CONSISTENCY',
        'source_commit': source_commit,
        'index_sha256': hashlib.sha256(index_raw).hexdigest(),
        'source_files': len(verified),
        'source_bytes': sum(item['bytes'] for item in verified),
        'sources': verified,
        'scope': 'COMPLETE_BYTES_AND_INTERNAL_SNAPSHOT_COHERENCE_ONLY',
        'git_commit_path_binding_verified_by_this_command': False,
        'live_branch_freshness_verified_by_this_command': False,
        'independent_review': False,
        'phase1_certified': False,
        'authority_issued': False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', required=True, type=Path)
    parser.add_argument('--source-commit', required=True)
    args = parser.parse_args()
    try:
        result = validate_bundle(args.bundle, args.source_commit)
    except PublicationError as exc:
        print(json.dumps({'status': 'REJECT', 'code': exc.code, 'path': exc.path}))
        return 2
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
