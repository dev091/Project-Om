from __future__ import annotations

import copy
import hashlib
import json
import os
import pathlib
import sys

ROOT = pathlib.Path("<EXACT_PR77_CHECKOUT>")
sys.path.insert(0, str(ROOT / "src"))

from council.artifact_manifest import (
    git_blob_sha1,
    parse_canonical_json,
    verify_manifest_contract,
)

MANIFEST_PATH = ROOT / "research/operations/cycles/20260916T150109Z-cycle148-artifacts/brahma_contract_v15/artifact-manifest.json"
BASE_TREE_PATH = pathlib.Path("<REVIEW_WORKSPACE>/base-tree.json")
TARGET_TREE_PATH = pathlib.Path("<REVIEW_WORKSPACE>/target-tree.json")
PAYLOAD_COMMIT_PATH = pathlib.Path("<REVIEW_WORKSPACE>/payload-commit.json")
PAYLOAD_TREE_PATH = pathlib.Path("<REVIEW_WORKSPACE>/payload-tree.json")

EXPECTED = {
    "head": "38e29a53fe24d8324b678c60b36a8fc6f5a75233",
    "tree": "b16ee7f757501ae2623311548e9c2fcd7c07d11c",
    "manifest_blob": "267edb56610b9ca073520624e16e85ccb447ae84",
    "payload_commit": "a81210a38533a208757d0d66c787f7803bbcaa03",
    "payload_tree": "c6ea19359a864d7c885485716345c2485e50a64d",
    "base_tree": "9102f53e23f9e49e4a2b83d3dfd10ae3e1a1f17c",
}


def blob_map(tree: dict[str, object]) -> dict[str, dict[str, object]]:
    return {item["path"]: item for item in tree["tree"] if item["type"] == "blob"}


def expect_reject(label: str, fn, findings: list[dict[str, str]]) -> None:
    try:
        fn()
    except (TypeError, ValueError) as exc:
        findings.append({"case": label, "status": "REJECTED", "exception": type(exc).__name__})
    else:
        findings.append({"case": label, "status": "UNSAFE_ACCEPT", "exception": ""})


raw = MANIFEST_PATH.read_bytes()
manifest = parse_canonical_json(raw)
contract = verify_manifest_contract(manifest)
base_tree = json.loads(BASE_TREE_PATH.read_text(encoding="utf-8"))
target_tree = json.loads(TARGET_TREE_PATH.read_text(encoding="utf-8"))
payload_commit = json.loads(PAYLOAD_COMMIT_PATH.read_text(encoding="utf-8"))
payload_tree = json.loads(PAYLOAD_TREE_PATH.read_text(encoding="utf-8"))

assert target_tree["sha"] == EXPECTED["tree"] and target_tree["truncated"] is False
assert base_tree["sha"] == EXPECTED["base_tree"] and base_tree["truncated"] is False
assert payload_commit["sha"] == EXPECTED["payload_commit"]
assert payload_commit["tree"]["sha"] == EXPECTED["payload_tree"]
assert payload_tree["sha"] == EXPECTED["payload_tree"] and payload_tree["truncated"] is False
assert payload_commit["parents"][0]["sha"] == "64da07be765cad7a6cf6bb6325e5cfe14d5c734d"

target = blob_map(target_tree)
base = blob_map(base_tree)
payload_tree_blobs = blob_map(payload_tree)
remote_changed = sorted(
    path for path, item in payload_tree_blobs.items()
    if path not in base or (item["mode"], item["sha"]) != (base[path]["mode"], base[path]["sha"])
)
remote_deleted = sorted(set(base) - set(payload_tree_blobs))
declared_changed = [entry["path"] for entry in manifest["changed_paths"]]
assert remote_deleted == []
assert remote_changed == declared_changed

target_changed = sorted(
    path for path, item in target.items()
    if path not in base or (item["mode"], item["sha"]) != (base[path]["mode"], base[path]["sha"])
)
assert target_changed == sorted(declared_changed + [str(MANIFEST_PATH.relative_to(ROOT))])

manifest_blob = git_blob_sha1(raw)
assert manifest_blob == EXPECTED["manifest_blob"]
manifest_rel = str(MANIFEST_PATH.relative_to(ROOT))
assert target[manifest_rel]["sha"] == EXPECTED["manifest_blob"]
assert target[manifest_rel]["mode"] == "100644"

server_mismatches: list[str] = []
for path, item in target.items():
    data = (ROOT / path).read_bytes()
    if item["mode"] != "100644" or git_blob_sha1(data) != item["sha"] or len(data) != item["size"]:
        server_mismatches.append(path)

payload_mismatches: list[str] = []
for entry in manifest["artifact_payloads"]:
    path = entry["path"]
    data = (ROOT / path).read_bytes()
    actual = {
        "bytes": len(data),
        "git_blob_sha1": git_blob_sha1(data),
        "mode": "100644",
        "path": path,
        "sha256": hashlib.sha256(data).hexdigest(),
    }
    if actual != entry:
        payload_mismatches.append(path)
    pitem = payload_tree_blobs.get(path)
    if pitem is None or pitem["mode"] != entry["mode"] or pitem["sha"] != entry["git_blob_sha1"]:
        payload_mismatches.append("payload-tree:" + path)

