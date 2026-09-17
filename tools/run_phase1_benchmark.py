"""Cache-free authoritative launcher for the bounded Phase 1 benchmark.

Invoke this tracked source as ``python -I tools/run_phase1_benchmark.py``.
The parent scans the worktree before any repository import, then starts an
isolated child interpreter whose cache lookup and writes use a fresh directory
outside the repository.  The benchmark module repeats the checks after import.
"""
from __future__ import annotations

import os
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
SELF = Path(__file__).resolve()
_CHILD = '--cache-isolated-child'


class LauncherError(RuntimeError):
    pass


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


def _verify_checkout() -> str:
    top = Path(subprocess.check_output(
        ['git', '-C', str(ROOT), 'rev-parse', '--show-toplevel'],
        text=True, timeout=10).strip()).resolve()
    if top != ROOT.resolve():
        raise LauncherError('TRUSTED_CHECKOUT_ROOT_MISMATCH')
    revision = subprocess.check_output(
        ['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], text=True,
        timeout=10).strip()
    if len(revision) != 40 or any(c not in '0123456789abcdef' for c in revision):
        raise LauncherError('TRUSTED_CHECKOUT_REVISION_UNAVAILABLE')
    caches = _repository_bytecode_paths()
    if caches:
        raise LauncherError('REPOSITORY_BYTECODE_PRESENT:' + ','.join(caches))
    status = subprocess.check_output(
        ['git', '-C', str(ROOT), 'status', '--porcelain=v1',
         '--untracked-files=all'], timeout=10)
    if status:
        raise LauncherError('TRUSTED_CHECKOUT_DIRTY')
    tracked = subprocess.check_output(
        ['git', '-C', str(ROOT), 'show',
         revision + ':tools/run_phase1_benchmark.py'], timeout=10)
    if tracked != SELF.read_bytes():
        raise LauncherError('AUTHORITY_LAUNCHER_CHECKOUT_MISMATCH')
    return revision


def _outside_repository(path: Path) -> Path:
    resolved = path.resolve()
    try:
        resolved.relative_to(ROOT.resolve())
    except ValueError:
        return resolved
    raise LauncherError('PYTHON_CACHE_PREFIX_INSIDE_REPOSITORY')


def _run_child(arguments: list[str]) -> int:
    if not sys.flags.isolated:
        raise LauncherError('ISOLATED_PYTHON_REQUIRED')
    if len(arguments) < 2 or arguments[0] != _CHILD:
        raise LauncherError('CACHE_CHILD_ARGUMENT_REQUIRED')
    expected = _outside_repository(Path(arguments[1]))
    actual = None if sys.pycache_prefix is None else Path(sys.pycache_prefix).resolve()
    if actual != expected:
        raise LauncherError('EXTERNAL_CACHE_PREFIX_MISMATCH')
    _verify_checkout()
    sys.path.insert(0, str(ROOT))
    sys.argv = ['src.brahma.phase1_benchmark', *arguments[2:]]
    runpy.run_module('src.brahma.phase1_benchmark', run_name='__main__', alter_sys=True)
    return 0


def main(arguments: list[str] | None = None) -> int:
    arguments = list(sys.argv[1:] if arguments is None else arguments)
    try:
        if arguments and arguments[0] == _CHILD:
            return _run_child(arguments)
        if not sys.flags.isolated:
            raise LauncherError('ISOLATED_PYTHON_REQUIRED')
        _verify_checkout()
        with tempfile.TemporaryDirectory(prefix='project-om-pycache-') as cache:
            cache_path = _outside_repository(Path(cache))
            command = [sys.executable, '-I', '-X',
                       'pycache_prefix=' + str(cache_path), str(SELF),
                       _CHILD, str(cache_path), *arguments]
            return subprocess.run(command, cwd=ROOT, check=False).returncode
    except (LauncherError, OSError, subprocess.SubprocessError) as exc:
        print(json.dumps({'status': 'REJECT', 'reason': str(exc)}, sort_keys=True),
              file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
