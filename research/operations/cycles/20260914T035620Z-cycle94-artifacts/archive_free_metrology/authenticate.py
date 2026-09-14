#!/usr/bin/env python3
"""Authenticate Cycle93 packages and 56 frozen repository records from exact bytes."""
from __future__ import annotations

import hashlib
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def blob(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


EXPECTED = {
    "candidate": {
        "manifest_sha256": "65ba838b076f07bc64a0195e6f32f95fd01be29453e9e1b96dcbb8c8e23925f9",
        "manifest_blob": "aa9e740c43a93884590b08c31360fa676c5b6fcf",
        "payload_root": "3d07bc6b5077fc67524ff253722cfe5157e377330559656d9d4d385fe7d002c0",
        "payloads": 12,
        "receipts": {"publication-receipt-1.json": "3f56b3b6be79c72b14d5b9da1c2d78db0910dc9f", "publication-receipt-2.json": "05a1a7fd69dca6d577e06e57fe3010e047414b1b"},
    },
    "safety": {
        "manifest_sha256": "2ba3dbe4068ac9703f78feafe8c52b3d350a636578544e9ddf5ac8807346bf03",
        "manifest_blob": "38bc6357b901ecf410a19c0b8b77bf6727cf2872",
        "payload_root": "696b891c7e15c581a19c53f6bc9db36dc254ae4309b7eac5a12dbf8c72df0e30",
        "payloads": 11,
        "receipts": {"publication-receipt-1.json": "110c00283bfab9758a11d19c91f2095538222463", "publication-receipt-2.json": "d9f76f6d3d1946deec598aac733afe38ca173544"},
    },
}


def package(name: str):
    root = HERE / "upstream" / name
    manifest_raw = (root / "artifact-manifest.json").read_bytes()
    manifest = json.loads(manifest_raw)
    checks = []
    for row in manifest["artifacts"]:
        raw = (root / row["relative_path"]).read_bytes()
        checks.append({"relative_path": row["relative_path"], "bytes": len(raw), "sha256": sha(raw), "git_blob": blob(raw),
                       "pass": len(raw) == row["bytes"] and sha(raw) == row["sha256"] and blob(raw) == row["git_blob"]})
    receipt_checks = []
    for rel, expected_blob in EXPECTED[name]["receipts"].items():
        raw = (root / rel).read_bytes()
        receipt_checks.append({"relative_path": rel, "bytes": len(raw), "sha256": sha(raw), "git_blob": blob(raw), "expected_git_blob": expected_blob, "pass": blob(raw) == expected_blob})
    root_bytes = canonical(sorted(manifest["artifacts"], key=lambda x: x["relative_path"].encode()))
    # Candidate v1 used direct canonical bytes; Safety explicitly used jq -cS output,
    # whose serialized value is newline terminated.
    computed_root = sha(root_bytes + (b"\n" if name == "safety" else b""))
    ok = (len(checks) == EXPECTED[name]["payloads"] and all(x["pass"] for x in checks) and all(x["pass"] for x in receipt_checks)
          and sha(manifest_raw) == EXPECTED[name]["manifest_sha256"] and blob(manifest_raw) == EXPECTED[name]["manifest_blob"]
          and manifest["payload_root_sha256"] == computed_root == EXPECTED[name]["payload_root"])
    return {"payload_count": len(checks), "payloads": checks, "payload_root_computed": computed_root,
            "manifest": {"bytes": len(manifest_raw), "sha256": sha(manifest_raw), "git_blob": blob(manifest_raw)},
            "receipts": receipt_checks, "pass": ok}


def records():
    fetch = json.loads((HERE / "repository-fetch-record.json").read_text())
    rows = []
    for row in fetch["rows"]:
        raw = (HERE / "repository-record-bodies" / row["local_file"]).read_bytes()
        exp = row["expected"]
        ok = (row["connector_blob"] == exp["git_blob"] and row["downloaded_bytes"] == exp["bytes"] and len(raw) == exp["bytes"]
              and sha(raw) == exp["sha256"] and blob(raw) == exp["git_blob"])
        rows.append({"evidence_id": row["evidence_id"], "commit": exp["commit"], "path": exp["path"],
                     "bytes": len(raw), "sha256": sha(raw), "git_blob": blob(raw), "connector_blob": row["connector_blob"], "pass": ok})
    return {"count": len(rows), "passed": sum(x["pass"] for x in rows), "failed": sum(not x["pass"] for x in rows), "rows": rows,
            "pass": len(rows) == 56 and all(x["pass"] for x in rows)}


def main():
    out = {"schema_version": "project-om.c94-exact-authentication.v1", "repository": "dev091/Project-Om",
           "authority": "EXACT_GITHUB_COMMIT_PATH_BYTES_ONLY_NO_CALLER_FLAGS", "candidate": package("candidate"),
           "safety": package("safety"), "frozen_repository_records": records(),
           "source_bodies": {"verified": "0/4", "status": "UNAVAILABLE_UNVERIFIED"}, "archives": 0}
    out["pass"] = out["candidate"]["pass"] and out["safety"]["pass"] and out["frozen_repository_records"]["pass"]
    print(json.dumps(out, sort_keys=True, separators=(",", ":")))
    return 0 if out["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
