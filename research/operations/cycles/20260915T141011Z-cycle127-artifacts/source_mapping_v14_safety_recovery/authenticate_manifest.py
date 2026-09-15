from __future__ import annotations

import hashlib
import json
import pathlib


ROOT = pathlib.Path(__file__).resolve().parent
MANIFEST_PATH = ROOT / "research/operations/cycles/20260915T141011Z-cycle127-artifacts/source_mapping_v14/artifact-manifest.json"
PREIMAGE_PATH = MANIFEST_PATH.with_name("payload-preimage.txt")
manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
rows = []
lines = []
for entry in manifest["entries"]:
    raw = (ROOT / entry["path"]).read_bytes()
    sha256 = hashlib.sha256(raw).hexdigest()
    git_sha1 = hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()
    match = len(raw) == entry["bytes"] and sha256 == entry["sha256"] and git_sha1 == entry["git_blob_sha1"]
    rows.append({"path": entry["path"], "match": match})
    lines.append((entry["path"].encode("utf-8"), (json.dumps(entry, ensure_ascii=False, sort_keys=True,
                  separators=(",", ":")) + "\n").encode("utf-8")))
preimage = b"".join(line for _, line in sorted(lines, key=lambda pair: pair[0]))
stored = PREIMAGE_PATH.read_bytes()
summary = {
    "schema": "project-om.cycle127.mapping-v14.safety-recovery.authentication.v1",
    "target_head": "f768a39c4a12ffb1e8f7f05a6d77c0158ab20cfd",
    "target_tree": "d98cd424b925f3830664f17e48ed4db6600ec32a",
    "manifest_blob": "edda906ffe56fe83fcb8473e61a78c67e720da2b",
    "entries": len(rows),
    "entries_matched": sum(row["match"] for row in rows),
    "preimage_bytes": len(preimage),
    "preimage_matches_stored": preimage == stored,
    "payload_root_sha256": hashlib.sha256(preimage).hexdigest(),
    "payload_root_matches_declared": hashlib.sha256(preimage).hexdigest() == manifest["payload_root_sha256"],
    "rows": rows,
}
print(json.dumps(summary, sort_keys=True, separators=(",", ":")))
raise SystemExit(0 if summary["entries"] == summary["entries_matched"] and
                 summary["preimage_matches_stored"] and summary["payload_root_matches_declared"] else 1)
