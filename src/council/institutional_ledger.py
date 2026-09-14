"""Git-rooted learning-ledger continuity for bounded evaluation runs.

The repository record is an immutable checkpoint, not a signature.  A run consumes
one exact Git-backed ledger/checkpoint pair and emits the complete next pair.  The
next run is permitted only after that pair has been independently published and
loaded from an exact commit.  This prevents a fresh output directory or a caller-
supplied zero head from silently starting a second history.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from typing import Any
import json
import os
import re
import subprocess

from .improvement_ledger import EMPTY_LEDGER_HEAD, read_ledger, record_cycle
from .self_improvement import canonical, digest


_HEX40 = re.compile(r"[0-9a-f]{40}")
_HEX64 = re.compile(r"[0-9a-f]{64}")


def _git(root: Path, *args: str) -> bytes:
    return subprocess.run(
        ["git", "-C", str(root), *args], check=True, stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    ).stdout


def _path(value: Any, field: str) -> str:
    if (not isinstance(value, str) or not value or Path(value).is_absolute()
            or ".." in Path(value).parts):
        raise ValueError(f"{field} must be a repository-relative path")
    return value


@dataclass(frozen=True)
class LedgerAuthority:
    root: Path
    repository_revision: str
    manifest_path: str
    manifest_git_blob_sha: str
    manifest_sha256: str
    ledger_path: str
    ledger_git_blob_sha: str
    ledger_sha256: str
    ledger_size_bytes: int
    ledger_head: str
    ledger_sequence: int
    validation_policy_sha256: str
    authority_id: str


def load_ledger_authority(root: str | Path, *, revision: str,
                          manifest_path: str = "research/operations/workbench-ledger-authority.json") -> LedgerAuthority:
    """Load a nonzero ledger checkpoint from exact Git objects and worktree bytes."""
    root = Path(root).resolve(strict=True)
    manifest_path = _path(manifest_path, "manifest_path")
    resolved = _git(root, "rev-parse", "--verify", f"{revision}^{{commit}}").decode().strip()
    if not _HEX40.fullmatch(resolved):
        raise ValueError("ledger authority revision must resolve to an exact commit")
    manifest_bytes = _git(root, "show", f"{resolved}:{manifest_path}")
    manifest_blob = _git(root, "rev-parse", f"{resolved}:{manifest_path}").decode().strip()
    try:
        value = json.loads(manifest_bytes)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("invalid ledger authority manifest") from exc
    required = {
        "schema_version", "authority_id", "repository", "ledger_path",
        "ledger_git_blob_sha", "ledger_sha256", "ledger_size_bytes", "ledger_head",
        "ledger_sequence", "validation_policy_sha256",
    }
    if set(value) != required or value["schema_version"] != "1.0" \
            or value["repository"] != "dev091/Project-Om":
        raise ValueError("unsupported or incomplete ledger authority manifest")
    ledger_path = _path(value["ledger_path"], "ledger_path")
    ledger_bytes = _git(root, "show", f"{resolved}:{ledger_path}")
    ledger_blob = _git(root, "rev-parse", f"{resolved}:{ledger_path}").decode().strip()
    if (not _HEX40.fullmatch(manifest_blob) or not _HEX40.fullmatch(ledger_blob)
            or ledger_blob != value["ledger_git_blob_sha"]
            or not _HEX64.fullmatch(value["ledger_sha256"])
            or sha256(ledger_bytes).hexdigest() != value["ledger_sha256"]
            or len(ledger_bytes) != value["ledger_size_bytes"]
            or not _HEX64.fullmatch(value["ledger_head"])
            or value["ledger_head"] == EMPTY_LEDGER_HEAD
            or type(value["ledger_sequence"]) is not int or value["ledger_sequence"] < 1
            or not _HEX64.fullmatch(value["validation_policy_sha256"])):
        raise ValueError("ledger authority identity mismatch")
    manifest_work = (root / manifest_path).resolve(strict=True)
    ledger_work = (root / ledger_path).resolve(strict=True)
    if (not manifest_work.is_relative_to(root) or not ledger_work.is_relative_to(root)
            or manifest_work.read_bytes() != manifest_bytes or ledger_work.read_bytes() != ledger_bytes):
        raise ValueError("worktree differs from exact ledger authority revision")
    rows = read_ledger(ledger_work, expected_head=value["ledger_head"])
    if len(rows) != value["ledger_sequence"]:
        raise ValueError("ledger sequence/checkpoint mismatch")
    return LedgerAuthority(
        root, resolved, manifest_path, manifest_blob, sha256(manifest_bytes).hexdigest(),
        ledger_path, ledger_blob, value["ledger_sha256"], value["ledger_size_bytes"],
        value["ledger_head"], value["ledger_sequence"], value["validation_policy_sha256"],
        value["authority_id"],
    )


def append_from_authority(authority: LedgerAuthority, destination: str | Path,
                          report: dict[str, Any], lessons: list[str]) -> tuple[str, dict[str, Any]]:
    """Atomically materialize, append, and checkpoint one single-writer continuation."""
    if not isinstance(authority, LedgerAuthority):
        raise ValueError("verified LedgerAuthority required")
    destination = Path(destination).resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        raise FileExistsError(str(destination))
    # Lock the immutable authority lineage, not the caller's output directory.
    # Otherwise two distinct output directories could fork the same prior head.
    lineage = authority.root / authority.ledger_path
    lock = lineage.with_name(lineage.name + ".continuation.lock")
    fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    temporary = destination.with_name(destination.name + ".tmp")
    try:
        os.close(fd)
        source = authority.root / authority.ledger_path
        temporary.write_bytes(source.read_bytes())
        os.replace(temporary, destination)
        head = record_cycle(destination, report, lessons, expected_head=authority.ledger_head)
        rows = read_ledger(destination, expected_head=head)
        checkpoint = {
            "schema_version": "1.0",
            "authority_id": authority.authority_id,
            "prior_repository_revision": authority.repository_revision,
            "prior_manifest_git_blob_sha": authority.manifest_git_blob_sha,
            "prior_manifest_sha256": authority.manifest_sha256,
            "prior_ledger_git_blob_sha": authority.ledger_git_blob_sha,
            "prior_ledger_sha256": authority.ledger_sha256,
            "previous_ledger_head": authority.ledger_head,
            "ledger_head": head,
            "ledger_sequence": len(rows),
            "validation_policy_sha256": authority.validation_policy_sha256,
            "ledger_sha256": sha256(destination.read_bytes()).hexdigest(),
            "ledger_size_bytes": destination.stat().st_size,
            "run_id": report.get("run_id"),
            "source_revision": report.get("source_revision"),
            "validation_digest": report.get("validation_digest"),
        }
        checkpoint["checkpoint_sha256"] = digest(checkpoint)
        return head, checkpoint
    except Exception:
        try:
            destination.unlink()
        except FileNotFoundError:
            pass
        raise
    finally:
        try:
            temporary.unlink()
        except FileNotFoundError:
            pass
        lock.unlink(missing_ok=True)


def next_manifest(checkpoint: dict[str, Any], *, ledger_path: str,
                  ledger_git_blob_sha: str) -> dict[str, Any]:
    """Create the exact manifest to publish with the completed ledger in a later commit."""
    unsigned = dict(checkpoint)
    recorded = unsigned.pop("checkpoint_sha256", None)
    if recorded != digest(unsigned) or not _HEX40.fullmatch(ledger_git_blob_sha):
        raise ValueError("invalid continuation checkpoint or ledger blob")
    return {
        "schema_version": "1.0", "authority_id": checkpoint["authority_id"],
        "repository": "dev091/Project-Om", "ledger_path": _path(ledger_path, "ledger_path"),
        "ledger_git_blob_sha": ledger_git_blob_sha,
        "ledger_sha256": checkpoint["ledger_sha256"],
        "ledger_size_bytes": checkpoint["ledger_size_bytes"],
        "ledger_head": checkpoint["ledger_head"],
        "ledger_sequence": checkpoint["ledger_sequence"],
        "validation_policy_sha256": checkpoint["validation_policy_sha256"],
    }
