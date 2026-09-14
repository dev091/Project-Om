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
from datetime import datetime, timezone

from .improvement_ledger import EMPTY_LEDGER_HEAD, read_ledger, record_cycle
from .self_improvement import canonical, digest


_HEX40 = re.compile(r"[0-9a-f]{40}")
_HEX64 = re.compile(r"[0-9a-f]{64}")


def _git(root: Path, *args: str, input_bytes: bytes | None = None) -> bytes:
    kwargs = {"input": input_bytes} if input_bytes is not None else {"stdin": subprocess.DEVNULL}
    return subprocess.run(
        ["git", "-C", str(root), *args], check=True, **kwargs,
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
    consumption_ref: str
    expected_consumption_commit: str | None
    remote_name: str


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
        "ledger_sequence", "validation_policy_sha256", "consumption_ref",
        "expected_consumption_commit", "remote_name",
    }
    if set(value) != required or value["schema_version"] != "2.0" \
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
            or not _HEX64.fullmatch(value["validation_policy_sha256"])
            or not isinstance(value["consumption_ref"], str)
            or not re.fullmatch(r"refs/heads/workbench-ledger-consumption/[a-z0-9][a-z0-9._-]{0,100}",
                                value["consumption_ref"])
            or (value["expected_consumption_commit"] is not None
                and not _HEX40.fullmatch(value["expected_consumption_commit"]))
            or value["remote_name"] != "origin"):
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
        value["authority_id"], value["consumption_ref"],
        value["expected_consumption_commit"], value["remote_name"],
    )


class LeaseConflictError(RuntimeError):
    """The immutable authority was already consumed by another contender."""


def consume_authority(authority: LedgerAuthority, *, run_id: str, source_revision: str,
                      validation_digest: str) -> dict[str, Any]:
    """Atomically claim an authority through an explicit Git ref compare-and-swap.

    The server-side ref update is global across clean checkouts.  A null expected
    commit means the ref must not yet exist.  This intentionally consumes the
    authority even if later evaluation fails; failed claims require a new published
    authority instead of replaying stale state.
    """
    if (not isinstance(authority, LedgerAuthority) or not isinstance(run_id, str) or not run_id
            or not _HEX40.fullmatch(source_revision) or not _HEX64.fullmatch(validation_digest)):
        raise ValueError("invalid authority-consumption identity")
    claim = {
        "schema_version": "1.0", "repository": "dev091/Project-Om",
        "authority_id": authority.authority_id,
        "authority_revision": authority.repository_revision,
        "authority_manifest_git_blob_sha": authority.manifest_git_blob_sha,
        "ledger_head": authority.ledger_head, "ledger_sequence": authority.ledger_sequence,
        "run_id": run_id, "source_revision": source_revision,
        "validation_digest": validation_digest,
        "consumption_ref": authority.consumption_ref,
        "expected_consumption_commit": authority.expected_consumption_commit,
    }
    claim_bytes = (canonical(claim) + "\n").encode()
    blob = _git(authority.root, "hash-object", "-w", "--stdin", input_bytes=claim_bytes).decode().strip()
    tree_input = f"100644 blob {blob}\tclaim.json\n".encode()
    tree = _git(authority.root, "mktree", input_bytes=tree_input).decode().strip()
    env = dict(os.environ)
    stamp = datetime.now(timezone.utc).isoformat()
    env.update({
        "GIT_AUTHOR_NAME": "Project Om Workbench", "GIT_AUTHOR_EMAIL": "workbench@project-om.invalid",
        "GIT_COMMITTER_NAME": "Project Om Workbench", "GIT_COMMITTER_EMAIL": "workbench@project-om.invalid",
        "GIT_AUTHOR_DATE": stamp, "GIT_COMMITTER_DATE": stamp,
    })
    parents = ["-p", authority.expected_consumption_commit] if authority.expected_consumption_commit else []
    completed = subprocess.run(
        ["git", "-C", str(authority.root), "commit-tree", tree, *parents],
        input=b"consume workbench ledger authority\n", env=env, check=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    commit = completed.stdout.decode().strip()
    expected = authority.expected_consumption_commit or ""
    push = subprocess.run(
        ["git", "-C", str(authority.root), "push", "--porcelain", authority.remote_name,
         f"{commit}:{authority.consumption_ref}",
         f"--force-with-lease={authority.consumption_ref}:{expected}"],
        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    if push.returncode != 0:
        raise LeaseConflictError("ledger authority compare-and-swap claim rejected")
    remote = _git(authority.root, "ls-remote", "--refs", authority.remote_name,
                  authority.consumption_ref).decode().strip().split()
    if len(remote) != 2 or remote[0] != commit or remote[1] != authority.consumption_ref:
        raise RuntimeError("ledger authority claim remote readback mismatch")
    receipt = dict(claim)
    receipt.update({"claim_git_blob_sha": blob, "claim_git_tree_sha": tree,
                    "claim_git_commit_sha": commit, "claimed_at": stamp})
    receipt["receipt_sha256"] = digest(receipt)
    return receipt


def append_from_authority(authority: LedgerAuthority, destination: str | Path,
                          report: dict[str, Any], lessons: list[str], *,
                          consumption_receipt: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    """Atomically materialize, append, and checkpoint one single-writer continuation."""
    if not isinstance(authority, LedgerAuthority):
        raise ValueError("verified LedgerAuthority required")
    unsigned_receipt = dict(consumption_receipt)
    receipt_hash = unsigned_receipt.pop("receipt_sha256", None)
    if (receipt_hash != digest(unsigned_receipt)
            or consumption_receipt.get("authority_revision") != authority.repository_revision
            or consumption_receipt.get("authority_manifest_git_blob_sha") != authority.manifest_git_blob_sha
            or consumption_receipt.get("run_id") != report.get("run_id")
            or consumption_receipt.get("source_revision") != report.get("source_revision")
            or consumption_receipt.get("validation_digest") != report.get("validation_digest")):
        raise ValueError("authority consumption receipt/report mismatch")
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
            "authority_consumption_commit": consumption_receipt["claim_git_commit_sha"],
            "authority_consumption_receipt_sha256": receipt_hash,
            "consumption_ref": authority.consumption_ref,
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
        "schema_version": "2.0", "authority_id": checkpoint["authority_id"],
        "repository": "dev091/Project-Om", "ledger_path": _path(ledger_path, "ledger_path"),
        "ledger_git_blob_sha": ledger_git_blob_sha,
        "ledger_sha256": checkpoint["ledger_sha256"],
        "ledger_size_bytes": checkpoint["ledger_size_bytes"],
        "ledger_head": checkpoint["ledger_head"],
        "ledger_sequence": checkpoint["ledger_sequence"],
        "validation_policy_sha256": checkpoint["validation_policy_sha256"],
        "consumption_ref": checkpoint["consumption_ref"],
        "expected_consumption_commit": checkpoint["authority_consumption_commit"],
        "remote_name": "origin",
    }
