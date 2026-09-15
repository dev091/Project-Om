from __future__ import annotations

import hashlib
import json
import pathlib
import sys


if len(sys.argv) != 3:
    raise SystemExit("usage: authenticate_payload.py REPOSITORY_ROOT OUTPUT")
root = pathlib.Path(sys.argv[1]).resolve()
out = pathlib.Path(sys.argv[2])
here = root / "research/operations/cycles/20260915T185823Z-cycle130-artifacts/source_mapping_v17"
manifest_raw = (here / "artifact-manifest.json").read_bytes()
manifest = json.loads(manifest_raw)


def blob(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


rows = []
parts = []
for expected in manifest["payloads"]:
    raw = (root / expected["path"]).read_bytes()
    actual = {"bytes": len(raw), "git_blob_sha1": blob(raw), "path": expected["path"], "sha256": hashlib.sha256(raw).hexdigest()}
    rows.append({"path": expected["path"], "expected": expected, "actual": actual, "match": actual == expected})
    parts.append((expected["path"].encode("utf-8"), actual))
preimage = b"".join((json.dumps(entry, sort_keys=True, separators=(",", ":")) + "\n").encode() for _, entry in sorted(parts))
summary = {
    "schema": "project-om.cycle130.mapping-v17.safety-authentication.v1",
    "target": {"pr": 59, "head": "c1fc80ef9f5a1882238cdf6245796ad5f81493a9", "tree": "a012cb5deff6299c0f9db5bce3b1d931066f6ce5", "parent": "16a0cc2c9761849bcdb0b09a1b123930ff98f20e"},
    "manifest": {"bytes": len(manifest_raw), "git_blob_sha1": blob(manifest_raw), "expected_git_blob_sha1": "64c2c4411caf4b12128e583cd711a4ac0be759b6"},
    "payload_count": len(rows),
    "payload_matched": sum(row["match"] for row in rows),
    "preimage_bytes": len(preimage),
    "preimage_sha256": hashlib.sha256(preimage).hexdigest(),
    "expected_preimage_bytes": 3602,
    "expected_preimage_sha256": "3f50adaea1e0e8ea153961498b39c8bfbc1aff0233a4212d4c07024018fc278d",
    "rows": rows,
}
out.parent.mkdir(parents=True, exist_ok=True)
out.write_bytes((json.dumps(summary, sort_keys=True, separators=(",", ":")) + "\n").encode())
ok = summary["manifest"]["git_blob_sha1"] == summary["manifest"]["expected_git_blob_sha1"] and summary["payload_count"] == summary["payload_matched"] == 14 and summary["preimage_bytes"] == summary["expected_preimage_bytes"] and summary["preimage_sha256"] == summary["expected_preimage_sha256"]
print(json.dumps({key: summary[key] for key in ("payload_count", "payload_matched", "preimage_bytes", "preimage_sha256")}, sort_keys=True))
raise SystemExit(0 if ok else 1)
