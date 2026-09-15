from __future__ import annotations

import hashlib
import json
import pathlib
import sys


if len(sys.argv) != 3:
    raise SystemExit("usage: authenticate_target.py REPOSITORY_ROOT OUTPUT")

root = pathlib.Path(sys.argv[1]).resolve()
output = pathlib.Path(sys.argv[2])
artifact_dir = root / (
    "research/operations/cycles/20260915T155556Z-cycle128-artifacts/"
    "source_mapping_v15"
)
manifest_path = artifact_dir / "artifact-manifest.json"
manifest_raw = manifest_path.read_bytes()
manifest = json.loads(manifest_raw)


def git_blob_sha1(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


rows = []
preimage_parts = []
for entry in manifest["entries"]:
    path = entry["path"]
    raw = (root / path).read_bytes()
    actual = {
        "bytes": len(raw),
        "git_blob_sha1": git_blob_sha1(raw),
        "path": path,
        "sha256": hashlib.sha256(raw).hexdigest(),
    }
    match = actual == entry
    rows.append({"path": path, "match": match, "actual": actual, "expected": entry})
    preimage_parts.append((path.encode("utf-8", "strict"), entry))

preimage = b"".join(
    (
        json.dumps(entry, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        + "\n"
    ).encode("utf-8", "strict")
    for _, entry in sorted(preimage_parts, key=lambda pair: pair[0])
)
stored_preimage = (artifact_dir / "payload-preimage.txt").read_bytes()
payload_root = hashlib.sha256(preimage).hexdigest()
result = {
    "schema": "project-om.cycle128.mapping-v15.safety-local-authentication.v1",
    "target": {
        "head": "32f9acc6dcaff0cb848fc7e28f4b3b1bcc7cd4ac",
        "tree": "45d87346493ef80c62ebe0fb33aafc67415e0748",
        "manifest_blob_expected": "d5b2c22136bc5adee009edec2d3323675b5c189e",
        "payload_root_expected": "a9dc43219e3d1fb6225adabde463c0e854dc5481a099fcb1edce4003f5e5586b",
    },
    "manifest": {
        "bytes": len(manifest_raw),
        "git_blob_sha1": git_blob_sha1(manifest_raw),
    },
    "entries": len(rows),
    "entries_matched": sum(row["match"] for row in rows),
    "preimage_bytes": len(preimage),
    "preimage_matches_stored": preimage == stored_preimage,
    "payload_root_sha256": payload_root,
    "payload_root_matches_expected": payload_root
    == "a9dc43219e3d1fb6225adabde463c0e854dc5481a099fcb1edce4003f5e5586b",
    "rows": rows,
}
output.write_text(json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n", encoding="utf-8")
print(json.dumps({key: result[key] for key in (
    "entries", "entries_matched", "preimage_bytes", "preimage_matches_stored",
    "payload_root_sha256", "payload_root_matches_expected",
)}, sort_keys=True))
ok = (
    result["entries"] == result["entries_matched"] == 26
    and result["preimage_bytes"] == 6786
    and result["preimage_matches_stored"]
    and result["payload_root_matches_expected"]
    and result["manifest"]["git_blob_sha1"] == result["target"]["manifest_blob_expected"]
)
raise SystemExit(0 if ok else 1)
