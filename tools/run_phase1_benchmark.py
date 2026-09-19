"""Cache-free launcher for the bounded Phase 1 benchmark.

Invoke this tracked source as ``python -I tools/run_phase1_benchmark.py``.
The parent verifies the checkout with an absolute trusted Git executable, creates
a fresh external cache, and performs a one-shot challenge/response over a private
inherited socket before the child imports repository code. Deterministic content
metadata is part of the hashed benchmark output; the random challenge is never
written to argv, the environment, or output.

This is a local integrity check, not provenance authentication or isolation from
a malicious process running as the same operating-system user. Exact-head
acceptance requires external repository/workflow evidence.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import runpy
import shutil
import socket
import stat
import struct
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
SELF = Path(__file__).resolve()
BENCHMARK = ROOT / 'src/brahma/phase1_benchmark.py'
_HANDOFF_FD = 198
_MAX_FRAME = 16384


class LauncherError(RuntimeError):
    pass


def _canonical(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=True, sort_keys=True,
                       separators=(',', ':'), allow_nan=False) + '\n').encode('utf-8')


def _trusted_git() -> Path:
    """Resolve Git outside caller PATH and require an executable regular file."""
    candidate = shutil.which('git', path=os.defpath)
    if candidate is None:
        raise LauncherError('TRUSTED_GIT_UNAVAILABLE')
    try:
        resolved = Path(candidate).resolve(strict=True)
        info = resolved.stat()
    except OSError as exc:
        raise LauncherError('TRUSTED_GIT_UNAVAILABLE') from exc
    if not stat.S_ISREG(info.st_mode) or not os.access(resolved, os.X_OK):
        raise LauncherError('TRUSTED_GIT_NOT_EXECUTABLE_REGULAR_FILE')
    return resolved


def _git_environment() -> dict[str, str]:
    return {'PATH': os.defpath, 'LC_ALL': 'C', 'LANG': 'C',
            'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': os.devnull}


def _git(git: Path, *arguments: str, text: bool = False) -> bytes | str:
    return subprocess.check_output(
        [str(git), '-C', str(ROOT), *arguments], text=text, timeout=10,
        env=_git_environment())


def _repository_bytecode_paths() -> tuple[str, ...]:
    found: set[str] = set()
    for directory, names, files in os.walk(ROOT, followlinks=False):
        here = Path(directory)
        if here == ROOT:
            names[:] = [name for name in names if name != '.git']
        for name in tuple(names):
            if name == '__pycache__':
                found.add((here / name).relative_to(ROOT).as_posix() + '/')
                names.remove(name)
        for name in files:
            if Path(name).suffix.lower() in {'.pyc', '.pyo'}:
                found.add((here / name).relative_to(ROOT).as_posix())
    return tuple(sorted(found))


def _verify_checkout() -> dict[str, str]:
    git = _trusted_git()
    top = Path(str(_git(git, 'rev-parse', '--show-toplevel', text=True)).strip()).resolve()
    if top != ROOT.resolve():
        raise LauncherError('TRUSTED_CHECKOUT_ROOT_MISMATCH')
    revision = str(_git(git, 'rev-parse', 'HEAD', text=True)).strip()
    tree = str(_git(git, 'rev-parse', 'HEAD^{tree}', text=True)).strip()
    if len(revision) != 40 or any(c not in '0123456789abcdef' for c in revision):
        raise LauncherError('TRUSTED_CHECKOUT_REVISION_UNAVAILABLE')
    if len(tree) != 40 or any(c not in '0123456789abcdef' for c in tree):
        raise LauncherError('TRUSTED_CHECKOUT_TREE_UNAVAILABLE')
    caches = _repository_bytecode_paths()
    if caches:
        raise LauncherError('REPOSITORY_BYTECODE_PRESENT:' + ','.join(caches))
    if _git(git, 'status', '--porcelain=v1', '--untracked-files=all'):
        raise LauncherError('TRUSTED_CHECKOUT_DIRTY')
    for path in (SELF, BENCHMARK):
        relative = path.relative_to(ROOT).as_posix()
        if _git(git, 'show', revision + ':' + relative) != path.read_bytes():
            raise LauncherError('EXECUTABLE_CHECKOUT_MISMATCH:' + relative)
    _git(git, 'cat-file', '-e', revision + '^{commit}')
    return {'revision': revision, 'tree': tree, 'git': str(git),
            'root': str(ROOT.resolve())}


def _outside_repository(path: Path) -> Path:
    resolved = path.resolve()
    try:
        resolved.relative_to(ROOT.resolve())
    except ValueError:
        return resolved
    raise LauncherError('PYTHON_CACHE_PREFIX_INSIDE_REPOSITORY')


def _repository_cache_namespace(cache: Path) -> Path:
    return cache.joinpath(*ROOT.resolve().parts[1:])


def _fresh_cache(path: Path, *, require_empty: bool = True) -> Path:
    resolved = _outside_repository(path)
    info = resolved.lstat()
    if not stat.S_ISDIR(info.st_mode) or resolved.is_symlink():
        raise LauncherError('FRESH_CACHE_DIRECTORY_REQUIRED')
    if info.st_uid != os.geteuid():
        raise LauncherError('FRESH_CACHE_OWNER_MISMATCH')
    if require_empty and any(resolved.iterdir()):
        raise LauncherError('FRESH_CACHE_NOT_EMPTY')
    if _repository_cache_namespace(resolved).exists():
        raise LauncherError('REPOSITORY_CACHE_NAMESPACE_NOT_FRESH')
    return resolved


def _metadata(checkout: dict[str, str]) -> dict[str, object]:
    """Describe deterministic content; this object is not an attestation."""
    body: dict[str, object] = {
        'schema': 'om-phase1-execution-metadata/v1',
        'authentication': 'NONE_OUTPUT_CANNOT_AUTHENTICATE_PROCESS',
        'reported_mode': 'ISOLATED_LAUNCHER_REPORTED',
        'reported_mode_is_authoritative': False,
        'external_acceptance_required': True,
        'declared_code_revision': checkout['revision'],
        'declared_tree': checkout['tree'],
        'repository_root_binding': 'GIT_TOPLEVEL_EQUALS_TRACKED_LAUNCHER_ROOT',
        'launcher_path': 'tools/run_phase1_benchmark.py',
        'launcher_sha256': hashlib.sha256(SELF.read_bytes()).hexdigest(),
        'benchmark_path': 'src/brahma/phase1_benchmark.py',
        'benchmark_sha256': hashlib.sha256(BENCHMARK.read_bytes()).hexdigest(),
        'reported_cache_policy': 'PARENT_CREATED_EMPTY_EXTERNAL_PREFIX',
        'python_isolated': True,
    }
    body['metadata_sha256'] = hashlib.sha256(_canonical(body)).hexdigest()
    return body


def _send_frame(channel: socket.socket, payload: object) -> None:
    raw = _canonical(payload)
    if len(raw) > _MAX_FRAME:
        raise LauncherError('HANDOFF_FRAME_TOO_LARGE')
    channel.sendall(struct.pack('!I', len(raw)) + raw)


def _recv_exact(channel: socket.socket, length: int) -> bytes:
    chunks = bytearray()
    while len(chunks) < length:
        part = channel.recv(length - len(chunks))
        if not part:
            raise LauncherError('HANDOFF_CHANNEL_CLOSED')
        chunks.extend(part)
    return bytes(chunks)


def _recv_frame(channel: socket.socket) -> object:
    length = struct.unpack('!I', _recv_exact(channel, 4))[0]
    if length <= 0 or length > _MAX_FRAME:
        raise LauncherError('INVALID_HANDOFF_FRAME')
    return json.loads(_recv_exact(channel, length))


def _child_channel() -> socket.socket | None:
    try:
        info = os.fstat(_HANDOFF_FD)
    except OSError:
        return None
    if not stat.S_ISSOCK(info.st_mode):
        raise LauncherError('INVALID_HANDOFF_DESCRIPTOR')
    return socket.socket(fileno=_HANDOFF_FD)


def _run_child(arguments: list[str], channel: socket.socket) -> int:
    if not sys.flags.isolated:
        raise LauncherError('ISOLATED_PYTHON_REQUIRED')
    message = _recv_frame(channel)
    if not isinstance(message, dict) or set(message) != {
            'cache', 'challenge', 'revision', 'tree'}:
        raise LauncherError('INVALID_PARENT_HANDOFF')
    challenge = message['challenge']
    if not isinstance(challenge, str) or len(challenge) != 64:
        raise LauncherError('INVALID_PARENT_CHALLENGE')
    try:
        challenge_bytes = bytes.fromhex(challenge)
    except ValueError as exc:
        raise LauncherError('INVALID_PARENT_CHALLENGE') from exc
    if len(challenge_bytes) != 32:
        raise LauncherError('INVALID_PARENT_CHALLENGE')
    expected_cache = _fresh_cache(Path(str(message['cache'])), require_empty=False)
    actual_cache = None if sys.pycache_prefix is None else Path(sys.pycache_prefix).resolve()
    if actual_cache != expected_cache:
        raise LauncherError('EXTERNAL_CACHE_PREFIX_MISMATCH')
    checkout = _verify_checkout()
    if message['revision'] != checkout['revision'] or message['tree'] != checkout['tree']:
        raise LauncherError('PARENT_CHECKOUT_BINDING_MISMATCH')
    metadata = _metadata(checkout)
    proof = hashlib.sha256(challenge_bytes + _canonical(metadata)).hexdigest()
    _send_frame(channel, {'proof': proof, 'metadata': metadata})
    go = _recv_frame(channel)
    expected_go = hashlib.sha256(challenge_bytes + b':GO').hexdigest()
    if go != {'go': expected_go}:
        raise LauncherError('PARENT_GO_PROOF_MISMATCH')
    if _repository_cache_namespace(expected_cache).exists():
        raise LauncherError('REPOSITORY_CACHE_CHANGED_BEFORE_IMPORT')
    sys.path.insert(0, str(ROOT))
    sys.argv = ['src.brahma.phase1_benchmark', *arguments]
    runpy.run_module(
        'src.brahma.phase1_benchmark', run_name='__main__', alter_sys=True,
        init_globals={'_PROJECT_OM_EXECUTION_METADATA': metadata})
    return 0


def _child_environment() -> dict[str, str]:
    env = {'PATH': os.defpath, 'LC_ALL': 'C', 'LANG': 'C',
           'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': os.devnull}
    if 'PYTHONHASHSEED' in os.environ:
        env['PYTHONHASHSEED'] = os.environ['PYTHONHASHSEED']
    return env


def _verify_output(raw: bytes, metadata: dict[str, object]) -> None:
    try:
        result = json.loads(raw)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise LauncherError('CHILD_OUTPUT_NOT_CANONICAL_JSON') from exc
    if not isinstance(result, dict) or result.get('execution_metadata') != metadata:
        raise LauncherError('EXPECTED_EXECUTION_METADATA_MISSING')
    if result.get('declared_code_revision') != metadata['declared_code_revision']:
        raise LauncherError('OUTPUT_REVISION_METADATA_MISMATCH')
    digest = result.pop('run_sha256', None)
    if digest != hashlib.sha256(_canonical(result)).hexdigest():
        raise LauncherError('OUTPUT_RUN_DIGEST_MISMATCH')


def _run_parent(arguments: list[str]) -> int:
    if not sys.flags.isolated:
        raise LauncherError('ISOLATED_PYTHON_REQUIRED')
    checkout = _verify_checkout()
    with tempfile.TemporaryDirectory(prefix='project-om-pycache-') as cache:
        cache_path = _fresh_cache(Path(cache))
        parent, child = socket.socketpair()
        challenge = os.urandom(32)
        command = [sys.executable, '-I', '-X',
                   'pycache_prefix=' + str(cache_path), str(SELF), *arguments]
        try:
            saved_handoff = os.dup(_HANDOFF_FD)
        except OSError:
            saved_handoff = None
        os.dup2(child.fileno(), _HANDOFF_FD, inheritable=True)
        try:
            process = subprocess.Popen(
                command, cwd=ROOT, env=_child_environment(), stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                pass_fds=(_HANDOFF_FD,))
        finally:
            if saved_handoff is None:
                os.close(_HANDOFF_FD)
            else:
                os.dup2(saved_handoff, _HANDOFF_FD, inheritable=True)
                os.close(saved_handoff)
        child.close()
        try:
            _send_frame(parent, {'cache': str(cache_path),
                                 'challenge': challenge.hex(),
                                 'revision': checkout['revision'],
                                 'tree': checkout['tree']})
            response = _recv_frame(parent)
            metadata = _metadata(checkout)
            expected_proof = hashlib.sha256(challenge + _canonical(metadata)).hexdigest()
            if response != {'proof': expected_proof, 'metadata': metadata}:
                raise LauncherError('CHILD_HANDOFF_PROOF_MISMATCH')
            _send_frame(parent, {'go': hashlib.sha256(challenge + b':GO').hexdigest()})
            stdout, stderr = process.communicate(timeout=120)
        except Exception as exc:
            process.kill()
            _stdout, child_error = process.communicate()
            detail = child_error.decode('utf-8', errors='replace').strip()
            raise LauncherError(
                'PARENT_CHILD_HANDOFF_FAILED:' + str(exc) +
                (':' + detail if detail else '')) from exc
        finally:
            parent.close()
        if process.returncode != 0:
            sys.stderr.buffer.write(stderr)
            return process.returncode
        _verify_output(stdout, metadata)
        sys.stdout.buffer.write(stdout)
        if stderr:
            sys.stderr.buffer.write(stderr)
        return 0


def main(arguments: list[str] | None = None) -> int:
    arguments = list(sys.argv[1:] if arguments is None else arguments)
    try:
        channel = _child_channel()
        if channel is not None:
            with channel:
                return _run_child(arguments, channel)
        return _run_parent(arguments)
    except (LauncherError, OSError, subprocess.SubprocessError,
            json.JSONDecodeError, ValueError) as exc:
        print(json.dumps({'status': 'REJECT', 'reason': str(exc)}, sort_keys=True),
              file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
