#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
PREFIX = "research/operations/cycles/20260916T074246Z-cycle142-artifacts/brahma_contract_v9_metrology"
PATHS = sorted([
    f"{PREFIX}/attempts.json",
    f"{PREFIX}/authentication.json",
    f"{PREFIX}/build_manifest.py",
    f"{PREFIX}/fresh-run-a.json",
    f"{PREFIX}/fresh-run-b.json",
    f"{PREFIX}/fresh_metrology.py",
    f"{PREFIX}/implementation-c/fresh-cycle61-after.json",
    f"{PREFIX}/implementation-d/fresh-cycle61-after.json",
    f"{PREFIX}/missing-path-run-a.json",
    f"{PREFIX}/missing-path-run-b.json",
    f"{PREFIX}/missing_path_probe.py",
    f"{PREFIX}/pre-fix-run/fresh-adversarial-results.json",
    f"{PREFIX}/pre_fix_replay.py",
    f"{PREFIX}/replay-c/fresh-adversarial-results.json",
    f"{PREFIX}/replay-d/fresh-adversarial-results.json",
    f"{PREFIX}/reproduce.md",
    f"{PREFIX}/result.json",
    f"{PREFIX}/result.md",
    f"{PREFIX}/test-summary.json",
])


def git_blob(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


rows = []
for path in PATHS:
    data = (ROOT / path).read_bytes()
    rows.append({
        "path": path,
        "mode": "100644",
        "git_blob_sha1": git_blob(data),
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    })
preimage = b"".join(
    (json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n").encode()
    for row in rows
)
manifest = {
    "schema_version": "project-om-cycle-artifact-manifest-v5",
    "repository": "dev091/Project-Om",
    "cycle_id": "20260916T074246Z-cycle142",
    "task_id": "phase1-brahma-contract-v9-metrology-cycle142-1",
    "role": "metrology_verification::reproducibility_reviewer",
    "runtime_id": "/root/cycle142_brahma_metrology",
    "target": {
        "pull_request": 71,
        "head": "14708e4803c020aa9193afca30e4fbc9aa0206c0",
        "tree": "a1211eba7c92e234b4451414e11f470dbcac851c",
        "manifest_blob": "c58a734aea4f4a0fa74b8eb9753689a7cf62ce00",
        "artifact_payload_root_sha256": "4ca75709889e4fde744d725f8680d9d75cade897f727b1785b6d28e2854accfa",
    },
    "artifact_payload_count": len(rows),
    "artifact_payloads": rows,
    "artifact_payload_root_sha256": hashlib.sha256(preimage).hexdigest(),
    "artifact_root_preimage_bytes": len(preimage),
    "verdict": "REJECT",
    "phase1": "IN_PROGRESS",
    "authenticated_external_bodies": "0/4",
    "promotions": 0,
    "merged": False,
    "capability_claim": False,
}
print(json.dumps(manifest, sort_keys=True, indent=2))
