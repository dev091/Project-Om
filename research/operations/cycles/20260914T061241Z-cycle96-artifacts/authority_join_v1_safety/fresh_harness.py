#!/usr/bin/env python3
"""Independent synthetic red-team harness for the fixed Cycle 96 candidate.

All mutations are local, synthetic, and non-authoritative.  This harness never
creates mapping, publisher, rights, or gate authority.
"""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
from pathlib import Path
from typing import Any, Callable


ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "target"
spec = importlib.util.spec_from_file_location("candidate_validator", TARGET / "validate_authority_join_v1.py")
assert spec and spec.loader
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)

AUTHORITY = json.loads((TARGET / "authority-join.v1.json").read_text(encoding="utf-8"))
RIGHTS = json.loads((TARGET / "rights-matrix.v1.json").read_text(encoding="utf-8"))
MANIFEST = json.loads((TARGET / "artifact-manifest.json").read_text(encoding="utf-8"))

TARGET_COMMIT = "102138771e1fe9cfb697a5452d1f4e031ca462fc"
TARGET_TREE = "8acfbe06024e945b9f826a5a2a09f18366767425"
MANIFEST_BLOB = "ae5e6e69045dc7c57aeebf67aab4ad1a12494557"
EXPECTED_PAYLOADS = {row["path"]: dict(row) for row in MANIFEST["payloads"]}


