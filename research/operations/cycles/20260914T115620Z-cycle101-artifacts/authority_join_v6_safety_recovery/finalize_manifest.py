#!/usr/bin/env python3
"""Write the review artifact manifest after all other artifacts are final."""

from __future__ import annotations

import hashlib
import json
import os
import stat
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "artifact-manifest.json"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_blob(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


payloads = []
for path in sorted(ROOT.rglob("*"), key=lambda p: p.relative_to(ROOT).as_posix()):
    if path == MANIFEST or path.is_dir():
        continue
    relative = path.relative_to(ROOT).as_posix()
    st = os.lstat(path)
    if not stat.S_ISREG(st.st_mode):
        raise RuntimeError(f"non-regular artifact rejected: {relative}")
    if st.st_nlink != 1:
        raise RuntimeError(f"multi-link artifact rejected: {relative}")
    data = path.read_bytes()
    payloads.append({
        "path": relative,
        "mode": f"100{stat.S_IMODE(st.st_mode):03o}",
        "bytes": len(data),
        "sha256": sha256(data),
        "git_blob": git_blob(data),
    })

canonical = json.dumps(
    payloads, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
).encode("utf-8")
manifest = {
    "schema_version": "project-om.cycle101-independent-review-artifact-manifest.v1",
    "manifest_self_excluded": True,
    "target_commit": "a05ac6dc769885ff91b111b51978efa2e7f43377",
    "target_manifest_blob": "48ebcf663a90844d46371e249c50fffcf54e793e",
    "target_manifest_sha256": "ddb3251b6347b62d021ff8c9d88f0965cc820502421d9a4655618b92472caeea",
    "target_payload_root_sha256": "fd67a93b37d2ef2ae6fbe82543a743ebfbd1cc11a31b716c66cdb77be6e3ec03",
    "verdict": "REJECT_BLOCKERS_PRESERVED",
    "blocker_ids": [f"C101-SAF-V6-{n:03d}" for n in range(1, 9)],
    "counts": {
        "payloads": len(payloads),
        "target_payloads_authenticated": 71,
        "candidate_cases_per_run": 220,
        "candidate_runs": 2,
        "retained_matrix_cases": [92, 67, 31],
        "fresh_cases_per_run": 52,
        "fresh_runs": 2,
        "fresh_matched_per_run": 33,
        "fresh_unexpected_accepts_per_run": 19,
        "fresh_false_rejects_per_run": 0,
        "fresh_untyped_errors_per_run": 0,
        "fresh_fd_delta_per_run": 0,
        "acceptance_scoped_case_executions": 734,
    },
    "gate_boundary": {
        "accepted_mappings": "0/4",
        "source_bodies_authenticated": "0/4",
        "external_source_bodies_used": 0,
        "raw_bodies_published": 0,
        "gate_promotions": 0,
        "phase1": "IN_PROGRESS",
    },
    "payload_root_algorithm": "sha256(canonical-json(payloads)); sort_keys=true; separators=(',',':'); ensure_ascii=false; allow_nan=false",
    "payload_root_sha256": sha256(canonical),
    "payloads": payloads,
}
MANIFEST.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print(json.dumps({
    "manifest": MANIFEST.name,
    "payload_count": len(payloads),
    "payload_root_sha256": manifest["payload_root_sha256"],
}, sort_keys=True))
