#!/usr/bin/env python3
"""Authenticate the pinned Cycle 101 payload snapshot before any execution."""

from __future__ import annotations

import hashlib
import json
import os
import stat
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "target"
HEAD_RECEIPT = ROOT / "github-provenance" / "exact-head-tree.json"
PARENT_RECEIPT = ROOT / "github-provenance" / "sole-parent-payload-tree.json"
SOURCE_RECEIPT = ROOT / "github-provenance" / "source-state.json"

EXPECTED_HEAD = "a05ac6dc769885ff91b111b51978efa2e7f43377"
EXPECTED_PARENT = "6b8be87ea0cba87755c246367044b7d87063d4ae"
EXPECTED_TREE = "55f99fc33f5e5bd0f46e6a1541809b5005fedf92"
EXPECTED_MANIFEST_BLOB = "48ebcf663a90844d46371e249c50fffcf54e793e"
EXPECTED_MANIFEST_SHA256 = "ddb3251b6347b62d021ff8c9d88f0965cc820502421d9a4655618b92472caeea"
EXPECTED_ROOT = "fd67a93b37d2ef2ae6fbe82543a743ebfbd1cc11a31b716c66cdb77be6e3ec03"
EXPECTED_SOURCE_HEAD = "fba6731725800a08fa30a90a1bd3907698cb071f"
EXPECTED_START = "8993eb9c3ae724869cd6832d7ec366c4afc89621"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_blob(data: bytes) -> str:
    header = b"blob " + str(len(data)).encode("ascii") + b"\0"
    return hashlib.sha1(header + data).hexdigest()


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    head = load(HEAD_RECEIPT)
    parent = load(PARENT_RECEIPT)
    source = load(SOURCE_RECEIPT)
    manifest_bytes = (TARGET / "artifact-manifest.json").read_bytes()
    manifest = json.loads(manifest_bytes)

    assert head["head_commit"]["sha"] == EXPECTED_HEAD
    assert head["head_commit"]["tree"] == EXPECTED_TREE
    assert head["head_commit"]["parents"] == [EXPECTED_PARENT]
    assert head["pull_request"]["number"] == 33
    assert head["pull_request"]["draft"] is True
    assert head["pull_request"]["merged"] is False
    assert head["pull_request"]["head_sha"] == EXPECTED_HEAD
    assert head["pull_request"]["base_sha"] == EXPECTED_START
    assert parent["commit"]["sha"] == EXPECTED_PARENT
    assert parent["commit"]["parents"] == [EXPECTED_START]
    assert source["source_operations_lifecycle_head"]["sha"] == EXPECTED_SOURCE_HEAD
    assert source["source_operations_lifecycle_head"]["parents"] == [EXPECTED_START]
    assert source["cycle101_starting_commit"]["sha"] == EXPECTED_START

    head_entries = {entry["path"]: entry for entry in head["target_entries"]}
    parent_entries = {entry["path"]: entry for entry in parent["target_entries"]}
    assert len(head_entries) == 72
    assert len(parent_entries) == 71
    assert set(head_entries) == set(parent_entries) | {"artifact-manifest.json"}
    assert head_entries["artifact-manifest.json"] == {
        "path": "artifact-manifest.json",
        "mode": "100644",
        "type": "blob",
        "sha": EXPECTED_MANIFEST_BLOB,
        "size": 18243,
    }
    for path, entry in parent_entries.items():
        assert head_entries[path] == entry

    assert sha256(manifest_bytes) == EXPECTED_MANIFEST_SHA256
    assert git_blob(manifest_bytes) == EXPECTED_MANIFEST_BLOB
    assert manifest["payload_count"] == 71
    assert len(manifest["payloads"]) == 71
    assert manifest["payload_root_sha256"] == EXPECTED_ROOT
    canonical = json.dumps(
        manifest["payloads"], sort_keys=True, separators=(",", ":"),
        ensure_ascii=False, allow_nan=False,
    ).encode("utf-8")
    assert sha256(canonical) == EXPECTED_ROOT
    assert manifest["gate_boundary"] == {
        "gate_promotions": 0,
        "phase1": "IN_PROGRESS",
        "raw_bodies_published": 0,
        "source_bodies_authenticated": "0/4",
    }

    payloads = {entry["path"]: entry for entry in manifest["payloads"]}
    assert len(payloads) == 71
    assert set(payloads) == set(parent_entries)
    results = []
    for path in sorted(payloads):
        declared = payloads[path]
        tree = head_entries[path]
        local = TARGET / path
        st = os.lstat(local)
        data = local.read_bytes()
        observed = {
            "path": path,
            "mode": f"100{stat.S_IMODE(st.st_mode):03o}",
            "regular": stat.S_ISREG(st.st_mode),
            "nlink": st.st_nlink,
            "bytes": len(data),
            "sha256": sha256(data),
            "git_blob": git_blob(data),
        }
        assert observed["regular"] and observed["nlink"] == 1
        assert observed["mode"] == declared["mode"] == tree["mode"] == "100644"
        assert tree["type"] == "blob"
        assert observed["bytes"] == declared["bytes"] == tree["size"]
        assert observed["sha256"] == declared["sha256"]
        assert observed["git_blob"] == declared["git_blob"] == tree["sha"]
        results.append({"declared": declared, "authenticated_tree": tree, "observed": observed})

    local_files = {p.name for p in TARGET.iterdir() if p.is_file()}
    assert local_files == set(head_entries)

    for stem, count in (("candidate-run", 220), ("prior92-run", 92), ("fresh67-run", 67), ("fresh31-run", 31)):
        a = (TARGET / f"{stem}-1.json").read_bytes()
        b = (TARGET / f"{stem}-2.json").read_bytes()
        assert a == b
        doc = json.loads(a)
        if stem == "candidate-run":
            assert doc["case_summary"]["matched"] == count
            assert doc["case_summary"]["total"] == count
        elif stem == "prior92-run":
            assert doc["fresh_review"]["matched"] == count
            assert doc["fresh_review"]["total"] == count
        elif stem == "fresh67-run":
            assert doc["matched"] == count
            assert doc["total"] == count
        else:
            assert doc["case_summary"]["matched"] == count
            assert doc["case_summary"]["total"] == count

    report = {
        "schema_version": "project-om.cycle101-v6-snapshot-authentication.v1",
        "authenticated": True,
        "repository": "dev091/Project-Om",
        "head": EXPECTED_HEAD,
        "head_tree": EXPECTED_TREE,
        "sole_parent_payload_commit": EXPECTED_PARENT,
        "payload_parent_parent": EXPECTED_START,
        "source_operations_lifecycle_head": EXPECTED_SOURCE_HEAD,
        "manifest": {
            "path": "research/operations/cycles/20260914T115620Z-cycle101-artifacts/authority_join_v6/artifact-manifest.json",
            "mode": "100644",
            "bytes": len(manifest_bytes),
            "git_blob": git_blob(manifest_bytes),
            "sha256": sha256(manifest_bytes),
        },
        "payload_count": len(results),
        "payload_root_sha256": sha256(canonical),
        "head_tree_entry_count": len(head_entries),
        "parent_tree_entry_count": len(parent_entries),
        "extra_or_missing_local_files": [],
        "published_receipts_byte_identical": True,
        "published_counts_per_run": {"candidate": 220, "prior92": 92, "fresh67": 67, "fresh31": 31},
        "payloads": results,
    }
    (ROOT / "snapshot-authentication.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps({k: report[k] for k in (
        "authenticated", "head", "head_tree", "sole_parent_payload_commit",
        "payload_count", "payload_root_sha256", "head_tree_entry_count",
        "parent_tree_entry_count", "published_receipts_byte_identical",
    )}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
