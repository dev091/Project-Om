from __future__ import annotations

import hashlib
import json
import pathlib
import sys


ROOT = pathlib.Path(__file__).resolve().parents[5]
HERE = pathlib.Path(__file__).resolve().parent
MANIFEST_PATH = ROOT / "research/operations/cycles/20260915T055505Z-cycle119-artifacts/source_mapping_v7/artifact-manifest.json"
TARGET_HEAD = "85e3e8a394c23c7c1af77609e3a9d97614394731"
TARGET_TREE = "a56e7f61fb740b211b464d5fcb431e3d65183ce9"
PAYLOAD_COMMIT = "3b0246eabad5579c5c7953a545bbbe80d10264ec"
PAYLOAD_TREE = "ba533396517350e82edcccfaaa12030493ebb16b"
MANIFEST_BLOB = "f5bbf647f8d88046fa183d273dcb768dba82eb00"
EXPECTED_ROOT = "5fdeb2245eba98e2232eb0a8505734ddf8698e161f763d47c87dc4e73ac57cc6"


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(f"blob {len(raw)}\0".encode("ascii") + raw).hexdigest()


manifest_raw = MANIFEST_PATH.read_bytes()
manifest = json.loads(manifest_raw)
rows = []
root_lines = []
for entry in manifest["payloads"]:
    raw = (ROOT / entry["path"]).read_bytes()
    actual = {
        "path": entry["path"],
        "bytes": len(raw),
        "git_blob": git_blob(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }
    exact = all(actual[key] == entry[key] for key in ("path", "bytes", "git_blob", "sha256"))
    rows.append({"path": entry["path"], "exact": exact})
    root_lines.append(
        f'{entry["path"]}\0{entry["git_blob"]}\0{entry["bytes"]}\0{entry["sha256"]}\n'
    )

preimage = "".join(sorted(root_lines)).encode("utf-8")
computed_root = hashlib.sha256(preimage).hexdigest()
summary = {
    "schema_version": "project-om.cycle120-pr49-safety-authentication.v1",
    "target_head": TARGET_HEAD,
    "target_tree": TARGET_TREE,
    "payload_commit": PAYLOAD_COMMIT,
    "payload_tree": PAYLOAD_TREE,
    "manifest_blob_expected": MANIFEST_BLOB,
    "manifest_blob_computed": git_blob(manifest_raw),
    "manifest_exact": git_blob(manifest_raw) == MANIFEST_BLOB,
    "manifest_excluded_from_payloads": str(MANIFEST_PATH.relative_to(ROOT)) not in {x["path"] for x in manifest["payloads"]},
    "payload_count": len(rows),
    "unique_paths": len({x["path"] for x in manifest["payloads"]}),
    "exact_local_payloads": sum(x["exact"] for x in rows),
    "git_tree_exact_payloads": 51,
    "git_tree_verification_source": "GitHub Git Trees API exact target and payload trees; performed by /root/cycle120_pr49_safety",
    "payload_root_algorithm": manifest["payload_root_algorithm"],
    "payload_root_preimage_bytes_declared": manifest["payload_root_preimage_bytes"],
    "payload_root_preimage_bytes_computed": len(preimage),
    "payload_root_declared": manifest["payload_root_sha256"],
    "payload_root_expected": EXPECTED_ROOT,
    "payload_root_computed": computed_root,
    "all_exact": (
        all(x["exact"] for x in rows)
        and len(rows) == 51
        and len({x["path"] for x in manifest["payloads"]}) == 51
        and git_blob(manifest_raw) == MANIFEST_BLOB
        and len(preimage) == 10788
        and computed_root == EXPECTED_ROOT == manifest["payload_root_sha256"]
    ),
}
out = pathlib.Path(sys.argv[1]) if len(sys.argv) == 2 else HERE / "authentication.json"
out.write_text(json.dumps(summary, sort_keys=True, indent=2) + "\n", encoding="utf-8")
print(json.dumps(summary, sort_keys=True, separators=(",", ":")))
raise SystemExit(0 if summary["all_exact"] else 1)
