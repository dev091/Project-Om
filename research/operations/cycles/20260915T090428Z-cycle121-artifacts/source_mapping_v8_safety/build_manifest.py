from __future__ import annotations

import hashlib
import json
import pathlib


HERE = pathlib.Path(__file__).resolve().parent
ROOT = pathlib.Path(__file__).resolve().parents[5]
EXCLUDE = {"artifact-manifest.json", "payload-preimage.txt"}


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(f"blob {len(raw)}\0".encode("ascii") + raw).hexdigest()


entries = []
for path in sorted(HERE.iterdir(), key=lambda item: item.name):
    if not path.is_file() or path.name in EXCLUDE:
        continue
    raw = path.read_bytes()
    entries.append({
        "path": path.relative_to(ROOT).as_posix(),
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "git_blob_sha1": git_blob(raw),
    })

preimage = ("\n".join(json.dumps(entry, sort_keys=True, separators=(",", ":")) for entry in entries) + "\n").encode("utf-8")
(HERE / "payload-preimage.txt").write_bytes(preimage)
manifest = {
    "schema_version": "project-om.artifact-manifest.v1",
    "candidate": "CYCLE121-PR50-MAPPING-V8-SAFETY",
    "target": {
        "head": "32bbc0e28ea7977024e43f6324a7e59f74da9ae1",
        "tree": "65b96e2bb4095557a7de2ba283d265ec56324b0b",
        "execution_commit": "a43eafd7123816e5dd9349097c48d302f6d581c6",
        "manifest_blob": "369d1c17a2fe19ff09dfc39c2e683277d99eea98"
    },
    "entries": entries,
    "payload_count": len(entries),
    "payload_preimage_bytes": len(preimage),
    "payload_root_algorithm": "sha256(concatenated path-sorted canonical JSON lines; each line binds path, bytes, sha256, git_blob_sha1)",
    "payload_root_sha256": hashlib.sha256(preimage).hexdigest(),
    "manifest_written_last": True,
    "not_root_covered": ["artifact-manifest.json", "payload-preimage.txt"],
}
(HERE / "artifact-manifest.json").write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"payload_count": len(entries), "preimage_bytes": len(preimage), "root": manifest["payload_root_sha256"]}, sort_keys=True, separators=(",", ":")))
