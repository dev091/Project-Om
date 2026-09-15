from __future__ import annotations

import hashlib
import json
import pathlib
import sys


if len(sys.argv) != 3:
    raise SystemExit("usage: authenticate_target.py REPOSITORY_ROOT OUTPUT")

root = pathlib.Path(sys.argv[1]).resolve()
output = pathlib.Path(sys.argv[2]).resolve()
here = root / (
    "research/operations/cycles/20260915T200940Z-cycle131-artifacts/"
    "source_mapping_v18"
)
manifest_raw = (here / "artifact-manifest.json").read_bytes()
manifest = json.loads(manifest_raw)


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


rows = []
entries = []
for expected in manifest["payloads"]:
    path = root / expected["path"]
    raw = path.read_bytes()
    actual = {
        "bytes": len(raw),
        "git_blob_sha1": git_blob(raw),
        "path": expected["path"],
        "sha256": hashlib.sha256(raw).hexdigest(),
    }
    rows.append({"path": expected["path"], "expected": expected, "actual": actual, "match": actual == expected})
    entries.append(actual)

preimage = b"".join(
    (json.dumps(item, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
    for item in sorted(entries, key=lambda entry: str(entry["path"]).encode("utf-8"))
)
expected_target = {
    "pr": 60,
    "branch": "phase1/source-body-shared-key-mapping-v18-cycle131",
    "draft": True,
    "open": True,
    "base": "phase1/source-body-shared-key-mapping-v17-cycle130",
    "head": "b633ec2611728e2042bee2bb81c049a473c533a2",
    "tree": "99f5a691b7ede2018e6dfbed422d15a7ad03da78",
    "parent": "d44b02cb11a5386e3f819897e49a9b56be6f7d62",
    "payload_commit": "d44b02cb11a5386e3f819897e49a9b56be6f7d62",
    "payload_tree": "5c2f7bd63a3e455ef4e1ddf630a66a7e07a4b163",
    "implementation_commit": "5e7b0c4aad1830a5ff009141c9eea327624ccef3",
    "implementation_tree": "dfc3b04a06605e000590dade9116dcb55b42c246",
}
summary = {
    "schema": "project-om.cycle131.mapping-v18.safety-target-authentication.v1",
    "repository": "dev091/Project-Om",
    "live_observation": expected_target,
    "operations_source": {
        "branch": "om-research-operations",
        "commit": "b70b1e090b404fffa85511ef516696456cb267c8",
        "tree": "3bb96df4f94b298dd3aaf6ce74df35009621de5d",
        "state_blob": "e604e8c95a021467f0f12d0cc21f5a2655442e36",
        "state_cycle_id": "20260915T200940Z",
        "state_revision": 340,
    },
    "manifest": {
        "bytes": len(manifest_raw),
        "git_blob_sha1": git_blob(manifest_raw),
        "expected_git_blob_sha1": "ee774927de7b6b1df18380c108a396ad21cbb120",
    },
    "payload_count": len(rows),
    "payload_matched": sum(bool(row["match"]) for row in rows),
    "preimage_bytes": len(preimage),
    "preimage_sha256": hashlib.sha256(preimage).hexdigest(),
    "expected_preimage_bytes": 11529,
    "expected_preimage_sha256": "bfdd61871910b4e1fb09acbab0bea1fc8262765d3d1868799530f194e6781985",
    "manifest_linkage": {
        "payload_source_commit": manifest.get("payload_source_commit"),
        "payload_source_tree": manifest.get("payload_source_tree"),
        "execution_source_commit": manifest.get("execution_source_commit"),
        "execution_source_tree": manifest.get("execution_source_tree"),
    },
    "rows": rows,
}
ok = (
    summary["manifest"]["git_blob_sha1"] == summary["manifest"]["expected_git_blob_sha1"]
    and summary["payload_count"] == summary["payload_matched"] == 44
    and summary["preimage_bytes"] == summary["expected_preimage_bytes"]
    and summary["preimage_sha256"] == summary["expected_preimage_sha256"]
    and summary["manifest_linkage"] == {
        "payload_source_commit": expected_target["payload_commit"],
        "payload_source_tree": expected_target["payload_tree"],
        "execution_source_commit": expected_target["implementation_commit"],
        "execution_source_tree": expected_target["implementation_tree"],
    }
)
summary["authenticated"] = ok
output.parent.mkdir(parents=True, exist_ok=True)
output.write_bytes((json.dumps(summary, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8"))
print(json.dumps({
    "authenticated": ok,
    "manifest_blob": summary["manifest"]["git_blob_sha1"],
    "payload_count": summary["payload_count"],
    "payload_matched": summary["payload_matched"],
    "preimage_bytes": summary["preimage_bytes"],
    "preimage_sha256": summary["preimage_sha256"],
}, sort_keys=True))
raise SystemExit(0 if ok else 1)
