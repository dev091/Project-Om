#!/usr/bin/env python3
"""Bounded, immutable-Git reproduction of the Cycle 110 evidence payload root."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import pathlib
import re
import selectors
import signal
import stat
import subprocess
import sys
import time
import unicodedata
from typing import Any

ALGORITHM_ID = "project-om.payload-root.compact-json-array-lf.sha256.v4"
LEGACY_ALGORITHM_IDS = (
    "project-om.payload-root.compact-json-array-lf.sha256.v1",
    "project-om.payload-root.compact-json-array-lf.sha256.v2",
    "project-om.payload-root.compact-json-array-lf.sha256.v3",
)
ENTRY_KEYS = ("path", "git_blob_sha", "sha256", "size_bytes")
ROOT_KEYS = {
    "schema_version", "repository", "cycle_id", "role", "runtime_id",
    "target_pr37_head", "candidate_commit", "payload_commit",
    "payload_root_sha256", "payloads", "manifest_published_last", "verdict",
}
HEX40 = re.compile(r"[0-9a-f]{40}\Z")
HEX64 = re.compile(r"[0-9a-f]{64}\Z")
DRIVE_PREFIX = re.compile(r"[A-Za-z]:")
WINDOWS_RESERVED = re.compile(r"(?:CON|PRN|AUX|NUL|CLOCK\$|COM[1-9¹²³]|LPT[1-9¹²³])(?:\..*)?\Z", re.IGNORECASE)

MAX_DOCUMENT_BYTES = 16_384
MAX_JSON_DEPTH = 64
MAX_JSON_TOKENS = 4_096
MAX_CONTAINER_WIDTH = 256
MAX_STRING_CODEPOINTS = 4_096
MAX_INTEGER_DIGITS = 19
MAX_SIZE = 2**63 - 1
GIT_TIMEOUT_SECONDS = 10
MAX_GIT_STDOUT_BYTES = MAX_DOCUMENT_BYTES
MAX_GIT_STDERR_BYTES = MAX_DOCUMENT_BYTES
GIT_READ_CHUNK_BYTES = 4096
GIT_EXECUTABLE = "/usr/local/bin/git"
LAST_GIT_CAPTURE_STATS: dict[str, int | bool] = {}

BOUND_MANIFEST_SIZE = 2106
BOUND_MANIFEST_SHA256 = "2b3102ea6ff0e02ab09f0ae9881278c37bb042a774b33d7452d1befb16b3053b"
BOUND_MANIFEST_GIT_BLOB = "76c54a7b844e1e1d6fe3f8b7527cd5bf8621e988"
BOUND_REPOSITORY = "dev091/Project-Om"
BOUND_EVIDENCE_HEAD = "fbb2e4119f2efa069f09b877cea67347dc172697"
BOUND_MANIFEST_PATH = "research/operations/cycles/20260914T205628Z-cycle110-artifacts/workbench_v2/artifact-manifest.json"
BOUND_PAYLOAD_ROOT = "bf474cfb53d686fdd635291c92b22747dbb61c330ae89533e1ea0ae24a75b856"
BOUND_PREIMAGE_BYTES = 1277
BOUND_ROOT_FIELDS = {
    "schema_version": "1.0", "repository": BOUND_REPOSITORY,
    "cycle_id": "20260914T205628Z-cycle110",
    "role": "ai_for_science::computational_scientist",
    "runtime_id": "/root/cycle110_workbench_v2",
    "target_pr37_head": "2049abf1cf7fed4fb0a1698eb2b1f88b63469407",
    "candidate_commit": "236a7579f7bafbc3c0a4fa89313c1b289fda78f0",
    "payload_commit": "f156fdcf263bd9ada7189df964d22bece927a539",
    "payload_root_sha256": BOUND_PAYLOAD_ROOT,
    "manifest_published_last": True,
    "verdict": "PASS_BOUNDED_CANDIDATE_REQUIRES_INDEPENDENT_REVIEW",
}
BOUND_PAYLOAD_IDENTITIES = (
    ("research/operations/cycles/20260914T205628Z-cycle110-artifacts/workbench_v2/attacks.json", "6db21a569514b86af075b6043f92835fcd90741e", "a5b4a7a5b0d1d98f506ddb4ab124b53ba0d82e3f55bf9366fb113e71f7a583a5", 1106),
    ("research/operations/cycles/20260914T205628Z-cycle110-artifacts/workbench_v2/commands.log", "109ef92dda97b4de6a336f0d72b2070c57f4b89b", "6f4aacb9d5b739fca518853d6c3e63ff50e0d44888c8c772ddc6195833afcb40", 388),
    ("research/operations/cycles/20260914T205628Z-cycle110-artifacts/workbench_v2/execution-summary.json", "3997709768af78aab163f802df5430112c9fbd82", "a08ae45d2b1747abb5a40de57c68273f9ef08ebbb6f8305b001e1bc8ec39459a", 1182),
    ("research/operations/cycles/20260914T205628Z-cycle110-artifacts/workbench_v2/result.md", "4433870d633eda17f7146bf8e90d6e756af38525", "d35ef40f9216c79b195c6b05139673651d1784defd82f043e3a880c8d7e7b112", 2918),
    ("research/operations/cycles/20260914T205628Z-cycle110-artifacts/workbench_v2/source-identities.json", "a61da78253672a6a22e67e1223b29e593d6a8bce", "a5f05457c4e779c8d02c33abe759306deb685b7713f14c680386bc486b3ef22c", 891),
)


class PayloadRootError(ValueError):
    """Stable typed rejection for malformed, unbounded, or unbound inputs."""


def _typed_str(value: Any, field: str) -> str:
    if type(value) is not str:
        raise PayloadRootError(f"{field} must be an exact built-in string")
    _validate_unicode_scalar(value, field)
    return value


def _validate_unicode_scalar(value: str, field: str) -> None:
    if len(value) > MAX_STRING_CODEPOINTS:
        raise PayloadRootError(f"{field} exceeds the string limit")
    if any(0xD800 <= ord(ch) <= 0xDFFF for ch in value):
        raise PayloadRootError(f"{field} contains a non-scalar Unicode value")


def _scan_json_bounds(raw: bytes) -> None:
    depth = tokens = 0
    in_string = escaped = False
    string_units = 0
    for byte in raw:
        if in_string:
            if escaped:
                escaped = False
            elif byte == 0x5C:
                escaped = True
            elif byte == 0x22:
                in_string = False
                tokens += 1
                string_units = 0
            else:
                string_units += 1
                if string_units > MAX_STRING_CODEPOINTS * 6:
                    raise PayloadRootError("JSON string token exceeds the byte limit")
            continue
        if byte == 0x22:
            in_string = True
        elif byte in (0x7B, 0x5B):
            depth += 1; tokens += 1
            if depth > MAX_JSON_DEPTH:
                raise PayloadRootError("JSON nesting exceeds the depth limit")
        elif byte in (0x7D, 0x5D):
            depth -= 1; tokens += 1
            if depth < 0:
                raise PayloadRootError("JSON delimiters are unbalanced")
        elif byte in (0x2C, 0x3A):
            tokens += 1
        if tokens > MAX_JSON_TOKENS:
            raise PayloadRootError("JSON token count exceeds the limit")
    if in_string or depth != 0:
        raise PayloadRootError("JSON document is structurally incomplete")


def _parse_int(token: str) -> int:
    digits = token[1:] if token.startswith("-") else token
    if len(digits) > MAX_INTEGER_DIGITS:
        raise PayloadRootError("JSON integer token exceeds the digit limit")
    try:
        return int(token)
    except ValueError as exc:
        raise PayloadRootError("invalid JSON integer token") from exc


def _parse_float(token: str) -> float:
    if len(token) > 128:
        raise PayloadRootError("JSON float token exceeds the length limit")
    try:
        value = float(token)
    except ValueError as exc:
        raise PayloadRootError("invalid JSON float token") from exc
    if not math.isfinite(value):
        raise PayloadRootError("non-finite JSON number is forbidden")
    return value


def _reject_constant(value: str) -> None:
    raise PayloadRootError(f"non-finite JSON number is forbidden: {value}")


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    if len(pairs) > MAX_CONTAINER_WIDTH:
        raise PayloadRootError("JSON object exceeds the width limit")
    result: dict[str, Any] = {}
    for key, value in pairs:
        if type(key) is not str:
            raise PayloadRootError("JSON object key must be an exact built-in string")
        _validate_unicode_scalar(key, "JSON key")
        if key in result:
            raise PayloadRootError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _validate_tree(value: Any, depth: int = 0) -> None:
    if depth > MAX_JSON_DEPTH:
        raise PayloadRootError("decoded JSON exceeds the depth limit")
    if type(value) is dict:
        if len(value) > MAX_CONTAINER_WIDTH:
            raise PayloadRootError("JSON object exceeds the width limit")
        for key, child in value.items():
            _typed_str(key, "JSON key")
            _validate_tree(child, depth + 1)
    elif type(value) is list:
        if len(value) > MAX_CONTAINER_WIDTH:
            raise PayloadRootError("JSON array exceeds the width limit")
        for child in value:
            _validate_tree(child, depth + 1)
    elif type(value) is str:
        _validate_unicode_scalar(value, "JSON string")
    elif type(value) not in (int, float, bool, type(None)):
        raise PayloadRootError("JSON contains a non-standard runtime type")
    elif type(value) is float and not math.isfinite(value):
        raise PayloadRootError("non-finite JSON number is forbidden")


def parse_json_document(raw: Any) -> dict[str, Any]:
    if type(raw) is not bytes:
        raise PayloadRootError("manifest body must be exact bytes")
    if len(raw) > MAX_DOCUMENT_BYTES:
        raise PayloadRootError("manifest body exceeds the byte limit")
    _scan_json_bounds(raw)
    try:
        text = raw.decode("utf-8", errors="strict")
        value = json.loads(text, object_pairs_hook=_unique_object,
                           parse_int=_parse_int, parse_float=_parse_float,
                           parse_constant=_reject_constant)
    except PayloadRootError:
        raise
    except (UnicodeError, json.JSONDecodeError, ValueError, RecursionError) as exc:
        raise PayloadRootError(f"manifest is not bounded strict UTF-8 JSON: {type(exc).__name__}") from exc
    if type(value) is not dict:
        raise PayloadRootError("manifest root must be an exact built-in object")
    _validate_tree(value)
    return value


def _canonical_path(value: Any) -> str:
    value = _typed_str(value, "path")
    if not value or value.startswith("/") or "\\" in value or DRIVE_PREFIX.match(value):
        raise PayloadRootError("path must be a non-empty repository-relative POSIX path")
    if unicodedata.normalize("NFC", value) != value:
        raise PayloadRootError("path must be Unicode NFC")
    for char in value:
        cp = ord(char)
        if cp < 0x20 or 0x7F <= cp <= 0x9F:
            raise PayloadRootError("path contains C0/C1/DEL control characters")
        if unicodedata.bidirectional(char) in {"LRE", "RLE", "LRO", "RLO", "PDF", "LRI", "RLI", "FSI", "PDI"}:
            raise PayloadRootError("path contains a bidi-control character")
    parts = value.split("/")
    if any(part in ("", ".", "..") for part in parts):
        raise PayloadRootError("path contains an empty, dot, or parent segment")
    for part in parts:
        if part.endswith((".", " ")) or ":" in part or WINDOWS_RESERVED.fullmatch(part):
            raise PayloadRootError("path is not portable across authority hosts")
    if pathlib.PurePosixPath(value).as_posix() != value:
        raise PayloadRootError("path is not canonical POSIX form")
    return value


def canonical_preimage(payloads: Any) -> bytes:
    if type(payloads) is not list:
        raise PayloadRootError("payloads must be an exact built-in array")
    if len(payloads) > MAX_CONTAINER_WIDTH:
        raise PayloadRootError("payloads exceed the width limit")
    normalized: list[dict[str, Any]] = []
    seen: set[str] = set()
    for index, item in enumerate(payloads):
        if type(item) is not dict:
            raise PayloadRootError(f"payload {index} must be an exact built-in object")
        if any(type(k) is not str for k in item) or set(item) != set(ENTRY_KEYS):
            raise PayloadRootError(f"payload {index} must contain exactly {ENTRY_KEYS!r}")
        path = _canonical_path(item["path"])
        if path in seen:
            raise PayloadRootError(f"duplicate payload path: {path}")
        seen.add(path)
        blob = _typed_str(item["git_blob_sha"], "git_blob_sha")
        digest = _typed_str(item["sha256"], "sha256")
        size = item["size_bytes"]
        if not HEX40.fullmatch(blob):
            raise PayloadRootError(f"payload {index} has invalid git_blob_sha")
        if not HEX64.fullmatch(digest):
            raise PayloadRootError(f"payload {index} has invalid sha256")
        if type(size) is not int or not 0 <= size <= MAX_SIZE:
            raise PayloadRootError(f"payload {index} size_bytes is not a bounded exact integer")
        normalized.append({"path": path, "git_blob_sha": blob, "sha256": digest, "size_bytes": size})
    normalized.sort(key=lambda entry: entry["path"].encode("utf-8", "strict"))
    try:
        return json.dumps(normalized, ensure_ascii=False, separators=(",", ":")).encode("utf-8", "strict") + b"\n"
    except (UnicodeError, TypeError, ValueError, RecursionError) as exc:
        raise PayloadRootError(f"canonical payload encoding failed: {type(exc).__name__}") from exc


def payload_root(payloads: Any) -> tuple[str, int]:
    preimage = canonical_preimage(payloads)
    return hashlib.sha256(preimage).hexdigest(), len(preimage)


def _payload_identities(payloads: Any) -> tuple[tuple[Any, ...], ...]:
    canonical_preimage(payloads)
    return tuple(sorted((x["path"], x["git_blob_sha"], x["sha256"], x["size_bytes"]) for x in payloads))


def load_bound_manifest_bytes(raw: Any) -> dict[str, Any]:
    manifest = parse_json_document(raw)
    if any(type(k) is not str for k in manifest) or set(manifest) != ROOT_KEYS:
        raise PayloadRootError("manifest root keys do not match the immutable contract")
    for key, expected in BOUND_ROOT_FIELDS.items():
        value = manifest.get(key)
        if type(value) is not type(expected) or value != expected:
            raise PayloadRootError(f"manifest field is not the immutable expected identity: {key}")
    if _payload_identities(manifest.get("payloads")) != tuple(sorted(BOUND_PAYLOAD_IDENTITIES)):
        raise PayloadRootError("payload eligible set does not match the immutable five-entry contract")
    digest, count = payload_root(manifest["payloads"])
    if (digest, count) != (BOUND_PAYLOAD_ROOT, BOUND_PREIMAGE_BYTES):
        raise PayloadRootError("canonical root does not match the immutable historical contract")
    if len(raw) != BOUND_MANIFEST_SIZE or hashlib.sha256(raw).hexdigest() != BOUND_MANIFEST_SHA256:
        raise PayloadRootError("manifest bytes do not match the immutable source body identity")
    return manifest


def _git_blob_sha1(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def _safe_repository_dir(value: Any) -> str:
    value = _typed_str(value, "repository directory")
    # Reject before pathlib, lstat, or subprocess: embedded NUL otherwise leaks
    # ValueError from several host APIs and violates the stable typed boundary.
    if "\0" in value:
        raise PayloadRootError("repository directory contains an embedded NUL")
    path = pathlib.Path(value)
    if not path.is_absolute() or any(part in (".", "..") for part in path.parts):
        raise PayloadRootError("repository directory must be an absolute canonical path")
    try:
        resolved = path.resolve(strict=True)
        if str(resolved) != value:
            raise PayloadRootError("repository directory aliases are forbidden")
        current = pathlib.Path(path.anchor)
        for part in path.parts[1:]:
            current /= part
            if stat.S_ISLNK(os.lstat(current).st_mode):
                raise PayloadRootError("repository directory symlinks are forbidden")
    except PayloadRootError:
        raise
    except OSError as exc:
        raise PayloadRootError(f"repository directory cannot be inspected: {type(exc).__name__}") from exc
    return value


def _terminate_process(proc: subprocess.Popen[bytes]) -> None:
    """Terminate the isolated process group and close both capture pipes."""
    if proc.poll() is None:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except (OSError, ProcessLookupError):
            try:
                proc.kill()
            except OSError:
                pass
    for stream in (proc.stdout, proc.stderr):
        if stream is not None:
            try:
                stream.close()
            except OSError:
                pass
    try:
        proc.wait(timeout=1)
    except (OSError, subprocess.SubprocessError):
        try:
            proc.kill()
            proc.wait(timeout=1)
        except (OSError, subprocess.SubprocessError):
            pass


def _bounded_git_capture(command: list[str], env: dict[str, str]) -> tuple[int, bytes, bytes]:
    """Capture Git incrementally; never retain more than either declared ceiling."""
    global LAST_GIT_CAPTURE_STATS
    LAST_GIT_CAPTURE_STATS = {
        "stdout_bytes_retained": 0,
        "stderr_bytes_retained": 0,
        "largest_requested_read": 0,
        "overflow_rejected": False,
    }
    try:
        proc = subprocess.Popen(
            command,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env,
            start_new_session=True,
        )
    except OSError as exc:
        raise PayloadRootError(f"immutable Git read failed: {type(exc).__name__}") from exc

    assert proc.stdout is not None and proc.stderr is not None
    selector = selectors.DefaultSelector()
    stdout = bytearray()
    stderr = bytearray()
    limits = {proc.stdout: MAX_GIT_STDOUT_BYTES, proc.stderr: MAX_GIT_STDERR_BYTES}
    buffers = {proc.stdout: stdout, proc.stderr: stderr}
    selector.register(proc.stdout, selectors.EVENT_READ)
    selector.register(proc.stderr, selectors.EVENT_READ)
    deadline = time.monotonic() + GIT_TIMEOUT_SECONDS
    try:
        while selector.get_map():
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise PayloadRootError("immutable Git read exceeded the time limit")
            events = selector.select(remaining)
            if not events:
                raise PayloadRootError("immutable Git read exceeded the time limit")
            for key, _ in events:
                stream = key.fileobj
                buf = buffers[stream]
                limit = limits[stream]
                # Read at most the remaining budget plus one sentinel byte. This
                # proves overflow without materializing the producer's full output.
                allowance = limit - len(buf)
                request_size = min(GIT_READ_CHUNK_BYTES, allowance + 1)
                LAST_GIT_CAPTURE_STATS["largest_requested_read"] = max(
                    int(LAST_GIT_CAPTURE_STATS["largest_requested_read"]), request_size
                )
                chunk = os.read(stream.fileno(), request_size)
                if not chunk:
                    selector.unregister(stream)
                    continue
                if len(chunk) > allowance:
                    label = "stdout" if stream is proc.stdout else "stderr"
                    LAST_GIT_CAPTURE_STATS["overflow_rejected"] = True
                    raise PayloadRootError(f"immutable Git {label} exceeds the byte limit")
                buf.extend(chunk)
                LAST_GIT_CAPTURE_STATS["stdout_bytes_retained"] = len(stdout)
                LAST_GIT_CAPTURE_STATS["stderr_bytes_retained"] = len(stderr)
        returncode = proc.wait(timeout=max(0.001, deadline - time.monotonic()))
        return returncode, bytes(stdout), bytes(stderr)
    except PayloadRootError:
        raise
    except (OSError, subprocess.SubprocessError) as exc:
        raise PayloadRootError(f"immutable Git read failed: {type(exc).__name__}") from exc
    finally:
        LAST_GIT_CAPTURE_STATS["stdout_bytes_retained"] = len(stdout)
        LAST_GIT_CAPTURE_STATS["stderr_bytes_retained"] = len(stderr)
        selector.close()
        _terminate_process(proc)


def _git(repository_dir: str, *args: str) -> bytes:
    env = {"PATH": "/usr/bin:/bin", "LC_ALL": "C", "LANG": "C",
           "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null",
           "GIT_CONFIG_SYSTEM": "/dev/null"}
    returncode, stdout, _stderr = _bounded_git_capture(
        [GIT_EXECUTABLE, "--no-replace-objects", "-C", repository_dir, *args],
        env,
    )
    if returncode != 0:
        raise PayloadRootError("immutable Git read rejected the requested object")
    return stdout


def read_exact_git_blob(repository_dir: Any, revision: Any, path: Any,
                        expected_blob: Any, expected_sha256: Any,
                        expected_size: Any) -> bytes:
    repo = _safe_repository_dir(repository_dir)
    revision = _typed_str(revision, "revision")
    path = _canonical_path(path)
    expected_blob = _typed_str(expected_blob, "expected Git blob")
    expected_sha256 = _typed_str(expected_sha256, "expected SHA-256")
    if not HEX40.fullmatch(revision) or not HEX40.fullmatch(expected_blob) or not HEX64.fullmatch(expected_sha256):
        raise PayloadRootError("Git object identities must be lowercase full-length hashes")
    if type(expected_size) is not int or not 0 <= expected_size <= MAX_DOCUMENT_BYTES:
        raise PayloadRootError("expected Git object size must be a bounded exact integer")
    resolved = _git(repo, "rev-parse", "--verify", revision + "^{commit}").strip()
    if resolved != revision.encode("ascii"):
        raise PayloadRootError("Git revision did not resolve to the exact requested commit")
    raw = _git(repo, "cat-file", "blob", revision + ":" + path)
    if len(raw) != expected_size or hashlib.sha256(raw).hexdigest() != expected_sha256 or _git_blob_sha1(raw) != expected_blob:
        raise PayloadRootError("Git blob body does not match all immutable identities")
    return raw


def load_bound_manifest_from_git(repository_dir: Any) -> dict[str, Any]:
    raw = read_exact_git_blob(repository_dir, BOUND_EVIDENCE_HEAD, BOUND_MANIFEST_PATH,
                              BOUND_MANIFEST_GIT_BLOB, BOUND_MANIFEST_SHA256,
                              BOUND_MANIFEST_SIZE)
    return load_bound_manifest_bytes(raw)


def load_bound_manifest(path: Any) -> dict[str, Any]:
    """Reject the removed mutable-filesystem acquisition API with a stable type."""
    _typed_str(path, "manifest path")
    raise PayloadRootError("filesystem manifest acquisition is forbidden; use the immutable Git-object loader")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("repository", help="canonical absolute path to a Git repository containing the pinned object")
    args = parser.parse_args(argv)
    try:
        manifest = load_bound_manifest_from_git(args.repository)
        digest, preimage_bytes = payload_root(manifest["payloads"])
    except PayloadRootError as exc:
        print(json.dumps({"algorithm_id": ALGORITHM_ID, "error_type": "PayloadRootError", "error": str(exc)}, sort_keys=True))
        return 2
    print(json.dumps({"algorithm_id": ALGORITHM_ID, "legacy_algorithm_ids": LEGACY_ALGORITHM_IDS,
                      "bound_repository": BOUND_REPOSITORY, "bound_evidence_head": BOUND_EVIDENCE_HEAD,
                      "bound_manifest_path": BOUND_MANIFEST_PATH, "bound_manifest_git_blob_sha": BOUND_MANIFEST_GIT_BLOB,
                      "payload_count": len(manifest["payloads"]), "preimage_bytes": preimage_bytes,
                      "payload_root_sha256": digest, "matches_immutable_contract": True}, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
