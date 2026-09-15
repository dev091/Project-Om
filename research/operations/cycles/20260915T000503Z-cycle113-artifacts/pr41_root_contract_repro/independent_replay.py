#!/usr/bin/env python3
"""Independent Cycle 113 replay of PR #41's bounded payload-root contract."""

from __future__ import annotations

import hashlib
import json
import pathlib
import re
from typing import Any

REPO = pathlib.Path(__file__).resolve().parents[5]
TARGET = REPO / "research/operations/cycles/20260914T230400Z-cycle112-artifacts/pr38_root_contract"
ORIGINAL = TARGET / "cycle110-implementer-artifact-manifest.json"
PACKAGE = TARGET / "artifact-manifest.json"
ORIGINAL_ROOT = "bf474cfb53d686fdd635291c92b22747dbb61c330ae89533e1ea0ae24a75b856"
PACKAGE_ROOT = "51639a507a10d147b7d55d9a8a95dc9474192026fc1215fd552ccacd18dff31b"
HEX40 = re.compile(r"[0-9a-f]{40}\Z")
HEX64 = re.compile(r"[0-9a-f]{64}\Z")
ENTRY_KEYS = ("path", "git_blob_sha", "sha256", "size_bytes")


class ReplayError(ValueError):
    pass


def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()


def validate_entry(item: Any, index: int) -> dict[str, Any]:
    if not isinstance(item, dict) or set(item) != set(ENTRY_KEYS):
        raise ReplayError(f"entry {index} has invalid keys")
    path = item["path"]
    if not isinstance(path, str) or not path or path.startswith("/") or "\\" in path:
        raise ReplayError(f"entry {index} has invalid path")
    if any(part in ("", ".", "..") for part in path.split("/")):
        raise ReplayError(f"entry {index} has noncanonical path")
    if any(ord(char) < 32 or ord(char) == 127 for char in path):
        raise ReplayError(f"entry {index} has control path")
    try:
        path.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ReplayError(f"entry {index} path is not UTF-8 encodable") from exc
    blob = item["git_blob_sha"]
    digest = item["sha256"]
    size = item["size_bytes"]
    if not isinstance(blob, str) or HEX40.fullmatch(blob) is None:
        raise ReplayError(f"entry {index} has invalid Git blob")
    if not isinstance(digest, str) or HEX64.fullmatch(digest) is None:
        raise ReplayError(f"entry {index} has invalid SHA-256")
    if isinstance(size, bool) or not isinstance(size, int) or not 0 <= size <= 2**63 - 1:
        raise ReplayError(f"entry {index} has invalid size")
    return {key: item[key] for key in ENTRY_KEYS}


def original_preimage(payloads: Any) -> bytes:
    if not isinstance(payloads, list):
        raise ReplayError("payloads is not a list")
    entries = [validate_entry(item, index) for index, item in enumerate(payloads)]
    paths = [entry["path"] for entry in entries]
    if len(paths) != len(set(paths)):
        raise ReplayError("duplicate path")
    entries.sort(key=lambda entry: entry["path"].encode("utf-8"))
    return json.dumps(entries, ensure_ascii=False, separators=(",", ":")).encode("utf-8") + b"\n"


def package_preimage(payloads: Any) -> bytes:
    if not isinstance(payloads, list):
        raise ReplayError("payloads is not a list")
    entries = [validate_entry(item, index) for index, item in enumerate(payloads)]
    paths = [entry["path"] for entry in entries]
    if len(paths) != len(set(paths)):
        raise ReplayError("duplicate path")
    entries.sort(key=lambda entry: entry["path"].encode("utf-8"))
    return b"".join(
        entry["path"].encode("utf-8")
        + b"\0"
        + entry["sha256"].encode("ascii")
        + b"\0"
        + str(entry["size_bytes"]).encode("ascii")
        + b"\n"
        for entry in entries
    )


def authenticate_payloads(manifest: dict[str, Any], base: pathlib.Path) -> list[dict[str, Any]]:
    results = []
    for entry in manifest["payloads"]:
        path = REPO / entry["path"]
        if not path.exists():
            path = base / pathlib.Path(entry["path"]).name
        data = path.read_bytes()
        results.append(
            {
                "path": entry["path"],
                "size_match": len(data) == entry["size_bytes"],
                "sha256_match": hashlib.sha256(data).hexdigest() == entry["sha256"],
                "git_blob_match": git_blob_sha(data) == entry["git_blob_sha"],
            }
        )
    return results


def main() -> int:
    original = json.loads(ORIGINAL.read_text(encoding="utf-8"))
    package = json.loads(PACKAGE.read_text(encoding="utf-8"))
    original_bytes = original_preimage(original["payloads"])
    package_bytes = package_preimage(package["payloads"])
    original_auth = authenticate_payloads(original, REPO / "evidence/implementer")
    package_auth = authenticate_payloads(package, TARGET)
    report = {
        "original_payloads": len(original_auth),
        "original_payloads_exact": sum(all(v for k, v in row.items() if k != "path") for row in original_auth),
        "original_preimage_bytes": len(original_bytes),
        "original_root": hashlib.sha256(original_bytes).hexdigest(),
        "original_root_match": hashlib.sha256(original_bytes).hexdigest() == ORIGINAL_ROOT,
        "package_payloads": len(package_auth),
        "package_payloads_exact": sum(all(v for k, v in row.items() if k != "path") for row in package_auth),
        "package_preimage_bytes": len(package_bytes),
        "package_root": hashlib.sha256(package_bytes).hexdigest(),
        "package_root_match": hashlib.sha256(package_bytes).hexdigest() == PACKAGE_ROOT,
    }
    print(json.dumps(report, sort_keys=True))
    return 0 if all((report["original_root_match"], report["package_root_match"], report["original_payloads_exact"] == 5, report["package_payloads_exact"] == 7)) else 1


if __name__ == "__main__":
    raise SystemExit(main())
