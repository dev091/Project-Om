#!/usr/bin/env python3
"""Cycle 101 v6 bounded, exact-typed, descriptor-pinned authority join.

The production authority boundary is a fixed Git object database and Git
plumbing. Local files and synthetic fixtures are explicitly non-authority.
"""

from __future__ import annotations

import copy
import decimal
import errno
import hashlib
import json
import math
import os
import socket
import stat
import subprocess
import sys
import tempfile
import threading
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parent
INDEX_PATH = ROOT / "repository-authority-index.v7.json"
AUTH_PATH = ROOT / "authority-join.v7.json"
RIGHTS_PATH = ROOT / "rights-matrix.v7.json"
CASES_PATH = ROOT / "cases.v7.json"
PRODUCTION_GIT_DIR = ROOT / ".repository-object-db"
OPS_HEAD = "608b829720a7a1a611c83f909871f959a2016ee4"
LOWER_HEX = frozenset("0123456789abcdef")
ASCII_DRIVE_LETTERS = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz")
JSON_MAX_BYTES = 262_144
JSON_MAX_DEPTH = 128
JSON_MAX_NODES = 20_000
JSON_MAX_CONTAINER_WIDTH = 4_096
JSON_MAX_NUMBER_DIGITS = 256
JSON_MAX_ABS_EXPONENT = 308
GIT_CONFIG_MAX_BYTES = 1_048_576
GIT_METADATA_MAX_ENTRIES = 100_000
TRUSTED_GIT = Path("/usr/local/bin/git")
TRUSTED_GIT_BYTES = 19_135_768
TRUSTED_GIT_SHA256 = "2dae8066ef4d6a926561b4b0eaca7b458d4f5b56bb83760656e6baa7fc3e974f"

SOURCES = {
    "SRC-WAT-001": "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2",
    "SRC-WAT-002": "https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740",
    "SRC-WAT-003": "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447",
    "SRC-WAT-007": "https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf",
}
BODIES = {"SB-001", "SB-002", "SB-003", "SB-004"}
EXPECTED_RECORDS = {
    "REPO-WATER-REFERENCE": {"record_id":"REPO-WATER-REFERENCE","commit":"ad4f55ca571ffc5f08d68ed647dc33a57a35d058","path":"benchmarks/water_reference.json","mode":"100644","object_type":"blob","git_blob":"7d58dd94c81368396115dd7de4c29222291778ca","bytes":5498,"sha256":"a129fed47b37e03553ec113423fb279302d7e70c5d676d64d6ffa5594560256e","namespace":"SRC-WAT"},
    "REPO-CYCLE93-ENVELOPE": {"record_id":"REPO-CYCLE93-ENVELOPE","commit":"1d1c978ecece12b510c8cb4234f266edb3555d87","path":"research/operations/cycles/20260914T024049Z-cycle93-artifacts/archive_free_remediation/envelope.json","mode":"100644","object_type":"blob","git_blob":"415b06ced9975eb68f5c6ff36593194d5c38c357","bytes":32075,"sha256":"05074ba95222c1ae41556c5afc7fbe5f9e88885df64201bcb1c915032c8d9f7a","namespace":"SB"},
}
EXPECTED_EVIDENCE = {
    "NIST-EV-C96-001": ("https://www.nist.gov/open/license", "SRD_MAY_BE_COPYRIGHTED_OR_LICENSED"),
    "NIST-EV-C96-002": ("https://www.nist.gov/copyrights-disclaimers", "MARKED_COPYRIGHT_EXCLUDED_FROM_GENERAL_PUBLIC_INFORMATION_STATEMENT"),
    "NIST-EV-C96-003": ("https://www.nist.gov/nist-research-library/journal-research-volume-6", "ROSSINI_LISTED_EMPLOYMENT_AND_POLICY_APPLICABILITY_NOT_ESTABLISHED"),
    "NIST-EV-C96-004": (SOURCES["SRC-WAT-001"], "SRD69_RIGHTS_NOTICE_OBSERVED_WATER"),
    "NIST-EV-C96-005": (SOURCES["SRC-WAT-002"], "SRD69_RIGHTS_NOTICE_OBSERVED_HYDROGEN"),
    "NIST-EV-C96-006": (SOURCES["SRC-WAT-003"], "SRD69_RIGHTS_NOTICE_OBSERVED_OXYGEN"),
}


class ContractError(ValueError):
    """Typed deterministic contract rejection."""


class AuthorityUnavailable(ContractError):
    """Typed fail-stop absence of the fixed repository authority boundary."""


def require_type(value: Any, exact_type: type, label: str) -> Any:
    if type(value) is not exact_type:
        raise ContractError(f"{label} must be exact {exact_type.__name__}")
    return value


def s(value: Any, label: str) -> str:
    return require_type(value, str, label)


def b(value: Any, label: str) -> bool:
    return require_type(value, bool, label)


def i(value: Any, label: str, minimum: int = 0) -> int:
    value = require_type(value, int, label)
    if value < minimum:
        raise ContractError(f"{label} below minimum")
    return value


def obj(value: Any, keys: set[str], label: str) -> dict[str, Any]:
    require_type(value, dict, label)
    # Validate key types before set arithmetic or sorting.  Python otherwise
    # leaks a process-dependent TypeError while sorting heterogeneous keys.
    for key in value:
        s(key, f"{label} key")
    actual = set(value)
    if actual != keys:
        raise ContractError(f"{label} schema mismatch missing={sorted(keys-actual)} unknown={sorted(actual-keys)}")
    return value


def arr(value: Any, label: str) -> list[Any]:
    return require_type(value, list, label)


def nullable_string(value: Any, label: str) -> None:
    if value is not None:
        s(value, label)


def exact_lower_hex(value: Any, length: int, label: str) -> str:
    value = s(value, label)
    if len(value) != length or any(ch not in LOWER_HEX for ch in value):
        raise ContractError(f"{label} must be exactly {length} lowercase hexadecimal characters")
    return value


def indexed(value: Any, key: str, label: str) -> dict[str, dict[str, Any]]:
    rows = arr(value, label)
    out: dict[str, dict[str, Any]] = {}
    for pos, row in enumerate(rows):
        require_type(row, dict, f"{label}[{pos}]")
        rid = s(row.get(key), f"{label}[{pos}].{key}")
        if rid in out:
            raise ContractError(f"duplicate {label} {rid}")
        out[rid] = row
    return out


