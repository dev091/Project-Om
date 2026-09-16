#!/usr/bin/env python3
"""Independent exact-byte verification for the frozen PR #73 publication."""

from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys


CHECKOUT = Path(__file__).resolve().parents[1] / "cycle144_brahma_contract_v11_work"
MANIFEST_REL = Path(
    "research/operations/cycles/20260916T105539Z-cycle144-artifacts/"
    "brahma_contract_v11/artifact-manifest.json"
)
EXPECTED = {
    "base_head": "a96abaa8d78be778b932f1052919a71ae0663a84",
    "base_tree": "7ee2bb2901fd2801291347157a9bc4d2779643c2",
    "head": "c3a2fe7577bd9b1f9c0b5cabfe5a58b4eb154ad3",
    "manifest_blob": "50e88a758e6646091ea80a7351306f342baf25da",
    "payload_commit": "1f904dc0d71521d30c829cab1af6739a1e316496",
    "payload_tree": "84ab812255d1b41d70d8a2694d3c6f34f5d591e2",
    "published_tree": "70e54a628c3bfe0884978b8105c9f13ee3f5577e",
    "root": "efea2034ac45525a16931f033847250573e75b9a1df2aabbee6087945d09babe",
}

sys.path.insert(0, str(CHECKOUT))
from src.council.artifact_manifest import (  # noqa: E402
    git_blob_sha1,
    parse_canonical_json,
    verify_manifest_contract,
)


def git(*args: str, binary: bool = False) -> bytes | str:
    out = subprocess.check_output(["git", "-C", str(CHECKOUT), *args])
    return out if binary else out.decode("utf-8").strip()


raw = (CHECKOUT / MANIFEST_REL).read_bytes()
manifest = parse_canonical_json(raw)
contract = verify_manifest_contract(manifest)
payload_mismatches: list[str] = []
for item in manifest["artifact_payloads"]:
    data = (CHECKOUT / item["path"]).read_bytes()
    actual = {
        "bytes": len(data),
        "git_blob_sha1": git_blob_sha1(data),
        "mode": "100644",
        "path": item["path"],
        "sha256": sha256(data).hexdigest(),
    }
    if actual != item:
        payload_mismatches.append(str(item["path"]))

changed = []
for line in git("diff-tree", "--no-commit-id", "--name-only", "-r", "HEAD^", "HEAD").splitlines():
    mode, _kind, blob, path = git("ls-tree", "HEAD", "--", line).split(maxsplit=3)
    changed.append({"git_blob_sha1": blob, "mode": mode, "path": path})
changed.sort(key=lambda item: item["path"])

manifest_blob = git("hash-object", str(CHECKOUT / MANIFEST_REL))
result = {
    "contract": contract,
    "expected": EXPECTED,
    "local_base_tree": git("rev-parse", "HEAD^^{tree}"),
    "local_manifest_blob": manifest_blob,
    "local_payload_tree": git("rev-parse", "HEAD^{tree}"),
    "manifest_canonical_json": True,
    "manifest_changed_inventory_matches_payload_commit": changed == manifest["changed_paths"],
    "manifest_git_blob_matches": manifest_blob == EXPECTED["manifest_blob"],
    "manifest_root_matches": contract["artifact_payload_root_sha256"] == EXPECTED["root"],
    "payload_content_mismatches": payload_mismatches,
    "payload_count": len(manifest["artifact_payloads"]),
    "schema_version": "project-om.cycle144.pr73-safety-authentication.v1",
}
result["pass"] = all(
    [
        result["local_base_tree"] == EXPECTED["base_tree"],
        result["local_payload_tree"] == EXPECTED["payload_tree"],
        result["manifest_changed_inventory_matches_payload_commit"],
        result["manifest_git_blob_matches"],
        result["manifest_root_matches"],
        not payload_mismatches,
    ]
)
print(json.dumps(result, indent=2, sort_keys=True))
