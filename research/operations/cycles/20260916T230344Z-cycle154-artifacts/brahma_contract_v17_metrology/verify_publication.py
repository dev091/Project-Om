"""Verify the retained repository-backed manifest against local exact bytes."""

from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import sys


TARGET_COMMIT = "8e7383c3c2165bb95c2a6875733a00041e2bcc7c"
TARGET_TREE = "096670ab9a5345d1a3a6371eb109a59f800facd6"
EXPECTED_MANIFEST_BLOB = "1c2c972f089e62af2ddb707edb65bb0ecf99d74d"
EXPECTED_SOURCE_BLOB = "e49c0c09d68ac16cbb1fa21b4799a3bbc013b554"
EXPECTED_TEST_BLOB = "256d8ff09f46670e2a04e2a8f3108609d5696dc4"
EXPECTED_DOC_BLOB = "f6c535b510991d1abfcb3d191138915f3ba72f5a"
MANIFEST_PATH = Path(
    "research/operations/cycles/20260916T160016Z-cycle149-artifacts/"
    "brahma_contract_v16/artifact-manifest.json"
)


def git_blob_sha1(raw: bytes) -> str:
    from hashlib import sha1

    return sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def main(repository: Path, target_checkout: Path, output: Path) -> int:
    sys.path.insert(0, str(target_checkout))
    from src.council.artifact_manifest import (  # pylint: disable=import-outside-toplevel
        parse_canonical_json,
        root_sha256,
        verify_manifest_contract,
    )

    raw = (repository / MANIFEST_PATH).read_bytes()
    manifest = parse_canonical_json(raw)
    verified = verify_manifest_contract(manifest)

    payload_mismatches: list[dict[str, object]] = []
    for entry in manifest["artifact_payloads"]:
        path = repository / entry["path"]
        body = path.read_bytes()
        observed = {
            "bytes": len(body),
            "sha256": sha256(body).hexdigest(),
            "git_blob_sha1": git_blob_sha1(body),
        }
        expected = {key: entry[key] for key in observed}
        if observed != expected:
            payload_mismatches.append({"path": entry["path"], "expected": expected, "observed": observed})

    changed_mismatches: list[dict[str, object]] = []
    for entry in manifest["changed_paths"]:
        path = repository / entry["path"]
        observed = git_blob_sha1(path.read_bytes())
        if observed != entry["git_blob_sha1"]:
            changed_mismatches.append({
                "path": entry["path"],
                "expected": entry["git_blob_sha1"],
                "observed": observed,
            })

    payload_root = root_sha256(manifest["artifact_payloads"])
    changed_root = root_sha256(manifest["changed_paths"])
    changed_blobs = {
        "src/council/artifact_manifest.py": git_blob_sha1(
            (target_checkout / "src/council/artifact_manifest.py").read_bytes()
        ),
        "tests/test_artifact_manifest_contract_v17.py": git_blob_sha1(
            (target_checkout / "tests/test_artifact_manifest_contract_v17.py").read_bytes()
        ),
        "docs/contract-v17-root-helper-policy.md": git_blob_sha1(
            (target_checkout / "docs/contract-v17-root-helper-policy.md").read_bytes()
        ),
    }
    expected_changed_blobs = {
        "src/council/artifact_manifest.py": EXPECTED_SOURCE_BLOB,
        "tests/test_artifact_manifest_contract_v17.py": EXPECTED_TEST_BLOB,
        "docs/contract-v17-root-helper-policy.md": EXPECTED_DOC_BLOB,
    }
    result = {
        "schema_version": "project-om.cycle154.contract-v17.metrology-publication-check.v1",
        "target_commit": TARGET_COMMIT,
        "target_tree": TARGET_TREE,
        "retained_manifest_path": str(MANIFEST_PATH),
        "retained_manifest_blob": git_blob_sha1(raw),
        "retained_manifest_blob_exact": git_blob_sha1(raw) == EXPECTED_MANIFEST_BLOB,
        "manifest_contract_verified": (
            verified["artifact_payload_count"] == manifest["artifact_payload_count"]
            and verified["changed_path_count"] == manifest["changed_path_count"]
            and verified["artifact_payload_root_sha256"]
            == manifest["artifact_payload_root_sha256"]
            and verified["changed_path_root_sha256"]
            == manifest["changed_path_root_sha256"]
            and verified["root_preimage_bytes"] == manifest["root_preimage_bytes"]
            and verified["changed_path_root_preimage_bytes"]
            == manifest["changed_path_root_preimage_bytes"]
        ),
        "payload_count": len(manifest["artifact_payloads"]),
        "payload_mismatches": payload_mismatches,
        "changed_path_count": len(manifest["changed_paths"]),
        "changed_path_mismatches": changed_mismatches,
        "payload_root": {"sha256": payload_root[0], "bytes": payload_root[1]},
        "payload_root_exact": payload_root == (
            manifest["artifact_payload_root_sha256"], manifest["root_preimage_bytes"]
        ),
        "changed_root": {"sha256": changed_root[0], "bytes": changed_root[1]},
        "changed_root_exact": changed_root == (
            manifest["changed_path_root_sha256"], manifest["changed_path_root_preimage_bytes"]
        ),
        "changed_blobs": changed_blobs,
        "changed_blobs_exact": changed_blobs == expected_changed_blobs,
        "authority_issued": manifest["authority_issued"],
        "authority_identity": manifest["authority_identity"],
        "phase1": manifest["phase1"],
        "promotions": manifest["promotions"],
        "external_bodies": manifest["external_bodies"],
    }
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    failures = (
        not result["retained_manifest_blob_exact"]
        or not result["manifest_contract_verified"]
        or bool(payload_mismatches)
        or bool(changed_mismatches)
        or not result["payload_root_exact"]
        or not result["changed_root_exact"]
        or not result["changed_blobs_exact"]
    )
    print(json.dumps({
        "payload_count": result["payload_count"],
        "payload_mismatches": len(payload_mismatches),
        "changed_path_count": result["changed_path_count"],
        "changed_path_mismatches": len(changed_mismatches),
        "payload_root_exact": result["payload_root_exact"],
        "changed_root_exact": result["changed_root_exact"],
        "changed_blobs_exact": result["changed_blobs_exact"],
    }, sort_keys=True))
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])))
