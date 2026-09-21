"""Repository-authenticated single-use ledger claim receipts for Cycle 271."""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from typing import Any
import json
import re
import subprocess

from .improvement_ledger import read_ledger
from .protected_evaluation import (
    EXPECTED_ORIGIN, OPERATIONS_BRANCH, OPERATIONS_RESERVATION_ID,
    _authenticated_remote_head, _canonical_origin, _git,
)
from .self_improvement import canonical, digest

RECEIPT_PATH = "research/operations/workbench/receipts/cycle271.json"


def _reject_constant(value: str) -> None:
    raise ValueError(f"non-finite JSON number: {value}")


def _no_duplicate_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    value: dict[str, Any] = {}
    for key, item in pairs:
        if key in value:
            raise ValueError(f"duplicate JSON key: {key}")
        value[key] = item
    return value


def _parse_json(raw: bytes) -> dict[str, Any]:
    value = json.loads(raw, object_pairs_hook=_no_duplicate_object,
                       parse_constant=_reject_constant)
    if not isinstance(value, dict):
        raise ValueError("JSON record must be an object")
    return value


def _control_record(path: Path) -> dict[str, Any]:
    """Load repository authority bytes: compact, sorted, newline-terminated."""
    raw = path.read_bytes()
    value = _parse_json(raw)
    if raw != (canonical(value) + "\n").encode():
        raise ValueError("repository control record is not canonical JSON")
    return value


def _semantic_record(path: Path, required: dict[str, type]) -> dict[str, Any]:
    """Load generated evidence semantically; pretty JSON is intentionally valid."""
    raw = path.read_bytes()
    if not raw.endswith(b"\n") or raw.endswith(b"\n\n"):
        raise ValueError("semantic evidence must have exactly one trailing newline")
    value = _parse_json(raw)
    if set(value) != set(required):
        raise ValueError(f"semantic evidence field set mismatch: {path.name}")
    for key, kind in required.items():
        if not isinstance(value[key], kind) or (kind is bool and type(value[key]) is not bool):
            raise ValueError(f"semantic evidence field type mismatch: {key}")
    return value


_AUTHORITY_SCHEMA = {
    "operations_revision": str, "origin_url": str, "remote_branch": str,
    "execution_nonce": str, "run_id": str, "readiness_path": str,
    "pointer_path": str, "ledger_path": str, "reservation_id": str,
    "previous_ledger_head": str, "previous_ledger_sequence": int,
    "identity_sha256": str,
}
_LEDGER_HEAD_SCHEMA = {
    "schema_version": str, "run_id": str, "execution_nonce": str,
    "source_revision": str, "authority_id": str,
    "evaluation_report_sha256": str, "previous_ledger_head": str,
    "ledger_head": str, "ledger_entry_sha256": str, "ledger_sequence": int,
}
_EVALUATION_SCHEMA = {
    "schema_version": str, "scope": str, "run_id": str, "execution_nonce": str,
    "source_revision": str, "source_revision_authenticated": bool,
    "evidence_identity_authenticated": bool, "authority_id": str,
    "repository_authority": dict, "policy": dict, "allocation_id": str,
    "allocation_digest": str, "allocation_sha256": str,
    "operations_ledger_authority": dict, "runtime_identity_sha256": str,
    "candidate_identities": dict, "validation_digest": str,
    "validation_content_digest": str, "validation_case_identities": list,
    "validation_consumed": bool, "baseline_version": str,
    "recommended_version": str, "decision": str, "evaluation": dict,
    "public_fixture_development_only": bool,
    "production_promotion_performed": bool, "scientific_capability_certified": bool,
    "report_sha256": str,
}


def _evidence_records(evidence: Path) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    authority = _semantic_record(evidence / "operations-authority.json", _AUTHORITY_SCHEMA)
    evaluation = _semantic_record(evidence / "evaluation.json", _EVALUATION_SCHEMA)
    ledger_head = _semantic_record(evidence / "ledger-head.json", _LEDGER_HEAD_SCHEMA)
    index = _semantic_record(evidence / "checksum-index.json",
                             {"schema_version": str, "entries": list, "index_sha256": str})
    indexed = {row.get("path"): row for row in index["entries"] if isinstance(row, dict)}
    for name in ("operations-authority.json", "evaluation.json", "ledger-head.json"):
        raw = (evidence / name).read_bytes()
        row = indexed.get(name)
        if (set(row or {}) != {"path", "bytes", "sha256"}
                or row["bytes"] != len(raw) or row["sha256"] != sha256(raw).hexdigest()):
            raise ValueError(f"semantic evidence checksum binding mismatch: {name}")
    return authority, evaluation, ledger_head


