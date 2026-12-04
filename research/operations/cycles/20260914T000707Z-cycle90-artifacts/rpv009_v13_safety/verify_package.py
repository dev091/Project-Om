#!/usr/bin/env python3
"""Read-only verifier for the finalized Safety package."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                      allow_nan=False).encode("utf-8")


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


manifest_raw = (ROOT / "manifest.json").read_bytes()
manifest = json.loads(manifest_raw)
rows = manifest["artifacts"]
identities = []
for row in rows:
    raw = (ROOT / row["relative_path"]).read_bytes()
    exact = {"relative_path": row["relative_path"], "bytes": len(raw),
             "sha256": sha256(raw), "git_blob": git_blob(raw)}
    if exact != row:
        raise SystemExit(f"identity mismatch: {row['relative_path']}")
    identities.append(exact)
computed = sha256(canonical(identities))
if computed != manifest["payload_root_sha256"]:
    raise SystemExit("payload root mismatch")
one = (ROOT / "verification-1.json").read_bytes()
two = (ROOT / "verification-2.json").read_bytes()
if one != two:
    raise SystemExit("receipt mismatch")
receipt = json.loads(one)
if (receipt["manifest_git_blob"] != git_blob(manifest_raw) or
        receipt["manifest_sha256"] != sha256(manifest_raw) or
        receipt["payload_root_computed"] != computed or
        receipt["artifacts_verified"] != len(rows)):
    raise SystemExit("receipt binding mismatch")
print(json.dumps({"status": "PASS", "artifacts_verified": len(rows),
                  "manifest_git_blob": git_blob(manifest_raw),
                  "manifest_sha256": sha256(manifest_raw),
                  "payload_root": computed, "receipts_byte_identical": True},
                 sort_keys=True, separators=(",", ":")))
