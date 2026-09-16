#!/usr/bin/env python3
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
MANIFEST = ROOT / "research/operations/cycles/20260916T074246Z-cycle142-artifacts/brahma_contract_v9/artifact-manifest.json"
EXPECTED_ROOT = "4ca75709889e4fde744d725f8680d9d75cade897f727b1785b6d28e2854accfa"


class DuplicateKey(ValueError):
    pass


def pairs(items):
    out = {}
    for key, value in items:
        if key in out:
            raise DuplicateKey(key)
        out[key] = value
    return out


def git_blob(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def payload_root(rows: list[dict]) -> tuple[str, int]:
    preimage = b"".join(
        (json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n").encode()
        for row in sorted(rows, key=lambda row: row["path"])
    )
    return hashlib.sha256(preimage).hexdigest(), len(preimage)


def verify(doc: dict) -> dict:
    expected_top = {
        "schema_version", "repository", "cycle_id", "task_id", "basis",
        "payload_commit", "payload_tree", "payload_parent", "changed_path_count",
        "changed_paths", "artifact_payload_count", "artifact_payloads",
        "artifact_payload_root_sha256", "tests", "replays", "phase1",
        "authenticated_external_bodies", "promotions", "merged", "capability_claim",
        "verdict",
    }
    if set(doc) != expected_top:
        raise ValueError("top-level schema")
    if type(doc["changed_path_count"]) is not int or type(doc["artifact_payload_count"]) is not int:
        raise TypeError("count type")
    if type(doc["artifact_payloads"]) is not list or type(doc["changed_paths"]) is not list:
        raise TypeError("row collection type")
    changed = doc["changed_paths"]
    payloads = doc["artifact_payloads"]
    if len(changed) != doc["changed_path_count"] or len(payloads) != doc["artifact_payload_count"]:
        raise ValueError("count mismatch")
    changed_names = [row["path"] for row in changed]
    payload_names = [row["path"] for row in payloads]
    if changed_names != sorted(changed_names) or len(changed_names) != len(set(changed_names)):
        raise ValueError("changed path ordering/uniqueness")
    if payload_names != sorted(payload_names) or len(payload_names) != len(set(payload_names)):
        raise ValueError("payload ordering/uniqueness")
    if doc["artifact_payload_count"] != 40 or doc["changed_path_count"] != 44:
        raise ValueError("inventory cardinality")
    if not set(payload_names).issubset(changed_names):
        raise ValueError("payload not in changed paths")
    changed_index = {row["path"]: row for row in changed}
    bad = []
    for row in payloads:
        if set(row) != {"path", "mode", "git_blob_sha1", "bytes", "sha256"}:
            raise ValueError("payload row schema")
        p = ROOT / row["path"]
        data = p.read_bytes()
        observed = {
            "mode": row["mode"],
            "git_blob_sha1": git_blob(data),
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        }
        if observed != {key: row[key] for key in observed}:
            bad.append(row["path"])
        if changed_index[row["path"]] != {
            "path": row["path"], "mode": row["mode"], "git_blob_sha1": row["git_blob_sha1"]
        }:
            raise ValueError("changed/payload identity disagreement")
    if bad:
        raise ValueError("payload identity mismatch: " + repr(bad))
    root, preimage_bytes = payload_root(payloads)
    if root != doc["artifact_payload_root_sha256"] or root != EXPECTED_ROOT:
        raise ValueError("payload root mismatch")
    return {"payloads": len(payloads), "changed_paths": len(changed), "root": root,
            "preimage_bytes": preimage_bytes, "mismatches": len(bad)}


def rejected(name: str, mutator) -> dict:
    doc = copy.deepcopy(BASE)
    mutator(doc)
    try:
        verify(doc)
        observed = "UNSAFE_ACCEPT"
    except (DuplicateKey, KeyError, TypeError, ValueError, OSError) as exc:
        observed = "REJECT"
        return {"case": name, "observed": observed, "error": type(exc).__name__}
    return {"case": name, "observed": observed, "error": None}


raw = MANIFEST.read_text()
BASE = json.loads(raw, object_pairs_hook=pairs, parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))
control = verify(BASE)
probes = []
probes.append(rejected("reverse-payload-order", lambda d: d["artifact_payloads"].reverse()))
probes.append(rejected("duplicate-payload", lambda d: d["artifact_payloads"].append(copy.deepcopy(d["artifact_payloads"][0]))))
probes.append(rejected("omit-payload", lambda d: d["artifact_payloads"].pop()))
probes.append(rejected("wrong-root", lambda d: d.update(artifact_payload_root_sha256="0" * 64)))
probes.append(rejected("boolean-count", lambda d: d.update(artifact_payload_count=True)))
probes.append(rejected("payload-extra-field", lambda d: d["artifact_payloads"][0].update(extra=1)))
probes.append(rejected("changed-path-reverse", lambda d: d["changed_paths"].reverse()))
probes.append(rejected("changed-path-omit", lambda d: d["changed_paths"].pop()))

duplicate_json = raw.replace('"schema_version":', '"schema_version":"duplicate",\n  "schema_version":', 1)
try:
    json.loads(duplicate_json, object_pairs_hook=pairs)
    probes.append({"case": "duplicate-json-key", "observed": "UNSAFE_ACCEPT", "error": None})
except DuplicateKey as exc:
    probes.append({"case": "duplicate-json-key", "observed": "REJECT", "error": type(exc).__name__})

first = BASE["artifact_payloads"][0]
payload = (ROOT / first["path"]).read_bytes() + b"\n"
probes.append({
    "case": "payload-extra-lf",
    "observed": "REJECT" if (
        len(payload) != first["bytes"] or hashlib.sha256(payload).hexdigest() != first["sha256"]
        or git_blob(payload) != first["git_blob_sha1"]
    ) else "UNSAFE_ACCEPT",
    "error": "IdentityMismatch",
})

result = {
    "schema_version": "project-om.cycle142-brahma-contract-v9-metrology-fresh.v1",
    "control": control,
    "probes": probes,
    "summary": {
        "total": len(probes),
        "rejected": sum(p["observed"] == "REJECT" for p in probes),
        "unsafe_accepts": sum(p["observed"] == "UNSAFE_ACCEPT" for p in probes),
    },
}
print(json.dumps(result, sort_keys=True, indent=2))