def _commit(root: Path, revision: str) -> str:
    value = str(_git(root, "rev-parse", "--verify", f"{revision}^{{commit}}", text=True)).strip()
    if not re.fullmatch(r"[0-9a-f]{40}", value):
        raise ValueError("claim revision is not an exact commit")
    return value


def _tree(root: Path, revision: str) -> str:
    return str(_git(root, "rev-parse", f"{revision}^{{tree}}", text=True)).strip()


def _blob(root: Path, revision: str, path: str) -> str:
    return str(_git(root, "rev-parse", f"{revision}:{path}", text=True)).strip()


def _changed(root: Path, old: str, new: str) -> list[str]:
    return sorted(line for line in str(_git(
        root, "diff-tree", "--no-commit-id", "--name-only", "-r", old, new, text=True
    )).splitlines() if line)


def _ledger_at(root: Path, revision: str, path: str, temporary: Path) -> list[dict[str, Any]]:
    raw = bytes(_git(root, "show", f"{revision}:{path}"))
    temporary.write_bytes(raw)
    try:
        lines = [json.loads(line) for line in raw.decode().splitlines() if line]
        if not lines:
            raise ValueError("ledger is empty")
        return read_ledger(temporary, lines[-1]["entry_sha256"])
    finally:
        temporary.unlink(missing_ok=True)


def create_atomic_update_receipt(operations_root: str | Path, evidence_root: str | Path,
                                 source_revision: str, old_revision: str,
                                 claim_commit: str) -> dict[str, Any]:
    root = Path(operations_root).resolve(strict=True)
    evidence = Path(evidence_root).resolve(strict=True)
    origin, remote_head = _authenticated_remote_head(root)
    claim = _commit(root, claim_commit)
    old = _commit(root, old_revision)
    if _commit(root, "HEAD") != claim or remote_head != claim:
        raise ValueError("ledger claim is not the authenticated remote branch head")
    if _commit(root, f"{claim}^") != old:
        raise ValueError("ledger claim is not a direct fast-forward from reserved head")
    authority, evaluation, ledger_head = _evidence_records(evidence)
    ledger_path = authority["ledger_path"]
    if _changed(root, old, claim) != [ledger_path]:
        raise ValueError("ledger claim commit changed paths beyond the reserved ledger")
    old_blob, new_blob = _blob(root, old, ledger_path), _blob(root, claim, ledger_path)
    with __import__("tempfile").TemporaryDirectory() as temporary:
        before = _ledger_at(root, old, ledger_path, Path(temporary) / "before")
        after = _ledger_at(root, claim, ledger_path, Path(temporary) / "after")
    if len(after) != len(before) + 1 or after[:-1] != before:
        raise ValueError("claim is not an append-only single ledger row")
    row = after[-1]
    nonce, run_id = authority["execution_nonce"], authority["run_id"]
    if (evaluation.get("execution_nonce") != nonce or evaluation.get("run_id") != run_id
            or row.get("payload", {}).get("execution_nonce") != nonce
            or row.get("payload", {}).get("run_id") != run_id
            or ledger_head.get("execution_nonce") != nonce
            or ledger_head.get("run_id") != run_id):
        raise ValueError("claim/evaluation identity is not bound to issued nonce")
    if row["previous_sha256"] != before[-1]["entry_sha256"]:
        raise ValueError("claim does not extend the observed reserved ledger parent")
    value = {
        "schema_version": "1.0", "state": "claimed",
        "reservation_id": OPERATIONS_RESERVATION_ID,
        "origin_url": origin, "remote_branch": OPERATIONS_BRANCH,
        "execution_nonce": nonce, "run_id": run_id,
        "source_revision": source_revision,
        "old_operations_revision": old, "claim_commit": claim,
        "old_tree": _tree(root, old), "claim_tree": _tree(root, claim),
        "ledger_path": ledger_path, "old_ledger_blob": old_blob, "new_ledger_blob": new_blob,
        "old_ledger_head": before[-1]["entry_sha256"],
        "new_ledger_head": row["entry_sha256"],
        "old_ledger_sequence": before[-1]["sequence"], "new_ledger_sequence": row["sequence"],
        "evaluation_report_sha256": evaluation["report_sha256"],
        "atomic_update": "non_forced_fast_forward",
    }
    receipt = root / RECEIPT_PATH
    receipt.parent.mkdir(parents=True, exist_ok=True)
    receipt.write_text(canonical(value) + "\n")
    return value


