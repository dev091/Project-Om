#!/usr/bin/env python3
"""Create deterministic identities and a manifest for Cycle 106 Safety evidence."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def identity(path: Path) -> dict[str, object]:
    data = path.read_bytes()
    return {
        "path": path.name,
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "git_blob": hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest(),
    }


payload_paths = sorted(
    path for path in ROOT.iterdir()
    if path.is_file() and path.name not in {"artifact-identities.json", "artifact-manifest.json"}
)
payloads = [identity(path) for path in payload_paths]
identities = {
    "schema_version": "project-om.cycle106-authority-path-v3-safety-identities.v1",
    "payload_count_excluding_this_index": len(payloads),
    "payloads": payloads,
}
(ROOT / "artifact-identities.json").write_text(json.dumps(identities, indent=2, sort_keys=True) + "\n", "utf-8")

all_payloads = payloads + [identity(ROOT / "artifact-identities.json")]
ordered = sorted(all_payloads, key=lambda row: str(row["path"]))
root_hash = hashlib.sha256(json.dumps(ordered, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
manifest = {
    "schema_version": "project-om.cycle106-authority-path-v3-safety-manifest.v1",
    "task_id": "phase1-authority-join-path-policy-v3-safety-1",
    "runtime_id": "/root/cycle106_authority_path_v3_safety",
    "role": "safety_ethics_governance::skeptic_red_team",
    "fixed_candidate_head": "4fac6b118a48ba89b7163c2e18eceebc7876bb7f",
    "fixed_candidate_manifest_blob": "25a3947621685d5b10d298f8896922d6e1372a75",
    "fixed_candidate_payload_root": "11c758d087b5761a91ef9ae51be80bef4338f3fd66d26394b7c9ff057497ff5c",
    "fixed_source_commit": "bfc6fe879c0f10d22af1e83138739dcfa3021377",
    "fixed_payload_commit": "54babbee36322efe00a7ede7e869a9243676729a",
    "predecessor_safety_head": "e11bb3350e4fd8f643f4ee76050b1e01ce307d47",
    "predecessor_safety_manifest_blob": "b204f0ee0f98bfd7922fac64f6d56c9a07e4d417",
    "authentication": "candidate 64/64 plus manifest; predecessor Safety 18/18 plus manifest",
    "published_replay": "601/601 x2; 1,202 executions; exact receipt a4c6ca9ba932227877a6fd292e4131de0685b4cfb0948e6abfc4e906cfd86111",
    "fresh_review": "72/81 x2; 8 unsafe accepts, 1 false reject, 0 untyped errors, FD delta 0; exact receipt 3a5fb8d98d8f10e6781a988bdc525d37f73f33b9870f04a75b1e743d0e95e48d",
    "findings": ["C106-SAF-001", "C106-SAF-002", "C106-SAF-003"],
    "payload_count": len(ordered),
    "payload_root_algorithm": "sha256(canonical-json(sorted payload identity objects; keys sorted; compact separators))",
    "payload_root_sha256": root_hash,
    "payloads": ordered,
    "publication_rule": "PAYLOADS_FIRST_MANIFEST_LAST_SEPARATE_SAFETY_BRANCH_NO_GATE_PROMOTION",
    "verdict": "REJECT",
}
(ROOT / "artifact-manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", "utf-8")
print(json.dumps({"payload_count": len(ordered), "payload_root_sha256": root_hash}, sort_keys=True))
