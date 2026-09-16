from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Iterable, Mapping


SCHEMA = "project-om-cycle-artifact-manifest-v2"


class ManifestError(ValueError):
    pass


@dataclass(frozen=True)
class Payload:
    path: str
    git_blob_sha1: str
    body: bytes


def _fail(code: str) -> None:
    raise ManifestError(code)


def _validate(payload: Payload) -> None:
    if type(payload.path) is not str or not payload.path or "\x00" in payload.path:
        _fail("PAYLOAD_PATH")
    if type(payload.git_blob_sha1) is not str or len(payload.git_blob_sha1) != 40:
        _fail("PAYLOAD_BLOB")
    try:
        int(payload.git_blob_sha1, 16)
    except ValueError as exc:
        raise ManifestError("PAYLOAD_BLOB") from exc
    if type(payload.body) is not bytes:
        _fail("PAYLOAD_BYTES")


def payload_record(payload: Payload) -> dict[str, object]:
    _validate(payload)
    return {
        "bytes": len(payload.body),
        "git_blob_sha1": payload.git_blob_sha1,
        "path": payload.path,
        "sha256": hashlib.sha256(payload.body).hexdigest(),
    }


def canonical_payload_preimage(records: Iterable[Mapping[str, object]]) -> bytes:
    ordered = sorted(records, key=lambda item: str(item["path"]).encode("utf-8"))
    return b"".join(
        json.dumps(dict(record), sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        + b"\n"
        for record in ordered
    )


def build_manifest(metadata: Mapping[str, object], payloads: Iterable[Payload]) -> bytes:
    records = [payload_record(payload) for payload in payloads]
    paths = [str(record["path"]) for record in records]
    if len(paths) != len(set(paths)):
        _fail("PAYLOAD_DUPLICATE")
    records.sort(key=lambda item: str(item["path"]).encode("utf-8"))
    preimage = canonical_payload_preimage(records)
    document = dict(metadata)
    document.update(
        {
            "schema_version": SCHEMA,
            "root_algorithm": "sha256(concat(compact lexical-key JSON payload lines, each one-byte LF-terminated, sorted by UTF-8 path bytes))",
            "payload_count": len(records),
            "payload_preimage_bytes": len(preimage),
            "payload_root_sha256": hashlib.sha256(preimage).hexdigest(),
            "payloads": records,
            "manifest_published_last": True,
        }
    )
    # Exactly one JSON value and one terminal LF; no suffix bytes.
    return json.dumps(document, sort_keys=True, indent=2, ensure_ascii=False).encode("utf-8") + b"\n"


def verify_manifest(raw: bytes, exact_tree: Mapping[str, tuple[str, bytes]]) -> dict[str, object]:
    if type(raw) is not bytes:
        _fail("MANIFEST_BYTES")
    try:
        document = json.loads(raw)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ManifestError("MANIFEST_JSON") from exc
    if type(document) is not dict or document.get("schema_version") != SCHEMA:
        _fail("MANIFEST_SCHEMA")
    payloads = document.get("payloads")
    if type(payloads) is not list or document.get("payload_count") != len(payloads):
        _fail("MANIFEST_COUNT")
    rebuilt = []
    for index, record in enumerate(payloads):
        if type(record) is not dict or set(record) != {"bytes", "git_blob_sha1", "path", "sha256"}:
            _fail(f"MANIFEST_RECORD_{index}")
        path = record["path"]
        if type(path) is not str or path not in exact_tree:
            _fail(f"MANIFEST_PATH_{index}")
        blob, body = exact_tree[path]
        if type(blob) is not str or type(body) is not bytes:
            _fail(f"TREE_RECORD_{index}")
        if record["git_blob_sha1"] != blob:
            _fail(f"MANIFEST_BLOB_{index}")
        if record["bytes"] != len(body):
            _fail(f"MANIFEST_BYTES_{index}")
        if record["sha256"] != hashlib.sha256(body).hexdigest():
            _fail(f"MANIFEST_SHA256_{index}")
        rebuilt.append(record)
    preimage = canonical_payload_preimage(rebuilt)
    if document.get("payload_preimage_bytes") != len(preimage):
        _fail("MANIFEST_ROOT_BYTES")
    if document.get("payload_root_sha256") != hashlib.sha256(preimage).hexdigest():
        _fail("MANIFEST_ROOT_SHA256")
    return document
