from __future__ import annotations

import hashlib
import json
import pathlib
import sys


HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[4]
EXCLUDED = {
    "artifact-manifest.json",
    "payload-preimage.txt",
    "result.json",
    "result.md",
}


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


if len(sys.argv) != 5:
    raise SystemExit("usage: build_manifest.py EXECUTION_COMMIT EXECUTION_TREE PAYLOAD_COMMIT PAYLOAD_TREE")

entries = []
for path in sorted(HERE.iterdir(), key=lambda item: item.name.encode("utf-8")):
    if not path.is_file() or path.name in EXCLUDED:
        continue
    raw = path.read_bytes()
    entries.append({
        "bytes": len(raw),
        "git_blob_sha1": git_blob(raw),
        "path": path.relative_to(ROOT).as_posix(),
        "sha256": hashlib.sha256(raw).hexdigest(),
    })
lines = [
    (json.dumps(entry, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
    for entry in sorted(entries, key=lambda entry: entry["path"].encode("utf-8"))
]
preimage = b"".join(lines)
(HERE / "payload-preimage.txt").write_bytes(preimage)
manifest = {
    "candidate": "C126-SOURCE-BODY-SHARED-KEY-MAPPING-V13-SAFETY-REVIEW",
    "entries": entries,
    "execution_source": {"commit": sys.argv[1], "tree": sys.argv[2]},
    "manifest_written_last": True,
    "payload_count": len(entries),
    "payload_preimage_bytes": len(preimage),
    "payload_root_algorithm": "validate exact entries; sort by exact UTF-8 path bytes; emit compact canonical JSON with lexical keys and one LF per entry; concatenate; SHA-256",
    "payload_root_sha256": hashlib.sha256(preimage).hexdigest(),
    "payload_source": {"commit": sys.argv[3], "tree": sys.argv[4]},
    "result_files_not_root_covered": [
        "artifact-manifest.json", "payload-preimage.txt", "result.json", "result.md"
    ],
    "schema": "project-om.artifact-manifest.v13",
}
(HERE / "artifact-manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
print(json.dumps({
    "payload_count": len(entries),
    "payload_preimage_bytes": len(preimage),
    "payload_root_sha256": manifest["payload_root_sha256"],
}, sort_keys=True))
