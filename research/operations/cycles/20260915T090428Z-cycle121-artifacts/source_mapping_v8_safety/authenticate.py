from __future__ import annotations

import hashlib
import json
import pathlib


ROOT = pathlib.Path(__file__).resolve().parents[5]
TARGET = ROOT / "research/operations/cycles/20260915T071335Z-cycle120-artifacts/source_mapping_v8"
MANIFEST = TARGET / "artifact-manifest.json"
EXPECTED_HEAD = "32bbc0e28ea7977024e43f6324a7e59f74da9ae1"
EXPECTED_TREE = "65b96e2bb4095557a7de2ba283d265ec56324b0b"
EXPECTED_EXECUTION = "a43eafd7123816e5dd9349097c48d302f6d581c6"
EXPECTED_MANIFEST_BLOB = "369d1c17a2fe19ff09dfc39c2e683277d99eea98"
EXPECTED_ROOT = "07bbd7a396c188a52143d0b494913a2a6f02b15114684df73dfa93f80eafecb0"


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(f"blob {len(raw)}\0".encode("ascii") + raw).hexdigest()


manifest_raw = MANIFEST.read_bytes()
manifest = json.loads(manifest_raw)
rows = []
preimage_lines = []
for entry in sorted(manifest["entries"], key=lambda item: item["path"]):
    path = ROOT / entry["path"]
    raw = path.read_bytes()
    observed = {
        "path": entry["path"],
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "git_blob_sha1": git_blob(raw),
    }
    expected = {key: entry[key] for key in ("path", "bytes", "sha256", "git_blob_sha1")}
    rows.append({"expected": expected, "observed": observed, "match": observed == expected})
    preimage_lines.append(json.dumps(expected, sort_keys=True, separators=(",", ":")))

preimage = ("\n".join(preimage_lines) + "\n").encode("utf-8")
summary = {
    "schema_version": "project-om.cycle121-pr50-safety-authentication.v1",
    "target": {"head": EXPECTED_HEAD, "tree": EXPECTED_TREE},
    "execution_commit": manifest["execution_source"]["commit"],
    "manifest": {
        "bytes": len(manifest_raw),
        "git_blob_sha1": git_blob(manifest_raw),
        "expected_git_blob_sha1": EXPECTED_MANIFEST_BLOB,
    },
    "payload": {
        "count": len(rows),
        "matched": sum(row["match"] for row in rows),
        "preimage_bytes": len(preimage),
        "root_sha256": hashlib.sha256(preimage).hexdigest(),
        "declared_root_sha256": manifest["payload_root_sha256"],
    },
    "checks": {
        "execution_commit_exact": manifest["execution_source"]["commit"] == EXPECTED_EXECUTION,
        "manifest_blob_exact": git_blob(manifest_raw) == EXPECTED_MANIFEST_BLOB,
        "payload_count_exact": len(rows) == manifest["payload_count"] == 62,
        "payload_identities_exact": all(row["match"] for row in rows),
        "preimage_bytes_exact": len(preimage) == manifest["payload_preimage_bytes"] == 16165,
        "payload_root_exact": hashlib.sha256(preimage).hexdigest() == manifest["payload_root_sha256"] == EXPECTED_ROOT,
    },
    "rows": rows,
}
out = pathlib.Path(__file__).with_name("authentication.json")
out.write_text(json.dumps(summary, sort_keys=True, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"checks": summary["checks"], "payload": summary["payload"]}, sort_keys=True, separators=(",", ":")))
if not all(summary["checks"].values()):
    raise SystemExit("authentication failed")
