from __future__ import annotations

import hashlib
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent
PACKAGE = ROOT / "target"
MANIFEST = PACKAGE / "artifact-manifest.json"
HEAD = "a3c336e2ec2e697d328631f193c582790eecfa49"
TREE = "eea3879fa649a80874ac92fe9fe2aacab816ed8a"
PAYLOAD_COMMIT = "a5dc49b3956a82710ec68e8714c771620ec38350"
PAYLOAD_TREE = "7e2bed8f9a1c3b95f5a51c1b89bcd2841bbb8917"
MANIFEST_BLOB = "a46bf263a9fd0f12e53303657c0c62c0430d3cf8"
EXPECTED_ROOT = "1c9b4f3af5590648334e6784d22c8110a81e16368eea3bef89c658ef90131fc0"

def git_blob(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()

raw_manifest = MANIFEST.read_bytes()
document = json.loads(raw_manifest)
assert git_blob(raw_manifest) == MANIFEST_BLOB
assert document["repository"] == "dev091/Project-Om"
assert document["payload_commit"] == PAYLOAD_COMMIT
assert document["payload_tree"] == PAYLOAD_TREE
assert document["payload_root_sha256"] == EXPECTED_ROOT
identities = []
for entry in document["payloads"]:
    path = PACKAGE / pathlib.PurePosixPath(entry["path"]).name
    raw = path.read_bytes()
    assert len(raw) == entry["size_bytes"], entry["path"]
    assert hashlib.sha256(raw).hexdigest() == entry["sha256"], entry["path"]
    assert git_blob(raw) == entry["git_blob_sha"], entry["path"]
    identities.append(entry)
preimage = b"".join(
    item["path"].encode("utf-8") + b"\0" + item["sha256"].encode("ascii") + b"\0" + str(item["size_bytes"]).encode("ascii") + b"\n"
    for item in sorted(identities, key=lambda item: item["path"])
)
root = hashlib.sha256(preimage).hexdigest()
assert root == EXPECTED_ROOT
historical = json.loads((PACKAGE / "cycle110-implementer-artifact-manifest.json").read_bytes())
historical_preimage = json.dumps(historical["payloads"], ensure_ascii=False, separators=(",", ":")).encode("utf-8") + b"\n"
historical_root = hashlib.sha256(historical_preimage).hexdigest()
assert historical_root == "bf474cfb53d686fdd635291c92b22747dbb61c330ae89533e1ea0ae24a75b856"
print(json.dumps({
    "head": HEAD, "tree": TREE, "payload_commit": PAYLOAD_COMMIT, "payload_tree": PAYLOAD_TREE,
    "manifest_blob": MANIFEST_BLOB, "manifest_size": len(raw_manifest),
    "manifest_sha256": hashlib.sha256(raw_manifest).hexdigest(),
    "payload_count": len(identities), "package_preimage_bytes": len(preimage), "package_root_sha256": root,
    "historical_payload_count": len(historical["payloads"]),
    "historical_preimage_bytes": len(historical_preimage), "historical_root_sha256": historical_root,
    "all_payload_sha256_size_git_blob_exact": True
}, sort_keys=True, separators=(",", ":")))
