from __future__ import annotations

import hashlib
import json
import pathlib
import sys


if len(sys.argv) != 6:
    raise SystemExit(
        "usage: build_manifest.py ARTIFACT_DIR PAYLOAD_COMMIT PAYLOAD_TREE SOURCE_OPS_COMMIT OUTPUT"
    )

artifact_dir = pathlib.Path(sys.argv[1]).resolve()
payload_commit, payload_tree, source_ops_commit = sys.argv[2:5]
output = pathlib.Path(sys.argv[5]).resolve()


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


payloads = []
for path in sorted(artifact_dir.iterdir(), key=lambda item: item.name.encode("utf-8")):
    if not path.is_file() or path == output or path.name == "artifact-manifest.json":
        continue
    if path.suffix == ".json" and path.with_name(path.name + ".gz").is_file():
        continue
    raw = path.read_bytes()
    payloads.append({
        "bytes": len(raw),
        "git_blob_sha1": git_blob(raw),
        "path": (
            "research/operations/cycles/20260915T200940Z-cycle131-artifacts/"
            f"source_mapping_v18_safety/{path.name}"
        ),
        "sha256": hashlib.sha256(raw).hexdigest(),
    })

preimage = b"".join(
    (json.dumps(item, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
    for item in payloads
)
manifest = {
    "canonical_entry": "compact lexical-key JSON plus LF with bytes, git_blob_sha1, path, sha256",
    "cycle_id": "20260915T200940Z-cycle131",
    "evidence_payload_commit": payload_commit,
    "evidence_payload_tree": payload_tree,
    "payload_count": len(payloads),
    "payload_preimage_bytes": len(preimage),
    "payload_root_sha256": hashlib.sha256(preimage).hexdigest(),
    "payloads": payloads,
    "repository": "dev091/Project-Om",
    "root_algorithm": "sha256(concat(canonical_entry_lines_sorted_by_utf8_path_bytes))",
    "runtime_id": "/root/cycle131_pr60_safety",
    "schema": "project-om.cycle131.mapping-v18.safety-artifact-manifest.v1",
    "source_operations_commit": source_ops_commit,
    "source_state_blob": "e604e8c95a021467f0f12d0cc21f5a2655442e36",
    "source_state_revision": 340,
    "target": {
        "head": "b633ec2611728e2042bee2bb81c049a473c533a2",
        "manifest_blob": "ee774927de7b6b1df18380c108a396ad21cbb120",
        "pr": 60,
        "tree": "99f5a691b7ede2018e6dfbed422d15a7ad03da78",
    },
    "task_id": "phase1-source-body-shared-key-mapping-v18-safety-1",
    "verdict": "PASS",
}
output.write_bytes((json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode("utf-8"))
print(json.dumps({
    "payload_count": manifest["payload_count"],
    "payload_preimage_bytes": manifest["payload_preimage_bytes"],
    "payload_root_sha256": manifest["payload_root_sha256"],
}, sort_keys=True))
