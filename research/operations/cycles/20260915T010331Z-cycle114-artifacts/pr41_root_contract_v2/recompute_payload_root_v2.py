#!/usr/bin/env python3
"""Strict, immutable-bound reproduction of the Cycle 110 evidence payload root."""

from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import re
import sys
from pathlib import PurePosixPath
from typing import Any

ALGORITHM_ID = "project-om.payload-root.compact-json-array-lf.sha256.v2"
LEGACY_ALGORITHM_ID = "project-om.payload-root.compact-json-array-lf.sha256.v1"
ENTRY_KEYS = ("path", "git_blob_sha", "sha256", "size_bytes")
ROOT_KEYS = {
    "schema_version", "repository", "cycle_id", "role", "runtime_id",
    "target_pr37_head", "candidate_commit", "payload_commit",
    "payload_root_sha256", "payloads", "manifest_published_last", "verdict",
}
HEX40 = re.compile(r"[0-9a-f]{40}\Z")
HEX64 = re.compile(r"[0-9a-f]{64}\Z")
MAX_SIZE = 2**63 - 1
BOUND_MANIFEST_NAME = "cycle110-implementer-artifact-manifest.json"
BOUND_MANIFEST_SIZE = 2106
BOUND_MANIFEST_SHA256 = "2b3102ea6ff0e02ab09f0ae9881278c37bb042a774b33d7452d1befb16b3053b"
BOUND_MANIFEST_GIT_BLOB = "76c54a7b844e1e1d6fe3f8b7527cd5bf8621e988"
BOUND_REPOSITORY = "dev091/Project-Om"
BOUND_EVIDENCE_HEAD = "fbb2e4119f2efa069f09b877cea67347dc172697"
BOUND_MANIFEST_PATH = "research/operations/cycles/20260914T205628Z-cycle110-artifacts/workbench_v2/artifact-manifest.json"
BOUND_PAYLOAD_ROOT = "bf474cfb53d686fdd635291c92b22747dbb61c330ae89533e1ea0ae24a75b856"
BOUND_PREIMAGE_BYTES = 1277
BOUND_ROOT_FIELDS = {
    "schema_version": "1.0",
    "repository": BOUND_REPOSITORY,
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
    """Stable typed rejection for every malformed or unbound input."""


def _reject_constant(value: str) -> None:
    raise PayloadRootError(f"non-finite JSON number is forbidden: {value}")


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise PayloadRootError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def parse_json_document(raw: Any) -> dict[str, Any]:
    if type(raw) is not bytes:
        raise PayloadRootError("manifest body must be exact bytes")
    try:
        text = raw.decode("utf-8", errors="strict")
        value = json.loads(text, object_pairs_hook=_unique_object, parse_constant=_reject_constant)
    except PayloadRootError:
        raise
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise PayloadRootError(f"manifest is not strict UTF-8 JSON: {exc.__class__.__name__}") from exc
    if not isinstance(value, dict):
        raise PayloadRootError("manifest root must be an object")
    return value


def _canonical_path(value: Any) -> str:
    if not isinstance(value, str):
        raise PayloadRootError("path must be a string")
    try:
        encoded = value.encode("utf-8", errors="strict")
    except UnicodeError as exc:
        raise PayloadRootError("path must be valid Unicode encodable as UTF-8") from exc
    if not encoded or value.startswith("/") or "\\" in value:
        raise PayloadRootError("path must be a non-empty relative POSIX path")
    if any(byte < 32 or byte == 127 for byte in encoded):
        raise PayloadRootError("path contains a control character")
    parts = value.split("/")
    if any(part in ("", ".", "..") for part in parts):
        raise PayloadRootError("path is not canonical")
    if PurePosixPath(value).as_posix() != value:
        raise PayloadRootError("path is not canonical POSIX form")
    return value


def canonical_preimage(payloads: Any) -> bytes:
    if not isinstance(payloads, list):
        raise PayloadRootError("payloads must be an array")
    normalized: list[dict[str, Any]] = []
    seen: set[str] = set()
    for index, item in enumerate(payloads):
        if not isinstance(item, dict):
            raise PayloadRootError(f"payload {index} must be an object")
        if set(item) != set(ENTRY_KEYS):
            raise PayloadRootError(f"payload {index} must contain exactly {ENTRY_KEYS!r}")
        path = _canonical_path(item["path"])
        if path in seen:
            raise PayloadRootError(f"duplicate payload path: {path}")
        seen.add(path)
        git_blob_sha = item["git_blob_sha"]
        sha256 = item["sha256"]
        size_bytes = item["size_bytes"]
        if not isinstance(git_blob_sha, str) or not HEX40.fullmatch(git_blob_sha):
            raise PayloadRootError(f"payload {index} has invalid git_blob_sha")
        if not isinstance(sha256, str) or not HEX64.fullmatch(sha256):
            raise PayloadRootError(f"payload {index} has invalid sha256")
        if isinstance(size_bytes, bool) or not isinstance(size_bytes, int):
            raise PayloadRootError(f"payload {index} size_bytes must be an integer")
        if not 0 <= size_bytes <= MAX_SIZE:
            raise PayloadRootError(f"payload {index} size_bytes is outside the bounded range")
        normalized.append({"path": path, "git_blob_sha": git_blob_sha, "sha256": sha256, "size_bytes": size_bytes})
    normalized.sort(key=lambda entry: entry["path"].encode("utf-8"))
    try:
        body = json.dumps(normalized, ensure_ascii=False, separators=(",", ":")).encode("utf-8", errors="strict")
    except UnicodeError as exc:
        raise PayloadRootError("canonical payload encoding is not valid UTF-8") from exc
    return body + b"\n"


def payload_root(payloads: Any) -> tuple[str, int]:
    preimage = canonical_preimage(payloads)
    return hashlib.sha256(preimage).hexdigest(), len(preimage)


def _payload_identities(payloads: Any) -> tuple[tuple[Any, ...], ...]:
    canonical_preimage(payloads)
    return tuple(sorted((item["path"], item["git_blob_sha"], item["sha256"], item["size_bytes"]) for item in payloads))


def load_bound_manifest_bytes(raw: Any) -> dict[str, Any]:
    manifest = parse_json_document(raw)
    if set(manifest) != ROOT_KEYS:
        raise PayloadRootError("manifest root keys do not match the immutable contract")
    for key, expected in BOUND_ROOT_FIELDS.items():
        value = manifest.get(key)
        if type(value) is not type(expected) or value != expected:
            raise PayloadRootError(f"manifest field is not the immutable expected identity: {key}")
    identities = _payload_identities(manifest.get("payloads"))
    if identities != tuple(sorted(BOUND_PAYLOAD_IDENTITIES)):
        raise PayloadRootError("payload eligible set does not match the immutable five-entry contract")
    digest, preimage_bytes = payload_root(manifest["payloads"])
    if digest != BOUND_PAYLOAD_ROOT or preimage_bytes != BOUND_PREIMAGE_BYTES:
        raise PayloadRootError("canonical root does not match the immutable historical contract")
    if len(raw) != BOUND_MANIFEST_SIZE or hashlib.sha256(raw).hexdigest() != BOUND_MANIFEST_SHA256:
        raise PayloadRootError("manifest bytes do not match the immutable source body identity")
    return manifest


def load_bound_manifest(path: Any) -> dict[str, Any]:
    try:
        source = pathlib.Path(path)
        if source.name != BOUND_MANIFEST_NAME:
            raise PayloadRootError("manifest filename does not match the immutable contract")
        raw = source.read_bytes()
    except PayloadRootError:
        raise
    except (OSError, TypeError, ValueError) as exc:
        raise PayloadRootError(f"bound manifest cannot be read: {exc.__class__.__name__}") from exc
    return load_bound_manifest_bytes(raw)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", help="byte-exact Cycle 110 implementer artifact manifest copy")
    args = parser.parse_args(argv)
    try:
        manifest = load_bound_manifest(args.manifest)
        digest, preimage_bytes = payload_root(manifest["payloads"])
    except PayloadRootError as exc:
        print(json.dumps({"algorithm_id": ALGORITHM_ID, "error_type": "PayloadRootError", "error": str(exc)}, sort_keys=True))
        return 2
    print(json.dumps({
        "algorithm_id": ALGORITHM_ID,
        "legacy_algorithm_id": LEGACY_ALGORITHM_ID,
        "bound_repository": BOUND_REPOSITORY,
        "bound_evidence_head": BOUND_EVIDENCE_HEAD,
        "bound_manifest_path": BOUND_MANIFEST_PATH,
        "bound_manifest_git_blob_sha": BOUND_MANIFEST_GIT_BLOB,
        "payload_count": len(manifest["payloads"]),
        "preimage_bytes": preimage_bytes,
        "payload_root_sha256": digest,
        "matches_immutable_contract": True,
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
