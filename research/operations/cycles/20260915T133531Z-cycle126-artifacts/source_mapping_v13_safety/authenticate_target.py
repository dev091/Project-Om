from __future__ import annotations

import hashlib
import json
import pathlib
import sys


ROOT = pathlib.Path(__file__).resolve().parents[5]
ARTIFACT = ROOT / "research/operations/cycles/20260915T133531Z-cycle126-artifacts/source_mapping_v13"
MANIFEST_PATH = ARTIFACT / "artifact-manifest.json"


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


manifest_raw = MANIFEST_PATH.read_bytes()
manifest = json.loads(manifest_raw)
rows = []
lines = []
for entry in manifest["entries"]:
    raw = (ROOT / entry["path"]).read_bytes()
    observed = {
        "bytes": len(raw),
        "git_blob_sha1": git_blob(raw),
        "path": entry["path"],
        "sha256": hashlib.sha256(raw).hexdigest(),
    }
    match = observed == entry
    rows.append({"path": entry["path"], "match": match})
    lines.append((entry["path"].encode("utf-8", "strict"),
                  (json.dumps(observed, ensure_ascii=False, sort_keys=True,
                              separators=(",", ":")) + "\n").encode("utf-8")))
preimage = b"".join(line for _, line in sorted(lines, key=lambda pair: pair[0]))
summary = {
    "schema": "project-om.cycle126.mapping-v13.target-authentication.v1",
    "runtime_id": "/root/cycle126_pr55_safety",
    "target": {
        "head": "496535934638c168f0ff3da978c2b9ebf1912019",
        "tree": "44f9051c2d6716b1abbf7f7164feb50e22e36660",
        "manifest_blob_expected": "484ec3b8655d5444c8744d8ba88263a5cc1e97b6",
        "manifest_blob_observed": git_blob(manifest_raw),
    },
    "entries": len(rows),
    "entries_matched": sum(row["match"] for row in rows),
    "preimage_bytes": len(preimage),
    "root_sha256": hashlib.sha256(preimage).hexdigest(),
    "root_expected": manifest["payload_root_sha256"],
    "root_matched": hashlib.sha256(preimage).hexdigest() == manifest["payload_root_sha256"],
    "stored_preimage_matched": preimage == (ARTIFACT / "payload-preimage.txt").read_bytes(),
    "rows": rows,
}
if len(sys.argv) != 2:
    raise SystemExit("usage: authenticate_target.py RECEIPT")
pathlib.Path(sys.argv[1]).write_text(json.dumps(summary, sort_keys=True, separators=(",", ":")) + "\n")
print(json.dumps({key: summary[key] for key in (
    "entries", "entries_matched", "preimage_bytes", "root_sha256",
    "root_matched", "stored_preimage_matched"
)}, sort_keys=True))
raise SystemExit(0 if all((
    summary["entries"] == 24,
    summary["entries_matched"] == 24,
    summary["preimage_bytes"] == 6211,
    summary["root_matched"],
    summary["stored_preimage_matched"],
    summary["target"]["manifest_blob_observed"] == summary["target"]["manifest_blob_expected"],
)) else 1)