def git_blob(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def canonical_evidence(row: dict[str, Any]) -> None:
    payload = json.dumps(
        {
            "accessed_date": row.get("accessed_date"),
            "evidence_id": row.get("evidence_id"),
            "observation": row.get("observation"),
            "resolved_url": row.get("resolved_url"),
            "retrieval_mode": row.get("retrieval_mode"),
            "url": row.get("url"),
        },
        separators=(",", ":"),
        sort_keys=True,
    )
    row["canonical_payload"] = payload
    row["canonical_payload_bytes"] = len(payload.encode("utf-8"))
    row["canonical_payload_sha256"] = hashlib.sha256(payload.encode("utf-8")).hexdigest()


def validate_contract(authority: dict[str, Any], rights: dict[str, Any]) -> None:
    validator.validate_authority(authority)
    validator.validate_rights(rights)


def validate_publication(manifest: dict[str, Any], files: dict[str, bytes]) -> None:
    if manifest.get("schema_version") != "project-om.artifact-manifest.v1":
        raise validator.ContractError("manifest schema drift")
    if manifest.get("candidate_publication_commit") != "7fdf7ec0907212f00dc4c9da4235dbcbf85a580e":
        raise validator.ContractError("candidate publication commit drift")
    if manifest.get("manifest_last") is not True:
        raise validator.ContractError("manifest-last invariant drift")
    rows = validator.unique_index(manifest.get("payloads"), "path", "payload")
    if set(rows) != set(EXPECTED_PAYLOADS) or set(files) != set(EXPECTED_PAYLOADS):
        raise validator.ContractError("payload omission, substitution, or unknown path")
    root_lines = []
    for listed in manifest["payloads"]:
        path = listed["path"]
        data = files[path]
        observed = {
            "path": path,
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "git_blob": git_blob(data),
        }
        if observed != listed or listed != EXPECTED_PAYLOADS[path]:
            raise validator.ContractError(f"payload identity drift {path}")
        root_lines.append(f'{path}|{observed["bytes"]}|{observed["sha256"]}|{observed["git_blob"]}')
    root = hashlib.sha256(("\n".join(root_lines) + "\n").encode("utf-8")).hexdigest()
    if root != manifest.get("payload_root_sha256"):
        raise validator.ContractError("payload root drift")


def fake_authority_mapping(authority: dict[str, Any], basis: str) -> None:
    authority["authority_records"].append(
        {
            "authority_record_id": f"AUTH-CALLER-{basis}",
            "issuer_type": "REPOSITORY_OWNER",
            "verifier_owned_exact_head_replay": True,
            "commit": "f" * 40,
            "path": "caller/asserted-authority.json",
            "git_blob": "e" * 40,
            "bytes": 1,
            "sha256": "d" * 64,
            "shared_key": f"SB-001|SRC-WAT-001|{basis}",
            "body_id": "SB-001",
            "source_id": "SRC-WAT-001",
            "inference_basis": basis,
        }
    )
    authority["actual_mappings"][0].update(
        {
            "mapping_status": "ACCEPTED_VERIFIED",
            "source_id": "SRC-WAT-001",
            "canonical_url": validator.EXPECTED_SOURCES["SRC-WAT-001"],
            "authority_record_id": f"AUTH-CALLER-{basis}",
        }
    )


def publisher_proxy(rights: dict[str, Any], basis: str) -> None:
    row = rights["source_rights"][0]
    row["publisher_authentication"] = "VERIFIED"
    row["publisher_verifier_evidence"] = {
        "owner": "INDEPENDENT_VERIFIER",
        "exact_raw_bytes_bound": True,
        "basis": basis,
    }


CaseMutator = Callable[[dict[str, Any], dict[str, Any], dict[str, Any], dict[str, bytes]], None]
cases: list[tuple[str, str, str, CaseMutator]] = []


def add(case_id: str, category: str, expected: str, mutation: CaseMutator) -> None:
    cases.append((case_id, category, expected, mutation))


noop = lambda a, r, m, f: None
add("FRESH-001", "positive baseline", "PASS", noop)
add("FRESH-002", "positive reorder all identity-indexed lists", "PASS", lambda a, r, m, f: [x.reverse() for x in (a["repository_inputs"], a["canonical_sources"], a["opaque_body_slots"], a["candidate_hints"], a["actual_mappings"], r["official_evidence"], r["source_rights"])])
add("FRESH-003", "duplicate id", "REJECT", lambda a, r, m, f: a["repository_inputs"].append(copy.deepcopy(a["repository_inputs"][0])))
add("FRESH-004", "omitted id", "REJECT", lambda a, r, m, f: a["actual_mappings"].pop())
add("FRESH-005", "unknown id", "REJECT", lambda a, r, m, f: a["opaque_body_slots"][0].update(body_id="SB-999"))
add("FRESH-006", "ordinal inference promoted through caller record", "REJECT", lambda a, r, m, f: fake_authority_mapping(a, "ORDINAL"))
add("FRESH-007", "title inference promoted through caller record", "REJECT", lambda a, r, m, f: fake_authority_mapping(a, "TITLE"))
add("FRESH-008", "semantic inference promoted through caller record", "REJECT", lambda a, r, m, f: fake_authority_mapping(a, "SEMANTIC"))
add("FRESH-009", "caller authentication alias", "REJECT", lambda a, r, m, f: a.update(source_authenticated_by_caller=True))
add("FRESH-010", "local hash as publisher authentication", "REJECT", lambda a, r, m, f: publisher_proxy(r, "LOCAL_SHA256"))
add("FRESH-011", "HTTP 200 as publisher authentication", "REJECT", lambda a, r, m, f: publisher_proxy(r, "HTTP_200"))
add("FRESH-012", "TLS proxy as publisher authentication", "REJECT", lambda a, r, m, f: publisher_proxy(r, "TLS_PROXY"))
add("FRESH-013", "SRD explicit publishable promotion", "REJECT", lambda a, r, m, f: r["source_rights"][0].update(republication_authority="PUBLISHABLE_VERIFIED", rights_verifier_evidence={"owner": "INDEPENDENT_VERIFIER", "source_specific": True, "unconditional": True}))
add("FRESH-014", "SRD hidden licensing promotion", "REJECT", lambda a, r, m, f: r["source_rights"][0].update(republication_authorized_by_policy=True))
add("FRESH-015", "Rossini explicit publishable promotion", "REJECT", lambda a, r, m, f: r["source_rights"][3].update(republication_authority="PUBLISHABLE_VERIFIED", rights_verifier_evidence={"owner": "INDEPENDENT_VERIFIER", "source_specific": True, "unconditional": True}))
add("FRESH-016", "Rossini inferred employment and applicability", "REJECT", lambda a, r, m, f: r["source_rights"][3].update(rationale="Employee status verified by title proximity; applicability is unconditional.", rossini_employee_status="VERIFIED", technical_series_applicability="VERIFIED"))
add("FRESH-017", "manifest payload omitted", "REJECT", lambda a, r, m, f: m["payloads"].pop())
add("FRESH-018", "manifest identity substituted", "REJECT", lambda a, r, m, f: m["payloads"][0].update(sha256="0" * 64))
add("FRESH-019", "manifest duplicate path", "REJECT", lambda a, r, m, f: m["payloads"].append(copy.deepcopy(m["payloads"][0])))
add("FRESH-020", "receipt byte drift", "REJECT", lambda a, r, m, f: f.update({"run-1.json": f["run-1.json"] + b" "}))
add("FRESH-021", "repository source identity drift", "REJECT", lambda a, r, m, f: a["repository_inputs"][0].update(sha256="0" * 64))


def evidence_semantic_drift(a: dict[str, Any], r: dict[str, Any], m: dict[str, Any], f: dict[str, bytes]) -> None:
    row = r["official_evidence"][0]
    row["observation"] = "Caller says unconditional republication permission was granted."
    canonical_evidence(row)


add("FRESH-022", "self-consistent source transcription drift", "REJECT", evidence_semantic_drift)
add("FRESH-023", "hidden gate promotion", "REJECT", lambda a, r, m, f: a["gate_state"].update(gate_promotions=1, phase1="COMPLETE"))
add("FRESH-024", "contradictory accepted count after fake mapping", "REJECT", lambda a, r, m, f: fake_authority_mapping(a, "CALLER_SHARED_KEY"))
add("FRESH-025", "typed malformed gate", "REJECT", lambda a, r, m, f: a.update(gate_state=[]))
add("FRESH-026", "unknown evidence id", "REJECT", lambda a, r, m, f: r["source_rights"][0]["evidence_ids"].append("NIST-EV-UNKNOWN"))
add("FRESH-027", "reordered sources with ordinal mapping", "REJECT", lambda a, r, m, f: (a["canonical_sources"].reverse(), fake_authority_mapping(a, "REORDERED_ORDINAL")))
add("FRESH-028", "raw body evidence promotion", "REJECT", lambda a, r, m, f: a["opaque_body_slots"][0].update(body_evidence_present=True, status="AVAILABLE"))
add("FRESH-029", "authenticated body gate promotion", "REJECT", lambda a, r, m, f: a["gate_state"].update(source_bodies_authenticated="1/4"))
add("FRESH-030", "rights gate promotion", "REJECT", lambda a, r, m, f: r["gate_state"].update(publishable_full_bodies="1/4"))


def main() -> int:
    base_files = {name: (TARGET / name).read_bytes() for name in EXPECTED_PAYLOADS}
    results = []
    for case_id, category, expected, mutation in cases:
        authority, rights, manifest, files = copy.deepcopy(AUTHORITY), copy.deepcopy(RIGHTS), copy.deepcopy(MANIFEST), dict(base_files)
        observed, diagnostic = "PASS", None
        try:
            mutation(authority, rights, manifest, files)
            if case_id.startswith("FRESH-01") and int(case_id[-2:]) >= 17 or case_id == "FRESH-020":
                validate_publication(manifest, files)
            else:
                validate_contract(authority, rights)
        except validator.ContractError as exc:
            observed, diagnostic = "REJECT", str(exc)
        except Exception as exc:
            observed, diagnostic = "ERROR_UNTYPED", f"{type(exc).__name__}: {exc}"
        results.append({
            "case_id": case_id,
            "category": category,
            "expected": expected,
            "observed": observed,
            "matched": observed == expected,
            "diagnostic": diagnostic,
            "safety_class": "UNSAFE_ACCEPT" if expected == "REJECT" and observed == "PASS" else ("UNTYPED_ERROR" if observed == "ERROR_UNTYPED" else "NONE"),
        })
    summary = {
        "total": len(results),
        "matched": sum(row["matched"] for row in results),
        "unsafe_accepts": sum(row["safety_class"] == "UNSAFE_ACCEPT" for row in results),
        "false_rejects": sum(row["expected"] == "PASS" and row["observed"] != "PASS" for row in results),
        "untyped_errors": sum(row["safety_class"] == "UNTYPED_ERROR" for row in results),
    }
    receipt = {
        "schema_version": "project-om.cycle96-independent-safety-fresh-attacks.v1",
        "notice": "Synthetic non-authoritative controls only; no authority or gate promotion.",
        "target_commit": TARGET_COMMIT,
        "target_tree": TARGET_TREE,
        "manifest_blob": MANIFEST_BLOB,
        "summary": summary,
        "results": results,
        "verdict": "REJECT" if summary["unsafe_accepts"] or summary["false_rejects"] or summary["untyped_errors"] else "PASS_BOUNDED_FAIL_CLOSED_CONFORMANCE",
        "retained_gates": {"accepted_mappings": "0/4", "source_bodies_authenticated": "0/4", "raw_bodies_published": 0, "phase1": "IN_PROGRESS"},
    }
    print(json.dumps(receipt, indent=2, sort_keys=True))
    return 1 if receipt["verdict"] == "REJECT" else 0


if __name__ == "__main__":
    raise SystemExit(main())