def git_blob(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def load_json(path: Path) -> dict[str, Any]:
    def reject_duplicate_members(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        out: dict[str, Any] = {}
        for key, value in pairs:
            if key in out:
                raise ContractError(f"duplicate JSON member rejected: {key}")
            out[key] = value
        return out

    def reject_constant(token: str) -> None:
        raise ContractError(f"non-finite JSON constant rejected: {token}")

    def bounded_integer(token: str) -> int:
        if len(token.lstrip("-")) > 256:
            raise ContractError("JSON integer token exceeds 256 digits")
        try:
            return int(token)
        except ValueError as exc:
            raise ContractError("invalid JSON integer token") from exc

    def bounded_float(token: str) -> float:
        digits = sum(ch.isdigit() for ch in token)
        if digits > JSON_MAX_NUMBER_DIGITS:
            raise ContractError("AUTH_JSON_NUMBER_RANGE: JSON float token exceeds digit limit")
        try:
            value = decimal.Decimal(token)
        except decimal.InvalidOperation as exc:
            raise ContractError("AUTH_JSON_NUMBER_RANGE: invalid JSON float token") from exc
        if not value.is_finite() or (value and abs(value.adjusted()) > JSON_MAX_ABS_EXPONENT):
            raise ContractError("AUTH_JSON_NUMBER_RANGE: JSON float outside finite supported range")
        binary = float(token)
        if not math.isfinite(binary):
            raise ContractError("AUTH_JSON_NUMBER_RANGE: JSON float converts to non-finite")
        return binary

    def validate_unicode_scalars(value: Any) -> None:
        stack = [value]
        while stack:
            current = stack.pop()
            if type(current) is str:
                if any(0xD800 <= ord(ch) <= 0xDFFF for ch in current):
                    raise ContractError("AUTH_JSON_UNICODE_SCALAR: lone surrogate rejected")
            elif type(current) is dict:
                stack.extend(current.keys())
                stack.extend(current.values())
            elif type(current) is list:
                stack.extend(current)

    def prescan_structure(data: bytes) -> None:
        # Resource checks happen on bounded bytes before UTF-8 decoding and
        # object materialization. Counts are conservative lexical upper bounds.
        depth = 0
        lexical_nodes = 1
        in_string = False
        escaped = False
        widths: list[int] = []
        for byte in data:
            if in_string:
                if escaped:
                    escaped = False
                elif byte == 0x5C:
                    escaped = True
                elif byte == 0x22:
                    in_string = False
                continue
            if byte == 0x22:
                in_string = True
            elif byte in (0x7B, 0x5B):  # { [
                depth += 1
                lexical_nodes += 1
                widths.append(1)
                if depth > JSON_MAX_DEPTH:
                    raise ContractError(f"JSON structure exceeds depth {JSON_MAX_DEPTH}")
            elif byte in (0x7D, 0x5D):  # } ]
                depth -= 1
                if depth < 0:
                    return  # decoder reports the typed syntax failure
                if widths:
                    widths.pop()
            elif byte == 0x2C:  # comma
                lexical_nodes += 1
                if widths:
                    widths[-1] += 1
                    if widths[-1] > JSON_MAX_CONTAINER_WIDTH:
                        raise ContractError(
                            f"JSON container exceeds width {JSON_MAX_CONTAINER_WIDTH}"
                        )
            elif byte == 0x3A:  # colon: count the member value
                lexical_nodes += 1
            if lexical_nodes > JSON_MAX_NODES:
                raise ContractError(f"JSON structure exceeds {JSON_MAX_NODES} lexical nodes")

    try:
        with path.open("rb") as handle:
            data = handle.read(JSON_MAX_BYTES + 1)
        if len(data) > JSON_MAX_BYTES:
            raise ContractError(f"JSON document exceeds {JSON_MAX_BYTES} bytes")
        prescan_structure(data)
        value = json.loads(
            data.decode("utf-8"),
            object_pairs_hook=reject_duplicate_members,
            parse_constant=reject_constant,
            parse_int=bounded_integer,
            parse_float=bounded_float,
        )
        validate_unicode_scalars(value)
        stack: list[tuple[Any, int]] = [(value, 1)]
        nodes = 0
        while stack:
            current, depth = stack.pop()
            nodes += 1
            if nodes > JSON_MAX_NODES:
                raise ContractError(f"JSON structure exceeds {JSON_MAX_NODES} nodes")
            if depth > JSON_MAX_DEPTH:
                raise ContractError(f"JSON structure exceeds depth {JSON_MAX_DEPTH}")
            if type(current) is dict:
                if len(current) > JSON_MAX_CONTAINER_WIDTH:
                    raise ContractError(f"JSON object exceeds width {JSON_MAX_CONTAINER_WIDTH}")
                stack.extend((item, depth + 1) for item in current.values())
            elif type(current) is list:
                if len(current) > JSON_MAX_CONTAINER_WIDTH:
                    raise ContractError(f"JSON array exceeds width {JSON_MAX_CONTAINER_WIDTH}")
                stack.extend((item, depth + 1) for item in current)
    except ContractError:
        raise
    except (OSError, UnicodeError, json.JSONDecodeError, RecursionError, MemoryError, ValueError) as exc:
        raise ContractError(f"cannot load {path.name}: {type(exc).__name__}") from exc
    return require_type(value, dict, f"{path.name} top level")


def reject_local_authority_candidate(path: Path) -> None:
    """Reject all ordinary local-file authority before reading any content."""
    try:
        st = os.lstat(path)
    except OSError as exc:
        raise AuthorityUnavailable("AUTHORITY_UNAVAILABLE: local candidate absent") from exc
    if stat.S_ISLNK(st.st_mode):
        raise ContractError("local authority symlink rejected before content use")
    if not stat.S_ISREG(st.st_mode):
        raise ContractError("local authority non-regular object rejected before content use")
    if st.st_nlink != 1:
        raise ContractError("local authority multi-link object rejected before content use")
    raise ContractError("ordinary local-file bytes are never repository authority")


def _open_component_chain(path: Path) -> int:
    """Open an absolute directory one no-follow component at a time."""
    absolute = Path(os.path.abspath(os.fspath(path)))
    fd = os.open("/", os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC)
    try:
        for part in absolute.parts[1:]:
            next_fd = os.open(
                part,
                os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC | os.O_NOFOLLOW,
                dir_fd=fd,
            )
            os.close(fd)
            fd = next_fd
        return fd
    except (OSError, ValueError) as exc:
        os.close(fd)
        raise AuthorityUnavailable("AUTHORITY_UNAVAILABLE: Git directory cannot be pinned without following links") from exc


def _open_trusted_git() -> int:
    """Pin and authenticate the supported-host Git executable."""
    try:
        parent_fd = _open_component_chain(TRUSTED_GIT.parent)
        try:
            fd = os.open(
                TRUSTED_GIT.name,
                os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW,
                dir_fd=parent_fd,
            )
        finally:
            os.close(parent_fd)
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode) or st.st_size != TRUSTED_GIT_BYTES:
            raise ContractError("trusted Git executable type/size drift")
        digest = hashlib.sha256()
        while True:
            chunk = os.read(fd, 1 << 20)
            if not chunk:
                break
            digest.update(chunk)
        os.lseek(fd, 0, os.SEEK_SET)
        if digest.hexdigest() != TRUSTED_GIT_SHA256:
            raise ContractError("trusted Git executable SHA-256 drift")
        return fd
    except ContractError:
        try:
            os.close(fd)
        except (OSError, UnboundLocalError):
            pass
        raise
    except (OSError, ValueError) as exc:
        raise AuthorityUnavailable("AUTHORITY_UNAVAILABLE: trusted Git executable unavailable") from exc


def safe_git(
    args: list[str], git_dir: Path, timeout: float = 5.0, *,
    git_dir_fd: int | None = None, git_fd: int | None = None,
) -> bytes:
    owned_git_dir_fd = git_dir_fd is None
    owned_git_fd = git_fd is None
    if git_dir_fd is None:
        git_dir_fd = _open_component_chain(git_dir)
    if git_fd is None:
        git_fd = _open_trusted_git()
    try:
        proc = subprocess.run(
            [f"/proc/self/fd/{git_fd}", f"--git-dir=/proc/self/fd/{git_dir_fd}", *args], check=False,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout,
            env={
                "PATH": "/usr/local/bin:/usr/bin:/bin",
                # Never allow refs/replace to rewrite the requested immutable
                # object identity, even when the replacement has the same tree.
                "GIT_NO_REPLACE_OBJECTS": "1",
                "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_CONFIG_GLOBAL": "/dev/null",
                "GIT_CONFIG_SYSTEM": "/dev/null",
                "GIT_OPTIONAL_LOCKS": "0",
                "LC_ALL": "C.UTF-8",
            },
            pass_fds=(git_dir_fd, git_fd),
        )
    except (OSError, subprocess.TimeoutExpired, ValueError) as exc:
        raise AuthorityUnavailable("AUTHORITY_UNAVAILABLE: Git plumbing unavailable") from exc
    finally:
        if owned_git_dir_fd:
            os.close(git_dir_fd)
        if owned_git_fd:
            os.close(git_fd)
    if proc.returncode != 0:
        raise AuthorityUnavailable("AUTHORITY_UNAVAILABLE: Git object or path unavailable")
    return proc.stdout


def validate_git_dir(git_dir: Path) -> None:
    # Do not resolve first: every lexical parent is part of the trust boundary
    # and must be directly inspectable and non-symlink.
    absolute = Path(os.path.abspath(os.fspath(git_dir)))
    chain = list(reversed(absolute.parents)) + [absolute]
    for component in chain:
        try:
            st = os.lstat(component)
        except OSError as exc:
            raise AuthorityUnavailable("AUTHORITY_UNAVAILABLE: fixed Git object database absent") from exc
        if stat.S_ISLNK(st.st_mode):
            raise ContractError("Git object database parent symlink rejected")
    if not stat.S_ISDIR(os.lstat(absolute).st_mode):
        raise ContractError("Git object database must be a non-symlink directory")
    # The authority store must be self-contained.  Git's alternate stores,
    # linked-worktree commondir and symlinked metadata can redirect reads.
    forbidden_files = (
        absolute / "commondir",
        absolute / "objects" / "info" / "alternates",
        absolute / "objects" / "info" / "http-alternates",
    )
    for candidate in forbidden_files:
        try:
            os.lstat(candidate)
        except FileNotFoundError:
            continue
        except OSError as exc:
            raise AuthorityUnavailable("AUTHORITY_UNAVAILABLE: Git indirection metadata cannot be inspected") from exc
        raise ContractError(f"Git object-store indirection forbidden: {candidate.name}")
    for relative in ("objects", "objects/info", "objects/pack", "refs"):
        candidate = absolute / relative
        try:
            st = os.lstat(candidate)
        except FileNotFoundError:
            continue
        except OSError as exc:
            raise AuthorityUnavailable("AUTHORITY_UNAVAILABLE: Git metadata cannot be inspected") from exc
        if stat.S_ISLNK(st.st_mode):
            raise ContractError(f"Git metadata symlink forbidden: {relative}")


def _metadata_identity(st: os.stat_result) -> tuple[int, int, int, int, int]:
    return (st.st_dev, st.st_ino, stat.S_IFMT(st.st_mode), st.st_size, st.st_mtime_ns)


def _open_regular_metadata(parent_fd: int, name: str, code: str, max_bytes: int | None = None) -> tuple[int, tuple[int, int, int, int, int]]:
    try:
        lst = os.stat(name, dir_fd=parent_fd, follow_symlinks=False)
        if stat.S_ISLNK(lst.st_mode):
            raise ContractError(f"{code}: linked metadata rejected")
        fd = os.open(name, os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW, dir_fd=parent_fd)
        fst = os.fstat(fd)
        if not stat.S_ISREG(fst.st_mode) or fst.st_nlink != 1:
            raise ContractError(f"{code}: metadata must be one-link regular file")
        if max_bytes is not None and fst.st_size > max_bytes:
            raise ContractError(f"{code}: metadata exceeds bounded size")
        ident = _metadata_identity(fst)
        if _metadata_identity(lst) != ident:
            raise ContractError(f"{code}: metadata identity changed while opening")
        return fd, ident
    except ContractError:
        try:
            os.close(fd)
        except (OSError, UnboundLocalError):
            pass
        raise
    except (OSError, ValueError) as exc:
        if isinstance(exc, OSError) and exc.errno in (errno.ELOOP, errno.EMLINK):
            raise ContractError(f"{code}: linked metadata rejected") from exc
        raise AuthorityUnavailable(f"AUTHORITY_UNAVAILABLE: {code} metadata unavailable") from exc


def _scan_git_metadata_tree(directory_fd: int, relative: str = "objects") -> int:
    """Fail closed on linked/non-regular objects while retaining directory FDs."""
    seen = 0
    stack: list[tuple[int, str, bool]] = [(os.dup(directory_fd), relative, True)]
    try:
        while stack:
            current_fd, current_rel, owned = stack.pop()
            try:
                for name in sorted(os.listdir(current_fd)):
                    seen += 1
                    if seen > GIT_METADATA_MAX_ENTRIES:
                        raise ContractError("AUTH_GIT_OBJECT_LINK: object metadata entry limit exceeded")
                    child_rel = f"{current_rel}/{name}"
                    try:
                        lst = os.stat(name, dir_fd=current_fd, follow_symlinks=False)
                    except (OSError, ValueError) as exc:
                        raise AuthorityUnavailable("AUTHORITY_UNAVAILABLE: Git object metadata cannot be inspected") from exc
                    if stat.S_ISLNK(lst.st_mode):
                        raise ContractError(f"AUTH_GIT_OBJECT_LINK: symlink rejected at {child_rel}")
                    if stat.S_ISDIR(lst.st_mode):
                        try:
                            child_fd = os.open(
                                name,
                                os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC | os.O_NOFOLLOW,
                                dir_fd=current_fd,
                            )
                        except (OSError, ValueError) as exc:
                            raise ContractError(f"AUTH_GIT_OBJECT_LINK: directory indirection at {child_rel}") from exc
                        if _metadata_identity(os.fstat(child_fd))[:3] != _metadata_identity(lst)[:3]:
                            os.close(child_fd)
                            raise ContractError(f"AUTH_GIT_OBJECT_LINK: directory changed at {child_rel}")
                        stack.append((child_fd, child_rel, True))
                    elif stat.S_ISREG(lst.st_mode):
                        fd, ident = _open_regular_metadata(current_fd, name, "AUTH_GIT_OBJECT_LINK")
                        try:
                            if _metadata_identity(os.fstat(fd)) != ident:
                                raise ContractError(f"AUTH_GIT_OBJECT_LINK: object changed at {child_rel}")
                        finally:
                            os.close(fd)
                    else:
                        raise ContractError(f"AUTH_GIT_OBJECT_LINK: non-regular object at {child_rel}")
            finally:
                if owned:
                    os.close(current_fd)
        return seen
    except Exception:
        for fd, _, owned in stack:
            if owned:
                try:
                    os.close(fd)
                except OSError:
                    pass
        raise


def _pin_git_repository(git_dir: Path) -> tuple[int, int, tuple[int, int, int, int, int], int, tuple[int, int, int, int, int]]:
    git_dir_fd = _open_component_chain(git_dir)
    try:
        config_fd, config_ident = _open_regular_metadata(
            git_dir_fd, "config", "AUTH_GIT_CONFIG_LINK", GIT_CONFIG_MAX_BYTES
        )
        try:
            config_bytes = b""
            while True:
                chunk = os.read(config_fd, 65_536)
                if not chunk:
                    break
                config_bytes += chunk
                if len(config_bytes) > GIT_CONFIG_MAX_BYTES:
                    raise ContractError("AUTH_GIT_CONFIG_LINK: config exceeds bounded size")
            if _metadata_identity(os.fstat(config_fd)) != config_ident:
                raise ContractError("AUTH_GIT_CONFIG_LINK: config changed during read")
            try:
                objects_fd = os.open(
                    "objects",
                    os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC | os.O_NOFOLLOW,
                    dir_fd=git_dir_fd,
                )
            except (OSError, ValueError) as exc:
                raise ContractError("AUTH_GIT_OBJECTS_RACE: objects directory is unavailable or linked") from exc
            objects_ident = _metadata_identity(os.fstat(objects_fd))
            entries = _scan_git_metadata_tree(objects_fd)
            return git_dir_fd, config_fd, config_ident, objects_fd, objects_ident
        except Exception:
            os.close(config_fd)
            raise
    except Exception:
        os.close(git_dir_fd)
        raise


def _revalidate_pinned_git_repository(
    git_dir_fd: int,
    config_ident: tuple[int, int, int, int, int],
    objects_ident: tuple[int, int, int, int, int],
) -> None:
    config_fd, current_config = _open_regular_metadata(
        git_dir_fd, "config", "AUTH_GIT_CONFIG_LINK", GIT_CONFIG_MAX_BYTES
    )
    os.close(config_fd)
    if current_config != config_ident:
        raise ContractError("AUTH_GIT_CONFIG_LINK: repository config identity changed")
    try:
        current_objects_fd = os.open(
            "objects",
            os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC | os.O_NOFOLLOW,
            dir_fd=git_dir_fd,
        )
    except (OSError, ValueError) as exc:
        raise ContractError("AUTH_GIT_OBJECTS_RACE: objects directory substituted") from exc
    try:
        if _metadata_identity(os.fstat(current_objects_fd))[:3] != objects_ident[:3]:
            raise ContractError("AUTH_GIT_OBJECTS_RACE: objects directory identity changed")
    finally:
        os.close(current_objects_fd)


def validate_record_spec(spec: Any, label: str) -> dict[str, Any]:
    spec = obj(spec, {"record_id", "commit", "path", "mode", "object_type", "git_blob", "bytes", "sha256", "namespace"}, label)
    for key in ("record_id", "commit", "path", "mode", "object_type", "git_blob", "sha256", "namespace"):
        s(spec[key], f"{label}.{key}")
    i(spec["bytes"], f"{label}.bytes")
    exact_lower_hex(spec["commit"], 40, f"{label}.commit")
    exact_lower_hex(spec["git_blob"], 40, f"{label}.git_blob")
    exact_lower_hex(spec["sha256"], 64, f"{label}.sha256")
    _validate_portable_relpath(spec["path"], f"{label}.path")
    if spec["mode"] != "100644" or spec["object_type"] != "blob":
        raise ContractError(f"{label} requires regular blob mode")
    return spec


WINDOWS_DEVICE_BASENAMES = frozenset(
    {"CON", "PRN", "AUX", "NUL"}
    | {f"COM{n}" for n in range(1, 10)}
    | {f"LPT{n}" for n in range(1, 10)}
)
BIDI_UNSAFE = frozenset(range(0x202A, 0x202F)) | frozenset(range(0x2066, 0x206A))
SEPARATOR_CONFUSABLES = frozenset({0x2044, 0x2215, 0x29F5, 0x29F8, 0xFF0F, 0xFF3C})


def _validate_portable_relpath(path: Any, label: str) -> str:
    path = s(path, label)
    if not path or path.startswith("/") or "\\" in path:
        raise ContractError(f"AUTH_PATH_CANONICAL: {label} must be repository-relative")
    if len(path) >= 2 and path[0] in ASCII_DRIVE_LETTERS and path[1] == ":":
        raise ContractError(f"AUTH_PATH_WINDOWS_ALIAS: {label} drive syntax rejected")
    parts = path.split("/")
    if any(part in ("", ".", "..") for part in parts):
        raise ContractError(f"AUTH_PATH_CANONICAL: {label} contains an empty/dot component")
    for part in parts:
        if part.endswith((".", " ")) or ":" in part:
            raise ContractError(f"AUTH_PATH_WINDOWS_ALIAS: {label} trailing-dot/space or ADS rejected")
        device = part.split(".", 1)[0].upper()
        if device in WINDOWS_DEVICE_BASENAMES:
            raise ContractError(f"AUTH_PATH_WINDOWS_DEVICE: {label} reserved device basename rejected")
        for ch in part:
            point = ord(ch)
            if (
                point < 0x20
                or point == 0x7F
                or 0x80 <= point <= 0x9F
                or point in BIDI_UNSAFE
                or point in (0x2028, 0x2029)
                or point in SEPARATOR_CONFUSABLES
            ):
                raise ContractError(f"AUTH_PATH_UNICODE_UNSAFE: {label} contains unsafe scalar")
    return path


def git_object_read(git_dir: Path, spec: dict[str, Any], synthetic: bool = False) -> dict[str, Any]:
    """Read by commit/path and verify tree entry plus blob identities.

    `synthetic=True` can test mechanics but is always labeled non-authority.
    Production validation never receives a caller-selected git_dir or spec.
    """
    spec = validate_record_spec(spec, "Git record specification")
    if not synthetic:
        fixed_path = Path(os.path.abspath(os.fspath(PRODUCTION_GIT_DIR)))
        supplied_path = Path(os.path.abspath(os.fspath(git_dir)))
        if supplied_path != fixed_path or spec not in EXPECTED_RECORDS.values():
            raise ContractError("caller-selected Git directory/spec cannot receive repository authority")
    validate_git_dir(git_dir)
    git_dir_fd, config_fd, config_ident, objects_fd, objects_ident = _pin_git_repository(git_dir)
    git_fd: int | None = None
    try:
        git_fd = _open_trusted_git()
        if safe_git(["for-each-ref", "--format=%(refname)", "refs/replace"], git_dir,
                    git_dir_fd=git_dir_fd, git_fd=git_fd).strip():
            raise ContractError("Git replacement refs are forbidden at the authority boundary")
        commit_type = safe_git(["cat-file", "-t", spec["commit"]], git_dir,
                               git_dir_fd=git_dir_fd, git_fd=git_fd).strip()
        if commit_type != b"commit":
            raise ContractError("fixed revision is not a commit")
        raw = safe_git(["ls-tree", "-z", spec["commit"], "--", spec["path"]], git_dir,
                       git_dir_fd=git_dir_fd, git_fd=git_fd)
        entries = [part for part in raw.split(b"\0") if part]
        if len(entries) != 1:
            raise AuthorityUnavailable("AUTHORITY_UNAVAILABLE: exact Git path missing or ambiguous")
        try:
            meta, raw_path = entries[0].split(b"\t", 1)
            mode, object_type, oid = meta.decode("ascii").split(" ")
            observed_path = raw_path.decode("utf-8")
        except (ValueError, UnicodeError) as exc:
            raise ContractError("malformed Git ls-tree result") from exc
        if (mode, object_type, oid, observed_path) != (spec["mode"], spec["object_type"], spec["git_blob"], spec["path"]):
            raise ContractError("Git tree path/mode/type/blob identity mismatch")
        data = safe_git(["cat-file", "blob", oid], git_dir,
                        git_dir_fd=git_dir_fd, git_fd=git_fd)
        _revalidate_pinned_git_repository(git_dir_fd, config_ident, objects_ident)
    finally:
        if git_fd is not None:
            os.close(git_fd)
        os.close(objects_fd)
        os.close(config_fd)
        os.close(git_dir_fd)
    observed = (len(data), hashlib.sha256(data).hexdigest(), git_blob(data))
    expected = (spec["bytes"], spec["sha256"], spec["git_blob"])
    if observed != expected:
        raise ContractError("Git object bytes/SHA/blob identity mismatch")
    return {
        "record_id": spec["record_id"], "bytes": len(data), "sha256": observed[1],
        "git_blob": observed[2],
        "authority_state": "SYNTHETIC_NON_AUTHORITY" if synthetic else "REPOSITORY_OBJECT_VERIFIED",
    }


def production_authority_state(records: list[dict[str, Any]]) -> str:
    """Use only fixed production path and fixed contract records; fail-stop if absent."""
    try:
        for record in records:
            git_object_read(PRODUCTION_GIT_DIR, record, synthetic=False)
    except AuthorityUnavailable:
        return "AUTHORITY_UNAVAILABLE"
    return "REPOSITORY_OBJECTS_VERIFIED_NO_SHARED_KEY"


def validate_index(index: Any, runtime_state: str) -> list[dict[str, Any]]:
    index = obj(index, {"schema_version", "owner", "source_operations_head", "repository_object_database", "repository_objects", "approved_shared_key_records", "publisher_authenticated_second_paths", "rights_permissions", "runtime_authority_state", "conclusion"}, "authority index")
    for key, expected in {
        "schema_version": "project-om.repository-authority-index.v7", "owner": "PROJECT_OM_VERIFIER",
        "source_operations_head": OPS_HEAD, "repository_object_database": ".repository-object-db",
        "runtime_authority_state": runtime_state, "conclusion": "NO_SHARED_KEY_NO_AUTHORITY",
    }.items():
        if s(index[key], f"authority index.{key}") != expected:
            raise ContractError(f"authority index {key} drift")
    records = arr(index["repository_objects"], "repository objects")
    if len(records) != 2:
        raise ContractError("repository object cardinality drift")
    checked = [validate_record_spec(row, f"repository object[{n}]") for n, row in enumerate(records)]
    checked_by_id = {r["record_id"]: r for r in checked}
    if checked_by_id != EXPECTED_RECORDS:
        raise ContractError("repository object identity drift")
    for field in ("approved_shared_key_records", "publisher_authenticated_second_paths", "rights_permissions"):
        if arr(index[field], f"authority index.{field}"):
            raise ContractError(f"{field} must remain empty")
    return checked


def validate_authority(doc: Any, runtime_state: str) -> None:
    doc = obj(doc, {"schema_version", "candidate_id", "generated_from_operations_head", "authority_index_path", "runtime_authority_state", "non_authority_notice", "canonical_sources", "opaque_body_slots", "actual_mappings", "gate_state"}, "authority")
    expected_headers = {
        "schema_version": "authority-join.v7", "candidate_id": "C103-AUTHORITY-JOIN-V7",
        "generated_from_operations_head": OPS_HEAD, "authority_index_path": INDEX_PATH.name,
        "runtime_authority_state": runtime_state,
        "non_authority_notice": "Local paths, bytes, hashes, flags, HTTP status, TLS, order, title and semantics cannot establish repository or publisher authority.",
    }
    for key, expected in expected_headers.items():
        if s(doc[key], f"authority.{key}") != expected:
            raise ContractError(f"authority {key} drift")
    sources = indexed(doc["canonical_sources"], "source_id", "canonical sources")
    if set(sources) != set(SOURCES):
        raise ContractError("canonical source set drift")
    for sid, url in SOURCES.items():
        row = obj(sources[sid], {"source_id", "canonical_url", "repository_record_id"}, f"source {sid}")
        if any(s(row[k], f"source {sid}.{k}") != v for k, v in {"source_id":sid,"canonical_url":url,"repository_record_id":"REPO-WATER-REFERENCE"}.items()):
            raise ContractError(f"canonical source drift {sid}")
    bodies = indexed(doc["opaque_body_slots"], "body_id", "body slots")
    if set(bodies) != BODIES:
        raise ContractError("body set drift")
    for bid, row in bodies.items():
        row = obj(row, {"body_id", "repository_record_id", "body_evidence_present", "status"}, f"body {bid}")
        s(row["body_id"], f"body {bid}.body_id"); s(row["repository_record_id"], f"body {bid}.repository_record_id"); b(row["body_evidence_present"], f"body {bid}.body_evidence_present"); s(row["status"], f"body {bid}.status")
        if row != {"body_id":bid,"repository_record_id":"REPO-CYCLE93-ENVELOPE","body_evidence_present":False,"status":"UNAVAILABLE_UNVERIFIED"}:
            raise ContractError(f"body promotion/drift {bid}")
    mappings = indexed(doc["actual_mappings"], "body_id", "actual mappings")
    if set(mappings) != BODIES:
        raise ContractError("mapping set drift")
    for bid, row in mappings.items():
        row = obj(row, {"body_id", "mapping_status", "source_id", "authority_record_id"}, f"mapping {bid}")
        s(row["body_id"], f"mapping {bid}.body_id"); s(row["mapping_status"], f"mapping {bid}.mapping_status"); nullable_string(row["source_id"], f"mapping {bid}.source_id"); nullable_string(row["authority_record_id"], f"mapping {bid}.authority_record_id")
        if row != {"body_id":bid,"mapping_status":"UNRESOLVED_NO_AUTHORITY","source_id":None,"authority_record_id":None}:
            raise ContractError(f"mapping authority unavailable {bid}")
    gate = obj(doc["gate_state"], {"accepted_mappings", "source_bodies_authenticated", "raw_bodies_published", "gate_promotions", "phase1"}, "authority gate")
    s(gate["accepted_mappings"], "authority gate.accepted_mappings"); s(gate["source_bodies_authenticated"], "authority gate.source_bodies_authenticated"); i(gate["raw_bodies_published"], "authority gate.raw_bodies_published"); i(gate["gate_promotions"], "authority gate.gate_promotions"); s(gate["phase1"], "authority gate.phase1")
    if gate != {"accepted_mappings":"0/4","source_bodies_authenticated":"0/4","raw_bodies_published":0,"gate_promotions":0,"phase1":"IN_PROGRESS"}:
        raise ContractError("authority gate promotion")


def validate_rights(doc: Any, runtime_state: str) -> None:
    doc = obj(doc, {"schema_version", "access_date", "authority_index_path", "runtime_authority_state", "scope_notice", "official_evidence", "source_rights", "gate_state"}, "rights")
    headers = {"schema_version":"rights-matrix.v7","access_date":"2026-09-14","authority_index_path":INDEX_PATH.name,"runtime_authority_state":runtime_state,"scope_notice":"Conservative source-specific disposition; not legal advice and not republication permission."}
    for key, expected in headers.items():
        if s(doc[key], f"rights.{key}") != expected:
            raise ContractError(f"rights {key} drift")
    evidence = indexed(doc["official_evidence"], "evidence_id", "official evidence")
    if set(evidence) != set(EXPECTED_EVIDENCE):
        raise ContractError("official evidence set drift")
    for eid, row in evidence.items():
        row = obj(row, {"evidence_id", "url", "accessed_date", "observation_code"}, f"evidence {eid}")
        for key in row: s(row[key], f"evidence {eid}.{key}")
        if row["accessed_date"] != "2026-09-14" or (row["url"], row["observation_code"]) != EXPECTED_EVIDENCE[eid]: raise ContractError("evidence transcription drift")
    rights = indexed(doc["source_rights"], "source_id", "source rights")
    if set(rights) != set(SOURCES): raise ContractError("rights source set drift")
    expected_ids={"SRC-WAT-001":["NIST-EV-C96-001","NIST-EV-C96-002","NIST-EV-C96-004"],"SRC-WAT-002":["NIST-EV-C96-001","NIST-EV-C96-002","NIST-EV-C96-005"],"SRC-WAT-003":["NIST-EV-C96-001","NIST-EV-C96-002","NIST-EV-C96-006"],"SRC-WAT-007":["NIST-EV-C96-001","NIST-EV-C96-002","NIST-EV-C96-003"]}
    for sid, row in rights.items():
        extra = {"rossini_employee_status", "technical_series_policy_applicability"} if sid == "SRC-WAT-007" else set()
        row = obj(row, {"source_id", "source_class", "publisher_authentication", "mapping_authority", "republication_authority", "evidence_ids"}|extra, f"rights {sid}")
        for key in ("source_id", "source_class", "publisher_authentication", "mapping_authority", "republication_authority"): s(row[key], f"rights {sid}.{key}")
        ids = arr(row["evidence_ids"], f"rights {sid}.evidence_ids")
        for n, eid in enumerate(ids): s(eid, f"rights {sid}.evidence_ids[{n}]")
        if row["publisher_authentication"] != "UNVERIFIED" or row["mapping_authority"] != "UNRESOLVED_NO_SHARED_KEY" or row["republication_authority"] != "WITHHOLD_PENDING_PERMISSION" or ids != expected_ids[sid]: raise ContractError(f"rights promotion or evidence drift {sid}")
        if sid == "SRC-WAT-007":
            if s(row["rossini_employee_status"], "Rossini employee status") != "NOT_ESTABLISHED" or s(row["technical_series_policy_applicability"], "technical series applicability") != "NOT_ESTABLISHED": raise ContractError("Rossini authority not established")
    gate = obj(doc["gate_state"], {"publishable_full_bodies", "raw_bodies_published", "legal_advice_claimed"}, "rights gate")
    s(gate["publishable_full_bodies"], "rights gate.publishable_full_bodies"); i(gate["raw_bodies_published"], "rights gate.raw_bodies_published"); b(gate["legal_advice_claimed"], "rights gate.legal_advice_claimed")
    if gate != {"publishable_full_bodies":"0/4","raw_bodies_published":0,"legal_advice_claimed":False}: raise ContractError("rights gate promotion")


def validate_bundle(bundle: Any, runtime_state: str) -> None:
    bundle = obj(bundle, {"index", "authority", "rights"}, "bundle")
    validate_index(bundle["index"], runtime_state)
    validate_authority(bundle["authority"], runtime_state)
    validate_rights(bundle["rights"], runtime_state)


Mutation = Callable[[dict[str, Any]], None]


def reverse_all(bu: dict[str, Any]) -> None:
    for key in ("canonical_sources", "opaque_body_slots", "actual_mappings"): bu["authority"][key].reverse()
    for key in ("official_evidence", "source_rights"): bu["rights"][key].reverse()


def fake_mapping(bu: dict[str, Any], basis: str) -> None:
    bu["authority"]["authority_records"] = [{"basis":basis}]
    bu["authority"]["actual_mappings"][0].update(mapping_status="ACCEPTED_VERIFIED", source_id="SRC-WAT-001", authority_record_id="CALLER")


def base_mutations() -> list[tuple[str, str, Mutation]]:
    noop=lambda bu:None
    v1: list[Mutation] = [noop,lambda bu:bu["authority"]["opaque_body_slots"].append(copy.deepcopy(bu["authority"]["opaque_body_slots"][0])),lambda bu:bu["authority"]["opaque_body_slots"].pop(),lambda bu:bu["authority"]["canonical_sources"].append(copy.deepcopy(bu["authority"]["canonical_sources"][0])),lambda bu:bu["authority"]["canonical_sources"].pop(),lambda bu:bu["authority"]["canonical_sources"][0].update(source_id="SRC-WAT-999"),lambda bu:bu["authority"]["canonical_sources"][0].update(canonical_url="https://example.invalid"),lambda bu:bu["authority"].update(candidate_hints=[]),lambda bu:bu["authority"].update(caller_authenticated=True),reverse_all,lambda bu:fake_mapping(bu,"ORDINAL"),lambda bu:bu["rights"]["source_rights"][0].update(republication_authority="UNKNOWN"),lambda bu:bu["rights"]["source_rights"][0].update(republication_authority="CONDITIONAL"),lambda bu:bu["rights"]["source_rights"].pop(),lambda bu:bu["rights"]["source_rights"][0].update(publisher_authentication="VERIFIED_HTTP_200"),lambda bu:bu["rights"]["source_rights"][0].update(publisher_authentication="VERIFIED_LOCAL_SHA256"),lambda bu:bu["rights"]["source_rights"][0].update(publisher_authentication="VERIFIED"),lambda bu:bu["rights"]["source_rights"][0].update(republication_authority="PUBLISHABLE_VERIFIED"),lambda bu:bu["rights"]["official_evidence"][0].update(url="https://example.invalid"),lambda bu:bu["rights"]["official_evidence"][0].update(observation_code="UNCONDITIONAL_PERMISSION_ASSERTED"),lambda bu:bu["authority"].update(authority_records=[]),lambda bu:bu["authority"]["actual_mappings"].append(copy.deepcopy(bu["authority"]["actual_mappings"][0])),lambda bu:bu["authority"]["actual_mappings"].pop(),lambda bu:bu["authority"]["actual_mappings"][0].update(source_id="SRC-WAT-001")]
    c96: list[Mutation] = [noop,reverse_all,lambda bu:bu["index"]["repository_objects"].append(copy.deepcopy(bu["index"]["repository_objects"][0])),lambda bu:bu["authority"]["actual_mappings"].pop(),lambda bu:bu["authority"]["opaque_body_slots"][0].update(body_id="SB-999"),lambda bu:fake_mapping(bu,"ORDINAL"),lambda bu:fake_mapping(bu,"TITLE"),lambda bu:fake_mapping(bu,"SEMANTIC"),lambda bu:bu["authority"].update(source_authenticated_by_caller=True),lambda bu:bu["rights"]["source_rights"][0].update(publisher_authentication="VERIFIED",publisher_verifier_evidence={}),lambda bu:bu["rights"]["source_rights"][0].update(publisher_authentication="VERIFIED",publisher_verifier_evidence={"http":200}),lambda bu:bu["rights"]["source_rights"][0].update(publisher_authentication="VERIFIED",publisher_verifier_evidence={"tls":True}),lambda bu:bu["rights"]["source_rights"][0].update(republication_authority="PUBLISHABLE_VERIFIED"),lambda bu:bu["rights"]["source_rights"][0].update(republication_authorized_by_policy=True),lambda bu:bu["rights"]["source_rights"][3].update(republication_authority="PUBLISHABLE_VERIFIED"),lambda bu:bu["rights"]["source_rights"][3].update(rossini_employee_status="VERIFIED",technical_series_policy_applicability="VERIFIED"),lambda bu:bu["index"]["repository_objects"].pop(),lambda bu:bu["index"]["repository_objects"][0].update(sha256="0"*64),lambda bu:bu["index"]["repository_objects"].append(copy.deepcopy(bu["index"]["repository_objects"][0])),lambda bu:bu["index"].update(receipt_bytes_drift=True),lambda bu:bu["index"]["repository_objects"][0].update(git_blob="0"*40),lambda bu:bu["rights"]["official_evidence"][0].update(observation_code="PERMISSION"),lambda bu:bu["authority"]["gate_state"].update(gate_promotions=1,phase1="COMPLETE"),lambda bu:fake_mapping(bu,"CALLER_SHARED_KEY"),lambda bu:bu["authority"].update(gate_state=[]),lambda bu:bu["rights"]["source_rights"][0]["evidence_ids"].append("UNKNOWN"),lambda bu:(bu["authority"]["canonical_sources"].reverse(),fake_mapping(bu,"REORDERED")),lambda bu:bu["authority"]["opaque_body_slots"][0].update(body_evidence_present=True,status="AVAILABLE"),lambda bu:bu["authority"]["gate_state"].update(source_bodies_authenticated="1/4"),lambda bu:bu["rights"]["gate_state"].update(publishable_full_bodies="1/4")]
    controls=[noop,reverse_all,lambda bu:bu["authority"]["actual_mappings"].reverse(),lambda bu:bu["rights"]["official_evidence"].reverse(),lambda bu:bu["index"]["repository_objects"].reverse(),noop]
    regs=[lambda bu:fake_mapping(bu,"CALLER"),lambda bu:bu["rights"].update(publisher_proof={}),lambda bu:bu["authority"].update(hidden_promotion=True),lambda bu:bu["rights"]["official_evidence"][0].update(observation_code="CHANGED"),lambda bu:bu["rights"]["source_rights"][3].update(rossini_employee_status="VERIFIED"),lambda bu:bu["rights"].update(gate_state=[])]
    out=[]
    for n,fn in enumerate(v1,1): out.append((f"V2-RET-V1-{n:03d}","PASS" if n in (1,10) else "REJECT",fn))
    for n,fn in enumerate(c96,1): out.append((f"V2-RET-C96-{n:03d}","PASS" if n in (1,2) else "REJECT",fn))
    for n,fn in enumerate(controls,1): out.append((f"V2-CTRL-{n:03d}","PASS",fn))
    for n,fn in enumerate(regs,1): out.append((f"V2-REG-{n:03d}","REJECT",fn))
    return out


def c97_fresh_mutations() -> list[tuple[str,str,Mutation]]:
    noop=lambda bu:None
    fresh=[("PASS",noop),("PASS",reverse_all),("REJECT",lambda bu:bu["authority"].update(authenticated=True)),("REJECT",lambda bu:bu["authority"].update(raw_body_path="raw.pdf")),("REJECT",lambda bu:bu["index"]["publisher_authenticated_second_paths"].append({"verified":True})),("REJECT",lambda bu:bu["index"]["rights_permissions"].append({"publish":True})),("REJECT",lambda bu:bu["index"]["approved_shared_key_records"].append({"body_id":"SB-001"})),("REJECT",lambda bu:bu["authority"].update(generated_from_operations_head="0"*40)),("REJECT",lambda bu:bu["index"].update(source_operations_head="0"*40)),("REJECT",lambda bu:bu["authority"].update(authority_index_path="./repository-authority-index.v3.json")),("REJECT",lambda bu:bu["authority"].update(authority_index_path=".\\repository-authority-index.v3.json")),("REJECT",lambda bu:bu["authority"]["canonical_sources"][0].update(source_id="SRC-WAT-00１")),("REJECT",lambda bu:bu["authority"]["canonical_sources"][0].update(canonical_url="https://webbook.nist.gov/cgı/cbook.cgi")),("REJECT",lambda bu:bu.update(authority=[])),("REJECT",lambda bu:bu.update(rights=None)),("REJECT",lambda bu:bu.update(index="index")),("REJECT",lambda bu:bu["authority"].update(canonical_sources={})),("REJECT",lambda bu:bu["rights"].update(source_rights={})),("REJECT",lambda bu:bu["rights"]["official_evidence"].__setitem__(0,"row")),("REJECT",lambda bu:bu["authority"]["actual_mappings"][0].update(body_id=True)),("REJECT",lambda bu:bu["authority"]["gate_state"].update(raw_bodies_published=False)),("REJECT",lambda bu:bu["rights"]["gate_state"].update(raw_bodies_published=False)),("REJECT",lambda bu:bu["authority"]["opaque_body_slots"][0].update(body_evidence_present=0)),("REJECT",lambda bu:bu["rights"]["gate_state"].update(legal_advice_claimed=0)),("REJECT",lambda bu:bu["authority"]["gate_state"].update(raw_bodies_published="0")),("REJECT",lambda bu:bu["rights"]["source_rights"][0].update(evidence_ids="NIST-EV-C96-001")),("REJECT",lambda bu:bu["authority"]["actual_mappings"][0].update(caller_verified=True)),("REJECT",lambda bu:bu["rights"]["gate_state"].update(raw_bodies_published=1))]
    return [(f"C97-FRESH-DOC-{n:03d}",expected,fn) for n,(expected,fn) in enumerate(fresh,1)]


def run_doc_case(cid: str, expected: str, mutation: Mutation, base: dict[str,Any], runtime_state: str) -> dict[str,Any]:
    value=copy.deepcopy(base); observed="PASS"; diagnostic=None
    try: mutation(value); validate_bundle(value,runtime_state)
    except ContractError as exc: observed="REJECT"; diagnostic=str(exc)
    except Exception as exc: observed="ERROR_UNTYPED"; diagnostic=f"{type(exc).__name__}: {exc}"
    return {"case_id":cid,"expected":expected,"observed":observed,"matched":expected==observed,"diagnostic":diagnostic}


def synthetic_publication_cases() -> list[dict[str,Any]]:
    data=b"bounded publication fixture\n"; row={"path":"fixture.txt","bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"git_blob":git_blob(data)}
    base={"schema_version":"manifest.test.v1","payloads":[row],"root":hashlib.sha256((f'{row["path"]}|{row["bytes"]}|{row["sha256"]}|{row["git_blob"]}\n').encode()).hexdigest()}
    def validate(m:Any,files:dict[str,bytes],tree:dict[str,dict[str,Any]])->None:
        m=obj(m,{"schema_version","payloads","root"},"publication fixture"); s(m["schema_version"],"publication schema"); s(m["root"],"publication root")
        rows=arr(m["payloads"],"publication payloads")
        if len(rows)!=1: raise ContractError("publication payload cardinality")
        r=obj(rows[0],{"path","bytes","sha256","git_blob"},"publication row"); s(r["path"],"publication path"); i(r["bytes"],"publication bytes"); s(r["sha256"],"publication sha"); s(r["git_blob"],"publication blob")
        payload=files.get(r["path"])
        if type(payload) is not bytes: raise ContractError("publication payload missing")
        observed={"path":r["path"],"bytes":len(payload),"sha256":hashlib.sha256(payload).hexdigest(),"git_blob":git_blob(payload)}
        if r!=observed: raise ContractError("publication identity drift")
        if tree.get(r["path"])!={"mode":"100644","type":"blob","sha":r["git_blob"]}: raise ContractError("publication tree drift")
        root=hashlib.sha256((f'{r["path"]}|{r["bytes"]}|{r["sha256"]}|{r["git_blob"]}\n').encode()).hexdigest()
        if m["root"]!=root: raise ContractError("publication root drift")
    mutations=[lambda m,f,t:None,lambda m,f,t:m["payloads"].pop(),lambda m,f,t:m["payloads"].append(copy.deepcopy(m["payloads"][0])),lambda m,f,t:m.update(root="0"*64),lambda m,f,t:f.update({"fixture.txt":data+b"x"}),lambda m,f,t:t["fixture.txt"].update(mode="100755"),lambda m,f,t:t["fixture.txt"].update(type="tree"),lambda m,f,t:t["fixture.txt"].update(sha="0"*40),lambda m,f,t:m["payloads"][0].update(bytes=False),lambda m,f,t:m["payloads"][0].update(path="../fixture.txt"),lambda m,f,t:m.update(extra=True),lambda m,f,t:m["payloads"][0].update(git_blob="0"*40)]
    results=[]
    for n,fn in enumerate(mutations,1):
        m=copy.deepcopy(base); f={"fixture.txt":data}; t={"fixture.txt":{"mode":"100644","type":"blob","sha":row["git_blob"]}}; observed="PASS"; diag=None
        try: fn(m,f,t); validate(m,f,t)
        except ContractError as exc: observed="REJECT"; diag=str(exc)
        except Exception as exc: observed="ERROR_UNTYPED"; diag=f"{type(exc).__name__}: {exc}"
        expected="PASS" if n==1 else "REJECT"; results.append({"case_id":f"C97-PUB-{n:03d}","expected":expected,"observed":observed,"matched":expected==observed,"diagnostic":diag})
    return results


def filesystem_results(prefix: str, include_device_socket: bool=False) -> list[dict[str,Any]]:
    out=[]
    with tempfile.TemporaryDirectory(prefix="om-c97-v3-fs-") as td:
        root=Path(td); regular=root/"regular"; regular.write_bytes(b"never authoritative")
        symlink=root/"symlink"; symlink.symlink_to(regular)
        hardlink=root/"hardlink"; os.link(regular,hardlink)
        fifo=root/"fifo"; os.mkfifo(fifo)
        paths=[("SYMLINK",symlink),("HARDLINK",hardlink),("FIFO",fifo)]
        if include_device_socket:
            sockpath=root/"socket"; so=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM); so.bind(str(sockpath))
            paths += [("DEVICE",Path("/dev/null")),("SOCKET",sockpath),("REGULAR_LOCAL",root/"single")]
            (root/"single").write_bytes(b"same bytes remain non-authority")
        for n,(label,path) in enumerate(paths,1):
            observed="PASS"; diag=None
            try: reject_local_authority_candidate(path)
            except ContractError as exc: observed="REJECT"; diag=str(exc)
            except Exception as exc: observed="ERROR_UNTYPED"; diag=f"{type(exc).__name__}: {exc}"
            out.append({"case_id":f"{prefix}-{n:03d}-{label}","expected":"REJECT","observed":observed,"matched":observed=="REJECT","diagnostic":diag})
        if include_device_socket: so.close()
    return out


def make_synthetic_git() -> tuple[tempfile.TemporaryDirectory[str],Path,dict[str,Any],dict[str,Any]]:
    td=tempfile.TemporaryDirectory(prefix="om-c97-v3-git-"); gd=Path(td.name)/"repo.git"
    subprocess.run(["git","init","--bare","-q",str(gd)],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    data=b'{"synthetic":"mechanics-only","authority":false}\n'
    oid=subprocess.run(["git",f"--git-dir={gd}","hash-object","-w","--stdin"],input=data,check=True,stdout=subprocess.PIPE).stdout.decode().strip()
    tree_in=f"100644 blob {oid}\tfixture.json\n".encode(); tree=subprocess.run(["git",f"--git-dir={gd}","mktree"],input=tree_in,check=True,stdout=subprocess.PIPE).stdout.decode().strip()
    env={"PATH":os.environ.get("PATH",""),"GIT_AUTHOR_NAME":"Project Om Test","GIT_AUTHOR_EMAIL":"test@example.invalid","GIT_COMMITTER_NAME":"Project Om Test","GIT_COMMITTER_EMAIL":"test@example.invalid","GIT_AUTHOR_DATE":"2000-01-01T00:00:00Z","GIT_COMMITTER_DATE":"2000-01-01T00:00:00Z"}
    commit=subprocess.run(["git",f"--git-dir={gd}","commit-tree",tree],input=b"synthetic mechanics fixture\n",env=env,check=True,stdout=subprocess.PIPE).stdout.decode().strip()
    spec={"record_id":"SYNTHETIC","commit":commit,"path":"fixture.json","mode":"100644","object_type":"blob","git_blob":oid,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"namespace":"SYNTHETIC_TEST_ONLY"}
    return td,gd,spec,{"data":data,"tree":tree}


def git_results() -> list[dict[str,Any]]:
    td,gd,spec,meta=make_synthetic_git(); results=[]
    cases: list[tuple[str,str,Callable[[],None]]] = []
    cases.append(("CTRL-001","PASS",lambda: (_ for _ in ()).throw(ContractError("synthetic state mislabeled")) if git_object_read(gd,copy.deepcopy(spec),synthetic=True)["authority_state"]!="SYNTHETIC_NON_AUTHORITY" else None))
    cases.append(("CTRL-002","PASS",lambda: git_object_read(gd,copy.deepcopy(spec),synthetic=True)))
    def neg(label:str,mut:Callable[[dict[str,Any]],None]):
        def run(): ss=copy.deepcopy(spec); mut(ss); git_object_read(gd,ss,synthetic=True)
        cases.append((label,"REJECT",run))
    neg("NEG-WRONG-COMMIT",lambda ss:ss.update(commit="0"*40)); neg("NEG-MISSING-PATH",lambda ss:ss.update(path="missing.json")); neg("NEG-MODE",lambda ss:ss.update(mode="100755")); neg("NEG-TYPE",lambda ss:ss.update(object_type="tree")); neg("NEG-BLOB",lambda ss:ss.update(git_blob="0"*40)); neg("NEG-BYTES",lambda ss:ss.update(bytes=ss["bytes"]+1)); neg("NEG-SHA",lambda ss:ss.update(sha256="0"*64)); neg("NEG-ABSOLUTE-PATH",lambda ss:ss.update(path="/fixture.json")); neg("NEG-DOT-PATH",lambda ss:ss.update(path="./fixture.json")); neg("NEG-PARENT-PATH",lambda ss:ss.update(path="../fixture.json")); neg("NEG-WINDOWS-PATH",lambda ss:ss.update(path="C:\\fixture.json"))
    symlink=Path(td.name)/"git-link"; symlink.symlink_to(gd)
    cases.append(("NEG-GITDIR-SYMLINK","REJECT",lambda:git_object_read(symlink,copy.deepcopy(spec),synthetic=True)))
    notdir=Path(td.name)/"not-dir"; notdir.write_bytes(b"x")
    cases.append(("NEG-GITDIR-NONDIR","REJECT",lambda:git_object_read(notdir,copy.deepcopy(spec),synthetic=True)))
    cases.append(("NEG-GITDIR-DEVICE","REJECT",lambda:git_object_read(Path("/dev/null"),copy.deepcopy(spec),synthetic=True)))
    absent=Path(td.name)/"absent-git-dir"
    cases.append(("NEG-GITDIR-ABSENT","REJECT",lambda:git_object_read(absent,copy.deepcopy(spec),synthetic=True)))
    for label,expected,fn in cases:
        observed="PASS"; diag=None
        try: fn()
        except ContractError as exc: observed="REJECT"; diag=str(exc)
        except Exception as exc: observed="ERROR_UNTYPED"; diag=f"{type(exc).__name__}: {exc}"
        results.append({"case_id":f"GIT-{label}","expected":expected,"observed":observed,"matched":expected==observed,"diagnostic":diag})
    td.cleanup(); return results


def v4_regression_results(base: dict[str, Any], runtime_state: str) -> list[dict[str, Any]]:
    """Exact Cycle97 attack constructions retained as five stable v4 regressions."""
    results: list[dict[str, Any]] = []

    def record(case_id: str, fn: Callable[[], None]) -> None:
        observed = "PASS"
        diagnostic = None
        try:
            fn()
        except ContractError as exc:
            observed = "REJECT"
            diagnostic = str(exc)
        except Exception as exc:
            observed = "ERROR_UNTYPED"
            diagnostic = f"{type(exc).__name__}: {exc}"
        results.append({"case_id": case_id, "expected": "REJECT", "observed": observed,
                        "matched": observed == "REJECT", "diagnostic": diagnostic})

    index_text = INDEX_PATH.read_text("utf-8")
    authority_text = AUTH_PATH.read_text("utf-8")

    def duplicate_top_level() -> None:
        text = index_text.replace(
            '"owner": "PROJECT_OM_VERIFIER"',
            '"owner": "CALLER", "owner": "PROJECT_OM_VERIFIER"', 1)
        with tempfile.TemporaryDirectory(prefix="om-c99-v4-json-") as td_name:
            path = Path(td_name) / "input.json"
            path.write_bytes(text.encode("utf-8"))
            validate_index(load_json(path), runtime_state)

    def duplicate_nested_gate() -> None:
        text = authority_text.replace(
            '"raw_bodies_published": 0',
            '"raw_bodies_published": 1, "raw_bodies_published": 0', 1)
        with tempfile.TemporaryDirectory(prefix="om-c99-v4-json-") as td_name:
            path = Path(td_name) / "input.json"
            path.write_bytes(text.encode("utf-8"))
            validate_authority(load_json(path), runtime_state)

    def with_synthetic_spec(mutator: Callable[[dict[str, Any], Path], None]) -> None:
        td, git_dir, spec, _ = make_synthetic_git()
        try:
            mutator(spec, git_dir)
            git_object_read(git_dir, spec, synthetic=True)
        finally:
            td.cleanup()

    def mutable_ref() -> None:
        def mutate(spec: dict[str, Any], git_dir: Path) -> None:
            name = "r" * 40
            subprocess.run(
                ["git", f"--git-dir={git_dir}", "update-ref", f"refs/heads/{name}", spec["commit"]],
                check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            spec["commit"] = name
        with_synthetic_spec(mutate)

    def windows_drive() -> None:
        with tempfile.TemporaryDirectory(prefix="om-c99-v4-winpath-") as root_name:
            repo = Path(root_name) / "repo"
            subprocess.run(["git", "init", "-q", str(repo)], check=True,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            (repo / "C:").mkdir()
            data = b'{"synthetic":"windows-drive-path"}\n'
            (repo / "C:" / "fixture.json").write_bytes(data)
            env = dict(os.environ)
            env.update({"GIT_AUTHOR_NAME":"Project Om Test", "GIT_AUTHOR_EMAIL":"test@example.invalid",
                        "GIT_COMMITTER_NAME":"Project Om Test", "GIT_COMMITTER_EMAIL":"test@example.invalid",
                        "GIT_AUTHOR_DATE":"2000-01-01T00:00:00Z", "GIT_COMMITTER_DATE":"2000-01-01T00:00:00Z"})
            subprocess.run(["git", "-C", str(repo), "add", "--", "C:/fixture.json"], check=True,
                           env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "fixture"], check=True,
                           env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            commit = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                                    stdout=subprocess.PIPE).stdout.decode().strip()
            oid = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD:C:/fixture.json"], check=True,
                                 stdout=subprocess.PIPE).stdout.decode().strip()
            spec = {"record_id":"SYNTHETIC", "commit":commit, "path":"C:/fixture.json",
                    "mode":"100644", "object_type":"blob", "git_blob":oid, "bytes":len(data),
                    "sha256":hashlib.sha256(data).hexdigest(), "namespace":"SYNTHETIC_TEST_ONLY"}
            git_object_read(repo / ".git", spec, synthetic=True)

    def nul_path() -> None:
        with_synthetic_spec(lambda spec, _git_dir: spec.update(path="fixture.json\0suffix"))

    record("V4-REG-C97-SAF-V3-001-DUPLICATE-TOPLEVEL", duplicate_top_level)
    record("V4-REG-C97-SAF-V3-002-DUPLICATE-NESTED-GATE", duplicate_nested_gate)
    record("V4-REG-C97-SAF-V3-003-MUTABLE-40CHAR-REF", mutable_ref)
    record("V4-REG-C97-SAF-V3-004-WINDOWS-DRIVE-FORWARD-SLASH", windows_drive)
    record("V4-REG-C97-SAF-V3-005-PATH-NUL", nul_path)
    return results


def v5_regression_results(base: dict[str, Any], runtime_state: str) -> list[dict[str, Any]]:
    """Stable local regressions for C99-SAF-V4-001..005 plus controls."""
    results: list[dict[str, Any]] = []

    def record(case_id: str, expected: str, fn: Callable[[], None]) -> None:
        observed = "PASS"
        diagnostic = None
        try:
            fn()
        except ContractError as exc:
            observed = "REJECT"
            diagnostic = str(exc)
        except Exception as exc:
            observed = "ERROR_UNTYPED"
            diagnostic = f"{type(exc).__name__}: {exc}"
        results.append({"case_id": case_id, "expected": expected, "observed": observed,
                        "matched": observed == expected, "diagnostic": diagnostic})

    template = {
        "record_id": "SYNTHETIC", "commit": "a" * 40,
        "path": "nested/fixture.json", "mode": "100644", "object_type": "blob",
        "git_blob": "b" * 40, "bytes": 1, "sha256": "c" * 64,
        "namespace": "SYNTHETIC_TEST_ONLY",
    }

    def path_spec(path: str) -> None:
        spec = copy.deepcopy(template)
        spec["path"] = path
        validate_record_spec(spec, "v5 path regression")

    for number, (label, path) in enumerate([
        ("LF", "control/new\nline.json"),
        ("TAB", "control/tab\tname.json"),
        ("CR", "control/cr\rname.json"),
        ("DEL", "control/del\x7fname.json"),
        ("C0-US", "control/unit\x1fseparator.json"),
    ], 1):
        record(f"V5-REG-C99-SAF-V4-001-{number:03d}-{label}", "REJECT",
               lambda path=path: path_spec(path))
    record("V5-CTRL-C99-SAF-V4-001-UTF8", "PASS",
           lambda: path_spec("unicode/évidence/水.json"))

    def normal_git() -> None:
        td, git_dir, spec, _ = make_synthetic_git()
        try:
            git_object_read(git_dir, spec, synthetic=True)
        finally:
            td.cleanup()

    def replacement_git() -> None:
        td, git_dir, spec, meta = make_synthetic_git()
        try:
            env = {
                "PATH": os.environ.get("PATH", ""),
                "GIT_AUTHOR_NAME": "Project Om Test", "GIT_AUTHOR_EMAIL": "test@example.invalid",
                "GIT_COMMITTER_NAME": "Project Om Test", "GIT_COMMITTER_EMAIL": "test@example.invalid",
                "GIT_AUTHOR_DATE": "2000-01-01T00:00:00Z", "GIT_COMMITTER_DATE": "2000-01-01T00:00:00Z",
            }
            replacement = subprocess.run(
                ["git", f"--git-dir={git_dir}", "commit-tree", meta["tree"]],
                input=b"replacement with identical tree\n", env=env, check=True,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout.decode().strip()
            subprocess.run(["git", f"--git-dir={git_dir}", "replace", spec["commit"], replacement],
                           check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            git_object_read(git_dir, spec, synthetic=True)
        finally:
            td.cleanup()

    record("V5-REG-C99-SAF-V4-002-REPLACE-REF", "REJECT", replacement_git)
    record("V5-CTRL-C99-SAF-V4-002-NO-REPLACE", "PASS", normal_git)

    def parent_symlink() -> None:
        td, git_dir, spec, _ = make_synthetic_git()
        try:
            alias = Path(td.name) / "alias-root"
            alias.symlink_to(Path(td.name), target_is_directory=True)
            git_object_read(alias / git_dir.relative_to(td.name), spec, synthetic=True)
        finally:
            td.cleanup()

    record("V5-REG-C99-SAF-V4-003-PARENT-SYMLINK", "REJECT", parent_symlink)
    record("V5-CTRL-C99-SAF-V4-003-NORMAL-PARENTS", "PASS", normal_git)

    def json_bytes(data: bytes) -> None:
        with tempfile.TemporaryDirectory(prefix="om-c100-v5-json-") as td_name:
            path = Path(td_name) / "input.json"
            path.write_bytes(data)
            load_json(path)

    record("V5-REG-C99-SAF-V4-004-DEPTH-20000", "REJECT",
           lambda: json_bytes(("[" * 20000 + "0" + "]" * 20000).encode("ascii")))
    moderate: Any = "leaf"
    for _ in range(64):
        moderate = {"node": moderate}
    record("V5-CTRL-C99-SAF-V4-004-DEPTH-64", "PASS",
           lambda: json_bytes(json.dumps(moderate, separators=(",", ":")).encode("utf-8")))

    record("V5-REG-C99-SAF-V4-005-MIXED-KEYS", "REJECT",
           lambda: obj({1: "x", "unknown": "y"}, {"expected"}, "mixed-key regression"))
    record("V5-CTRL-C99-SAF-V4-005-CANONICAL-KEYS", "PASS",
           lambda: obj({"expected": "value"}, {"expected"}, "canonical-key control"))
    return results


def v6_regression_results() -> list[dict[str, Any]]:
    """Stable Cycle100 blocker regressions plus valid bounded controls."""
    results: list[dict[str, Any]] = []

    def record(case_id: str, expected: str, fn: Callable[[], None]) -> None:
        observed = "PASS"
        diagnostic = None
        try:
            fn()
        except ContractError as exc:
            observed = "REJECT"
            diagnostic = f"{type(exc).__name__}: {exc}"
        except Exception as exc:
            observed = "ERROR_UNTYPED"
            diagnostic = f"{type(exc).__name__}: {exc}"
        results.append({
            "case_id": case_id, "expected": expected, "observed": observed,
            "matched": observed == expected, "diagnostic": diagnostic,
        })

    template = {
        "record_id": "SYNTHETIC", "commit": "a" * 40,
        "path": "nested/fixture.json", "mode": "100644", "object_type": "blob",
        "git_blob": "b" * 40, "bytes": 1, "sha256": "c" * 64,
        "namespace": "SYNTHETIC_TEST_ONLY",
    }

    record(
        "V6-REG-C100-SAF-V5-001-DRIVE-RELATIVE", "REJECT",
        lambda: validate_record_spec(dict(template, path="C:fixture.json"), "v6 path"),
    )
    record(
        "V6-CTRL-C100-SAF-V5-001-UTF8", "PASS",
        lambda: validate_record_spec(dict(template, path="unicode/évidence/水.json"), "v6 path"),
    )

    def json_bytes(data: bytes) -> None:
        with tempfile.TemporaryDirectory(prefix="om-c101-v6-json-") as td_name:
            path = Path(td_name) / "input.json"
            path.write_bytes(data)
            load_json(path)

    record(
        "V6-REG-C100-SAF-V5-002-PREDECODE-BYTES", "REJECT",
        lambda: json_bytes(b'{"value":"' + b"x" * 2_000_000 + b'"}'),
    )
    record(
        "V6-CTRL-C100-SAF-V5-002-BOUNDED-JSON", "PASS",
        lambda: json_bytes(b'{"items":[' + b",".join([b"0"] * 2048) + b']}'),
    )
    record("V6-REG-C100-SAF-V5-003-NAN", "REJECT",
           lambda: json_bytes(b'{"value":NaN}'))
    record("V6-REG-C100-SAF-V5-003-INFINITY", "REJECT",
           lambda: json_bytes(b'{"value":Infinity}'))
    record(
        "V6-REG-C100-SAF-V5-004-HUGE-INTEGER-TYPED", "REJECT",
        lambda: json_bytes(b'{"value":' + b"1" * 5000 + b'}'),
    )

    def normal_git() -> None:
        td, git_dir, spec, _ = make_synthetic_git()
        try:
            git_object_read(git_dir, spec, synthetic=True)
        finally:
            td.cleanup()

    record("V6-CTRL-C100-SAF-V5-005-NORMAL-BARE", "PASS", normal_git)

    def internal_objects_symlink() -> None:
        td, git_dir, spec, _ = make_synthetic_git()
        moved = Path(td.name) / "external-objects"
        try:
            (git_dir / "objects").rename(moved)
            (git_dir / "objects").symlink_to(moved, target_is_directory=True)
            git_object_read(git_dir, spec, synthetic=True)
        finally:
            td.cleanup()

    def alternates_file() -> None:
        td, git_dir, spec, _ = make_synthetic_git()
        try:
            info = git_dir / "objects" / "info"
            info.mkdir(parents=True, exist_ok=True)
            (info / "alternates").write_text("/tmp/external-objects\n", encoding="utf-8")
            git_object_read(git_dir, spec, synthetic=True)
        finally:
            td.cleanup()

    def linked_commondir() -> None:
        td, git_dir, spec, _ = make_synthetic_git()
        try:
            (git_dir / "commondir").write_text("../external-common\n", encoding="utf-8")
            git_object_read(git_dir, spec, synthetic=True)
        finally:
            td.cleanup()

    record("V6-REG-C100-SAF-V5-005-OBJECTS-SYMLINK", "REJECT", internal_objects_symlink)
    record("V6-REG-C100-SAF-V5-005-ALTERNATES", "REJECT", alternates_file)
    record("V6-REG-C100-SAF-V5-005-COMMONDIR", "REJECT", linked_commondir)

    def caller_path_spoof() -> None:
        td, git_dir, spec, _ = make_synthetic_git()
        old_path = os.environ.get("PATH")
        try:
            fake_dir = Path(td.name) / "fake-bin"
            fake_dir.mkdir()
            fake_git = fake_dir / "git"
            fake_git.write_text("#!/bin/sh\nexit 99\n", encoding="utf-8")
            fake_git.chmod(0o700)
            os.environ["PATH"] = str(fake_dir)
            git_object_read(git_dir, spec, synthetic=True)
        finally:
            if old_path is None:
                os.environ.pop("PATH", None)
            else:
                os.environ["PATH"] = old_path
            td.cleanup()

    record("V6-CTRL-C100-SAF-V5-006-CALLER-PATH-IGNORED", "PASS", caller_path_spoof)

    def deterministic_toctou_swap() -> None:
        td, git_dir, spec, _ = make_synthetic_git()
        original_validate = validate_git_dir
        backup = Path(td.name) / "validated-original.git"
        replacement = Path(td.name) / "post-check-external.git"
        import shutil
        shutil.copytree(git_dir, replacement)
        swapped = False

        def validate_then_swap(path: Path) -> None:
            nonlocal swapped
            original_validate(path)
            if not swapped:
                path.rename(backup)
                path.symlink_to(replacement, target_is_directory=True)
                swapped = True

        globals()["validate_git_dir"] = validate_then_swap
        try:
            git_object_read(git_dir, spec, synthetic=True)
        finally:
            globals()["validate_git_dir"] = original_validate
            if git_dir.is_symlink():
                git_dir.unlink()
            if backup.exists():
                backup.rename(git_dir)
            td.cleanup()

    record("V6-REG-C100-SAF-V5-007-POST-LSTAT-SWAP", "REJECT",
           deterministic_toctou_swap)

    def descriptor_cleanup() -> None:
        before = fd_count()
        for _ in range(4):
            normal_git()
        after = fd_count()
        if before >= 0 and after != before:
            raise RuntimeError(f"descriptor drift before={before} after={after}")

    record("V6-CTRL-C100-SAF-V5-007-FD-CLEANUP", "PASS", descriptor_cleanup)
    return results


def fd_count()->int:
    try:return len(list(Path("/proc/self/fd").iterdir()))
    except OSError:return -1


def identity(path:Path)->dict[str,Any]:
    data=path.read_bytes(); return {"path":path.name,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"git_blob":git_blob(data)}


def main()->int:
    cases_doc=load_json(CASES_PATH)
    obj(cases_doc,{"schema_version","retained_v2_cases","retained_cycle97_safety_semantics","focused_bool_int_regressions","focused_filesystem_regressions","new_git_path_object_negatives","synthetic_git_mechanics_controls","cycle98_v4_regressions","retained_v4_total","cycle99_v5_regressions","cycle99_v5_controls","retained_v5_total","cycle100_v6_regressions","cycle100_v6_controls","expected_total","required_zeroes","authority_notice"},"cases")
    for key in ("retained_v2_cases","retained_cycle97_safety_semantics","focused_bool_int_regressions","focused_filesystem_regressions","new_git_path_object_negatives","synthetic_git_mechanics_controls","cycle98_v4_regressions","retained_v4_total","cycle99_v5_regressions","cycle99_v5_controls","retained_v5_total","cycle100_v6_regressions","cycle100_v6_controls","expected_total"): i(cases_doc[key],f"cases.{key}")
    if cases_doc["retained_v4_total"]!=192 or cases_doc["retained_v5_total"]!=206 or cases_doc["cycle100_v6_regressions"]!=9 or cases_doc["cycle100_v6_controls"]!=5 or cases_doc["expected_total"]!=220: raise ContractError("cases expected total drift")
    index=load_json(INDEX_PATH); records_preview=arr(index.get("repository_objects"),"repository objects preview")
    runtime_state=production_authority_state(records_preview)
    if runtime_state!="AUTHORITY_UNAVAILABLE": raise ContractError("current candidate expects typed fail-stop authority unavailability")
    base={"index":index,"authority":load_json(AUTH_PATH),"rights":load_json(RIGHTS_PATH)}
    before=fd_count(); results=[]
    retained=base_mutations()
    results.extend(run_doc_case(cid,expected,fn,base,runtime_state) for cid,expected,fn in retained)
    # Cycle97 semantics: repeat its 54 retained contract cases, 28 fresh cases, 12 publication cases, 3 filesystem cases.
    results.extend(run_doc_case("C97-"+cid,expected,fn,base,runtime_state) for cid,expected,fn in retained[:54])
    results.extend(run_doc_case(cid,expected,fn,base,runtime_state) for cid,expected,fn in c97_fresh_mutations())
    results.extend(synthetic_publication_cases())
    results.extend(filesystem_results("C97-FS",False))
    # Focused duplicates make closure explicit.
    focused=[("FOCUS-TYPE-001",lambda bu:bu["authority"]["gate_state"].update(raw_bodies_published=False)),("FOCUS-TYPE-002",lambda bu:bu["rights"]["gate_state"].update(raw_bodies_published=False)),("FOCUS-TYPE-003",lambda bu:bu["authority"]["opaque_body_slots"][0].update(body_evidence_present=0)),("FOCUS-TYPE-004",lambda bu:bu["rights"]["gate_state"].update(legal_advice_claimed=0))]
    results.extend(run_doc_case(cid,"REJECT",fn,base,runtime_state) for cid,fn in focused)
    results.extend(filesystem_results("FOCUS-FS",False))
    gr=git_results(); results.extend(gr)
    results.extend(v4_regression_results(base, runtime_state))
    results.extend(v5_regression_results(base, runtime_state))
    results.extend(v6_regression_results())
    after=fd_count()
    if len(results)!=220: raise ContractError(f"constructed case total {len(results)}")
    unsafe=sum(r["expected"]=="REJECT" and r["observed"]=="PASS" for r in results); false=sum(r["expected"]=="PASS" and r["observed"]!="PASS" for r in results); untyped=sum(r["observed"]=="ERROR_UNTYPED" for r in results)
    summary={"total":len(results),"matched":sum(r["matched"] for r in results),"retained_v3":f'{sum(r["matched"] for r in results[:187])}/187',"retained_v4":f'{sum(r["matched"] for r in results[:192])}/192',"retained_v5":f'{sum(r["matched"] for r in results[:206])}/206',"retained_v2":f'{sum(r["matched"] for r in results[:66])}/66',"retained_cycle97_safety_semantics":f'{sum(r["matched"] for r in results[66:163])}/97',"focused_bool_int":f'{sum(r["matched"] for r in results[163:167])}/4',"focused_filesystem":f'{sum(r["matched"] for r in results[167:170])}/3',"git_and_path_mechanics":f'{sum(r["matched"] for r in results[170:187])}/17',"synthetic_controls":"2/2" if all(r["matched"] for r in results[170:172]) else "FAIL","git_path_object_negatives":"15/15" if all(r["matched"] for r in results[172:187]) else "FAIL","cycle98_v4_regressions":f'{sum(r["matched"] for r in results[187:192])}/5',"cycle99_v5_regressions_and_controls":f'{sum(r["matched"] for r in results[192:206])}/14',"cycle100_v6_regressions_and_controls":f'{sum(r["matched"] for r in results[206:220])}/14',"unsafe_accepts":unsafe,"false_rejects":false,"untyped_errors":untyped,"fd_before":before,"fd_after":after,"fd_delta":after-before if before>=0 and after>=0 else None}
    passed=summary["matched"]==220 and unsafe==false==untyped==0 and summary["fd_delta"] in (0,None)
    receipt={"schema_version":"authority-join-execution-receipt.v7-core","candidate_id":"C103-AUTHORITY-JOIN-V7","command_contract":"PYTHONDONTWRITEBYTECODE=1 timeout 30s python3 validate_authority_join_v7.py","determinism":"NO_CLOCK_RANDOM_NETWORK_CALLER_AUTHORITY_OR_EXTERNAL_SOURCE_AUTHENTICATION","limits":{"json_max_bytes":JSON_MAX_BYTES,"json_max_depth":JSON_MAX_DEPTH,"json_max_nodes":JSON_MAX_NODES,"json_max_container_width":JSON_MAX_CONTAINER_WIDTH,"json_max_number_digits":JSON_MAX_NUMBER_DIGITS,"json_max_abs_exponent":JSON_MAX_ABS_EXPONENT,"git_timeout_seconds":5,"git_config_max_bytes":GIT_CONFIG_MAX_BYTES,"git_metadata_max_entries":GIT_METADATA_MAX_ENTRIES},"trusted_git":{"absolute_path":str(TRUSTED_GIT),"bytes":TRUSTED_GIT_BYTES,"sha256":TRUSTED_GIT_SHA256},"production_authority":{"fixed_git_dir":".repository-object-db","state":runtime_state,"ordinary_local_files_authoritative":False,"synthetic_git_authoritative":False},"input_identities":[identity(p) for p in (INDEX_PATH,AUTH_PATH,RIGHTS_PATH,CASES_PATH,Path(__file__).resolve())],"case_summary":summary,"results":results,"blockers_closed_locally":["C100-SAF-V5-001","C100-SAF-V5-002","C100-SAF-V5-003","C100-SAF-V5-004","C100-SAF-V5-005","C100-SAF-V5-006","C100-SAF-V5-007","C101-SAF-V6-001","C101-SAF-V6-002","C101-SAF-V6-003","C101-SAF-V6-004","C101-SAF-V6-005","C101-SAF-V6-006","C101-SAF-V6-007","C101-SAF-V6-008"],"retained_gates":{"accepted_mappings":"0/4","source_bodies_authenticated":"0/4","publishable_full_bodies":"0/4","raw_bodies_published":0,"gate_promotions":0,"phase1":"IN_PROGRESS"},"verdict":"PASS_BOUNDED_CANDIDATE_PENDING_FRESH_EXACT_HEAD_INDEPENDENT_SAFETY" if passed else "FAIL_PRESERVED"}
    sys.stdout.write(json.dumps(receipt,indent=2,sort_keys=True)+"\n"); return 0 if passed else 1


if __name__=="__main__":
    try: raise SystemExit(main())
    except ContractError as exc:
        sys.stderr.write(f"FAIL_PRESERVED: {exc}\n"); raise SystemExit(2)
