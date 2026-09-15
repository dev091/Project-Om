from __future__ import annotations

import hashlib
import json
import pathlib


HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[4]
EXCLUDED = {"artifact-manifest.json", "payload-preimage.txt"}


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(f"blob {len(raw)}\0".encode("ascii") + raw).hexdigest()


entries = []
for path in sorted(HERE.iterdir(), key=lambda item: item.name):
    if not path.is_file() or path.name in EXCLUDED:
        continue
    raw = path.read_bytes()
    entries.append({
        "bytes": len(raw),
        "git_blob_sha1": git_blob(raw),
        "path": str(path.relative_to(ROOT)),
        "sha256": hashlib.sha256(raw).hexdigest(),
    })

preimage = ("\n".join(json.dumps(entry, sort_keys=True, separators=(",", ":")) for entry in entries) + "\n").encode("utf-8")
(HERE / "payload-preimage.txt").write_bytes(preimage)
manifest = {
    "candidate": "CYCLE122-PR51-MAPPING-V9-SAFETY-RECOVERY",
    "entries": entries,
    "manifest_written_last": True,
    "not_root_covered": ["artifact-manifest.json", "payload-preimage.txt"],
    "payload_count": len(entries),
    "payload_preimage_bytes": len(preimage),
    "payload_root_algorithm": "sha256(concatenated path-sorted canonical JSON lines; each line binds path, bytes, sha256, git_blob_sha1)",
    "payload_root_sha256": hashlib.sha256(preimage).hexdigest(),
    "schema_version": "project-om.artifact-manifest.v1",
    "target": {
        "execution_commit": "816c02c82d2455ff0825c34930f11cff883a948e",
        "head": "847662b2566b86ebc450f1748d8f63a6ce75743c",
        "source_manifest_blob": "8cf68e1670d075932f5020412425730366df1059",
        "tree": "00d67c431d41a8c8245d92be4725fe38127459f5",
    },
    "verdict": "REJECT_BOUNDED_EXACT_HEAD_ACCOUNTING_CONFORMANCE",
}
(HERE / "artifact-manifest.json").write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"payload_count": len(entries), "preimage_bytes": len(preimage), "root": manifest["payload_root_sha256"]}, sort_keys=True))
