"""Repository-authenticated single-use ledger claim receipts for Cycle 270."""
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

RECEIPT_PATH = "research/operations/workbench/receipts/cycle270.json"


def _record(path: Path) -> dict[str, Any]:
    raw = path.read_bytes()
    value = json.loads(raw)
    if raw != (canonical(value) + "\n").encode():
        raise ValueError("receipt/evidence record is not canonical JSON")
    return value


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
    authority = _record(evidence / "operations-authority.json")
    evaluation = _record(evidence / "evaluation.json")
    ledger_head = _record(evidence / "ledger-head.json")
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
    receipt = _record(root / RECEIPT_PATH)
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
    evaluation = _record(evidence / "evaluation.json")
    authority = _record(evidence / "operations-authority.json")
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
