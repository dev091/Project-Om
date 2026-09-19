"""Read immutable Git blobs, not size-limited Contents responses. No repository writes.

Audit covers byte integrity and strict JSON syntax; it does NOT certify scientific
claims, scheduler health, ledger authority, or Phase 1 completion.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import sys
from typing import Any

MAX_SOURCE_BYTES = 16 * 1024 * 1024
MAX_RESPONSE_BYTES = 16 * 1024
STATE_PATHS = tuple('research/operations/' + n for n in
                    ('execution-state.json', 'current-state.json', 'state.json'))
REPOSITORY = 'dev091/Project-Om'

class LookupFailure(ValueError):
    """A typed, fail-closed lookup failure, never an empty-project inference."""
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)

def require_ref(ref: str) -> None:
    if not isinstance(ref, str) or not re.fullmatch(r'[0-9a-f]{40}', ref):
        raise LookupFailure('IMMUTABLE_COMMIT_REQUIRED')

def require_path(path: str) -> None:
    if (not isinstance(path, str) or not path or path.startswith('/')
            or '\\' in path or any(p in ('', '.', '..') for p in path.split('/'))
            or any(ord(c) < 32 for c in path)):
        raise LookupFailure('INVALID_REPOSITORY_PATH')

def blob_sha(raw: bytes) -> str:
    return hashlib.sha1(b'blob ' + str(len(raw)).encode('ascii') + b'\0' + raw).hexdigest()

def unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out = {}
    for key, value in pairs:
        if key in out:
            raise LookupFailure('DUPLICATE_JSON_KEY')
        out[key] = value
    return out

def reject_constant(_: str) -> None:
    raise LookupFailure('NONFINITE_JSON_NUMBER')

def finite_float(text: str) -> float:
    result = float(text)
    if not math.isfinite(result):
        raise LookupFailure('NONFINITE_JSON_NUMBER')
    return result

def validate_blob(raw: bytes, expected_size: int, expected_sha: str) -> dict[str, Any]:
    if type(raw) is not bytes or type(expected_size) is not int or expected_size < 0:
        raise LookupFailure('INVALID_BLOB_METADATA')
    if not isinstance(expected_sha, str) or not re.fullmatch(r'[0-9a-f]{40}', expected_sha):
        raise LookupFailure('INVALID_BLOB_METADATA')
    if not raw:
        raise LookupFailure('BODY_UNAVAILABLE')
    if len(raw) > MAX_SOURCE_BYTES:
        raise LookupFailure('SOURCE_SIZE_LIMIT')
    if len(raw) != expected_size:
        raise LookupFailure('BYTE_COUNT_MISMATCH')
    if blob_sha(raw) != expected_sha:
        raise LookupFailure('GIT_BLOB_MISMATCH')
    try:
        obj = json.loads(raw.decode('utf-8'), object_pairs_hook=unique_object,
                         parse_constant=reject_constant, parse_float=finite_float)
    except UnicodeError as exc:
        raise LookupFailure('INVALID_UTF8') from exc
    except (json.JSONDecodeError, RecursionError, ValueError) as exc:
        if isinstance(exc, LookupFailure):
            raise
        raise LookupFailure('INVALID_JSON') from exc
    if not isinstance(obj, dict):
        raise LookupFailure('STATE_OBJECT_REQUIRED')
    return obj

def git(repo: Path, *args: str) -> bytes:
    try:
        result = subprocess.run(['git', '-C', str(repo), *args], capture_output=True,
                                check=True, timeout=60)
        return result.stdout
    except (OSError, subprocess.SubprocessError) as exc:
        raise LookupFailure('GIT_READ_FAILED') from exc

def read_state(repo: Path, ref: str, path: str) -> tuple[dict[str, Any], dict[str, Any], bytes]:
    require_ref(ref)
    require_path(path)
    if git(repo, 'cat-file', '-t', ref).strip() != b'commit':
        raise LookupFailure('IMMUTABLE_COMMIT_REQUIRED')
    entry = git(repo, 'ls-tree', '-z', ref, '--', path)
    try:
        records = entry.rstrip(b'\0').split(b'\0')
        if len(records) != 1 or not records[0]:
            raise LookupFailure('SOURCE_MISSING')
        meta, entry_path = records[0].split(b'\t', 1)
        mode, kind, sha = meta.decode('ascii').split()
        if entry_path.decode('utf-8') != path or kind != 'blob' or mode not in ('100644', '100755'):
            raise LookupFailure('REGULAR_FILE_REQUIRED')
        size = int(git(repo, 'cat-file', '-s', sha).strip())
    except (UnicodeError, ValueError) as exc:
        if isinstance(exc, LookupFailure):
            raise
        raise LookupFailure('INVALID_GIT_METADATA') from exc
    if not 0 <= size <= MAX_SOURCE_BYTES:
        raise LookupFailure('SOURCE_SIZE_LIMIT')
    raw = git(repo, 'cat-file', 'blob', sha)
    obj = validate_blob(raw, size, sha)
    receipt = {'path': path, 'source_commit': ref, 'git_blob_sha': sha,
               'bytes': size, 'sha256': hashlib.sha256(raw).hexdigest(),
               'integrity': 'PASS', 'strict_json': 'PASS'}
    return obj, receipt, raw

def type_name(value: Any) -> str:
    if value is None:
        return 'null'
    return {dict: 'object', list: 'array', str: 'string', bool: 'boolean',
            int: 'integer', float: 'number'}[type(value)]

def summary(obj: dict[str, Any]) -> dict[str, Any]:
    # No automatic selection between differently named ledgers.
    fields = {}
    for key, value in obj.items():
        item = {'type': type_name(value)}
        if isinstance(value, (dict, list, str)):
            item['length'] = len(value)
        if not isinstance(value, (dict, list)) and len(json.dumps(value)) <= 256:
            item['value'] = value
        fields[key] = item
    return {'fields': fields, 'scope': 'STRUCTURE_ONLY_NOT_LIVENESS_OR_AUTHORITY'}

def resolve_pointer(obj: Any, pointer: str) -> Any:
    if pointer == '':
        return obj
    if not isinstance(pointer, str) or not pointer.startswith('/'):
        raise LookupFailure('INVALID_JSON_POINTER')
    for token in pointer[1:].split('/'):
        if re.search(r'~(?![01])', token):
            raise LookupFailure('INVALID_JSON_POINTER')
        token = token.replace('~1', '/').replace('~0', '~')
        try:
            if isinstance(obj, dict):
                obj = obj[token]
            elif isinstance(obj, list) and re.fullmatch(r'0|[1-9][0-9]*', token):
                obj = obj[int(token)]
            else:
                raise LookupFailure('POINTER_NOT_FOUND')
        except (KeyError, IndexError, ValueError) as exc:
            raise LookupFailure('POINTER_NOT_FOUND') from exc
    return obj

def bounded_query(obj: dict[str, Any], pointer: str, offset: int = 0, limit: int = 10) -> dict[str, Any]:
    if type(offset) is not int or offset < 0 or type(limit) is not int or not 1 <= limit <= 100:
        raise LookupFailure('INVALID_PAGE')
    value = resolve_pointer(obj, pointer)
    total = len(value) if isinstance(value, (list, dict)) else 1
    if offset >= total and not (offset == 0 and total == 0):
        raise LookupFailure('OFFSET_OUT_OF_RANGE')
    if isinstance(value, dict):
        value = dict(list(value.items())[offset:offset + limit])
    elif isinstance(value, list):
        value = value[offset:offset + limit]
    end = min(total, offset + limit)
    result = {'pointer': pointer, 'offset': offset, 'total': total,
              'partial': offset != 0 or end < total,
              'next_offset': end if end < total else None, 'value': value}
    encode_bounded(result)
    return result

def encode_bounded(obj: Any) -> bytes:
    raw = (json.dumps(obj, ensure_ascii=True, indent=2, allow_nan=False) + '\n').encode('utf-8')
    if len(raw) > MAX_RESPONSE_BYTES:
        raise LookupFailure('RESPONSE_TOO_LARGE_USE_SMALLER_PAGE_OR_DEEPER_POINTER')
    return raw

def assert_fresh(index: dict[str, Any], ref: str, current_blobs: dict[str, str]) -> str:
    """Commit may advance for unrelated notes; all source blobs must still match."""
    require_ref(ref)
    if index.get('schema') != 'om-context-index/v1' or index.get('repository') != REPOSITORY:
        raise LookupFailure('INVALID_INDEX')
    require_ref(index.get('source_commit'))
    if index.get('all_passed') is not True:
        raise LookupFailure('INDEX_NOT_VALIDATED')
    sources = index.get('sources')
    if not isinstance(sources, list) or len(sources) != len(STATE_PATHS):
        raise LookupFailure('INCOMPLETE_SOURCE_SET')
    try:
        recorded = {x['path']: x['git_blob_sha'] for x in sources}
    except (KeyError, TypeError) as exc:
        raise LookupFailure('INVALID_INDEX') from exc
    if any(x.get('integrity') != 'PASS' or x.get('strict_json') != 'PASS' for x in sources):
        raise LookupFailure('INDEX_NOT_VALIDATED')
    if len(recorded) != len(sources) or set(recorded) != set(STATE_PATHS):
        raise LookupFailure('INCOMPLETE_SOURCE_SET')
    if current_blobs != recorded:
        raise LookupFailure('STALE_INDEX_REBUILD_REQUIRED')
    return 'SAME_COMMIT' if index.get('source_commit') == ref else 'SAME_SOURCE_BLOBS_AT_NEW_COMMIT'

def audit(repo: Path, ref: str, output: Path) -> dict[str, Any]:
    require_ref(ref)
    output.mkdir(parents=True, exist_ok=True)
    sources = []
    for path in STATE_PATHS:
        name = Path(path).name
        try:
            obj, receipt, raw = read_state(repo, ref, path)
            (output / 'sources').mkdir(exist_ok=True)
            (output / 'sources' / name).write_bytes(raw)
            report = {**receipt, **summary(obj)}
            (output / (name + '.summary.json')).write_bytes(encode_bounded(report))
            sources.append({**receipt, 'summary_file': name + '.summary.json'})
        except LookupFailure as exc:
            sources.append({'path': path, 'integrity': 'UNVERIFIED', 'error': exc.code})
    index = {'schema': 'om-context-index/v1', 'repository': REPOSITORY,
             'source_commit': ref, 'authority': 'NOT_SELECTED_USE_GOVERNED_CHECKPOINTS',
             'validation_scope': 'EXACT_BYTES_AND_JSON_NOT_SCIENTIFIC_OR_RUNTIME_HEALTH',
             'sources': sources, 'all_passed': all(x.get('strict_json') == 'PASS' for x in sources)}
    (output / 'index.json').write_bytes(encode_bounded(index))
    return index

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=Path('.'))
    parser.add_argument('--ref', required=True)
    parser.add_argument('--output', type=Path, default=Path('/tmp/om-context-audit'))
    parser.add_argument('--path', choices=STATE_PATHS)
    parser.add_argument('--pointer', default='')
    parser.add_argument('--offset', type=int, default=0)
    parser.add_argument('--limit', type=int, default=10)
    args = parser.parse_args()
    try:
        if args.path:
            obj, receipt, _ = read_state(args.repo, args.ref, args.path)
            result = {'source': receipt, 'query': bounded_query(obj, args.pointer, args.offset, args.limit)}
            sys.stdout.buffer.write(encode_bounded(result))
            return 0
        index = audit(args.repo, args.ref, args.output)
        sys.stdout.buffer.write(encode_bounded(index))
        return 0 if index['all_passed'] else 1
    except LookupFailure as exc:
        print(json.dumps({'status': 'LOOKUP_ERROR', 'code': exc.code}))
        return 2

if __name__ == '__main__':
    raise SystemExit(main())