def verify_atomic_update_receipt(operations_root: str | Path, evidence_root: str | Path,
                                 source_revision: str) -> dict[str, Any]:
    root = Path(operations_root).resolve(strict=True)
    evidence = Path(evidence_root).resolve(strict=True)
    origin, remote_head = _authenticated_remote_head(root)
    receipt_commit = _commit(root, "HEAD")
    if receipt_commit != remote_head:
        raise ValueError("receipt is not at authenticated remote branch head")
    receipt = _control_record(root / RECEIPT_PATH)
    required = {
        "schema_version", "state", "reservation_id", "origin_url", "remote_branch",
        "execution_nonce", "run_id", "source_revision", "old_operations_revision",
        "claim_commit", "old_tree", "claim_tree", "ledger_path", "old_ledger_blob",
        "new_ledger_blob", "old_ledger_head", "new_ledger_head",
        "old_ledger_sequence", "new_ledger_sequence", "evaluation_report_sha256",
        "atomic_update",
    }
    if (set(receipt) != required or receipt["schema_version"] != "1.0"
            or receipt["state"] != "claimed"
            or receipt["reservation_id"] != OPERATIONS_RESERVATION_ID
            or receipt["origin_url"] != origin or receipt["remote_branch"] != OPERATIONS_BRANCH
            or receipt["source_revision"] != source_revision
            or receipt["atomic_update"] != "non_forced_fast_forward"):
        raise ValueError("receipt does not bind the authorized repository update")
    claim, old = _commit(root, receipt["claim_commit"]), _commit(root, receipt["old_operations_revision"])
    if _commit(root, f"{receipt_commit}^") != claim or _commit(root, f"{claim}^") != old:
        raise ValueError("receipt/claim ancestry is not the two-step remote update")
    if _changed(root, old, claim) != [receipt["ledger_path"]]:
        raise ValueError("claim commit changed non-ledger paths")
    if _changed(root, claim, receipt_commit) != [RECEIPT_PATH]:
        raise ValueError("receipt commit changed paths beyond its canonical receipt")
    if (_tree(root, old) != receipt["old_tree"] or _tree(root, claim) != receipt["claim_tree"]
            or _blob(root, old, receipt["ledger_path"]) != receipt["old_ledger_blob"]
            or _blob(root, claim, receipt["ledger_path"]) != receipt["new_ledger_blob"]):
        raise ValueError("receipt commit/tree/blob identity mismatch")
    with __import__("tempfile").TemporaryDirectory() as temporary:
        before = _ledger_at(root, old, receipt["ledger_path"], Path(temporary) / "before")
        after = _ledger_at(root, claim, receipt["ledger_path"], Path(temporary) / "after")
    if (len(after) != len(before) + 1 or after[:-1] != before
            or before[-1]["entry_sha256"] != receipt["old_ledger_head"]
            or after[-1]["entry_sha256"] != receipt["new_ledger_head"]
            or before[-1]["sequence"] != receipt["old_ledger_sequence"]
            or after[-1]["sequence"] != receipt["new_ledger_sequence"]):
        raise ValueError("receipt ledger transition mismatch")
    authority, evaluation, ledger_head = _evidence_records(evidence)
    if (evaluation["report_sha256"] != receipt["evaluation_report_sha256"]
            or evaluation["execution_nonce"] != receipt["execution_nonce"]
            or evaluation["run_id"] != receipt["run_id"]
            or authority["execution_nonce"] != receipt["execution_nonce"]
            or authority["run_id"] != receipt["run_id"]
            or after[-1]["payload"]["execution_nonce"] != receipt["execution_nonce"]
            or after[-1]["payload"]["run_id"] != receipt["run_id"]):
        raise ValueError("receipt/evidence/ledger cross-binding mismatch")
    raw = bytes(_git(root, "show", f"{receipt_commit}:{RECEIPT_PATH}"))
    if raw != (root / RECEIPT_PATH).read_bytes():
        raise ValueError("working receipt differs from authenticated remote commit")
    return {
        "schema_version": "1.0", "verified": True,
        "atomic_update_receipt_authenticated": True,
        "origin_url": origin, "remote_branch": OPERATIONS_BRANCH,
        "receipt_commit": receipt_commit,
        "receipt_blob": _blob(root, receipt_commit, RECEIPT_PATH),
        "receipt_sha256": sha256(raw).hexdigest(), "receipt_size_bytes": len(raw),
        "claim_commit": claim, "old_operations_revision": old,
        "execution_nonce": receipt["execution_nonce"], "run_id": receipt["run_id"],
        "identity_sha256": digest({"receipt_commit": receipt_commit,
                                   "receipt_sha256": sha256(raw).hexdigest(),
                                   "claim_commit": claim, "old_operations_revision": old}),
    }
