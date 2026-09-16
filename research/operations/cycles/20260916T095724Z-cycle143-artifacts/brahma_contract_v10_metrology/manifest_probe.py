from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2]).resolve()
TREE = "7ee2bb2901fd2801291347157a9bc4d2779643c2"
MANIFEST_REL = "research/operations/cycles/20260916T095724Z-cycle143-artifacts/brahma_contract_v10/artifact-manifest.json"
MANIFEST_BLOB = "b6a831fe63599c3f96a175caccd05dd909be7dc1"


class DuplicateKey(ValueError):
    pass


def unique_pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise DuplicateKey(key)
        result[key] = value
    return result


def real_blob(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def literal_nul_blob(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\\0" + data).hexdigest()


def root(rows, separator: str) -> tuple[str, int]:
    preimage = b"".join(
        (json.dumps(row, sort_keys=True, separators=(",", ":")) + separator).encode()
        for row in sorted(rows, key=lambda row: row["path"])
    )
    return hashlib.sha256(preimage).hexdigest(), len(preimage)


def tree_index() -> dict[str, dict[str, str]]:
    output = subprocess.check_output(["git", "-C", str(ROOT), "ls-tree", "-r", TREE], text=True)
    result = {}
    for line in output.splitlines():
        metadata, path = line.split("\t", 1)
        mode, kind, blob = metadata.split()
        if kind == "blob":
            result[path] = {"path": path, "mode": mode, "git_blob_sha1": blob}
    return result


def verify(document: dict) -> dict:
    payloads = document["artifact_payloads"]
    changed = document["changed_paths"]
    if type(document["artifact_payload_count"]) is not int or type(document["changed_path_count"]) is not int:
        raise TypeError("counts must be exact integers")
    if len(payloads) != document["artifact_payload_count"] or len(changed) != document["changed_path_count"]:
        raise ValueError("inventory count mismatch")
    payload_names = [row["path"] for row in payloads]
    changed_names = [row["path"] for row in changed]
    if payload_names != sorted(payload_names) or len(payload_names) != len(set(payload_names)):
        raise ValueError("payload order or uniqueness")
    if changed_names != sorted(changed_names) or len(changed_names) != len(set(changed_names)):
        raise ValueError("changed-path order or uniqueness")
    if len(payloads) != 40 or len(changed) != 42:
        raise ValueError("closed inventory cardinality")
    index = tree_index()
    for row in payloads:
        if set(row) != {"path", "mode", "git_blob_sha1", "bytes", "sha256"}:
            raise ValueError("payload schema")
        data = (ROOT / row["path"]).read_bytes()
        observed = {
            "path": row["path"], "mode": "100644", "git_blob_sha1": real_blob(data),
            "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
        }
        if row != observed:
            raise ValueError("payload identity")
    for row in changed:
        if set(row) != {"path", "mode", "git_blob_sha1"} or index.get(row["path"]) != row:
            raise ValueError("changed-path identity")
    computed, size = root(payloads, "\n")
    if computed != document["artifact_payload_root_sha256"] or size != document["root_preimage_bytes"]:
        raise ValueError("LF-framed root")
    return {"payloads": len(payloads), "changed_paths": len(changed), "root": computed,
            "preimage_bytes": size}


raw = (ROOT / MANIFEST_REL).read_bytes()
manifest_blob = real_blob(raw)
json_error = None
try:
    json.loads(raw, object_pairs_hook=unique_pairs)
except Exception as exc:
    json_error = {"type": type(exc).__name__, "message": str(exc)}

forensic = json.loads(raw[:-2], object_pairs_hook=unique_pairs)
index = tree_index()
payload_blob_mismatches = []
payload_content_mismatches = []
literal_nul_matches = 0
for row in forensic["artifact_payloads"]:
    data = (ROOT / row["path"]).read_bytes()
    if row["bytes"] != len(data) or row["sha256"] != hashlib.sha256(data).hexdigest():
        payload_content_mismatches.append(row["path"])
    if row["git_blob_sha1"] != real_blob(data):
        payload_blob_mismatches.append(row["path"])
    if row["git_blob_sha1"] == literal_nul_blob(data):
        literal_nul_matches += 1

changed_mismatches = []
changed_literal_nul_matches = 0
for row in forensic["changed_paths"]:
    data = (ROOT / row["path"]).read_bytes()
    if index.get(row["path"]) != row:
        changed_mismatches.append(row["path"])
    if row["git_blob_sha1"] == literal_nul_blob(data):
        changed_literal_nul_matches += 1

lf_root, lf_bytes = root(forensic["artifact_payloads"], "\n")
literal_root, literal_bytes = root(forensic["artifact_payloads"], "\\n")

corrected = copy.deepcopy(forensic)
for row in corrected["artifact_payloads"]:
    data = (ROOT / row["path"]).read_bytes()
    row["git_blob_sha1"] = real_blob(data)
for row in corrected["changed_paths"]:
    row["git_blob_sha1"] = index[row["path"]]["git_blob_sha1"]
corrected["artifact_payload_root_sha256"], corrected["root_preimage_bytes"] = root(
    corrected["artifact_payloads"], "\n"
)
control = verify(corrected)


def reject(name, mutator):
    document = copy.deepcopy(corrected)
    mutator(document)
    try:
        verify(document)
        return {"case": name, "observed": "UNSAFE_ACCEPT", "error": None}
    except Exception as exc:
        return {"case": name, "observed": "REJECT", "error": type(exc).__name__}


probes = [
    reject("reverse-payload-order", lambda d: d["artifact_payloads"].reverse()),
    reject("duplicate-payload", lambda d: d["artifact_payloads"].append(copy.deepcopy(d["artifact_payloads"][0]))),
    reject("omit-payload", lambda d: d["artifact_payloads"].pop()),
    reject("boolean-payload-count", lambda d: d.update(artifact_payload_count=True)),
    reject("wrong-root", lambda d: d.update(artifact_payload_root_sha256="0" * 64)),
    reject("literal-lf-root", lambda d: d.update(artifact_payload_root_sha256=literal_root,
                                                  root_preimage_bytes=literal_bytes)),
    reject("payload-literal-nul-blob", lambda d: d["artifact_payloads"][0].update(
        git_blob_sha1=literal_nul_blob((ROOT / d["artifact_payloads"][0]["path"]).read_bytes()))),
    reject("changed-literal-nul-blob", lambda d: d["changed_paths"][0].update(
        git_blob_sha1=literal_nul_blob((ROOT / d["changed_paths"][0]["path"]).read_bytes()))),
    reject("omit-changed-path", lambda d: d["changed_paths"].pop()),
    reject("extra-payload-field", lambda d: d["artifact_payloads"][0].update(extra=True)),
    reject("unsafe-mode", lambda d: d["changed_paths"][0].update(mode="100755")),
]
duplicate_raw = raw[:-2].replace(b'"schema_version":', b'"schema_version":"duplicate","schema_version":', 1)
try:
    json.loads(duplicate_raw, object_pairs_hook=unique_pairs)
    probes.append({"case": "duplicate-json-key", "observed": "UNSAFE_ACCEPT", "error": None})
except Exception as exc:
    probes.append({"case": "duplicate-json-key", "observed": "REJECT", "error": type(exc).__name__})

result = {
    "schema_version": "project-om.cycle143.brahma-contract-v10-metrology-probe.v1",
    "target": {"tree": TREE, "manifest_path": MANIFEST_REL, "manifest_blob": manifest_blob,
               "expected_manifest_blob": MANIFEST_BLOB},
    "published_manifest": {
        "valid_json": json_error is None,
        "json_error": json_error,
        "ends_with_literal_backslash_n": raw.endswith(b"\\n"),
        "payload_count": len(forensic["artifact_payloads"]),
        "payload_content_mismatches": len(payload_content_mismatches),
        "payload_git_blob_mismatches": len(payload_blob_mismatches),
        "payload_declared_blobs_matching_literal_nul_bug": literal_nul_matches,
        "changed_path_count": len(forensic["changed_paths"]),
        "changed_path_git_blob_mismatches": len(changed_mismatches),
        "changed_path_declared_blobs_matching_literal_nul_bug": changed_literal_nul_matches,
        "declared_root": forensic["artifact_payload_root_sha256"],
        "declared_root_preimage_bytes": forensic["root_preimage_bytes"],
        "computed_lf_root": lf_root,
        "computed_lf_preimage_bytes": lf_bytes,
        "computed_literal_backslash_n_root": literal_root,
        "computed_literal_backslash_n_preimage_bytes": literal_bytes,
        "declared_root_matches_literal_backslash_n": (
            forensic["artifact_payload_root_sha256"] == literal_root
            and forensic["root_preimage_bytes"] == literal_bytes
        ),
    },
    "corrected_diagnostic_control": control,
    "probes": probes,
    "summary": {
        "probe_total": len(probes),
        "rejected": sum(row["observed"] == "REJECT" for row in probes),
        "unsafe_accepts": sum(row["observed"] == "UNSAFE_ACCEPT" for row in probes),
        "publication_failures": 4,
        "decision": "REJECT",
    },
}
OUT.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
print(json.dumps(result, sort_keys=True, indent=2))
