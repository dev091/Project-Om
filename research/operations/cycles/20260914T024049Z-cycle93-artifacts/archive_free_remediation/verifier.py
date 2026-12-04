#!/usr/bin/env python3
"""Fail-closed verifier for the Cycle93 archive-free repository authority envelope."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import pathlib
import re
from typing import Any

EXPECTED_ENTRY_ROOT = "1ed4a3c26444c57958dafaca02628940666cef5455e88edf3086dcc89d7ac33d"
EXPECTED_IDS_ROOT = "6a442025c1df76d8f704032a12cf3be8785a63dd2ebd28b386ca4bf0d977d3ed"
EXPECTED_COUNT = 56
EXPECTED_ENV_SEMANTIC_ROOT = "c8f0399a2b7ad6123e503f5788710c86c3eeef9d767ebd200927597d5efc05bd"
EXPECTED_AUTHORITY_SEMANTIC_ROOT = "53bb3cfbd662c8364a7a0f96979b13bded425d051a4ad7f786b697a7a5c95add"
ENTRY_KEYS = {"evidence_id", "group", "commit", "path", "mode", "git_blob", "bytes", "sha256"}
TOP_KEYS = {"schema_version", "repository", "scope", "decision", "entry_count", "entries",
            "inventory_root_sha256", "required_evidence_ids_sha256", "ordering_contract",
            "caller_order_authoritative", "excluded_archives", "source_bodies", "prior_failures",
            "retained_gates", "limitations", "authority_record", "metadata_contract"}
AUTH_TOP_KEYS = {"schema_version", "repository", "authority_contract", "authority_provenance",
                 "source_inventory", "closed_archives", "source_bodies", "prior_failures",
                 "retained_gates", "limitations"}
EXCLUDED_ARCHIVE_KEYS = {"relative_name", "declared_bytes", "declared_git_blob", "declared_sha256",
                         "git_object_status", "old_tree_bytes", "old_tree_git_blob", "reason"}
SOURCE_BODY_KEYS = {"source_id", "status", "body_evidence_present"}
FAILURE_KEYS = {"id", "evidence_commit", "status", "finding_ids"}
AUTHORITY_RECORD_KEYS = {"relative_path", "bytes", "sha256", "git_blob"}
SOURCE_INVENTORY_KEYS = {"count", "passed", "failed", "rows"}
PACKAGE_KEYS = {"head", "manifest_blob", "manifest_sha256", "payload_root_sha256", "artifacts"}
PACKAGE_ARTIFACT_KEYS = {"relative_path", "bytes", "sha256", "git_blob"}
SOURCE_AUTH_RECORD_KEYS = {"commit", "path", "git_blob", "bytes", "sha256", "method", "checked_at"}
PROVENANCE_KEYS = {"source_authentication_record", "candidate_package", "safety_package"}
ARCHIVE_CONTAINER_KEYS = {"entry_count", "excluded_count", "excluded"}
SOURCE_CONTAINER_KEYS = {"verified", "entries"}
EXCLUDED = {"source-safety.tar.gz", "source-v13.tar.gz"}
GROUPS = {"v14_candidate_text": 17, "cycle91_safety_reject": 16,
          "cycle91_authentication_failure": 11, "cycle92_missing_objects_failure": 12}
EXPECTED_GATES = {"RPV-009": "OPEN_BLOCKING_OPERATIONAL", "SYSTEM-SAFETY": "REJECT",
                  "external_authority": "NOT_DEPLOYED_NOT_VERIFIED", "freeze": "REJECTED",
                  "mahesh": "DIGITAL_ONLY", "metrology": "BLOCKED", "phase1": "IN_PROGRESS",
                  "positive_path": "TEST_DOUBLE_ONLY", "source_bodies_verified": "0/4",
                  "vishnu": "REJECTED"}
EXPECTED_LIMITATIONS = [
    "References authenticate repository text evidence, not external source bodies.",
    "No archive bytes are copied or reconstructed.",
    "No scientific, physical, operational, deployment, or institutional capability is certified.",
    "Candidate is pending a fresh independent exact-head Safety review; Metrology remains blocked.",
]
EXPECTED_PACKAGE = {
    "candidate_package": {"head": "5bf652d22b69d5d5423412fcb6c77b57b3d8f804",
                          "manifest_blob": "2becec6584c4863f722602b5e7121c3454e12130",
                          "manifest_sha256": "18b5d0310f10cd7ebc20f6e02f203f4b5f48cd043778e54b7296ae23ed690412",
                          "payload_root_sha256": "3d207cf481867d00ecb5b301d1027d18ea5e9b5f4385c59b99af82d7aef8d06d",
                          "artifact_count": 9},
    "safety_package": {"head": "7e3c72104e527eea25397502e15cf1b02372582e",
                       "manifest_blob": "2a31a3843a5b8a721e8e632ecd30daf154ab6619",
                       "manifest_sha256": "4d6e47c1e01033b882c799e254112a5b43f8d099021b4e813c059ca7c4054d75",
                       "payload_root_sha256": "bf3af5a100cee41dc92b84a82eaf7be1d58df49141d58a0111abba89dc65105f",
                       "artifact_count": 11},
}


class VerificationError(Exception):
    def __init__(self, code: str, detail: str = ""):
        super().__init__(detail)
        self.code = code
        self.detail = detail


def canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def digest(value: Any) -> str:
    return hashlib.sha256(canonical(value)).hexdigest()


def no_dupes(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key, value in pairs:
        if key in out:
            raise VerificationError("E_DUPLICATE_KEY", key)
        out[key] = value
    return out


def load_strict(path: str | pathlib.Path) -> Any:
    try:
        raw = pathlib.Path(path).read_bytes()
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise VerificationError("E_UTF8", str(exc)) from exc
    except OSError as exc:
        raise VerificationError("E_IO", str(exc)) from exc
    try:
        return json.loads(text, object_pairs_hook=no_dupes,
                          parse_constant=lambda x: (_ for _ in ()).throw(VerificationError("E_NONFINITE", x)))
    except VerificationError:
        raise
    except Exception as exc:
        raise VerificationError("E_JSON", str(exc)) from exc


def require_dict(value: Any, keys: set[str], code: str, detail: str) -> dict[str, Any]:
    if type(value) is not dict or set(value) != keys:
        raise VerificationError(code, detail)
    return value


def require_list(value: Any, code: str, detail: str) -> list[Any]:
    if type(value) is not list:
        raise VerificationError(code, detail)
    return value


def valid_path(path: Any) -> bool:
    if type(path) is not str or not path or "\\" in path or ":" in path or path.startswith("/"):
        return False
    parts = path.split("/")
    return all(part not in ("", ".", "..") for part in parts) and not re.match(r"^[A-Za-z]:", path)


def normalized_envelope(env: dict[str, Any]) -> dict[str, Any]:
    out = copy.deepcopy(env)
    entries = out.get("entries")
    if type(entries) is not list or any(type(row) is not dict or type(row.get("evidence_id")) is not str for row in entries):
        raise VerificationError("E_ENTRY_SCHEMA", "normalize")
    out["entries"] = sorted(entries, key=lambda row: row["evidence_id"].encode("utf-8"))
    return out


def normalized_authority(records: dict[str, Any]) -> dict[str, Any]:
    out = copy.deepcopy(records)
    inv = out.get("source_inventory")
    if type(inv) is not dict or type(inv.get("rows")) is not list:
        raise VerificationError("E_AUTHORITY_SCHEMA", "inventory")
    if any(type(row) is not dict or type(row.get("evidence_id")) is not str for row in inv["rows"]):
        raise VerificationError("E_AUTHORITY_ROW_SCHEMA", "normalize")
    inv["rows"] = sorted(inv["rows"], key=lambda row: row["evidence_id"].encode("utf-8"))
    provenance = out.get("authority_provenance")
    if type(provenance) is not dict:
        raise VerificationError("E_AUTHORITY_SCHEMA", "provenance")
    for name in ("candidate_package", "safety_package"):
        pkg = provenance.get(name)
        if type(pkg) is not dict or type(pkg.get("artifacts")) is not list:
            raise VerificationError("E_PACKAGE_SCHEMA", name)
        if any(type(row) is not dict or type(row.get("relative_path")) is not str for row in pkg["artifacts"]):
            raise VerificationError("E_PACKAGE_ARTIFACT_SCHEMA", name)
        pkg["artifacts"] = sorted(pkg["artifacts"], key=lambda row: row["relative_path"].encode("utf-8"))
    return out


def validate_entry(row: Any, code: str = "E_ENTRY_SCHEMA") -> dict[str, Any]:
    row = require_dict(row, ENTRY_KEYS, code, "entry")
    if not all(type(row[key]) is str for key in ("evidence_id", "group", "commit", "path", "mode", "git_blob", "sha256")):
        raise VerificationError("E_TYPE", str(row.get("evidence_id", "")))
    if type(row["bytes"]) is not int or isinstance(row["bytes"], bool) or row["bytes"] <= 0:
        raise VerificationError("E_TYPE", str(row.get("evidence_id", "")) + ":bytes")
    if row["mode"] != "100644" or not re.fullmatch(r"[0-9a-f]{40}", row["commit"]) or not re.fullmatch(r"[0-9a-f]{40}", row["git_blob"]) or not re.fullmatch(r"[0-9a-f]{64}", row["sha256"]):
        raise VerificationError("E_IDENTITY", row["evidence_id"])
    if not valid_path(row["path"]):
        raise VerificationError("E_PATH", row["evidence_id"])
    if row["path"].split("/")[-1] in EXCLUDED or row["path"].endswith(".tar.gz"):
        raise VerificationError("E_ARCHIVE", row["evidence_id"])
    return row


def validate_closed_metadata(env: dict[str, Any]) -> None:
    if env["schema_version"] != "project-om.archive-free-reference-envelope.v2" or env["repository"] != "dev091/Project-Om":
        raise VerificationError("E_SCHEMA", "identity")
    if env["scope"] != "IMMUTABLE_UTF8_REFERENCE_ENVELOPE_ONLY_NO_EXTERNAL_SOURCE_AUTHENTICATION":
        raise VerificationError("E_SCOPE", "scope")
    if env["decision"] != "PASS_BOUNDED_ARCHIVE_FREE_REMEDIATION_PENDING_INDEPENDENT_EXACT_HEAD_SAFETY":
        raise VerificationError("E_LIFECYCLE", "decision")
    if env["metadata_contract"] != "ALL_FIELDS_STRICT_CLOSED_TYPED_AND_BOUND_BY_SEMANTIC_ROOT":
        raise VerificationError("E_METADATA_CONTRACT", "metadata_contract")
    if env["ordering_contract"] != "INTERNAL_SORT_BY_EVIDENCE_ID_UTF8" or env["caller_order_authoritative"] is not False:
        raise VerificationError("E_ORDER", "metadata")
    if env["retained_gates"] != EXPECTED_GATES:
        raise VerificationError("E_GATES", "retained_gates")
    if env["limitations"] != EXPECTED_LIMITATIONS:
        raise VerificationError("E_LIMITATIONS", "limitations")
    ar = require_dict(env["authority_record"], AUTHORITY_RECORD_KEYS, "E_AUTHORITY_BINDING", "authority_record")
    if ar != {"relative_path": "repository-records.json", "bytes": 38451,
              "sha256": "f84ab6607f791d902a838902889adcba7494c78a9cde2d562ae94543c77b0056",
              "git_blob": "894821ee15cd7e5d9d0762a994ee35afb919b86a"}:
        raise VerificationError("E_AUTHORITY_BINDING", "identity")
    source_rows = require_list(env["source_bodies"], "E_SOURCE_BODY", "container")
    if len(source_rows) != 4:
        raise VerificationError("E_SOURCE_BODY", "count")
    expected_ids = {"SB-001", "SB-002", "SB-003", "SB-004"}
    seen: set[str] = set()
    for row in source_rows:
        row = require_dict(row, SOURCE_BODY_KEYS, "E_SOURCE_BODY", "row")
        if type(row["source_id"]) is not str or row["source_id"] in seen:
            raise VerificationError("E_SOURCE_BODY", "duplicate-or-type")
        seen.add(row["source_id"])
        if row["status"] != "UNAVAILABLE_UNVERIFIED" or row["body_evidence_present"] is not False:
            raise VerificationError("E_SOURCE_BODY", row["source_id"])
    if seen != expected_ids:
        raise VerificationError("E_SOURCE_BODY", "ids")
    archives = require_list(env["excluded_archives"], "E_ARCHIVE_EXCLUSION", "container")
    if len(archives) != 2:
        raise VerificationError("E_ARCHIVE_EXCLUSION", "count")
    names: set[str] = set()
    for row in archives:
        row = require_dict(row, EXCLUDED_ARCHIVE_KEYS, "E_ARCHIVE_EXCLUSION", "row")
        if type(row["relative_name"]) is not str or row["relative_name"] in names:
            raise VerificationError("E_ARCHIVE_EXCLUSION", "duplicate-or-type")
        names.add(row["relative_name"])
        if row["git_object_status"] != "NOT_FOUND_404" or type(row["declared_bytes"]) is not int or isinstance(row["declared_bytes"], bool) or row["declared_bytes"] <= 0:
            raise VerificationError("E_ARCHIVE_EXCLUSION", row["relative_name"])
        if type(row["old_tree_bytes"]) is not int or isinstance(row["old_tree_bytes"], bool) or row["old_tree_bytes"] <= 0:
            raise VerificationError("E_ARCHIVE_EXCLUSION", row["relative_name"] + ":old-bytes")
        if not re.fullmatch(r"[0-9a-f]{40}", str(row["declared_git_blob"])) or not re.fullmatch(r"[0-9a-f]{40}", str(row["old_tree_git_blob"])) or not re.fullmatch(r"[0-9a-f]{64}", str(row["declared_sha256"])):
            raise VerificationError("E_ARCHIVE_EXCLUSION", row["relative_name"] + ":identity")
    if names != EXCLUDED:
        raise VerificationError("E_ARCHIVE_EXCLUSION", "names")
    failures = require_list(env["prior_failures"], "E_FAILURE_HISTORY", "container")
    if len(failures) != 5:
        raise VerificationError("E_FAILURE_HISTORY", "count")
    seen_failures: set[str] = set()
    for row in failures:
        row = require_dict(row, FAILURE_KEYS, "E_FAILURE_HISTORY", "row")
        if type(row["id"]) is not str or row["id"] in seen_failures or type(row["status"]) is not str or "PASS" in row["status"]:
            raise VerificationError("E_FAILURE_HISTORY", "id-or-status")
        if not re.fullmatch(r"[0-9a-f]{40}", str(row["evidence_commit"])) or type(row["finding_ids"]) is not list or any(type(x) is not str for x in row["finding_ids"]):
            raise VerificationError("E_FAILURE_HISTORY", row["id"])
        seen_failures.add(row["id"])
    if "cycle92_archive_free_safety" not in seen_failures:
        raise VerificationError("E_FAILURE_HISTORY", "missing-cycle92")


def validate_authority(records: Any) -> list[dict[str, Any]]:
    records = require_dict(records, AUTH_TOP_KEYS, "E_AUTHORITY_SCHEMA", "top")
    if records["schema_version"] != "project-om.repository-authority-record.v2" or records["repository"] != "dev091/Project-Om":
        raise VerificationError("E_AUTHORITY_SCHEMA", "identity")
    if records["authority_contract"] != "IMMUTABLE_EXACT_GIT_OBJECT_RECORDS_ONLY_NO_CALLER_OBSERVATIONS":
        raise VerificationError("E_AUTHORITY_ORIGIN", "contract")
    if digest(normalized_authority(records)) != EXPECTED_AUTHORITY_SEMANTIC_ROOT:
        raise VerificationError("E_AUTHORITY_ROOT", "repository-records")
    if records["retained_gates"] != EXPECTED_GATES or records["limitations"] != EXPECTED_LIMITATIONS[:-1]:
        raise VerificationError("E_AUTHORITY_METADATA", "gates-or-limitations")
    source_container = require_dict(records["source_bodies"], SOURCE_CONTAINER_KEYS, "E_AUTHORITY_SOURCE", "container")
    if source_container["verified"] != "0/4" or source_container["entries"] != records_source_entries(records):
        raise VerificationError("E_AUTHORITY_SOURCE", "closed")
    archive_container = require_dict(records["closed_archives"], ARCHIVE_CONTAINER_KEYS, "E_AUTHORITY_ARCHIVE", "container")
    if archive_container["entry_count"] != 0 or archive_container["excluded_count"] != 2:
        raise VerificationError("E_AUTHORITY_ARCHIVE", "counts")
    for row in require_list(archive_container["excluded"], "E_AUTHORITY_ARCHIVE", "rows"):
        require_dict(row, EXCLUDED_ARCHIVE_KEYS, "E_AUTHORITY_ARCHIVE", "row")
    provenance = require_dict(records["authority_provenance"], PROVENANCE_KEYS, "E_AUTHORITY_SCHEMA", "provenance")
    source_auth = require_dict(provenance["source_authentication_record"], SOURCE_AUTH_RECORD_KEYS, "E_AUTHORITY_ORIGIN", "source-record")
    expected_source_auth = {"commit": "5bf652d22b69d5d5423412fcb6c77b57b3d8f804",
                            "path": "research/operations/cycles/20260914T020002Z-cycle92-artifacts/archive_free_reference_envelope/source-authentication.json",
                            "git_blob": "f76be1e8212efbbe0515821a757eca9a8a6cbee9", "bytes": 30011,
                            "sha256": "fec69786d8c069a7b9f018b7b1baf2f170536411b147924ee5c6e100132b141e",
                            "method": "GitHub exact blob fetch plus frozen commit directory identity",
                            "checked_at": "2026-09-14T02:13:00Z"}
    if source_auth != expected_source_auth:
        raise VerificationError("E_AUTHORITY_ORIGIN", "source-record-identity")
    for name, expected in EXPECTED_PACKAGE.items():
        pkg = require_dict(provenance[name], PACKAGE_KEYS, "E_PACKAGE_SCHEMA", name)
        artifacts = require_list(pkg["artifacts"], "E_PACKAGE_SCHEMA", name + ":artifacts")
        if len(artifacts) != expected["artifact_count"]:
            raise VerificationError("E_PACKAGE_COUNT", name)
        seen: set[str] = set()
        for row in artifacts:
            row = require_dict(row, PACKAGE_ARTIFACT_KEYS, "E_PACKAGE_ARTIFACT_SCHEMA", name)
            if type(row["relative_path"]) is not str or row["relative_path"] in seen or not valid_path(row["relative_path"]):
                raise VerificationError("E_PACKAGE_ARTIFACT_SCHEMA", name + ":path")
            seen.add(row["relative_path"])
            if type(row["bytes"]) is not int or isinstance(row["bytes"], bool) or row["bytes"] <= 0 or not re.fullmatch(r"[0-9a-f]{40}", str(row["git_blob"])) or not re.fullmatch(r"[0-9a-f]{64}", str(row["sha256"])):
                raise VerificationError("E_PACKAGE_ARTIFACT_SCHEMA", name + ":identity")
        for key in ("head", "manifest_blob", "manifest_sha256", "payload_root_sha256"):
            if pkg[key] != expected[key]:
                raise VerificationError("E_PACKAGE_IDENTITY", name + ":" + key)
        if digest(sorted(artifacts, key=lambda row: row["relative_path"].encode("utf-8"))) != pkg["payload_root_sha256"]:
            raise VerificationError("E_PACKAGE_ROOT", name)
    inventory = require_dict(records["source_inventory"], SOURCE_INVENTORY_KEYS, "E_AUTHORITY_SCHEMA", "inventory")
    rows = require_list(inventory["rows"], "E_AUTHORITY_ROW_SCHEMA", "rows")
    if inventory["count"] != EXPECTED_COUNT or inventory["passed"] != EXPECTED_COUNT or inventory["failed"] != 0 or len(rows) != EXPECTED_COUNT:
        raise VerificationError("E_AUTHORITY_COUNT", "inventory")
    seen_ids: set[str] = set()
    seen_paths: set[tuple[str, str]] = set()
    for raw in rows:
        row = validate_entry(raw, "E_AUTHORITY_ROW_SCHEMA")
        key = (row["commit"], row["path"])
        if row["evidence_id"] in seen_ids or row["evidence_id"].casefold() in {x.casefold() for x in seen_ids} or key in seen_paths:
            raise VerificationError("E_AUTHORITY_DUPLICATE", row["evidence_id"])
        seen_ids.add(row["evidence_id"])
        seen_paths.add(key)
    return rows


def records_source_entries(records: dict[str, Any]) -> list[dict[str, Any]]:
    value = records.get("source_bodies", {}).get("entries") if type(records.get("source_bodies")) is dict else None
    rows = require_list(value, "E_AUTHORITY_SOURCE", "entries")
    for row in rows:
        require_dict(row, SOURCE_BODY_KEYS, "E_AUTHORITY_SOURCE", "row")
    return rows


def verify(env: Any, repository_records: Any) -> dict[str, Any]:
    env = require_dict(env, TOP_KEYS, "E_SCHEMA", "top")
    validate_closed_metadata(env)
    entries = require_list(env["entries"], "E_ENTRY_SCHEMA", "entries")
    if type(env["entry_count"]) is not int or isinstance(env["entry_count"], bool) or env["entry_count"] != EXPECTED_COUNT or len(entries) != EXPECTED_COUNT:
        raise VerificationError("E_COUNT", "entries")
    seen: set[str] = set()
    folded: set[str] = set()
    paths: set[tuple[str, str]] = set()
    groups: dict[str, int] = {}
    for raw in entries:
        row = validate_entry(raw)
        key = row["evidence_id"]
        path_key = (row["commit"], row["path"])
        if key in seen or key.casefold() in folded or path_key in paths:
            raise VerificationError("E_DUPLICATE", key)
        seen.add(key)
        folded.add(key.casefold())
        paths.add(path_key)
        groups[row["group"]] = groups.get(row["group"], 0) + 1
    ordered = sorted(entries, key=lambda row: row["evidence_id"].encode("utf-8"))
    if digest(ordered) != EXPECTED_ENTRY_ROOT or env["inventory_root_sha256"] != EXPECTED_ENTRY_ROOT:
        raise VerificationError("E_ROOT", "inventory")
    if digest([row["evidence_id"] for row in ordered]) != EXPECTED_IDS_ROOT or env["required_evidence_ids_sha256"] != EXPECTED_IDS_ROOT:
        raise VerificationError("E_REQUIRED_SET", "ids")
    if groups != GROUPS:
        raise VerificationError("E_GROUPS", str(groups))
    if digest(normalized_envelope(env)) != EXPECTED_ENV_SEMANTIC_ROOT:
        raise VerificationError("E_ENVELOPE_SEMANTIC_ROOT", "metadata-or-entries")
    observed = validate_authority(repository_records)
    expected_by_id = {row["evidence_id"]: row for row in entries}
    observed_by_id = {row["evidence_id"]: row for row in observed}
    if set(expected_by_id) != set(observed_by_id):
        raise VerificationError("E_CLOSED_INVENTORY", "evidence-ids")
    for evidence_id, expected in expected_by_id.items():
        if observed_by_id[evidence_id] != expected:
            raise VerificationError("E_OBSERVED_IDENTITY", evidence_id)
    return {"code": "PASS_VALID", "entries": EXPECTED_COUNT,
            "inventory_root_sha256": EXPECTED_ENTRY_ROOT,
            "envelope_semantic_root_sha256": EXPECTED_ENV_SEMANTIC_ROOT,
            "authority_semantic_root_sha256": EXPECTED_AUTHORITY_SEMANTIC_ROOT,
            "source_bodies_verified": "0/4", "archives_in_entries": 0}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("envelope")
    parser.add_argument("repository_records")
    args = parser.parse_args()
    try:
        out = verify(load_strict(args.envelope), load_strict(args.repository_records))
        print(json.dumps(out, sort_keys=True, separators=(",", ":")))
        return 0
    except VerificationError as exc:
        print(json.dumps({"code": exc.code, "detail": exc.detail}, sort_keys=True, separators=(",", ":")))
        return 1
    except Exception as exc:
        print(json.dumps({"code": "E_INTERNAL_FAIL_CLOSED", "detail": type(exc).__name__}, sort_keys=True, separators=(",", ":")))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