changed_identity_mismatches: list[str] = []
for entry in manifest["changed_paths"]:
    item = target.get(entry["path"])
    if item is None or item["mode"] != entry["mode"] or item["sha"] != entry["git_blob_sha1"]:
        changed_identity_mismatches.append(entry["path"])

findings: list[dict[str, str]] = []
for key in sorted(manifest):
    candidate = copy.deepcopy(manifest)
    del candidate[key]
    expect_reject("missing:" + key, lambda candidate=candidate: verify_manifest_contract(candidate), findings)

candidate = copy.deepcopy(manifest)
candidate["unexpected"] = "field"
expect_reject("extra:unexpected", lambda: verify_manifest_contract(candidate), findings)

candidate = copy.deepcopy(manifest)
candidate["artifact_payloads"] = list(reversed(candidate["artifact_payloads"]))
expect_reject("reordered:artifact_payloads", lambda: verify_manifest_contract(candidate), findings)

candidate = copy.deepcopy(manifest)
candidate["changed_paths"] = list(reversed(candidate["changed_paths"]))
expect_reject("reordered:changed_paths", lambda: verify_manifest_contract(candidate), findings)

for field in (
    "source_head", "source_tree", "base_head", "base_tree", "base_manifest_blob",
    "payload_commit", "payload_tree", "evidence_commit", "evidence_tree",
    "artifact_payload_root_sha256", "changed_path_root_sha256",
):
    candidate = copy.deepcopy(manifest)
    original = candidate[field]
    candidate[field] = ("0" if original[0] != "0" else "1") + original[1:]
    expect_reject("mutated:" + field, lambda candidate=candidate: verify_manifest_contract(candidate), findings)

candidate = copy.deepcopy(manifest)
candidate["artifact_payloads"][0]["bytes"] += 1
expect_reject("mutated:payload-bytes", lambda: verify_manifest_contract(candidate), findings)

candidate = copy.deepcopy(manifest)
candidate["artifact_payloads"][0]["sha256"] = "0" * 64
expect_reject("mutated:payload-sha256", lambda: verify_manifest_contract(candidate), findings)

candidate = copy.deepcopy(manifest)
candidate["changed_paths"][0]["git_blob_sha1"] = "0" * 40
expect_reject("mutated:changed-git-blob", lambda: verify_manifest_contract(candidate), findings)

expect_reject("framing:extra-lf", lambda: parse_canonical_json(raw + b"\n"), findings)
expect_reject("framing:missing-lf", lambda: parse_canonical_json(raw[:-1]), findings)
expect_reject("framing:literal-backslash-n", lambda: parse_canonical_json(raw[:-1] + b"\\n"), findings)
expect_reject("json:duplicate-key", lambda: parse_canonical_json(b'{"x":1,"x":2}\n'), findings)

class IntSubclass(int):
    pass

candidate = copy.deepcopy(manifest)
candidate["artifact_payload_count"] = IntSubclass(candidate["artifact_payload_count"])
expect_reject("type:int-subclass", lambda: verify_manifest_contract(candidate), findings)

class StrSubclass(str):
    pass

candidate = copy.deepcopy(manifest)
candidate["source_head"] = StrSubclass(candidate["source_head"])
expect_reject("type:str-subclass", lambda: verify_manifest_contract(candidate), findings)

unsafe_accepts = sum(x["status"] == "UNSAFE_ACCEPT" for x in findings)
summary = {
    "schema_version": "project-om.cycle148.brahma-contract-v15-metrology-probe.v1",
    "target": EXPECTED,
    "environment": {
        "GIT_DIR": os.environ.get("GIT_DIR"),
        "GIT_WORK_TREE": os.environ.get("GIT_WORK_TREE"),
        "PATH": os.environ.get("PATH"),
    },
    "canonical_manifest": {
        "bytes": len(raw),
        "git_blob_sha1": manifest_blob,
        "sha256": hashlib.sha256(raw).hexdigest(),
        **contract,
    },
    "remote_readback": {
        "base_blob_count": len(base),
        "target_blob_count": len(target),
        "payload_tree_blob_count": len(payload_tree_blobs),
        "changed_count": len(remote_changed),
        "target_changed_count_including_manifest": len(target_changed),
        "deleted_count": len(remote_deleted),
        "server_mismatches": server_mismatches,
        "payload_mismatches": payload_mismatches,
        "changed_identity_mismatches": changed_identity_mismatches,
    },
    "perturbations": {
        "cases": len(findings),
        "unsafe_accepts": unsafe_accepts,
        "typed_rejections": len(findings) - unsafe_accepts,
        "findings": findings,
    },
}
assert not server_mismatches
assert not payload_mismatches
assert not changed_identity_mismatches
assert unsafe_accepts == 0
print(json.dumps(summary, indent=2, sort_keys=True, ensure_ascii=False))
