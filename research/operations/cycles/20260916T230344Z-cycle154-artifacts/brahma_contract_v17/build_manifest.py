"""Build the Cycle154 evidence manifest with exact byte identities."""

from hashlib import sha1, sha256
import json
from pathlib import Path

root = Path(__file__).resolve().parent
output = root / "artifact-manifest.json"
files = sorted(
    path
    for path in root.rglob("*")
    if path.is_file()
    and path != output
    and path.name != "lifecycle-result.json"
    and "__pycache__" not in path.parts
    # Independent reviewers share the scratch filesystem but own disjoint
    # publication paths. Their outputs must not enter this implementer manifest.
    and not path.relative_to(root).parts[0].startswith("brahma_contract_v17_")
)
entries = []
for path in files:
    data = path.read_bytes()
    entries.append(
        {
            "bytes": len(data),
            "git_blob_sha1": sha1(
                b"blob " + str(len(data)).encode("ascii") + b"\0" + data
            ).hexdigest(),
            "mode": "100644",
            "path": path.relative_to(root).as_posix(),
            "sha256": sha256(data).hexdigest(),
        }
    )
preimage = b"".join(
    (json.dumps(entry, sort_keys=True, separators=(",", ":")) + "\n").encode()
    for entry in entries
)
manifest = {
    "schema_version": "project-om.cycle154.contract-v17-evidence-manifest.v1",
    "repository": "dev091/Project-Om",
    "cycle_id": "20260916T230344Z",
    "runtime_id": "/root/cycle154_contract_v17",
    "candidate_pull_request": 79,
    "candidate_commit": "8e7383c3c2165bb95c2a6875733a00041e2bcc7c",
    "candidate_tree": "096670ab9a5345d1a3a6371eb109a59f800facd6",
    "artifact_payload_count": len(entries),
    "artifact_payload_root_sha256": sha256(preimage).hexdigest(),
    "root_preimage_bytes": len(preimage),
    "artifact_payloads": entries,
    "classification": "BOUNDED_CANDIDATE_PUBLISHED_PENDING_INDEPENDENT_REVIEW",
    "phase1": "IN_PROGRESS",
    "external_bodies": "0/4",
    "vishnu": "REJECTED",
    "mahesh": "DIGITAL_ONLY",
    "authority_issued": False,
    "promotions": 0,
    "merged": False,
}
output.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print(json.dumps({"count": len(entries), "root": sha256(preimage).hexdigest(), "bytes": len(preimage)}))
