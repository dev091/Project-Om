#!/usr/bin/env python3
"""Recompute the versioned legacy Project Om payload-root contract."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import PurePosixPath
from typing import Any

ALGORITHM_ID = "project-om.payload-root.compact-json-array-lf.sha256.v1"
ENTRY_KEYS = ("path", "git_blob_sha", "sha256", "size_bytes")
HEX40 = re.compile(r"[0-9a-f]{40}\Z")
HEX64 = re.compile(r"[0-9a-f]{64}\Z")
MAX_SIZE = 2**63 - 1


class PayloadRootError(ValueError):
    """Typed validation failure for malformed root inputs."""


def _canonical_path(value: Any) -> str:
    if not isinstance(value, str):
        raise PayloadRootError("path must be a string")
    if not value or value.startswith("/") or "\\" in value:
        raise PayloadRootError("path must be a non-empty relative POSIX path")
    if any(ord(char) < 32 or ord(char) == 127 for char in value):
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
    normalized = []
    seen = set()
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
        normalized.append(
            {
                "path": path,
                "git_blob_sha": git_blob_sha,
                "sha256": sha256,
                "size_bytes": size_bytes,
            }
        )
    normalized.sort(key=lambda entry: entry["path"].encode("utf-8"))
    body = json.dumps(
        normalized,
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode("utf-8")
    return body + b"\n"


def payload_root(payloads: Any) -> tuple[str, int]:
    preimage = canonical_preimage(payloads)
    return hashlib.sha256(preimage).hexdigest(), len(preimage)


def load_manifest(path: str) -> dict[str, Any]:
    try:
        with open(path, "r", encoding="utf-8") as handle:
            value = json.load(handle)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise PayloadRootError(f"manifest cannot be loaded: {exc.__class__.__name__}") from exc
    if not isinstance(value, dict):
        raise PayloadRootError("manifest root must be an object")
    return value


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest")
    parser.add_argument("--expect")
    args = parser.parse_args()
    try:
        manifest = load_manifest(args.manifest)
        digest, preimage_bytes = payload_root(manifest.get("payloads"))
        claimed = args.expect or manifest.get("payload_root_sha256")
        if claimed is not None and claimed != digest:
            raise PayloadRootError("computed root does not match expected root")
    except PayloadRootError as exc:
        print(json.dumps({"algorithm_id": ALGORITHM_ID, "error": str(exc)}))
        return 2
    print(
        json.dumps(
            {
                "algorithm_id": ALGORITHM_ID,
                "payload_count": len(manifest["payloads"]),
                "preimage_bytes": preimage_bytes,
                "payload_root_sha256": digest,
                "matches_expected": claimed == digest if claimed is not None else None,
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
