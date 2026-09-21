"""Bounded local command workbench. Commands are not independent model agents.

Run only inspected/trusted Python code. This is NOT a security sandbox: processes
share the filesystem, can access the network, and can evade a process group. The
host must provide isolation/CPU/memory controls for untrusted code. The coordinator
limits concurrency, direct task time, retained output and dependency execution.
It never calls a model API, changes platform settings, deploys or performs Git writes.
"""
from __future__ import annotations

from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from typing import Any, Mapping, Sequence
import json
import math
import os
import re
import selectors
import signal
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import unicodedata
import uuid

from .repository_trust import RepositoryAuthority, load_repository_authority


_PRODUCTION_MANIFEST_PATH = "research/operations/evaluation-authority.json"
_OPERATIONS_AUTHORITY_REF = "refs/remotes/origin/om-research-operations"
_OPERATIONS_SOURCE_REGISTRY_DIR = "research/operations/authority-index"
_OPERATIONS_READINESS_RECORD_DIR = "research/operations/readiness/by-revision"
_OPERATIONS_EVIDENCE_RECORD_DIR = "research/operations/evidence-anchors/by-revision"
_HEX40 = re.compile(r"[0-9a-f]{40}")
_HEX64 = re.compile(r"[0-9a-f]{64}")


def _stamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def _canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _hash(value: Any) -> str:
    return sha256(_canonical(value)).hexdigest()


def canonical_operations_record_bytes(value: Any) -> bytes:
    """Serialize one operations record with the repository's only accepted bytes."""
    if not isinstance(value, dict):
        raise ValueError("operations record must be a JSON object")
    return _canonical(value) + b"\n"


def verify_operations_record_readback(expected: bytes, actual: bytes) -> dict[str, Any]:
    """Require repository read-back bytes to equal the canonical published bytes."""
    if not isinstance(expected, bytes) or not isinstance(actual, bytes):
        raise TypeError("operations record comparison requires bytes")
    if actual != expected:
        raise ValueError("operations record repository read-back differs from publication")
    try:
        value = json.loads(actual)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("operations record is not canonical JSON") from exc
    if actual != canonical_operations_record_bytes(value):
        raise ValueError("operations record bytes are not canonical")
    return value




def _authority_identity(authority: RepositoryAuthority) -> tuple[Any, ...]:
    """Return every repository-backed field relevant at a public boundary."""
    return (
        type(authority), authority.root, authority.source_revision,
        authority.manifest_path, authority.manifest_git_blob_sha,
        authority.manifest_sha256, authority.authority_id,
        authority.policy_sha256, authority.files, authority.candidate_specs,
        authority.execution_task_contracts,
        authority.required_artifacts, authority.execution_workflow,
        authority.public_fixture_development_only,
        authority.verified,
    )


def _git_bytes(root: Path, *args: str) -> bytes:
    return subprocess.run(
        ["git", "-C", str(root), *args], check=True,
        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    ).stdout


def _git_text(root: Path, *args: str) -> str:
    return _git_bytes(root, *args).decode("utf-8").strip()


def _load_operations_json_at_revision(root: Path, path: str,
                                      operations_revision: str) -> tuple[dict[str, Any], dict[str, Any]]:
    """Read one fixed operations record from one exact repository-owned commit."""
    if not _HEX40.fullmatch(operations_revision):
        raise ValueError("operations record requires an exact commit")
    raw = _git_bytes(root, "show", f"{operations_revision}:{path}")
    blob = _git_text(root, "rev-parse", f"{operations_revision}:{path}")
    if not _HEX40.fullmatch(blob):
        raise ValueError("operations record blob identity is malformed")
    try:
        value = json.loads(raw)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("operations record is not canonical JSON") from exc
    verify_operations_record_readback(canonical_operations_record_bytes(value), raw)
    return value, {
        "operations_revision": operations_revision,
        "path": path,
        "git_blob_sha": blob,
        "sha256": sha256(raw).hexdigest(),
        "size_bytes": len(raw),
    }


def _load_operations_json(root: Path, path: str) -> tuple[dict[str, Any], dict[str, Any]]:
    """Read one fixed record from the current repository-owned authority ref."""
    operations_revision = _git_text(
        root, "rev-parse", "--verify", f"{_OPERATIONS_AUTHORITY_REF}^{{commit}}"
    )
    return _load_operations_json_at_revision(root, path, operations_revision)

def _revision_record_path(directory: str, revision: str) -> str:
    """Map exactly one immutable commit identity to one operations record path."""
    if not _HEX40.fullmatch(revision):
        raise ValueError("revision-keyed operations record requires an exact commit")
    return f"{directory}/{revision}.json"


def _validate_operations_readiness(readiness: dict[str, Any],
                                   identity: dict[str, Any], *,
                                   current: str, tree: str) -> tuple[str, dict[str, Any]]:
    """Validate a repository-selected post-publication barrier for one exact head."""
    required = {
        "schema_version", "kind", "candidate_revision", "candidate_tree_sha",
        "records_revision", "revision_registry",
    }
    pointer_keys = {"path", "git_blob_sha", "sha256", "size_bytes"}
    expected_path = _revision_record_path(_OPERATIONS_READINESS_RECORD_DIR, current)
    expected_registry_path = _revision_record_path(_OPERATIONS_SOURCE_REGISTRY_DIR, current)
    if (set(readiness) != required or readiness.get("schema_version") != "1.0"
            or readiness.get("kind") != "project_om_workbench_readiness"
            or readiness.get("candidate_revision") != current
            or readiness.get("candidate_tree_sha") != tree
            or identity.get("path") != expected_path
            or not _HEX40.fullmatch(identity.get("operations_revision", ""))):
        raise ValueError("operations readiness record is invalid")
    records_revision = readiness.get("records_revision")
    pointer = readiness.get("revision_registry")
    if (not _HEX40.fullmatch(records_revision or "")
            or not isinstance(pointer, dict) or set(pointer) != pointer_keys
            or pointer.get("path") != expected_registry_path
            or not _HEX40.fullmatch(pointer.get("git_blob_sha", ""))
            or not _HEX64.fullmatch(pointer.get("sha256", ""))
            or not isinstance(pointer.get("size_bytes"), int)
            or isinstance(pointer.get("size_bytes"), bool)
            or pointer["size_bytes"] < 0):
        raise ValueError("operations readiness binding is malformed")
    return records_revision, pointer


def _workflow_identity_record(value: Any) -> dict[str, Any]:
    """Validate one immutable exact workflow identity, never a generic selector."""
    keys = {"path", "git_blob_sha", "sha256", "size_bytes"}
    if not isinstance(value, dict) or set(value) != keys:
        raise ValueError("execution workflow identity is incomplete")
    path = value.get("path")
    if (not _canonical_relative_path(path)
            or Path(path).parent != Path(".github/workflows")
            or Path(path).suffix not in {".yml", ".yaml"}
            or Path(path).stem.casefold() in {"latest", "generic", "workflow", "dispatch"}
            or not _HEX40.fullmatch(value.get("git_blob_sha", ""))
            or not _HEX64.fullmatch(value.get("sha256", ""))
            or not isinstance(value.get("size_bytes"), int)
            or isinstance(value.get("size_bytes"), bool)
            or value["size_bytes"] < 0):
        raise ValueError("execution workflow identity is malformed")
    return {key: value[key] for key in ("path", "git_blob_sha", "sha256", "size_bytes")}


def _validate_execution_workflow_identity(
        authority: RepositoryAuthority, operations_value: Any,
        required_files: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Require manifest, operations record and exact required file to agree."""
    operations = _workflow_identity_record(operations_value)
    manifest = {
        "path": authority.execution_workflow.path,
        "git_blob_sha": authority.execution_workflow.git_blob_sha,
        "sha256": authority.execution_workflow.sha256,
        "size_bytes": authority.execution_workflow.size_bytes,
    }
    if operations != manifest:
        raise ValueError("manifest and operations execution workflow disagree")
    if required_files.get(manifest["path"]) != manifest:
        raise ValueError("execution workflow is omitted or substituted")
    return manifest


_MANDATORY_OPERATIONS_SOURCE_FILES = frozenset({
    "src/council/focused_targets.py",
    "src/council/workbench.py",
    "src/council/repository_trust.py",
    "tests/test_workbench.py",
    "tests/test_repository_trust.py",
    "tests/repository_authority_fixture.py",
    "tests/test_cycle255_controller_cache.py",
    "tests/test_cycle255_workflow_identity.py",
    "tests/test_cycle256_candidate_only_evidence.py",
    "tests/test_cycle258_focused_targets.py",
    _PRODUCTION_MANIFEST_PATH,
})


def _validate_operations_required_files(paths: set[str]) -> None:
    """Reject an authority record that omits any loader-root source identity."""
    if not isinstance(paths, set) or not _MANDATORY_OPERATIONS_SOURCE_FILES <= paths:
        raise ValueError("operations source authority omits a mandatory file")


def _authenticated_file_identity(value: Any) -> dict[str, Any]:
    """Return one canonical identity from a verifier-minted file record."""
    keys = ("path", "git_blob_sha", "sha256", "size_bytes")
    identity = {key: getattr(value, key, None) for key in keys}
    if (not _canonical_relative_path(identity["path"])
            or not _HEX40.fullmatch(identity["git_blob_sha"] or "")
            or not _HEX64.fullmatch(identity["sha256"] or "")
            or not isinstance(identity["size_bytes"], int)
            or isinstance(identity["size_bytes"], bool)
            or identity["size_bytes"] < 0):
        raise ValueError("authenticated file identity is malformed")
    return identity


def validate_operations_source_authority_publication(
        record: Any, authority: RepositoryAuthority) -> dict[str, Any]:
    """Reject a publisher record unless it exactly closes over repository authority.

    This is the publication-side counterpart of the independent loader.  It
    prevents a publisher from omitting the manifest pointer path, omitting the
    manifest's own immutable identity, or publishing only a subset of the
    manifest-listed files.
    """
    required = {
        "schema_version", "kind", "candidate_revision", "candidate_tree_sha",
        "manifest", "required_files", "execution_workflow",
    }
    if (type(authority) is not RepositoryAuthority or not authority.verified
            or not isinstance(record, dict) or set(record) != required
            or record.get("schema_version") != "1.0"
            or record.get("kind") != "project_om_approved_workbench_source"
            or record.get("candidate_revision") != authority.source_revision
            or not _HEX40.fullmatch(record.get("candidate_tree_sha", ""))):
        raise ValueError("operations source authority publication is invalid")
    manifest_bytes = _git_bytes(
        authority.root, "show",
        f"{authority.source_revision}:{authority.manifest_path}",
    )
    manifest = {
        "path": authority.manifest_path,
        "git_blob_sha": authority.manifest_git_blob_sha,
        "sha256": authority.manifest_sha256,
        "size_bytes": len(manifest_bytes),
    }
    if record.get("manifest") != manifest:
        raise ValueError("operations source authority manifest pointer is incomplete")
    files = record.get("required_files")
    if not isinstance(files, list) or not files:
        raise ValueError("operations source authority publication has no required files")
    actual: dict[str, dict[str, Any]] = {}
    for item in files:
        if not isinstance(item, dict) or set(item) != {
            "path", "git_blob_sha", "sha256", "size_bytes",
        }:
            raise ValueError("operations source authority required file is malformed")
        path = item.get("path")
        if path in actual:
            raise ValueError("operations source authority required file is duplicated")
        actual[path] = dict(item)
    expected = {
        path: _authenticated_file_identity(value)
        for path, value in authority.files.items()
    }
    expected[authority.manifest_path] = manifest
    if actual.get(authority.manifest_path) != manifest:
        raise ValueError("operations source authority omits manifest self identity")
    if actual != expected:
        raise ValueError("operations source authority does not bind every manifest file")
    _validate_operations_required_files(set(actual))
    workflow = _validate_execution_workflow_identity(
        authority, record.get("execution_workflow"), actual
    )
    tree = _git_text(
        authority.root, "rev-parse", f"{authority.source_revision}^{{tree}}"
    )
    if record["candidate_tree_sha"] != tree:
        raise ValueError("operations source authority tree identity differs")
    return {**record, "execution_workflow": workflow}


def build_operations_source_authority_record(
        authority: RepositoryAuthority) -> dict[str, Any]:
    """Build the only source-authority record shape eligible for publication."""
    if type(authority) is not RepositoryAuthority or not authority.verified:
        raise ValueError("verified repository authority is required for publication")
    manifest_bytes = _git_bytes(
        authority.root, "show",
        f"{authority.source_revision}:{authority.manifest_path}",
    )
    manifest = {
        "path": authority.manifest_path,
        "git_blob_sha": authority.manifest_git_blob_sha,
        "sha256": authority.manifest_sha256,
        "size_bytes": len(manifest_bytes),
    }
    files = [
        _authenticated_file_identity(authority.files[path])
        for path in sorted(authority.files)
    ]
    files.append(manifest)
    files.sort(key=lambda item: item["path"])
    workflow = _authenticated_file_identity(authority.execution_workflow)
    record = {
        "schema_version": "1.0",
        "kind": "project_om_approved_workbench_source",
        "candidate_revision": authority.source_revision,
        "candidate_tree_sha": _git_text(
            authority.root, "rev-parse", f"{authority.source_revision}^{{tree}}"
        ),
        "manifest": manifest,
        "required_files": files,
        "execution_workflow": workflow,
    }
    return validate_operations_source_authority_publication(record, authority)


def _load_operations_source_authority(root: str | Path) -> tuple[RepositoryAuthority, dict[str, Any], dict[str, Any]]:
    """Resolve HEAD only after its repository-owned readiness barrier is visible."""
    checkout = Path(root).resolve(strict=True)
    current = _git_text(checkout, "rev-parse", "--verify", "HEAD^{commit}")
    tree = _git_text(checkout, "rev-parse", f"{current}^{{tree}}")
    readiness_path = _revision_record_path(_OPERATIONS_READINESS_RECORD_DIR, current)
    readiness, readiness_identity = _load_operations_json(checkout, readiness_path)
    records_revision, expected_registry = _validate_operations_readiness(
        readiness, readiness_identity, current=current, tree=tree
    )
    readiness_revision = readiness_identity["operations_revision"]
    subprocess.run(
        ["git", "-C", str(checkout), "merge-base", "--is-ancestor",
         records_revision, readiness_revision],
        check=True, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    registry_path = _revision_record_path(_OPERATIONS_SOURCE_REGISTRY_DIR, current)
    registry, registry_identity = _load_operations_json_at_revision(
        checkout, registry_path, records_revision
    )
    pointer_keys = {"path", "git_blob_sha", "sha256", "size_bytes"}
    if {key: registry_identity[key] for key in pointer_keys} != expected_registry:
        raise ValueError("readiness registry identity mismatch")
    required_registry = {
        "schema_version", "kind", "candidate_revision", "source_authority_record",
    }
    if (set(registry) != required_registry or registry["schema_version"] != "1.0"
            or registry["kind"] != "project_om_workbench_source_authority_index"
            or registry["candidate_revision"] != current
            or not isinstance(registry["source_authority_record"], dict)
            or set(registry["source_authority_record"]) != pointer_keys):
        raise ValueError("operations source authority registry is invalid")
    pointer = registry["source_authority_record"]
    if (not _canonical_relative_path(pointer.get("path"))
            or not _HEX40.fullmatch(pointer.get("git_blob_sha", ""))
            or not _HEX64.fullmatch(pointer.get("sha256", ""))
            or not isinstance(pointer.get("size_bytes"), int)
            or isinstance(pointer.get("size_bytes"), bool)
            or pointer["size_bytes"] < 0):
        raise ValueError("operations source authority pointer is malformed")
    record, record_identity = _load_operations_json_at_revision(
        checkout, pointer["path"], records_revision
    )
    if {key: record_identity[key] for key in pointer_keys} != pointer:
        raise ValueError("operations source authority pointer identity mismatch")
    required = {
        "schema_version", "kind", "candidate_revision", "candidate_tree_sha",
        "manifest", "required_files", "execution_workflow",
    }
    if (set(record) != required or record["schema_version"] != "1.0"
            or record["kind"] != "project_om_approved_workbench_source"
            or record.get("candidate_revision") != current
            or not _HEX40.fullmatch(record.get("candidate_tree_sha", ""))):
        raise ValueError("operations source authority record is invalid")
    approved = record["candidate_revision"]
    approved_tree = _git_text(checkout, "rev-parse", f"{approved}^{{tree}}")
    if approved_tree != record["candidate_tree_sha"] or approved_tree != tree:
        raise ValueError("approved source tree identity mismatch")
    manifest = record["manifest"]
    if not isinstance(manifest, dict) or set(manifest) != {
        "path", "git_blob_sha", "sha256", "size_bytes",
    } or manifest["path"] != _PRODUCTION_MANIFEST_PATH:
        raise ValueError("approved manifest identity is invalid")
    authority = load_repository_authority(
        checkout, manifest_path=_PRODUCTION_MANIFEST_PATH, revision=approved
    )
    manifest_bytes = _git_bytes(checkout, "show", f"{approved}:{_PRODUCTION_MANIFEST_PATH}")
    if (authority.manifest_git_blob_sha != manifest["git_blob_sha"]
            or authority.manifest_sha256 != manifest["sha256"]
            or len(manifest_bytes) != manifest["size_bytes"]):
        raise ValueError("approved authority manifest does not match operations record")
    files = record["required_files"]
    if not isinstance(files, list) or not files:
        raise ValueError("operations source authority has no required files")
    seen: set[str] = set()
    required_file_identities: dict[str, dict[str, Any]] = {}
    for item in files:
        if not isinstance(item, dict) or set(item) != {
            "path", "git_blob_sha", "sha256", "size_bytes",
        }:
            raise ValueError("operations required-file identity is invalid")
        path = item["path"]
        if (path in seen or not _canonical_relative_path(path)
                or not _HEX40.fullmatch(item["git_blob_sha"])
                or not _HEX64.fullmatch(item["sha256"])
                or not isinstance(item["size_bytes"], int)
                or isinstance(item["size_bytes"], bool) or item["size_bytes"] < 0):
            raise ValueError("operations required-file identity is malformed")
        seen.add(path)
        required_file_identities[path] = {
            key: item[key] for key in ("path", "git_blob_sha", "sha256", "size_bytes")
        }
        committed = _git_bytes(checkout, "show", f"{approved}:{path}")
        blob = _git_text(checkout, "rev-parse", f"{approved}:{path}")
        current_path = (checkout / path).resolve(strict=True)
        if (not current_path.is_relative_to(checkout) or not current_path.is_file()
                or blob != item["git_blob_sha"]
                or len(committed) != item["size_bytes"]
                or sha256(committed).hexdigest() != item["sha256"]
                or current_path.read_bytes() != committed):
            raise ValueError("operations required-file bytes do not match")
    _validate_operations_required_files(seen)
    execution_workflow = _validate_execution_workflow_identity(
        authority, record["execution_workflow"], required_file_identities
    )
    return authority, record, {
        **record_identity,
        "readiness": {
            key: readiness_identity[key]
            for key in ("operations_revision", "path", "git_blob_sha", "sha256", "size_bytes")
        },
        "registry": {
            key: registry_identity[key]
            for key in ("operations_revision", "path", "git_blob_sha", "sha256", "size_bytes")
        },
        "execution_workflow": execution_workflow,
    }

def _load_boundary_authority(root: str | Path,
                             supplied: RepositoryAuthority) -> RepositoryAuthority:
    """Reload authority from this checkout's exact HEAD; never trust a caller mint.

    The supplied value is retained only as a compatibility assertion.  Authentication
    is performed again from Git objects and current bytes.  An authority for another
    commit is rejected even when that commit has the same tree.
    """
    checkout = Path(root).resolve(strict=True)
    if type(supplied) is not RepositoryAuthority:
        raise ValueError("repository authority object is required")
    if supplied.manifest_path == _PRODUCTION_MANIFEST_PATH:
        loaded, _, _ = _load_operations_source_authority(checkout)
        # Compatibility values cannot select or replace authority.  A mismatch is
        # rejected, while the repository-owned operations record remains decisive.
        if _authority_identity(supplied) != _authority_identity(loaded):
            raise ValueError("caller authority does not match operations-approved source")
        return loaded
    loaded = load_repository_authority(
        checkout, manifest_path=supplied.manifest_path, revision="HEAD"
    )
    if (type(supplied) is not RepositoryAuthority
            or _authority_identity(supplied) != _authority_identity(loaded)):
        raise ValueError("caller authority does not match internally pinned checkout HEAD")
    return loaded


def _has_forbidden_path_codepoint(value: str) -> bool:
    """Reject NUL plus Unicode control/format/surrogate path characters."""
    return any(
        character == "\x00" or unicodedata.category(character) in {"Cc", "Cf", "Cs"}
        for character in value
    )


def _canonical_relative_path(value: Any, *, allow_root: bool = False) -> bool:
    if not isinstance(value, str) or not value or len(value.encode("utf-8")) > 4096:
        return False
    if _has_forbidden_path_codepoint(value) or "\\" in value:
        return False
    if allow_root and value == ".":
        return True
    path = Path(value)
    return (
        not path.is_absolute()
        and ".." not in path.parts
        and "." not in path.parts
        and str(path) == value
    )


def _id(value: str) -> None:
    if not isinstance(value, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,99}", value):
        raise ValueError("invalid task/role identifier")


@dataclass(frozen=True)
class WorkTask:
    task_id: str
    argv: tuple[str, ...]
    dependencies: tuple[str, ...] = ()
    owner_role: str = "lead-assistant"
    source_path: str | None = None
    artifact_paths: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        _id(self.task_id)
        _id(self.owner_role)
        if not isinstance(self.argv, tuple) or not self.argv or any(
            not isinstance(x, str) or not x or "\x00" in x for x in self.argv
        ):
            raise ValueError("argv must be a nonempty immutable tuple of nonempty strings")
        if not isinstance(self.dependencies, tuple) or len(set(self.dependencies)) != len(self.dependencies):
            raise ValueError("dependencies must be a unique immutable tuple")
        for key in self.dependencies:
            _id(key)
        # No shell strings, executable lookup, or accidental non-Python commands.
        if Path(self.argv[0]).resolve() != Path(sys.executable).resolve():
            raise ValueError("workbench accepts this interpreter only; review Python code before execution")
        if self.source_path is not None and (
            not isinstance(self.source_path, str) or not self.source_path
            or Path(self.source_path).is_absolute() or ".." in Path(self.source_path).parts
        ):
            raise ValueError("source_path must be repository-relative")
        if (not isinstance(self.artifact_paths, tuple)
                or len(set(self.artifact_paths)) != len(self.artifact_paths)):
            raise ValueError("artifact_paths must be a unique immutable tuple")
        for name in self.artifact_paths:
            if (not isinstance(name, str) or not name or Path(name).is_absolute()
                    or ".." in Path(name).parts):
                raise ValueError("artifact_paths must be output-relative")


def _execution_task_contract(task: WorkTask | Mapping[str, Any]) -> dict[str, Any]:
    """Return the repository-comparable command contract, excluding interpreter path."""
    if isinstance(task, WorkTask):
        task_id, argv, dependencies = task.task_id, task.argv, task.dependencies
        owner_role, source_path = task.owner_role, task.source_path
    elif isinstance(task, Mapping):
        task_id, argv, dependencies = task["task_id"], task["argv"], task["dependencies"]
        owner_role, source_path = task["owner_role"], task["source_path"]
    else:
        raise TypeError("execution task contract requires a WorkTask or mapping")
    argv_tail = list(argv[1:])
    for flag, placeholder in (("--source-revision", "{source_revision}"),
                              ("--run-id", "{run_id}")):
        if flag in argv_tail:
            index = argv_tail.index(flag)
            if index + 1 >= len(argv_tail):
                raise ValueError("execution task command flag has no value")
            argv_tail[index + 1] = placeholder
    return {
        "task_id": task_id,
        "task_id_sha256": sha256(task_id.encode()).hexdigest(),
        "source_path": source_path,
        "owner_role": owner_role,
        "argv_tail": argv_tail,
        "dependencies": list(dependencies),
    }


def _task_authentication_binding(
    authority: RepositoryAuthority, task_id: str,
    task: WorkTask | Mapping[str, Any] | None = None,
) -> tuple[str, str]:
    """Derive classification only from the exact repository authority manifest."""
    spec = authority.execution_task_contracts.get(task_id)
    if spec is None:
        if task is None:
            return "DIAGNOSTIC_NON_AUTHENTICATING", _hash({
                "task_id_sha256": sha256(task_id.encode()).hexdigest(),
                "repository_contract": None,
            })
        return "DIAGNOSTIC_NON_AUTHENTICATING", _hash({
            **_execution_task_contract(task),
            "authentication_eligible": False,
            "repository_contract": None,
        })
    expected = dict(spec)
    eligible = expected.pop("authentication_eligible")
    if task is not None and _execution_task_contract(task) != expected:
        raise ValueError("runtime task differs from repository execution contract")
    return (
        "CANDIDATE_AUTHENTICATING" if eligible else "EXECUTION_NON_AUTHENTICATING",
        _hash(spec),
    )


@dataclass(frozen=True)
class WorkLimits:
    parallel_commands: int = 2
    maximum_tasks: int = 32
    task_timeout_seconds: float = 30.0
    batch_timeout_seconds: float = 120.0
    output_limit_bytes: int = 262144
    python_cache_max_entries: int = 4096
    python_cache_max_bytes: int = 67108864
    python_cache_max_queries: int = 16384
    python_cache_max_depth: int = 64
    python_cache_cleanup_timeout_seconds: float = 5.0
    python_cache_monitor_interval_seconds: float = 0.01
    python_cache_max_samples: int = 4096

    def __post_init__(self) -> None:
        for key, low, high in (("parallel_commands", 1, 4), ("maximum_tasks", 1, 128),
                               ("output_limit_bytes", 128, 4194304),
                               ("python_cache_max_entries", 1, 65536),
                               ("python_cache_max_bytes", 1024, 1073741824),
                               ("python_cache_max_queries", 8, 262144),
                               ("python_cache_max_depth", 1, 256),
                               ("python_cache_max_samples", 1, 65536)):
            value = getattr(self, key)
            if type(value) is not int or not low <= value <= high:
                raise ValueError(f"{key} must be an integer within [{low}, {high}]")
        for key in ("task_timeout_seconds", "batch_timeout_seconds",
                    "python_cache_cleanup_timeout_seconds"):
            value = getattr(self, key)
            if type(value) not in (int, float) or not math.isfinite(value) or not .05 <= value <= 600:
                raise ValueError(f"{key} must be finite within [0.05, 600]")
        value = self.python_cache_monitor_interval_seconds
        if type(value) not in (int, float) or not math.isfinite(value) or not .001 <= value <= 1:
            raise ValueError("python_cache_monitor_interval_seconds must be finite within [0.001, 1]")


def snapshot(root: Path, paths: Sequence[str]) -> dict[str, str]:
    """Digest explicitly declared files; not an authentication or full Git checkout proof."""
    if not paths or len(set(paths)) != len(paths):
        raise ValueError("source paths must be nonempty and unique")
    result = {}
    for name in paths:
        if not isinstance(name, str) or not name or Path(name).is_absolute() or ".." in Path(name).parts:
            raise ValueError("source paths must be repository-relative")
        p = (root / name).resolve(strict=True)
        if not p.is_relative_to(root) or not p.is_file():
            raise ValueError("source file escapes work root or is not a file")
        result[name] = sha256(p.read_bytes()).hexdigest()
    return result


def _validate_graph(tasks: Sequence[WorkTask], maximum: int) -> None:
    if not tasks or len(tasks) > maximum or any(not isinstance(t, WorkTask) for t in tasks):
        raise ValueError("empty, invalid or over-budget task batch")
    ids = {t.task_id for t in tasks}
    if len(ids) != len(tasks):
        raise ValueError("duplicate task IDs")
    reserved = {"checkpoint.json", "report.json"}
    reserved.update(name for task in tasks for name in (f"{task.task_id}.json", f"{task.task_id}.log"))
    declared = [name for task in tasks for name in task.artifact_paths]
    if len(set(declared)) != len(declared) or set(declared) & reserved:
        raise ValueError("artifact paths collide with another artifact or workbench record")
    parts = [Path(name).parts for name in declared]
    if any(a != b and (a[:len(b)] == b or b[:len(a)] == a) for a in parts for b in parts):
        raise ValueError("artifact file and directory paths collide")
    for task in tasks:
        if task.task_id in task.dependencies or set(task.dependencies) - ids:
            raise ValueError("unknown or self dependency")
    resolved: set[str] = set()
    while len(resolved) < len(ids):
        ready = {t.task_id for t in tasks if set(t.dependencies) <= resolved} - resolved
        if not ready:
            raise ValueError("cyclic task graph")
        resolved |= ready


def _validate_task_sources(tasks: Sequence[WorkTask], authority: RepositoryAuthority) -> None:
    """Bind each direct Python entry point to an authenticated repository file.

    Inline ``-c`` and module ``-m`` execution are intentionally excluded because
    their command source cannot be identified as one exact repository path. A
    small, reviewed repository script can provide equivalent bounded behavior.
    Imported standard-library code remains part of the trusted interpreter, while
    every repository Python file used by approved entry points is authority-listed.
    """
    for task in tasks:
        if task.source_path is None or task.source_path not in authority.files:
            raise ValueError(f"task {task.task_id} source is not repository-authority bound")
        if len(task.argv) < 2 or task.argv[1] in {"-c", "-m"}:
            raise ValueError(f"task {task.task_id} must execute an authenticated repository script")
        script = Path(task.argv[1])
        if script.is_absolute():
            try:
                actual = str(script.resolve(strict=True).relative_to(authority.root))
            except (ValueError, OSError) as exc:
                raise ValueError(f"task {task.task_id} script escapes repository") from exc
        else:
            actual = str(script)
        if actual != task.source_path or Path(actual).suffix != ".py":
            raise ValueError(f"task {task.task_id} argv/source identity mismatch")


def _terminate(process: subprocess.Popen) -> None:
    # Each child starts its own session. Kill its process group, including ordinary
    # descendants, even when the direct parent already exited with an open pipe.
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    process.wait(timeout=5)



def _identity(info: os.stat_result) -> dict[str, int]:
    """Return the bounded POSIX identity fields used in cache receipts."""
    return {
        "dev": info.st_dev, "ino": info.st_ino, "uid": info.st_uid,
        "gid": info.st_gid, "mode": stat.S_IMODE(info.st_mode), "nlink": info.st_nlink,
    }


def _cache_child_tuple(name: str, info: os.stat_result) -> list[Any]:
    """Canonical descriptor-relative child tuple used by topology evidence."""
    if stat.S_ISDIR(info.st_mode):
        kind = "directory"
    elif stat.S_ISREG(info.st_mode):
        kind = "file"
    elif stat.S_ISLNK(info.st_mode):
        kind = "symlink"
    else:
        kind = "other"
    return [
        name, kind, info.st_dev, info.st_ino, info.st_uid, info.st_gid,
        stat.S_IMODE(info.st_mode), info.st_nlink, info.st_size,
    ]


def _valid_cache_child_tuples(value: Any) -> bool:
    if not isinstance(value, list) or len(value) > 4096:
        return False
    names: list[str] = []
    for row in value:
        if (not isinstance(row, list) or len(row) != 9
                or not isinstance(row[0], str) or not row[0]
                or "/" in row[0] or "\\" in row[0]
                or _has_forbidden_path_codepoint(row[0])
                or row[1] not in {"directory", "file"}
                or any(type(item) is not int or item < 0 for item in row[2:])):
            return False
        names.append(row[0])
    return names == sorted(names) and len(names) == len(set(names))


def _topology_sample_id(task_id_sha256: str, detail: dict[str, Any],
                        child_before: dict[str, int],
                        child_after: dict[str, int]) -> str:
    bound = dict(detail)
    bound.pop("sample_id", None)
    return _hash({
        "kind": "authenticated_descriptor_relative_topology_sample",
        "task_id_sha256": task_id_sha256,
        "detail": bound,
        "child_before": child_before,
        "child_after": child_after,
    })


_CACHE_EVENT_KEYS = {
    "sequence", "stage", "action", "child_name", "parent_before", "parent_after",
    "child_before", "child_after", "detail", "previous_sha256", "event_sha256",
}


def _cache_event(receipt: dict[str, Any], *, stage: str, action: str,
                 child_name: str, parent_before: Any = None,
                 parent_after: Any = None, child_before: Any = None,
                 child_after: Any = None, detail: dict[str, Any] | None = None) -> None:
    """Append one hash-chained descriptor event; events are immutable receipt evidence."""
    events = receipt["descriptor_events"]
    # Identity dictionaries are also retained by the live cache handle and may
    # advance through legitimate nlink transitions during cleanup.  Snapshot all
    # event values before hashing so later handle updates cannot rewrite history.
    frozen = lambda value: None if value is None else json.loads(_canonical(value))
    row = {
        "sequence": len(events), "stage": stage, "action": action,
        "child_name": child_name, "parent_before": frozen(parent_before),
        "parent_after": frozen(parent_after), "child_before": frozen(child_before),
        "child_after": frozen(child_after), "detail": frozen(detail or {}),
        "previous_sha256": events[-1]["event_sha256"] if events else "0" * 64,
    }
    row["event_sha256"] = _hash(row)
    events.append(row)


def _record_monitor_event(receipt: dict[str, Any], handle: "_PythonCacheHandle",
                          violation: str) -> None:
    """Bind the first monitor violation to the retained cache descriptor and measurements."""
    if any(event["action"] == "monitor_violation"
           for event in receipt["descriptor_events"]):
        return
    try:
        current = _identity(os.fstat(handle.cache_fd))
    except OSError:
        current = handle.cache_identity
    _cache_event(
        receipt, stage="runtime", action="monitor_violation",
        child_name=handle.cache_name, child_before=handle.cache_identity,
        child_after=current,
        detail={"violation": violation, "observed": dict(receipt["observed"]),
                "samples": receipt["monitor"]["samples"]},
    )


def _persist_raw_cache_evidence(task: WorkTask, task_status: str,
                                process_status: str,
                                receipt: dict[str, Any],
                                authority: RepositoryAuthority) -> None:
    """Persist raw receipt, event ledger and independent transcript commitment."""
    configured = os.environ.get("PROJECT_OM_RAW_TASK_CACHE_EVIDENCE")
    if not configured:
        return
    root = Path(configured)
    if not root.is_absolute():
        raise RuntimeError("raw cache evidence directory must be absolute")
    resolved = root.resolve(strict=True)
    info = resolved.stat()
    if (not resolved.is_dir() or info.st_uid != os.geteuid()
            or stat.S_IMODE(info.st_mode) & 0o077):
        raise RuntimeError("raw cache evidence directory is unsafe")
    directory_fd = os.open(
        resolved, os.O_RDONLY | os.O_DIRECTORY | getattr(os, "O_NOFOLLOW", 0)
    )
    task_id = task.task_id
    authentication_class, task_contract_sha256 = _task_authentication_binding(
        authority, task_id, task
    )
    prefix = f"{sha256(task_id.encode()).hexdigest()}-{receipt['instance_id']}"
    payloads = {
        prefix + ".receipt.json": _canonical({
            "task_id": task_id, "task_status": task_status,
            "process_status": process_status, "python_cache": receipt,
            "authentication_class": authentication_class,
            "task_contract_sha256": task_contract_sha256,
        }) + b"\n",
        prefix + ".events.json": _canonical({
            "task_id_sha256": receipt["task_id_sha256"],
            "instance_id": receipt["instance_id"],
            "descriptor_events": receipt["descriptor_events"],
        }) + b"\n",
        prefix + ".transcript.json": _canonical(
            _topology_transcript_anchor(receipt, task_id, authority, task)
        ) + b"\n",
    }
    try:
        flags = (os.O_WRONLY | os.O_CREAT | os.O_EXCL
                 | getattr(os, "O_NOFOLLOW", 0))
        for name, data in payloads.items():
            fd = os.open(name, flags, 0o600, dir_fd=directory_fd)
            try:
                os.write(fd, data)
                os.fsync(fd)
            finally:
                os.close(fd)
    finally:
        os.close(directory_fd)


def _same_object(actual: os.stat_result, expected: dict[str, int], *,
                 exact_mode: bool = True) -> bool:
    keys = ("dev", "ino", "uid", "gid", "nlink")
    return (stat.S_ISDIR(actual.st_mode)
            and all(getattr(actual, "st_" + key) == expected[key] for key in keys)
            and (not exact_mode or stat.S_IMODE(actual.st_mode) == expected["mode"]))


def _same_immutable_directory_identity(
        actual: os.stat_result, expected: dict[str, int], *,
        exact_mode: bool = True) -> bool:
    """Compare immutable descriptor identity without treating directory nlink as identity.

    A supervised writer can legitimately add a child directory between monitor
    samples, changing the directory link count while the opened object and its
    canonical parent-relative name remain the same.  This helper is only the
    pre-walk identity gate: nlink growth is accepted later only by the closed,
    descriptor-relative repository topology proof.
    """
    keys = ("dev", "ino", "uid", "gid")
    return (stat.S_ISDIR(actual.st_mode)
            and all(getattr(actual, "st_" + key) == expected[key] for key in keys)
            and (not exact_mode or stat.S_IMODE(actual.st_mode) == expected["mode"]))


def _owned_child_nlink_transition(before: int, after: int) -> bool:
    """Accept the exact owned-child removal transition for the backing filesystem.

    POSIX filesystems normally decrement the parent directory link count by one
    (for example 3 -> 2). Some Linux filesystems report a constant directory
    nlink of 2; that platform behavior is accepted only at this descriptor-bound
    removal point, never during general identity checks.
    """
    return ((before >= 3 and after == before - 1)
            or (before == 2 and after == 2))


def _cpython_atomic_cache_rename(
    before: Mapping[str, list[Any]], after: Mapping[str, list[Any]],
) -> tuple[str, str] | None:
    """Recognize CPython's one-inode temporary-pyc to final-pyc rename."""
    removed = sorted(set(before) - set(after))
    added = sorted(set(after) - set(before))
    if len(removed) != 1 or len(added) != 1:
        return None
    temporary, final = removed[0], added[0]
    match = re.fullmatch(
        r"(.+\.cpython-[0-9]+(?:\.opt-[0-9]+)?\.pyc)\.[0-9]+",
        temporary,
    )
    old, new = before[temporary], after[final]
    shared = set(before) & set(after)
    if (match is None or final != match.group(1)
            or any(before[name] != after[name] for name in shared)
            or old[1] != new[1] or old[1] != "file"
            or old[2:9] != new[2:9] or new[7] != 1):
        return None
    return temporary, final


def _stable_directory_nlink_retry(
    first_before: dict[str, int], first_after: dict[str, int],
    first_directories: int, second_before: dict[str, int],
    second_after: dict[str, int], second_directories: int, *,
    budget_available: bool = True,
    first_children_before: list[list[Any]] | None = None,
    first_children_after: list[list[Any]] | None = None,
    second_children_before: list[list[Any]] | None = None,
    second_children_after: list[list[Any]] | None = None,
    growth_provenance: str = "legacy_helper",
) -> bool:
    """Accept only stable same-descriptor growth with exact per-child continuity."""
    identities = (first_before, first_after, second_before, second_after)
    keys = {"dev", "ino", "uid", "gid", "mode", "nlink"}
    if (not budget_available or type(first_directories) is not int
            or type(second_directories) is not int
            or first_directories < 0 or second_directories < 0
            or any(not isinstance(value, dict) or set(value) != keys
                   or any(type(value[key]) is not int or value[key] < 0 for key in keys)
                   for value in identities)):
        return False
    stable = ("dev", "ino", "uid", "gid", "mode")
    if any(value[key] != first_before[key]
           for value in identities[1:] for key in stable):
        return False
    legacy_basic = (
        first_after["nlink"] != 2 + first_directories
        and second_after["nlink"] == 2 + second_directories
        and second_directories >= first_directories
        and second_after["nlink"] >= first_after["nlink"]
    )
    child_sets = (
        first_children_before, first_children_after,
        second_children_before, second_children_after,
    )
    if all(value is None for value in child_sets):
        return legacy_basic
    topology_changed = first_children_before != first_children_after
    tuple_basic = (
        topology_changed
        and second_after["nlink"] == 2 + second_directories
        and second_directories >= first_directories
    )
    if (not tuple_basic or any(not _valid_cache_child_tuples(value)
                         for value in child_sets)
            or first_children_after != second_children_before
            or second_children_before != second_children_after):
        return False
    before = {row[0]: row for row in first_children_before or []}
    final = {row[0]: row for row in second_children_after or []}
    def monotonic_same_child(old: list[Any], new: list[Any]) -> bool:
        if old[:7] != new[:7]:
            return False
        if old[1] == "file":
            return old[7] == new[7] == 1 and new[8] >= old[8]
        return new[7] >= old[7] and new[8] >= old[8]

    renamed = _cpython_atomic_cache_rename(before, final)
    renamed_from = renamed[0] if renamed else None
    if any(name != renamed_from
           and (name not in final or not monotonic_same_child(row, final[name]))
           for name, row in before.items()):
        return False
    added = sorted(
        name for name in set(final) - set(before)
        if renamed is None or name != renamed[1]
    )
    evolved = any(
        name in final and final[name] != row
        for name, row in before.items()
    )
    return (
        (bool(added) or evolved or renamed is not None)
        and growth_provenance == "supervised_task_cache_growth"
        and all(final[name][1] in {"directory", "file"} for name in added)
    )

def _empty_python_cache_receipt(limits: WorkLimits, task_id: str) -> dict[str, Any]:
    instance_id = uuid.uuid4().hex
    container = f".project-om-cachebox-{sha256(task_id.encode()).hexdigest()[:12]}-{instance_id}"
    cache_nonce = uuid.uuid4().hex
    cache_name = "cache-" + cache_nonce
    path = str(Path("/tmp") / container / cache_name)
    payload: dict[str, Any] = {
        "schema_version": "1.4", "scope": "task", "root": "/tmp",
        "external_to_checkout": True, "instance_id": instance_id,
        "task_id_sha256": sha256(task_id.encode()).hexdigest(),
        "cache_nonce": cache_nonce, "path_sha256": sha256(path.encode()).hexdigest(),
        "limits": {
            "maximum_entries": limits.python_cache_max_entries,
            "maximum_bytes": limits.python_cache_max_bytes,
            "maximum_queries": limits.python_cache_max_queries,
            "maximum_depth": limits.python_cache_max_depth,
            "cleanup_timeout_seconds": float(limits.python_cache_cleanup_timeout_seconds),
            "monitor_interval_seconds": float(limits.python_cache_monitor_interval_seconds),
            "maximum_samples": limits.python_cache_max_samples,
        },
        "observed": {"entries": 0, "bytes": 0, "queries": 0, "maximum_depth": 0},
        "monitor": {
            "method": "bounded_periodic_sampling", "samples": 0,
            "requested_interval_seconds": float(limits.python_cache_monitor_interval_seconds),
            "maximum_samples": limits.python_cache_max_samples,
            "last_sample_offset_seconds": 0.0, "violation": None,
            "detection_guarantee": "sampled_only_no_between_sample_guarantee",
        },
        "cleanup": {
            "attempted": False, "cleaned": False, "result": "not_started",
            "duration_seconds": 0.0, "deadline_exceeded": False,
            "residual_state": "not_measured", "causes": [],
        },
        "creation": {"stage": "not_started", "completed": False, "failure_stage": None},
        "descriptor_events": [],
        "topology_evidence": {
            "observation_count": 0, "pair_count": 0,
            "stable_pairs": 0, "persistent_pairs": 0,
            "budget_exhausted_pairs": 0,
            "monitor_samples": 0, "event_count": 0,
        },
        "initial": {"parent": None, "container": None, "cache": None},
        "final": {"parent": None, "container": None, "cache": None},
        "receipt_sha256": None,
        "_container_name": container, "_cache_name": cache_name, "_path": path,
    }
    return payload


@dataclass
class _PythonCacheHandle:
    path: Path
    parent_fd: int
    container_fd: int
    cache_fd: int
    container_name: str
    cache_name: str
    parent_identity: dict[str, int]
    container_identity: dict[str, int]
    cache_identity: dict[str, int]


def _new_python_cache(root: Path, receipt: dict[str, Any]) -> _PythonCacheHandle:
    """Create a descriptor-bound cache inside a unique private /tmp container."""
    flags = os.O_RDONLY | os.O_DIRECTORY | getattr(os, "O_NOFOLLOW", 0)
    receipt["creation"]["stage"] = "parent_open"
    parent_fd = os.open("/tmp", flags)
    container_fd = cache_fd = -1
    try:
        parent_stat = os.fstat(parent_fd)
        receipt["creation"]["stage"] = "parent_opened"
        _cache_event(receipt, stage="creation", action="parent_opened",
                     child_name="/tmp", parent_after=_identity(parent_stat))
        if not stat.S_ISDIR(parent_stat.st_mode):
            raise RuntimeError("fixed Python cache parent is not a directory")
        receipt["creation"]["stage"] = "container_mkdir"
        parent_before_container = _identity(os.fstat(parent_fd))
        os.mkdir(receipt["_container_name"], 0o700, dir_fd=parent_fd)
        container_fd = os.open(receipt["_container_name"], flags, dir_fd=parent_fd)
        container_stat = os.fstat(container_fd)
        receipt["creation"]["stage"] = "container_created"
        _cache_event(receipt, stage="creation", action="child_created",
                     child_name=receipt["_container_name"],
                     parent_before=parent_before_container,
                     parent_after=_identity(os.fstat(parent_fd)),
                     child_after=_identity(container_stat),
                     detail={"object": "container"})
        if (not _same_object(container_stat, _identity(container_stat))
                or stat.S_IMODE(container_stat.st_mode) != 0o700
                or container_stat.st_uid != os.geteuid()):
            raise RuntimeError("private Python cache container is unsafe")
        receipt["creation"]["stage"] = "cache_mkdir"
        parent_before_cache = _identity(os.fstat(container_fd))
        os.mkdir(receipt["_cache_name"], 0o700, dir_fd=container_fd)
        cache_fd = os.open(receipt["_cache_name"], flags, dir_fd=container_fd)
        cache_stat = os.fstat(cache_fd)
        receipt["creation"]["stage"] = "cache_created"
        _cache_event(receipt, stage="creation", action="child_created",
                     child_name=receipt["_cache_name"],
                     parent_before=parent_before_cache,
                     parent_after=_identity(os.fstat(container_fd)),
                     child_after=_identity(cache_stat),
                     detail={"object": "cache"})
        if (stat.S_IMODE(cache_stat.st_mode) != 0o700
                or cache_stat.st_uid != os.geteuid()):
            raise RuntimeError("task Python cache is unsafe")
        path = Path(receipt["_path"])
        if path.is_relative_to(root):
            raise RuntimeError("task Python cache is inside the trusted checkout")
        receipt["initial"] = {
            "parent": _identity(parent_stat), "container": _identity(container_stat),
            "cache": _identity(cache_stat),
        }
        # Seed the topology state from the descriptor-created empty cache.  Any
        # later baseline advancement must therefore be justified by a retained
        # stable topology pair rather than by silently accepting the first
        # monitor snapshot after the Python child has started writing.
        receipt["_topology_snapshot"] = {
            receipt["_cache_name"]: {
                "identity": _identity(cache_stat),
                "depth": 0,
                "directories": 0,
                "children": [],
            },
        }
        receipt["creation"].update(stage="completed", completed=True)
        return _PythonCacheHandle(
            path, parent_fd, container_fd, cache_fd,
            receipt["_container_name"], receipt["_cache_name"],
            _identity(parent_stat), _identity(container_stat), _identity(cache_stat),
        )
    except Exception:
        # Every partial creation stage is rolled back through retained descriptors.
        started = time.monotonic()
        cleanup = receipt["cleanup"]
        failure_stage = receipt["creation"]["stage"]
        receipt["creation"].update(failure_stage=failure_stage, completed=False)
        cleanup["attempted"] = True
        cleanup["result"] = "creation_failed"
        cleanup["causes"] = ["creation_failed"]
        failed_child = (receipt["_cache_name"] if failure_stage.startswith("cache")
                        else receipt["_container_name"] if failure_stage.startswith("container")
                        else "/tmp")
        _cache_event(receipt, stage="creation", action="creation_failed",
                     child_name=failed_child,
                     parent_after=_identity(os.fstat(parent_fd)) if parent_fd >= 0 else None,
                     detail={"failure_stage": failure_stage})
        try:
            if cache_fd >= 0:
                os.close(cache_fd); cache_fd = -1
            if container_fd >= 0:
                try:
                    os.rmdir(receipt["_cache_name"], dir_fd=container_fd)
                except FileNotFoundError:
                    pass
                os.close(container_fd); container_fd = -1
            if parent_fd >= 0:
                try:
                    os.rmdir(receipt["_container_name"], dir_fd=parent_fd)
                except FileNotFoundError:
                    pass
                receipt["final"]["parent"] = _identity(os.fstat(parent_fd))
        except OSError:
            cleanup["result"] = "interrupted"
        finally:
            for fd in (cache_fd, container_fd, parent_fd):
                if fd >= 0:
                    try:
                        os.close(fd)
                    except OSError:
                        pass
            cleanup["duration_seconds"] = time.monotonic() - started
            residual = os.path.lexists(Path("/tmp") / receipt["_container_name"])
            cleanup["residual_state"] = "present" if residual else "none"
            cleanup["cleaned"] = not residual
            _cache_event(
                receipt, stage="cleanup", action="cleanup_completed",
                child_name=receipt["_container_name"],
                parent_after=receipt["final"]["parent"],
                detail={"attempted": True, "cleaned": cleanup["cleaned"],
                        "residual_state": cleanup["residual_state"]},
            )
        raise


def _sample_python_cache(handle: _PythonCacheHandle, receipt: dict[str, Any],
                         limits: WorkLimits, started: float) -> str | None:
    """Boundedly sample exact child tuples; retry one authenticated topology pair."""
    monitor = receipt["monitor"]
    if monitor["samples"] >= limits.python_cache_max_samples:
        return "sample_limit"
    monitor["samples"] += 1
    sample_number = monitor["samples"]
    monitor["last_sample_offset_seconds"] = max(0.0, time.monotonic() - started)
    observed = receipt["observed"]
    current_entries = current_bytes = current_depth = 0
    current_topology: dict[str, dict[str, Any]] = {}
    # The process deadline and the descriptor proof deadline are distinct. A
    # timed-out child is already terminated before the final sample, but its
    # legitimate cache growth still needs one bounded closure pass so cleanup
    # cannot mask the public timed_out terminal status.
    retry_deadline = time.monotonic() + 0.05

    def commit_observed() -> None:
        observed["entries"] = max(observed["entries"], current_entries)
        observed["bytes"] = max(observed["bytes"], current_bytes)
        observed["maximum_depth"] = max(observed["maximum_depth"], current_depth)

    def query() -> None:
        observed["queries"] += 1
        if observed["queries"] > limits.python_cache_max_queries:
            raise OverflowError("query_limit")

    def retry_query() -> None:
        query()
        if time.monotonic() > retry_deadline:
            raise TimeoutError("topology_retry_deadline")

    def exact_named(parent_fd: int, name: str, fd: int,
                    expected: dict[str, int]) -> os.stat_result:
        """Bind an opened directory to its exact name and immutable identity.

        The evolving nlink field is deliberately excluded here.  The subsequent
        descriptor walk and close_cross_sample_topology must prove any nlink
        transition from exact repository-backed child tuples before the baseline
        can advance.
        """
        query()
        linked = os.stat(name, dir_fd=parent_fd, follow_symlinks=False)
        opened = os.fstat(fd)
        linked_identity = _identity(linked)
        if (not _same_immutable_directory_identity(opened, linked_identity)
                or not _same_immutable_directory_identity(opened, expected)):
            raise RuntimeError("identity_changed")
        return opened

    def exact_child(parent_fd: int, name: str,
                    expected: list[Any]) -> list[Any]:
        retry_query()
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
        if expected[1] == "directory":
            flags |= os.O_DIRECTORY
        child_fd = os.open(name, flags, dir_fd=parent_fd)
        try:
            opened = os.fstat(child_fd)
            actual = _cache_child_tuple(name, opened)
            if actual != expected:
                raise RuntimeError("identity_changed")
            return actual
        finally:
            os.close(child_fd)

    def exact_walked_directory_child(
        parent_fd: int, name: str, initial: list[Any],
        walked_identity: dict[str, int], walked_directories: int,
    ) -> list[Any]:
        """Close a directory tuple after its recursive descriptor walk.

        The supervised writer may add a child directory while that descriptor
        is being walked, so the tuple captured in its parent can legitimately
        advance in nlink/size.  Accept only the exact immutable inode plus the
        nlink derived by the completed child snapshot.  Any later mutation,
        substitution, shrink, or unobserved descendant is rejected.
        """
        retry_query()
        child_fd = os.open(
            name,
            os.O_RDONLY | os.O_DIRECTORY | getattr(os, "O_NOFOLLOW", 0),
            dir_fd=parent_fd,
        )
        try:
            actual = _cache_child_tuple(name, os.fstat(child_fd))
        finally:
            os.close(child_fd)
        stable = [
            walked_identity[key]
            for key in ("dev", "ino", "uid", "gid", "mode")
        ]
        if (actual[:7] != initial[:7]
                or actual[2:7] != stable
                or actual[7] != walked_identity["nlink"]
                or actual[7] != 2 + walked_directories
                or actual[7] < initial[7]
                or actual[8] < initial[8]):
            raise RuntimeError("identity_changed")
        return actual

    def exact_growing_file_child(
        parent_fd: int, name: str, initial: list[Any],
    ) -> list[Any]:
        """Bind one opened pyc inode while allowing only monotonic byte growth."""
        retry_query()
        child_fd = os.open(
            name, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0), dir_fd=parent_fd
        )
        try:
            actual = _cache_child_tuple(name, os.fstat(child_fd))
        finally:
            os.close(child_fd)
        if (actual[:8] != initial[:8] or actual[8] < initial[8]
                or actual[1] != "file" or actual[7] != 1):
            raise RuntimeError("identity_changed")
        return actual

    def scan_children(fd: int) -> list[list[Any]]:
        retry_query()
        with os.scandir(os.dup(fd)) as iterator:
            names = sorted(entry.name for entry in iterator)
        rows: list[list[Any]] = []
        for name in names:
            retry_query()
            linked = os.stat(name, dir_fd=fd, follow_symlinks=False)
            row = _cache_child_tuple(name, linked)
            if row[1] not in {"directory", "file"}:
                raise PermissionError("unsafe_type")
            if linked.st_uid != os.geteuid() or linked.st_gid != os.getegid():
                raise PermissionError("unsafe_mode_or_owner")
            if row[6] & 0o022:
                raise PermissionError("unsafe_mode_or_owner")
            if row[1] == "file" and linked.st_nlink != 1:
                raise PermissionError("hard_link")
            exact_child(fd, name, row)
            rows.append(row)
        return rows

    def growth_provenance(relative: str, before: list[list[Any]],
                          after: list[list[Any]]) -> str:
        """Classify only monotonic growth of the supervised Python cache.

        A Python writer may extend an already observed .pyc file or add descendants
        below an already observed directory between samples.  Preserve the exact
        object identity fields while allowing only monotonic size/nlink evolution;
        a rename, inode substitution, shrink, or unrelated child remains
        unattributed and fails closed.
        """
        left = {row[0]: row for row in before}
        right = {row[0]: row for row in after}
        repository_binding = receipt["repository_directory_binding"]
        repository_directories = set(repository_binding["directories"])
        repository_paths = set(repository_binding["paths"])
        repository_prefix = receipt.get("_repository_cache_root_prefix", "")

        def repository_projection(path: str) -> tuple[str, str | None]:
            """Map one cache-relative directory to the exact checkout tree."""
            if not _canonical_relative_path(path) or not repository_prefix:
                return "outside_repository", None
            if path == repository_prefix:
                return "repository_root", "."
            if repository_prefix.startswith(path + "/"):
                return "repository_ancestor", "."
            if path.startswith(repository_prefix + "/"):
                relative_path = path[len(repository_prefix) + 1:]
                if (relative_path in repository_directories
                        and _canonical_relative_path(relative_path)):
                    return "repository_directory", relative_path
            return "outside_repository", None

        def allowed_directory(name: str) -> bool:
            if (not name or "/" in name or "\\" in name
                    or _has_forbidden_path_codepoint(name)):
                return False
            candidate = f"{relative}/{name}"
            relation, repository_relative = repository_projection(candidate)
            return relation in {
                "repository_ancestor", "repository_root", "repository_directory",
            } and repository_relative is not None

        def allowed_pyc(name: str) -> bool:
            if (not name.endswith(".pyc") or "/" in name or "\\" in name
                    or _has_forbidden_path_codepoint(name)):
                return False
            relation, repository_relative = repository_projection(relative)
            if relation not in {"repository_root", "repository_directory"}:
                return False
            match = re.fullmatch(r"(.+)\.cpython-[0-9]+(?:\.opt-[0-9]+)?\.pyc", name)
            if match is None:
                return False
            source = match.group(1) + ".py"
            candidate = source if repository_relative == "." else (
                repository_relative + "/" + source
            )
            return candidate in repository_paths

        def continued(name: str, old: list[Any], new: list[Any]) -> bool:
            if old[:7] != new[:7]:
                return False
            if old[1] == "file":
                return (allowed_pyc(name) and old[7] == new[7] == 1
                        and new[8] >= old[8])
            return (allowed_directory(name) and new[7] >= old[7]
                    and new[8] >= old[8])

        renamed = _cpython_atomic_cache_rename(left, right)
        if renamed is not None and not allowed_pyc(renamed[1]):
            return "unattributed_or_substituted"
        renamed_from = renamed[0] if renamed else None
        if any(name != renamed_from
               and (name not in right or not continued(name, row, right[name]))
               for name, row in left.items()):
            return "unattributed_or_substituted"
        added = sorted(
            name for name in set(right) - set(left)
            if renamed is None or name != renamed[1]
        )
        if any(
            not (right[name][1] == "file" and allowed_pyc(name)
                 and right[name][7] == 1)
            and not (right[name][1] == "directory" and allowed_directory(name))
            for name in added
        ):
            return "unattributed_or_substituted"
        # An ancestor can change only through the nlink/size fields of an
        # already-bound child while the direct additions occur farther down the
        # same descriptor-walked subtree.  Accept that monotonic continuation
        # here; close_cross_sample_topology still evaluates the descendant's
        # exact direct transition, so an external name, removal, substitution,
        # shrink, or persistent mutation cannot hide behind the ancestor.
        if not added and before == after:
            return "unattributed_or_substituted"
        return "supervised_task_cache_growth"

    def event_row(*, attempt: int, relative: str,
                  before: dict[str, int], after: dict[str, int],
                  depth: int, directories: int, consistent: bool,
                  outcome: str, queries_before: int, queries_after: int,
                  children_before: list[list[Any]],
                  children_after: list[list[Any]],
                  provenance: str,
                  ancestry: list[dict[str, Any]]) -> dict[str, Any]:
        repository_prefix = receipt["_repository_cache_root_prefix"]
        repository_directories = set(
            receipt["repository_directory_binding"]["directories"]
        )
        if relative == repository_prefix:
            repository_relation, repository_relative = "repository_root", "."
        elif repository_prefix.startswith(relative + "/"):
            repository_relation, repository_relative = "repository_ancestor", "."
        elif relative.startswith(repository_prefix + "/"):
            repository_relative = relative[len(repository_prefix) + 1:]
            repository_relation = (
                "repository_directory"
                if repository_relative in repository_directories
                else "outside_repository"
            )
            if repository_relation == "outside_repository":
                repository_relative = None
        else:
            repository_relation, repository_relative = "outside_repository", None
        frozen_ancestry = json.loads(_canonical(ancestry))
        if (not frozen_ancestry
                or frozen_ancestry[-1]["cache_relative_path"] != relative):
            raise RuntimeError("descriptor_ancestry_mismatch")
        frozen_ancestry[-1]["identity"] = dict(before)
        pair_index = receipt["topology_evidence"]["pair_count"]
        observation_index = pair_index * 2 + attempt - 1
        detail = {
            "attempt": attempt,
            "observation_index": observation_index,
            "pair_index": pair_index,
            "cache_relative_path": relative,
            "path_sha256": sha256(relative.encode()).hexdigest(),
            "descriptor_ancestry": frozen_ancestry,
            "ancestry_sha256": _hash(frozen_ancestry),
            "parent_cache_relative_path": (
                frozen_ancestry[-2]["cache_relative_path"]
                if len(frozen_ancestry) > 1 else None
            ),
            "repository_relative_path": repository_relative,
            "repository_relation": repository_relation,
            "depth": depth,
            "directories": directories,
            "nlink": after["nlink"],
            "consistent": consistent,
            "outcome": outcome,
            "queries_before": queries_before,
            "queries_after": queries_after,
            "monitor_sample": sample_number,
            "maximum_queries": limits.python_cache_max_queries,
            "maximum_depth": limits.python_cache_max_depth,
            "children_before": children_before,
            "children_after": children_after,
            "growth_provenance": provenance,
            "repository_directory_binding_sha256":
                receipt["repository_directory_binding"]["binding_sha256"],
        }
        detail["sample_id"] = _topology_sample_id(
            receipt["task_id_sha256"], detail, before, after
        )
        return {
            "attempt": attempt, "relative": relative,
            "before": before, "after": after, "detail": detail,
        }

    def append_pair(first: dict[str, Any], second: dict[str, Any]) -> None:
        # Reserve monitor_violation plus cache/container removal and completion.
        if len(receipt["descriptor_events"]) > 250:
            raise OverflowError("sample_limit")
        topology = receipt["topology_evidence"]
        topology["observation_count"] += 2
        topology["pair_count"] += 1
        outcome = second["detail"]["outcome"]
        if outcome == "stable":
            topology["stable_pairs"] += 1
        elif outcome == "persistent":
            topology["persistent_pairs"] += 1
        elif outcome == "budget_exhausted":
            topology["budget_exhausted_pairs"] += 1
        else:
            raise RuntimeError("invalid_topology_pair_outcome")
        for row in (first, second):
            _cache_event(
                receipt, stage="runtime", action="topology_observation",
                child_name=handle.cache_name,
                child_before=row["before"], child_after=row["after"],
                detail=row["detail"],
            )

    def stable_snapshot(
        fd: int, depth: int, relative: str
    ) -> tuple[int, int, int, dict[str, int], dict[str, int], int,
               list[list[Any]], list[list[Any]]]:
        nonlocal current_entries, current_bytes, current_depth
        retry_query()
        current_depth = max(current_depth, depth)
        if depth > limits.python_cache_max_depth:
            raise OverflowError("depth_limit")
        before = os.fstat(fd)
        with os.scandir(os.dup(fd)) as iterator:
            entries = sorted(list(iterator), key=lambda item: item.name)
        count = total = directories = 0
        maximum_depth = depth
        children_before: list[list[Any]] = []
        for entry in entries:
            retry_query()
            info = entry.stat(follow_symlinks=False)
            row = _cache_child_tuple(entry.name, info)
            children_before.append(row)
            count += 1
            mode = row[6]
            if info.st_uid != os.geteuid() or info.st_gid != os.getegid() or mode & 0o022:
                raise PermissionError("unsafe_mode_or_owner")
            if row[1] not in {"directory", "file"}:
                raise PermissionError("unsafe_type")
            if row[1] == "file":
                if info.st_nlink != 1:
                    raise PermissionError("hard_link")
                total += info.st_size
                row = exact_growing_file_child(fd, entry.name, row)
                children_before[-1] = row
            else:
                directories += 1
                child_fd = os.open(
                    entry.name,
                    os.O_RDONLY | os.O_DIRECTORY | getattr(os, "O_NOFOLLOW", 0),
                    dir_fd=fd,
                )
                try:
                    child = os.fstat(child_fd)
                    opened_row = _cache_child_tuple(entry.name, child)
                    if (opened_row[:7] != row[:7]
                            or opened_row[7] < row[7]
                            or opened_row[8] < row[8]):
                        raise RuntimeError("identity_changed")
                    row = opened_row
                    children_before[-1] = row
                    child_result = stable_snapshot(
                        child_fd, depth + 1, relative + "/" + entry.name
                    )
                    child_count, child_bytes, child_depth = child_result[:3]
                    count += child_count
                    total += child_bytes
                    maximum_depth = max(maximum_depth, child_depth)
                    exact_walked_directory_child(
                        fd, entry.name, row, child_result[4], child_result[5]
                    )
                finally:
                    os.close(child_fd)
            if count > limits.python_cache_max_entries:
                current_entries = max(current_entries, count)
                current_bytes = max(current_bytes, total)
                raise OverflowError("entry_limit")
            if total > limits.python_cache_max_bytes:
                current_entries = max(current_entries, count)
                current_bytes = max(current_bytes, total)
                raise OverflowError("byte_limit")
        children_after = scan_children(fd)
        retry_query()
        after = os.fstat(fd)
        before_id, after_id = _identity(before), _identity(after)
        if any(before_id[key] != after_id[key]
               for key in ("dev", "ino", "uid", "gid", "mode")):
            raise RuntimeError("identity_changed")
        return (
            count, total, maximum_depth, before_id, after_id, directories,
            children_before, children_after,
        )

    def walk(fd: int, depth: int, relative: str,
             ancestors: tuple[dict[str, Any], ...] = (),
             parent_child: list[Any] | None = None) -> tuple[int, int]:
        nonlocal current_entries, current_bytes, current_depth
        query()
        if depth > limits.python_cache_max_depth:
            raise OverflowError("depth_limit")
        entry_base, byte_base, depth_base = (
            current_entries, current_bytes, current_depth
        )
        current_depth = max(current_depth, depth)
        directory_before = os.fstat(fd)
        current_ancestry = list(ancestors) + [{
            "depth": depth,
            "cache_relative_path": relative,
            "path_sha256": sha256(relative.encode()).hexdigest(),
            "parent_index": depth - 1 if depth else None,
            "parent_child": parent_child,
            "identity": _identity(directory_before),
        }]
        q_before = observed["queries"]
        with os.scandir(os.dup(fd)) as iterator:
            entries = sorted(list(iterator), key=lambda item: item.name)
        directories = 0
        children_before: list[list[Any]] = []
        for entry in entries:
            query()
            info = entry.stat(follow_symlinks=False)
            row = _cache_child_tuple(entry.name, info)
            children_before.append(row)
            current_entries += 1
            mode = row[6]
            if info.st_uid != os.geteuid() or info.st_gid != os.getegid() or mode & 0o022:
                raise PermissionError("unsafe_mode_or_owner")
            if row[1] not in {"directory", "file"}:
                raise PermissionError("unsafe_type")
            if row[1] == "file":
                if info.st_nlink != 1:
                    raise PermissionError("hard_link")
                current_bytes += info.st_size
                row = exact_growing_file_child(fd, entry.name, row)
                children_before[-1] = row
            else:
                directories += 1
                child_fd = os.open(
                    entry.name,
                    os.O_RDONLY | os.O_DIRECTORY | getattr(os, "O_NOFOLLOW", 0),
                    dir_fd=fd,
                )
                try:
                    child = os.fstat(child_fd)
                    opened_row = _cache_child_tuple(entry.name, child)
                    if (opened_row[:7] != row[:7]
                            or opened_row[7] < row[7]
                            or opened_row[8] < row[8]):
                        raise RuntimeError("identity_changed")
                    row = opened_row
                    children_before[-1] = row
                    child_relative = relative + "/" + entry.name
                    walk(
                        child_fd, depth + 1, child_relative,
                        tuple(current_ancestry), row,
                    )
                    walked = current_topology.get(child_relative)
                    if walked is None:
                        raise RuntimeError("identity_changed")
                    exact_walked_directory_child(
                        fd, entry.name, row,
                        walked["identity"], walked["directories"],
                    )
                finally:
                    os.close(child_fd)
            if current_entries > limits.python_cache_max_entries:
                raise OverflowError("entry_limit")
            if current_bytes > limits.python_cache_max_bytes:
                raise OverflowError("byte_limit")
        children_after = scan_children(fd)
        query()
        directory_after = os.fstat(fd)
        first_before, first_after = _identity(directory_before), _identity(directory_after)
        stable_parent = all(
            first_before[key] == first_after[key]
            for key in ("dev", "ino", "uid", "gid", "mode")
        )
        exact_children = children_before == children_after
        exact_nlink = directory_after.st_nlink == 2 + directories
        if stable_parent and exact_children and exact_nlink:
            current_topology[relative] = {
                "identity": first_after,
                "depth": depth,
                "directories": directories,
                "children": children_after,
                "descriptor_ancestry": current_ancestry,
            }
            return current_entries, current_bytes
        if not stable_parent:
            raise RuntimeError("identity_changed")

        provenance = growth_provenance(relative, children_before, children_after)
        first = event_row(
            attempt=1, relative=relative, before=first_before, after=first_after,
            depth=depth, directories=directories, consistent=False,
            outcome="unstable", queries_before=q_before,
            queries_after=observed["queries"],
            children_before=children_before, children_after=children_after,
            provenance=provenance, ancestry=current_ancestry,
        )
        if len(receipt["descriptor_events"]) > 250:
            raise OverflowError("sample_limit")
        if time.monotonic() > retry_deadline:
            second = event_row(
                attempt=2, relative=relative, before=first_after, after=first_after,
                depth=depth, directories=len([
                    row for row in children_after if row[1] == "directory"
                ]), consistent=False, outcome="budget_exhausted",
                queries_before=observed["queries"], queries_after=observed["queries"],
                children_before=children_after, children_after=children_after,
                provenance=provenance, ancestry=current_ancestry,
            )
            append_pair(first, second)
            raise RuntimeError("nlink_changed")
        try:
            result = stable_snapshot(fd, depth, relative)
            (retry_entries, retry_bytes, retry_depth, second_before,
             second_after, second_directories,
             second_children_before, second_children_after) = result
            accepted = _stable_directory_nlink_retry(
                first_before, first_after, directories,
                second_before, second_after, second_directories,
                budget_available=time.monotonic() <= retry_deadline,
                first_children_before=children_before,
                first_children_after=children_after,
                second_children_before=second_children_before,
                second_children_after=second_children_after,
                growth_provenance=provenance,
            )
            second = event_row(
                attempt=2, relative=relative, before=second_before,
                after=second_after, depth=depth,
                directories=second_directories, consistent=accepted,
                outcome="stable" if accepted else "persistent",
                queries_before=first["detail"]["queries_after"],
                queries_after=observed["queries"],
                children_before=second_children_before,
                children_after=second_children_after,
                provenance=provenance, ancestry=current_ancestry,
            )
            append_pair(first, second)
            if not accepted:
                raise RuntimeError("nlink_changed")
        except (OverflowError, TimeoutError) as exc:
            second = event_row(
                attempt=2, relative=relative, before=first_after, after=first_after,
                depth=depth, directories=len([
                    row for row in children_after if row[1] == "directory"
                ]), consistent=False, outcome="budget_exhausted",
                queries_before=first["detail"]["queries_after"],
                queries_after=observed["queries"],
                children_before=children_after, children_after=children_after,
                provenance=provenance, ancestry=current_ancestry,
            )
            append_pair(first, second)
            if isinstance(exc, OverflowError):
                raise
            raise RuntimeError("nlink_changed") from exc
        except (PermissionError, RuntimeError, OSError):
            if not any(
                event["action"] == "topology_observation"
                and event["detail"].get("sample_id") == first["detail"]["sample_id"]
                for event in receipt["descriptor_events"]
            ):
                second = event_row(
                    attempt=2, relative=relative, before=first_after,
                    after=first_after, depth=depth,
                    directories=len([
                        row for row in children_after if row[1] == "directory"
                    ]), consistent=False, outcome="persistent",
                    queries_before=first["detail"]["queries_after"],
                    queries_after=observed["queries"],
                    children_before=children_after,
                    children_after=children_after,
                    provenance=provenance, ancestry=current_ancestry,
                )
                append_pair(first, second)
            raise
        current_entries = entry_base + retry_entries
        current_bytes = byte_base + retry_bytes
        current_depth = max(depth_base, retry_depth)
        current_topology[relative] = {
            "identity": second_after,
            "depth": depth,
            "directories": second_directories,
            "children": second_children_after,
            "descriptor_ancestry": current_ancestry,
        }
        return current_entries, current_bytes

    def close_cross_sample_topology() -> bool:
        """Close one full descriptor snapshot against its predecessor.

        A live supervised writer can add a repository-backed descendant after
        its parent was visited but before the full depth-first walk finishes.
        That yields a transient missing/new-path discontinuity even though a
        second complete walk is stable.  Return ``False`` only for that whole-
        snapshot discontinuity so the caller can perform exactly one bounded
        full retry.  Identity, child-tuple and provenance failures still raise
        immediately and therefore cannot be retried into acceptance.
        """
        previous = receipt.get("_topology_snapshot")
        if previous is None:
            receipt["_topology_snapshot"] = current_topology
            return True
        if not isinstance(previous, dict):
            raise RuntimeError("identity_changed")
        for relative in sorted(set(previous) & set(current_topology)):
            old = previous[relative]
            new = current_topology[relative]
            old_children = old.get("children")
            new_children = new.get("children")
            if old_children == new_children:
                continue
            provenance = growth_provenance(relative, old_children, new_children)
            if provenance != "supervised_task_cache_growth":
                # A supervised writer may create an empty file and fill it
                # between adjacent 10-ms monitor samples.  Before classifying
                # that otherwise-unattributed name as an identity attack, make
                # one descriptor-relative bounded traversal.  If the write has
                # crossed a resource ceiling, stable_snapshot raises the exact
                # resource violation; otherwise the unattributed addition is
                # still rejected below.  This does not authenticate the name or
                # widen the explicit between-sample blind window.
                stable_snapshot(handle.cache_fd, 0, handle.cache_name)
            before_id = old.get("identity")
            after_id = new.get("identity")
            if (not _valid_cache_child_tuples(old_children)
                    or not _valid_cache_child_tuples(new_children)
                    or not isinstance(before_id, dict)
                    or not isinstance(after_id, dict)):
                raise RuntimeError("identity_changed")
            q = observed["queries"]
            first = event_row(
                attempt=1, relative=relative, before=before_id, after=after_id,
                depth=new["depth"], directories=new["directories"],
                consistent=False, outcome="unstable",
                queries_before=q, queries_after=q,
                children_before=old_children, children_after=new_children,
                provenance=provenance,
                ancestry=new["descriptor_ancestry"],
            )
            accepted = _stable_directory_nlink_retry(
                before_id, after_id, old["directories"],
                after_id, after_id, new["directories"],
                first_children_before=old_children,
                first_children_after=new_children,
                second_children_before=new_children,
                second_children_after=new_children,
                growth_provenance=provenance,
            )
            second = event_row(
                attempt=2, relative=relative, before=after_id, after=after_id,
                depth=new["depth"], directories=new["directories"],
                consistent=accepted,
                outcome="stable" if accepted else "persistent",
                queries_before=q, queries_after=q,
                children_before=new_children, children_after=new_children,
                provenance=provenance,
                ancestry=new["descriptor_ancestry"],
            )
            append_pair(first, second)
            if not accepted:
                raise RuntimeError("identity_changed")
        # Removing an observed directory or adding a new descendant without a
        # parent tuple transition is a closed-world discontinuity.
        missing = set(previous) - set(current_topology)
        new_paths = set(current_topology) - set(previous)
        allowed_new_paths: set[str] = set()
        # Close the whole newly observed descendant chain, not only its first
        # directory.  Each step must be an exact directory tuple in its
        # descriptor-sampled parent, and the chain must anchor in a parent that
        # existed in the authenticated prior snapshot.  This admits Python's
        # monotonic cache layout creation while an unanchored insertion,
        # substitution, removal, or persistent mutation still fails closed.
        unresolved = set(new_paths)
        while unresolved:
            progressed = False
            for relative in sorted(unresolved):
                parent = relative.rsplit("/", 1)[0]
                parent_new = current_topology.get(parent)
                leaf = relative.rsplit("/", 1)[-1]
                if parent_new is None or (
                    parent not in previous and parent not in allowed_new_paths
                ):
                    continue
                new_map = {row[0]: row for row in parent_new["children"]}
                old_map = {
                    row[0]: row
                    for row in previous.get(parent, {}).get("children", [])
                }
                row = new_map.get(leaf)
                if row is None or row[1] != "directory":
                    continue
                if (parent in previous and leaf in old_map
                        and old_map[leaf] != row):
                    continue
                allowed_new_paths.add(relative)
                unresolved.remove(relative)
                progressed = True
            if not progressed:
                break
        if missing or new_paths - allowed_new_paths:
            return False
        receipt["_topology_snapshot"] = current_topology
        return True

    try:
        parent = os.fstat(handle.parent_fd)
        linked_parent = os.lstat("/tmp")
        if not _same_parent_object(parent, _identity(linked_parent)):
            raise RuntimeError("parent_identity_changed")
        container = exact_named(
            handle.parent_fd, handle.container_name, handle.container_fd,
            handle.container_identity,
        )
        cache = exact_named(
            handle.container_fd, handle.cache_name, handle.cache_fd,
            handle.cache_identity,
        )
        for item in (container, cache):
            if (stat.S_IMODE(item.st_mode) != 0o700 or item.st_uid != os.geteuid()
                    or item.st_gid != os.getegid()):
                raise PermissionError("private_root_metadata")
        walk(handle.cache_fd, 0, handle.cache_name)
        if not close_cross_sample_topology():
            # One complete retry closes a traversal-order race.  It does not
            # widen the trust boundary: every descriptor/path/tuple is sampled
            # again and the same immutable prior snapshot remains authoritative.
            current_entries = current_bytes = current_depth = 0
            current_topology = {}
            walk(handle.cache_fd, 0, handle.cache_name)
            if not close_cross_sample_topology():
                raise RuntimeError("identity_changed")
        root_snapshot = current_topology.get(handle.cache_name)
        if root_snapshot is None:
            raise RuntimeError("identity_changed")
        # Advance exactly the cache-root nlink baseline after the descriptor
        # topology closure succeeds.  Stable identity fields remain immutable;
        # the root nlink is derived from the exact authenticated directory
        # tuples.  Cleanup and the next monitor sample use this new baseline.
        advanced = root_snapshot["identity"]
        if (any(advanced[key] != handle.cache_identity[key]
                for key in ("dev", "ino", "uid", "gid", "mode"))
                or advanced["nlink"] != 2 + root_snapshot["directories"]):
            raise RuntimeError("identity_changed")
        handle.cache_identity = dict(advanced)
        # One bounded full retry closes a real writer's monotonic final growth
        # without accepting a new external child or an identity substitution.
        # The retry is derived only from descriptor observations; no caller flag
        # authenticates it. A second change remains a fail-closed violation.
        final_children = scan_children(handle.cache_fd)
        root_snapshot = current_topology.get(handle.cache_name)
        if root_snapshot is None:
            raise RuntimeError("identity_changed")
        if final_children != root_snapshot["children"]:
            if growth_provenance(
                handle.cache_name, root_snapshot["children"], final_children
            ) != "supervised_task_cache_growth":
                # Close the same race as cross-sample comparison: a writer can
                # cross a byte/entry ceiling between the root walk and this
                # final child scan.  Re-sample before classifying the otherwise
                # unattributed name so a real resource breach retains its exact
                # measured counters in the public receipt.
                stable_snapshot(handle.cache_fd, 0, handle.cache_name)
                raise RuntimeError("identity_changed")
            current_entries = current_bytes = current_depth = 0
            current_topology = {}
            walk(handle.cache_fd, 0, handle.cache_name)
            if not close_cross_sample_topology():
                raise RuntimeError("identity_changed")
            final_children = scan_children(handle.cache_fd)
            root_snapshot = current_topology.get(handle.cache_name)
            if (root_snapshot is None
                    or final_children != root_snapshot["children"]):
                raise RuntimeError("identity_changed")
            advanced = root_snapshot["identity"]
            if (any(advanced[key] != handle.cache_identity[key]
                    for key in ("dev", "ino", "uid", "gid", "mode"))
                    or advanced["nlink"] != 2 + root_snapshot["directories"]):
                raise RuntimeError("identity_changed")
            handle.cache_identity = dict(advanced)
        for row in final_children:
            exact_child(handle.cache_fd, row[0], row)
        cache_final = exact_named(
            handle.container_fd, handle.cache_name, handle.cache_fd,
            handle.cache_identity,
        )
        if any(
            getattr(cache_final, "st_" + key) != cache.__getattribute__("st_" + key)
            for key in ("dev", "ino", "uid", "gid", "mode")
        ):
            raise RuntimeError("identity_changed")
        query()
        with os.scandir(os.dup(handle.container_fd)) as iterator:
            container_entries = list(iterator)
        if len(container_entries) != 1:
            raise RuntimeError("container_nlink_changed")
        only = container_entries[0]
        query()
        only_info = only.stat(follow_symlinks=False)
        if (only.name != handle.cache_name
                or only_info.st_dev != cache.st_dev or only_info.st_ino != cache.st_ino
                or container.st_nlink not in (2, 3)):
            raise RuntimeError("container_nlink_changed")
        return None
    except OverflowError as exc:
        return str(exc)
    except PermissionError as exc:
        return str(exc)
    except OSError:
        return "identity_changed"
    except RuntimeError as exc:
        value = str(exc)
        return value if value in {
            "identity_changed", "parent_identity_changed", "nlink_changed",
            "container_nlink_changed",
        } else "identity_changed"
    finally:
        commit_observed()


_RESOURCE_MONITOR_VIOLATIONS = {
    "sample_limit", "query_limit", "depth_limit", "entry_limit", "byte_limit",
}
_UNSAFE_MONITOR_VIOLATIONS = {
    "unsafe_mode_or_owner", "unsafe_type", "hard_link",
}
_IDENTITY_MONITOR_VIOLATIONS = {
    "identity_changed", "parent_identity_changed", "nlink_changed",
    "container_nlink_changed", "private_root_metadata",
}


def _cache_monitor_result(violation: Any) -> str | None:
    """Map one closed monitor claim to its persistent causal result."""
    if violation is None:
        return None
    if violation in _RESOURCE_MONITOR_VIOLATIONS:
        return "resource_limit"
    if violation in _UNSAFE_MONITOR_VIOLATIONS:
        return "unsafe_entry"
    if violation in _IDENTITY_MONITOR_VIOLATIONS:
        return "identity_changed"
    return None


_CLEANUP_CAUSES = {
    "identity_changed", "unsafe_entry", "resource_limit", "deadline",
    "interrupted", "creation_failed", "unexpected_child", "residual_present",
}


def _same_parent_object(actual: os.stat_result, expected: dict[str, int]) -> bool:
    """Bind the shared parent without treating unrelated sibling nlinks as task state."""
    return (
        stat.S_ISDIR(actual.st_mode)
        and all(getattr(actual, "st_" + key) == expected[key]
                for key in ("dev", "ino", "uid", "gid"))
        and stat.S_IMODE(actual.st_mode) == expected["mode"]
    )


def _derived_cache_result(violation: Any, causes: Sequence[str]) -> str | None:
    """Derive the public result from sampled evidence plus descriptor cleanup causes."""
    if (not isinstance(causes, (list, tuple)) or len(set(causes)) != len(causes)
            or any(cause not in _CLEANUP_CAUSES for cause in causes)):
        return None
    monitor_result = _cache_monitor_result(violation)
    if violation is not None and monitor_result is None:
        return None
    cause_set = set(causes)
    # A sampled violation is evidence, not a substitute for the descriptor-owned
    # cause ledger.  Keeping the mapped class in both places makes the public
    # result mechanically derivable and rejects a caller that merely re-hashes a
    # receipt after deleting (or substituting) its causal evidence.
    if monitor_result is not None and monitor_result not in cause_set:
        return None
    candidates = set()
    if monitor_result is not None:
        candidates.add(monitor_result)
    if "creation_failed" in cause_set:
        candidates.add("creation_failed")
    if "deadline" in cause_set:
        candidates.add("deadline")
    if "interrupted" in cause_set:
        candidates.add("interrupted")
    if "unsafe_entry" in cause_set:
        candidates.add("unsafe_entry")
    if "resource_limit" in cause_set:
        candidates.add("resource_limit")
    if "identity_changed" in cause_set:
        candidates.add("identity_changed")
    if not candidates:
        return "clean"
    for value in (
        "creation_failed", "deadline", "interrupted", "unsafe_entry",
        "resource_limit", "identity_changed",
    ):
        if value in candidates:
            return value
    return None


def _verify_cache_event_ledger(cache: dict[str, Any], valid_identity: Any) -> list[str] | None:
    """Validate the closed descriptor-event chain and derive its only causal claims."""
    events = cache["descriptor_events"]
    creation = cache["creation"]
    if (not isinstance(events, list) or not 1 <= len(events) <= 256
            or not isinstance(creation, dict)
            or set(creation) != {"stage", "completed", "failure_stage"}
            or type(creation["completed"]) is not bool
            or not isinstance(creation["stage"], str)
            or (creation["failure_stage"] is not None
                and not isinstance(creation["failure_stage"], str))):
        return None
    container_name = (
        f".project-om-cachebox-{cache['task_id_sha256'][:12]}-{cache['instance_id']}"
    )
    cache_name = "cache-" + cache["cache_nonce"]
    binding = cache.get("repository_directory_binding")
    if not isinstance(binding, dict):
        return None
    checkout_path = binding.get("checkout_path")
    directories = binding.get("directories")
    if (not isinstance(checkout_path, str) or not isinstance(directories, list)):
        return None
    repository_prefix = cache_name + "/" + checkout_path.lstrip("/")
    directory_set = set(directories)

    def project_cache_path(value: Any) -> tuple[str, str | None] | None:
        if not _canonical_relative_path(value) or not value.startswith(cache_name):
            return None
        if value == repository_prefix:
            return "repository_root", "."
        if repository_prefix.startswith(value + "/"):
            return "repository_ancestor", "."
        if value.startswith(repository_prefix + "/"):
            relative = value[len(repository_prefix) + 1:]
            if relative in directory_set and _canonical_relative_path(relative):
                return "repository_directory", relative
        return "outside_repository", None

    def repository_backed_transition(
        detail: dict[str, Any], before_rows: dict[str, list[Any]],
        final_rows: dict[str, list[Any]],
    ) -> bool:
        projection = project_cache_path(detail.get("cache_relative_path"))
        if projection is None or projection[0] == "outside_repository":
            return False
        paths = set(binding.get("paths", ()))
        cache_relative = detail["cache_relative_path"]
        relation, repository_relative = projection

        def allowed_directory(name: str) -> bool:
            projected = project_cache_path(cache_relative + "/" + name)
            return projected is not None and projected[0] != "outside_repository"

        def allowed_pyc(name: str) -> bool:
            match = re.fullmatch(r"(.+)\.cpython-[0-9]+(?:\.opt-[0-9]+)?\.pyc", name)
            if match is None or relation not in {"repository_root", "repository_directory"}:
                return False
            source = match.group(1) + ".py"
            candidate = source if repository_relative == "." else (
                str(repository_relative) + "/" + source
            )
            return candidate in paths

        changed = {
            name for name in set(before_rows) | set(final_rows)
            if before_rows.get(name) != final_rows.get(name)
        }
        if not changed:
            return False
        atomic_publication = _cpython_atomic_cache_rename(
            before_rows, final_rows
        )
        if atomic_publication is not None:
            # Cycle 281 captured CPython replacing exactly one numeric-suffixed
            # temporary bytecode file with its canonical name.  The helper binds
            # the same inode and all retained metadata/size, and rejects any
            # additional or mixed change.  Source binding still comes only from
            # the repository-derived canonical .pyc name.
            return allowed_pyc(atomic_publication[1])
        for name in changed:
            row = final_rows.get(name)
            if row is None:
                return False
            if row[1] == "directory":
                if not allowed_directory(name):
                    return False
            elif row[1] == "file":
                if not allowed_pyc(name):
                    return False
            else:
                return False
        return True

    def valid_descriptor_ancestry(detail: dict[str, Any],
                                  event: dict[str, Any],
                                  observation_index: int) -> bool:
        ancestry = detail.get("descriptor_ancestry")
        if (not isinstance(ancestry, list) or not ancestry
                or len(ancestry) != detail.get("depth", -1) + 1
                or detail.get("observation_index") != observation_index
                or detail.get("pair_index") != observation_index // 2
                or detail.get("attempt") != observation_index % 2 + 1
                or detail.get("ancestry_sha256") != _hash(ancestry)):
            return False
        previous_path: str | None = None
        identities: set[tuple[int, int]] = set()
        for index, row in enumerate(ancestry):
            if (not isinstance(row, dict) or set(row) != {
                    "depth", "cache_relative_path", "path_sha256",
                    "parent_index", "parent_child", "identity",
                }
                    or row["depth"] != index
                    or row["parent_index"] != (index - 1 if index else None)
                    or not _canonical_relative_path(row["cache_relative_path"])
                    or row["path_sha256"] != sha256(
                        row["cache_relative_path"].encode()
                    ).hexdigest()
                    or not valid_identity(row["identity"], strict=True)):
                return False
            path = row["cache_relative_path"]
            if index == 0:
                if path != cache_name or row["parent_child"] is not None:
                    return False
            elif (previous_path is None
                  or not path.startswith(previous_path + "/")
                  or "/" in path[len(previous_path) + 1:]):
                return False
            if index:
                parent_child = row["parent_child"]
                leaf = path.rsplit("/", 1)[-1]
                identity = row["identity"]
                if (not _valid_cache_child_tuples([parent_child])
                        or parent_child[0] != leaf
                        or parent_child[1] != "directory"
                        or parent_child[2:7] != [
                            identity["dev"], identity["ino"], identity["uid"],
                            identity["gid"], identity["mode"],
                        ]):
                    return False
            identity_key = (row["identity"]["dev"], row["identity"]["ino"])
            if identity_key in identities:
                return False
            identities.add(identity_key)
            previous_path = path
        initial_cache = cache.get("initial", {}).get("cache")
        if (not isinstance(initial_cache, dict)
                or any(ancestry[0]["identity"][key] != initial_cache[key]
                       for key in ("dev", "ino", "uid", "gid", "mode"))
                or ancestry[-1]["cache_relative_path"]
                != detail.get("cache_relative_path")
                or ancestry[-1]["identity"] != event.get("child_before")):
            return False
        expected_parent = (
            ancestry[-2]["cache_relative_path"] if len(ancestry) > 1 else None
        )
        return detail.get("parent_cache_relative_path") == expected_parent
    previous = "0" * 64
    causes: set[str] = set()
    actions: list[str] = []
    monitor_events: list[dict[str, Any]] = []
    topology_events: list[dict[str, Any]] = []
    created: dict[str, dict[str, Any]] = {}
    removed: dict[str, dict[str, Any]] = {}
    completed: list[dict[str, Any]] = []
    failures: list[dict[str, Any]] = []
    anomaly_allowed = {
        "identity_changed", "unsafe_entry", "resource_limit", "deadline",
        "interrupted", "unexpected_child",
    }
    for index, event in enumerate(events):
        if not isinstance(event, dict) or set(event) != _CACHE_EVENT_KEYS:
            return None
        unsigned = dict(event)
        event_hash = unsigned.pop("event_sha256")
        if (event["sequence"] != index or event["previous_sha256"] != previous
                or not isinstance(event_hash, str) or event_hash != _hash(unsigned)
                or event["stage"] not in {"creation", "runtime", "cleanup"}
                or event["action"] not in {
                    "parent_opened", "child_created", "monitor_violation",
                    "topology_observation", "cleanup_anomaly", "child_removed", "creation_failed",
                    "cleanup_completed",
                }
                or not isinstance(event["child_name"], str)
                or not isinstance(event["detail"], dict)):
            return None
        previous = event_hash
        actions.append(event["action"])
        for field in ("parent_before", "parent_after", "child_before", "child_after"):
            if event[field] is not None and not valid_identity(event[field], strict=True):
                return None
        if event["action"] == "parent_opened":
            if (event["stage"] != "creation" or event["child_name"] != "/tmp"
                    or event["parent_before"] is not None
                    or event["parent_after"] is None
                    or event["child_before"] is not None or event["child_after"] is not None
                    or event["detail"]):
                return None
        elif event["action"] == "child_created":
            object_name = event["detail"].get("object")
            expected = container_name if object_name == "container" else cache_name
            if (event["stage"] != "creation"
                    or set(event["detail"]) != {"object"}
                    or object_name not in {"container", "cache"}
                    or event["child_name"] != expected
                    or event["child_before"] is not None or event["child_after"] is None
                    or event["parent_before"] is None or event["parent_after"] is None):
                return None
            if any(event["parent_before"][key] != event["parent_after"][key]
                   for key in ("dev", "ino", "uid", "gid", "mode")):
                return None
            created[object_name] = event
        elif event["action"] == "monitor_violation":
            detail = event["detail"]
            if (event["stage"] != "runtime" or event["child_name"] != cache_name
                    or event["child_before"] is None or event["child_after"] is None
                    or set(detail) != {"violation", "observed", "samples"}
                    or _cache_monitor_result(detail["violation"]) is None
                    or type(detail["samples"]) is not int or detail["samples"] < 1
                    or not isinstance(detail["observed"], dict)
                    or set(detail["observed"]) != {"entries", "bytes", "queries", "maximum_depth"}
                    or any(type(value) is not int or value < 0
                           for value in detail["observed"].values())):
                return None
            monitor_events.append(event)
            causes.add(_cache_monitor_result(detail["violation"]) or "")
        elif event["action"] == "topology_observation":
            detail = event["detail"]
            topology_keys = {
                "attempt", "cache_relative_path", "path_sha256",
                "observation_index", "pair_index", "descriptor_ancestry",
                "ancestry_sha256", "parent_cache_relative_path",
                "repository_relative_path", "repository_relation",
                "depth", "directories", "nlink",
                "consistent", "outcome", "queries_before", "queries_after",
                "monitor_sample", "maximum_queries", "maximum_depth",
                "children_before", "children_after", "growth_provenance",
                "repository_directory_binding_sha256", "sample_id",
            }
            if (event["stage"] != "runtime" or event["child_name"] != cache_name
                    or event["parent_before"] is not None or event["parent_after"] is not None
                    or event["child_before"] is None or event["child_after"] is None
                    or set(detail) != topology_keys
                    or detail["attempt"] not in {1, 2}
                    or not valid_descriptor_ancestry(
                        detail, event, len(topology_events)
                    )
                    or project_cache_path(detail["cache_relative_path"]) is None
                    or not re.fullmatch(r"[0-9a-f]{64}", detail["path_sha256"])
                    or detail["path_sha256"] != sha256(
                        detail["cache_relative_path"].encode()
                    ).hexdigest()
                    or (
                        detail["repository_relation"],
                        detail["repository_relative_path"],
                    ) != project_cache_path(detail["cache_relative_path"])
                    or not re.fullmatch(r"[0-9a-f]{64}", detail["sample_id"])
                    or type(detail["depth"]) is not int or detail["depth"] < 0
                    or type(detail["directories"]) is not int or detail["directories"] < 0
                    or type(detail["nlink"]) is not int or detail["nlink"] < 0
                    or type(detail["queries_before"]) is not int
                    or type(detail["queries_after"]) is not int
                    or detail["queries_before"] < 0
                    or detail["queries_after"] < detail["queries_before"]
                    or type(detail["monitor_sample"]) is not int
                    or not 1 <= detail["monitor_sample"] <= cache["monitor"]["samples"]
                    or detail["maximum_queries"] != cache["limits"]["maximum_queries"]
                    or detail["maximum_depth"] != cache["limits"]["maximum_depth"]
                    or detail["queries_after"] > cache["observed"]["queries"]
                    or detail["depth"] > cache["observed"]["maximum_depth"]
                    or detail["depth"] > detail["maximum_depth"]
                    or not _valid_cache_child_tuples(detail["children_before"])
                    or not _valid_cache_child_tuples(detail["children_after"])
                    or detail["growth_provenance"] not in {
                        "supervised_task_cache_growth",
                        "unattributed_or_substituted",
                    }
                    or detail["repository_directory_binding_sha256"]
                    != cache["repository_directory_binding"]["binding_sha256"]
                    or type(detail["consistent"]) is not bool
                    or detail["outcome"] not in {
                        "unstable", "stable", "persistent", "budget_exhausted",
                    }
                    or detail["nlink"] != event["child_after"]["nlink"]
                    or detail["sample_id"] != _topology_sample_id(
                        cache["task_id_sha256"], detail,
                        event["child_before"], event["child_after"],
                    )
                    or any(event["child_before"][key] != event["child_after"][key]
                           for key in ("dev", "ino", "uid", "gid", "mode"))):
                return None
            topology_events.append(event)
        elif event["action"] == "cleanup_anomaly":
            detail = event["detail"]
            if (event["stage"] != "cleanup" or set(detail) != {"cause", "observed"}
                    or detail["cause"] not in anomaly_allowed
                    or not isinstance(detail["observed"], dict)
                    or set(detail["observed"]) != {"entries", "bytes", "queries", "maximum_depth"}
                    or any(type(value) is not int or value < 0
                           for value in detail["observed"].values())
                    or all(event[field] is None for field in (
                        "parent_before", "parent_after", "child_before", "child_after"))):
                return None
            causes.add(detail["cause"])
        elif event["action"] == "child_removed":
            object_name = event["detail"].get("object")
            expected = cache_name if object_name == "cache" else container_name
            detail_keys = ({"object", "located_child_name"}
                           if object_name == "cache" else {"object"})
            located = event["detail"].get("located_child_name", expected)
            located_pattern = re.escape(cache_name) + r"(?:\.[A-Za-z0-9_-]{1,32})?"
            if (event["stage"] != "cleanup" or set(event["detail"]) != detail_keys
                    or object_name not in {"cache", "container"}
                    or event["child_name"] != expected
                    or not isinstance(located, str)
                    or (object_name == "cache"
                        and re.fullmatch(located_pattern, located) is None)
                    or (object_name == "container" and located != container_name)
                    or event["parent_before"] is None or event["parent_after"] is None
                    or event["child_before"] is None or event["child_after"] is not None):
                return None
            if object_name == "cache" and located != cache_name:
                causes.add("identity_changed")
            if any(event["parent_before"][key] != event["parent_after"][key]
                   for key in ("dev", "ino", "uid", "gid", "mode")):
                return None
            removed[object_name] = event
        elif event["action"] == "creation_failed":
            if (event["stage"] != "creation"
                    or set(event["detail"]) != {"failure_stage"}
                    or event["detail"]["failure_stage"] != creation["failure_stage"]
                    or event["child_name"] not in {"/tmp", container_name, cache_name}):
                return None
            failures.append(event)
            causes.add("creation_failed")
        else:
            if (event["stage"] != "cleanup" or event["child_name"] != container_name
                    or set(event["detail"]) != {"attempted", "cleaned", "residual_state"}
                    or event["detail"]["attempted"] is not True
                    or type(event["detail"]["cleaned"]) is not bool
                    or event["detail"]["residual_state"] not in {"none", "present"}):
                return None
            completed.append(event)
            if event["detail"]["residual_state"] == "present":
                causes.add("residual_present")
    if len(topology_events) % 2:
        return None
    stable_fields = ("dev", "ino", "uid", "gid", "mode")
    previous_sample = 0
    previous_queries = 0
    for offset in range(0, len(topology_events), 2):
        first, second = topology_events[offset:offset + 2]
        one, two = first["detail"], second["detail"]
        if (one["attempt"] != 1 or one["outcome"] != "unstable"
                or one["consistent"] is not False
                or two["attempt"] != 2
                or one["monitor_sample"] != two["monitor_sample"]
                or one["monitor_sample"] < previous_sample
                or one["cache_relative_path"] != two["cache_relative_path"]
                or one["path_sha256"] != two["path_sha256"]
                or one["pair_index"] != offset // 2
                or two["pair_index"] != offset // 2
                or one["observation_index"] != offset
                or two["observation_index"] != offset + 1
                or one["descriptor_ancestry"][:-1]
                != two["descriptor_ancestry"][:-1]
                or one["parent_cache_relative_path"]
                != two["parent_cache_relative_path"]
                or one["repository_relative_path"] != two["repository_relative_path"]
                or one["repository_relation"] != two["repository_relation"]
                or one["depth"] != two["depth"]
                or one["maximum_queries"] != two["maximum_queries"]
                or one["maximum_depth"] != two["maximum_depth"]
                or one["queries_before"] < previous_queries
                or two["queries_before"] != one["queries_after"]
                or two["queries_after"] < two["queries_before"]
                or one["children_after"] != two["children_before"]
                or first["child_after"] != second["child_before"]
                or any(first["child_after"][key] != second["child_before"][key]
                       for key in stable_fields)):
            return None
        previous_sample = one["monitor_sample"]
        previous_queries = two["queries_after"]
        before_rows = {row[0]: row for row in one["children_before"]}
        final_rows = {row[0]: row for row in two["children_after"]}
        preserved = all(
            name in final_rows
            and row[:7] == final_rows[name][:7]
            and final_rows[name][7] >= row[7]
            and final_rows[name][8] >= row[8]
            and (row[1] == "directory"
                 or row[7] == final_rows[name][7] == 1)
            for name, row in before_rows.items()
        )
        added = sorted(set(final_rows) - set(before_rows))
        evolved = any(
            name in final_rows and final_rows[name] != row
            for name, row in before_rows.items()
        )
        if two["outcome"] == "stable":
            if (two["consistent"] is not True
                    or two["repository_relation"] == "outside_repository"
                    or two["nlink"] != 2 + two["directories"]
                    or two["children_before"] != two["children_after"]
                    or not preserved or not (added or evolved)
                    or not repository_backed_transition(one, before_rows, final_rows)
                    or one["growth_provenance"] != "supervised_task_cache_growth"
                    or two["growth_provenance"] != "supervised_task_cache_growth"):
                return None
        elif (two["outcome"] not in {"persistent", "budget_exhausted"}
              or two["consistent"] is not False):
            return None
    topology_evidence = cache.get("topology_evidence")
    if (not isinstance(topology_evidence, dict)
            or set(topology_evidence) != {
                "observation_count", "pair_count", "stable_pairs",
                "persistent_pairs", "budget_exhausted_pairs",
                "monitor_samples", "event_count",
            }
            or any(type(value) is not int or value < 0
                   for value in topology_evidence.values())):
        return None
    outcomes = [
        topology_events[offset + 1]["detail"]["outcome"]
        for offset in range(0, len(topology_events), 2)
    ]
    if (topology_evidence["observation_count"] != len(topology_events)
            or topology_evidence["pair_count"] != len(topology_events) // 2
            or topology_evidence["stable_pairs"] != outcomes.count("stable")
            or topology_evidence["persistent_pairs"] != outcomes.count("persistent")
            or topology_evidence["budget_exhausted_pairs"]
            != outcomes.count("budget_exhausted")
            or topology_evidence["monitor_samples"] != cache["monitor"]["samples"]
            or topology_evidence["event_count"] != len(events)):
        return None
    if actions.count("parent_opened") > 1 or len(completed) != 1:
        return None
    if (completed[0]["detail"]["attempted"] != cache["cleanup"]["attempted"]
            or completed[0]["detail"]["cleaned"] != cache["cleanup"]["cleaned"]
            or completed[0]["detail"]["residual_state"] != cache["cleanup"]["residual_state"]
            or completed[0]["parent_after"] != cache["final"]["parent"]):
        return None
    if creation["completed"]:
        if (creation["stage"] != "completed" or creation["failure_stage"] is not None
                or failures or set(created) != {"container", "cache"}
                or created["container"]["child_after"] != cache["initial"]["container"]
                or created["cache"]["child_after"] != cache["initial"]["cache"]
                or cache["initial"]["parent"] is None
                or actions.count("parent_opened") != 1):
            return None
        if cache["cleanup"]["cleaned"] and (
            set(removed) != {"container", "cache"}
            or removed["cache"]["child_before"]["dev"] != cache["initial"]["cache"]["dev"]
            or removed["cache"]["child_before"]["ino"] != cache["initial"]["cache"]["ino"]
            or removed["container"]["child_before"]["dev"] != cache["initial"]["container"]["dev"]
            or removed["container"]["child_before"]["ino"] != cache["initial"]["container"]["ino"]
        ):
            return None
    else:
        if (len(failures) != 1 or creation["failure_stage"] is None
                or creation["stage"] == "completed" or monitor_events
                or "container" in removed or "cache" in removed):
            return None
    violation = cache["monitor"]["violation"]
    if violation is None:
        if monitor_events:
            return None
    elif (len(monitor_events) != 1
          or monitor_events[0]["detail"]["violation"] != violation
          or monitor_events[0]["detail"]["samples"] > cache["monitor"]["samples"]):
        return None
    if monitor_events:
        snapshot = monitor_events[0]["detail"]["observed"]
        if any(snapshot[key] > cache["observed"][key] for key in snapshot):
            return None
        limits = cache["limits"]
        evidenced = {
            "entry_limit": snapshot["entries"] > limits["maximum_entries"],
            "byte_limit": snapshot["bytes"] > limits["maximum_bytes"],
            "query_limit": snapshot["queries"] > limits["maximum_queries"],
            "depth_limit": snapshot["maximum_depth"] > limits["maximum_depth"],
            "sample_limit": monitor_events[0]["detail"]["samples"] >= limits["maximum_samples"],
        }
        if violation in evidenced and not evidenced[violation]:
            return None
    if "resource_limit" in causes and not monitor_events:
        resource_events = [
            event for event in events
            if event["action"] == "cleanup_anomaly"
            and event["detail"].get("cause") == "resource_limit"
        ]
        if len(resource_events) != 1:
            return None
        measured = resource_events[0]["detail"]["observed"]
        limits = cache["limits"]
        if not (measured["entries"] > limits["maximum_entries"]
                or measured["bytes"] > limits["maximum_bytes"]
                or measured["queries"] > limits["maximum_queries"]
                or measured["maximum_depth"] > limits["maximum_depth"]):
            return None
    return sorted(causes)


def _verify_cache_receipt(cache: Any, task_status: str, task_id: str | None,
                          process_status: str,
                          authority: RepositoryAuthority) -> bool:
    """Reject malformed or re-hashed cache claims and bind process/cleanup states."""
    try:
        if process_status not in {"succeeded", "failed", "timed_out"}:
            return False
        if not isinstance(cache, dict):
            return False
        expected_keys = {
            "schema_version", "scope", "root", "external_to_checkout", "instance_id",
            "task_id_sha256", "cache_nonce", "path_sha256", "limits", "observed",
            "monitor", "cleanup", "creation", "descriptor_events", "initial", "final",
            "repository_directory_binding", "topology_evidence", "receipt_sha256",
        }
        if set(cache) != expected_keys:
            return False
        unsigned = dict(cache)
        receipt_hash = unsigned.pop("receipt_sha256")
        if (not isinstance(receipt_hash, str) or receipt_hash != _hash(unsigned)
                or cache["schema_version"] != "1.4" or cache["scope"] != "task"
                or cache["root"] != "/tmp" or cache["external_to_checkout"] is not True
                or not re.fullmatch(r"[0-9a-f]{32}", cache["instance_id"])
                or not re.fullmatch(r"[0-9a-f]{32}", cache["cache_nonce"])
                or not re.fullmatch(r"[0-9a-f]{64}", cache["task_id_sha256"])
                or not re.fullmatch(r"[0-9a-f]{64}", cache["path_sha256"])):
            return False
        if task_id is not None and cache["task_id_sha256"] != sha256(task_id.encode()).hexdigest():
            return False
        if not isinstance(authority, RepositoryAuthority) or not authority.verified:
            return False
        expected_repository_directory_binding = _repository_directory_binding(authority)
        binding = cache["repository_directory_binding"]
        if not isinstance(binding, dict) or set(binding) != {
            "schema_version", "source_revision", "source_tree_sha",
            "checkout_path", "paths", "directories", "path_count",
            "binding_sha256",
        }:
            return False
        binding_hash = binding["binding_sha256"]
        paths = binding["paths"]
        directories = binding["directories"]
        checkout_path = binding["checkout_path"]
        if (binding["schema_version"] != "1.2"
                or not re.fullmatch(r"[0-9a-f]{40}", binding["source_revision"])
                or not re.fullmatch(r"[0-9a-f]{40}", binding["source_tree_sha"])
                or not isinstance(checkout_path, str)
                or not Path(checkout_path).is_absolute()
                or _has_forbidden_path_codepoint(checkout_path)
                or str(Path(checkout_path)) != checkout_path
                or not isinstance(paths, list) or not 1 <= len(paths) <= 4096
                or paths != sorted(set(paths))
                or any(not _canonical_relative_path(name) for name in paths)
                or type(binding["path_count"]) is not int
                or binding["path_count"] != len(paths)
                or not isinstance(directories, list) or len(directories) > 4096
                or directories != sorted(set(directories))
                or any(not _canonical_relative_path(name) for name in directories)
                or any(not any(path.startswith(name + "/") for path in paths)
                       for name in directories)
                or not isinstance(binding_hash, str)
                or not _repository_directory_binding_matches(
                    binding, expected_repository_directory_binding
                )):
            return False
        reconstructed = str(Path("/tmp") / (
            f".project-om-cachebox-{cache['task_id_sha256'][:12]}-{cache['instance_id']}"
        ) / ("cache-" + cache["cache_nonce"]))
        if cache["path_sha256"] != sha256(reconstructed.encode()).hexdigest():
            return False

        limits, observed = cache["limits"], cache["observed"]
        monitor, cleanup, creation = cache["monitor"], cache["cleanup"], cache["creation"]
        if set(limits) != {
            "maximum_entries", "maximum_bytes", "maximum_queries", "maximum_depth",
            "cleanup_timeout_seconds", "monitor_interval_seconds", "maximum_samples",
        } or set(observed) != {"entries", "bytes", "queries", "maximum_depth"}:
            return False
        if set(monitor) != {
            "method", "samples", "requested_interval_seconds", "maximum_samples",
            "last_sample_offset_seconds", "violation", "detection_guarantee",
        } or set(cleanup) != {
            "attempted", "cleaned", "result", "duration_seconds",
            "deadline_exceeded", "residual_state", "causes",
        }:
            return False
        if (monitor["method"] != "bounded_periodic_sampling"
                or monitor["detection_guarantee"] != "sampled_only_no_between_sample_guarantee"
                or type(monitor["samples"]) is not int or monitor["samples"] < 0
                or monitor["samples"] > monitor["maximum_samples"]
                or monitor["maximum_samples"] != limits["maximum_samples"]
                or monitor["requested_interval_seconds"] != limits["monitor_interval_seconds"]
                or type(monitor["last_sample_offset_seconds"]) not in (int, float)
                or not math.isfinite(monitor["last_sample_offset_seconds"])
                or monitor["last_sample_offset_seconds"] < 0
                or (monitor["violation"] is not None and not isinstance(monitor["violation"], str))):
            return False
        if any(type(observed[key]) is not int or observed[key] < 0 for key in observed):
            return False
        if any(type(limits[key]) is not int or limits[key] <= 0
               for key in ("maximum_entries", "maximum_bytes", "maximum_queries",
                           "maximum_depth", "maximum_samples")):
            return False
        if (type(limits["cleanup_timeout_seconds"]) not in (int, float)
                or not math.isfinite(limits["cleanup_timeout_seconds"])
                or limits["cleanup_timeout_seconds"] <= 0
                or type(limits["monitor_interval_seconds"]) not in (int, float)
                or not math.isfinite(limits["monitor_interval_seconds"])
                or limits["monitor_interval_seconds"] <= 0):
            return False
        if (type(cleanup["attempted"]) is not bool or type(cleanup["cleaned"]) is not bool
                or type(cleanup["deadline_exceeded"]) is not bool
                or type(cleanup["duration_seconds"]) not in (int, float)
                or not math.isfinite(cleanup["duration_seconds"])
                or cleanup["duration_seconds"] < 0
                or cleanup["residual_state"] not in {"none", "present", "not_measured"}
                or not isinstance(cleanup["causes"], list)
                or cleanup["causes"] != sorted(set(cleanup["causes"]))
                or any(not isinstance(cause, str) or cause not in _CLEANUP_CAUSES
                       for cause in cleanup["causes"])):
            return False
        if (cleanup["duration_seconds"] > limits["cleanup_timeout_seconds"]
                and not cleanup["deadline_exceeded"]):
            return False

        def valid_identity(value: Any, strict: bool = False) -> bool:
            return (isinstance(value, dict)
                    and set(value) == {"dev", "ino", "uid", "gid", "mode", "nlink"}
                    and all(type(value[key]) is int and value[key] >= 0 for key in value)
                    and (not strict or (
                        value["dev"] > 0 and value["ino"] > 0
                        and value["mode"] > 0 and value["nlink"] > 0
                    )))
        initial, final = cache["initial"], cache["final"]
        if set(initial) != {"parent", "container", "cache"} or set(final) != {
            "parent", "container", "cache"
        }:
            return False
        creation_failed = "creation_failed" in cleanup["causes"]
        if initial["parent"] is None:
            if any(value is not None for value in initial.values()) or not creation_failed:
                return False
        else:
            if creation_failed or not all(valid_identity(initial[key]) for key in initial):
                return False
            if initial["container"]["mode"] != 0o700 or initial["cache"]["mode"] != 0o700:
                return False
        for value in final.values():
            if value is not None and not valid_identity(value):
                return False
        if initial["parent"] is not None:
            if final["parent"] is None:
                return False
            if any(final["parent"][key] != initial["parent"][key]
                   for key in ("dev", "ino", "uid", "gid", "mode")):
                return False

        event_causes = _verify_cache_event_ledger(cache, valid_identity)
        if event_causes is None or cleanup["causes"] != event_causes:
            return False
        result = _derived_cache_result(monitor["violation"], event_causes)
        if result is None or cleanup["result"] != result:
            return False
        if result != "clean" and result not in cleanup["causes"]:
            return False
        allowed_causes = {
            "clean": set(),
            "identity_changed": {"identity_changed", "unexpected_child", "residual_present"},
            "unsafe_entry": {"unsafe_entry", "unexpected_child", "residual_present"},
            "resource_limit": {"resource_limit", "residual_present"},
            "deadline": {"deadline", "residual_present"},
            "interrupted": {"interrupted", "residual_present"},
            "creation_failed": {"creation_failed"},
        }
        if set(cleanup["causes"]) - allowed_causes[result]:
            return False
        if cleanup["cleaned"]:
            if (cleanup["residual_state"] != "none"
                    or final["container"] is not None or final["cache"] is not None
                    or "residual_present" in cleanup["causes"]
                    or result in {"deadline", "interrupted"}):
                return False
        else:
            if cleanup["residual_state"] != "present":
                return False
            if "residual_present" not in cleanup["causes"]:
                return False
            if final["container"] is None and final["cache"] is None:
                return False

        over_limit = (
            observed["entries"] > limits["maximum_entries"]
            or observed["bytes"] > limits["maximum_bytes"]
            or observed["queries"] > limits["maximum_queries"]
            or observed["maximum_depth"] > limits["maximum_depth"]
        )
        monitor_result = _cache_monitor_result(monitor["violation"])
        if monitor_result is not None and monitor_result != result:
            return False
        if creation["completed"]:
            if monitor["samples"] < 1:
                return False
            if over_limit and result != "resource_limit":
                return False
        elif monitor["samples"] != 0:
            return False
        if result == "clean":
            if (cleanup["causes"] or monitor_result is not None
                    or not cleanup["cleaned"] or cleanup["deadline_exceeded"]
                    or cleanup["attempted"] is not True):
                return False
            expected_process = {
                "succeeded": "succeeded",
                "failed": "failed",
                "timed_out": "timed_out",
                "batch_timeout": "timed_out",
                "output_limit": "failed",
                "artifact_missing": "succeeded",
            }.get(task_status)
            if expected_process != process_status:
                return False
            if process_status == "succeeded":
                if monitor["samples"] < 1 or over_limit:
                    return False
            elif process_status not in {"failed", "timed_out"}:
                return False
        elif result == "identity_changed":
            if (task_status != "cleanup_failed" or cleanup["deadline_exceeded"]
                    or "identity_changed" not in cleanup["causes"]
                    or (monitor_result != "identity_changed"
                        and "unexpected_child" not in cleanup["causes"])):
                return False
        elif result == "unsafe_entry":
            if (task_status != "cleanup_failed" or cleanup["deadline_exceeded"]
                    or "unsafe_entry" not in cleanup["causes"]
                    or (monitor_result != "unsafe_entry"
                        and "unexpected_child" not in cleanup["causes"])):
                return False
        elif result == "resource_limit":
            if (task_status != "cache_limit" or cleanup["deadline_exceeded"]
                    or "resource_limit" not in cleanup["causes"]
                    or (not over_limit and monitor_result != "resource_limit")):
                return False
        elif result == "deadline":
            if (task_status != "cleanup_failed" or not cleanup["deadline_exceeded"]
                    or "deadline" not in cleanup["causes"]):
                return False
        elif result == "interrupted":
            if (task_status != "cleanup_failed" or cleanup["deadline_exceeded"]
                    or "interrupted" not in cleanup["causes"]):
                return False
        elif result == "creation_failed":
            if (task_status != "failed" or cleanup["causes"] != ["creation_failed"]
                    or monitor_result is not None or monitor["samples"] != 0
                    or any(value is not None for value in initial.values())):
                return False
        else:
            return False
        return task_status != "succeeded" or (
            result == "clean" and not cleanup["causes"] and monitor["violation"] is None
        )
    except (KeyError, TypeError, ValueError):
        return False


def _close_python_cache(handle: _PythonCacheHandle, receipt: dict[str, Any],
                        limits: WorkLimits) -> None:
    """Descriptor-relative, independently bounded traversal and cleanup."""
    started = time.monotonic()
    deadline = started + limits.python_cache_cleanup_timeout_seconds
    observed = receipt["observed"]
    cleanup = receipt["cleanup"]
    cleanup["attempted"] = True
    causes: list[str] = []
    seen: set[tuple[int, int]] = set()
    # Runtime sampling already binds mutations. Refresh legitimate directory nlinks
    # created by Python's nested cache layout before destructive cleanup.
    for fd, expected in ((handle.container_fd, handle.container_identity),
                         (handle.cache_fd, handle.cache_identity)):
        expected["nlink"] = os.fstat(fd).st_nlink

    def tick(depth: int = 0) -> None:
        observed["queries"] += 1
        observed["maximum_depth"] = max(observed["maximum_depth"], depth)
        if observed["queries"] > limits.python_cache_max_queries:
            raise OverflowError("cache query limit")
        if depth > limits.python_cache_max_depth:
            raise OverflowError("cache depth limit")
        if time.monotonic() >= deadline:
            cleanup["deadline_exceeded"] = True
            raise TimeoutError("cache cleanup deadline")
        for fd, expected in (
            (handle.parent_fd, handle.parent_identity),
            (handle.container_fd, handle.container_identity),
            (handle.cache_fd, handle.cache_identity),
        ):
            if fd < 0:
                continue
            current = os.fstat(fd)
            same = (_same_parent_object(current, expected)
                    if fd == handle.parent_fd else _same_object(current, expected))
            if not same:
                causes.append("identity_changed")
            if fd in (handle.container_fd, handle.cache_fd):
                if (stat.S_IMODE(current.st_mode) != 0o700
                        or current.st_uid != os.geteuid()):
                    causes.append("identity_changed")

    def observe(info: os.stat_result, depth: int) -> None:
        identity = (info.st_dev, info.st_ino)
        if identity not in seen:
            seen.add(identity)
            observed["entries"] += 1
            if stat.S_ISREG(info.st_mode):
                observed["bytes"] += info.st_size
        observed["maximum_depth"] = max(observed["maximum_depth"], depth)
        if (observed["entries"] > limits.python_cache_max_entries
                or observed["bytes"] > limits.python_cache_max_bytes):
            raise OverflowError("cache resource limit")

    def locate(parent_fd: int, identity: dict[str, int], depth: int) -> str | None:
        tick(depth)
        with os.scandir(os.dup(parent_fd)) as iterator:
            for entry in iterator:
                tick(depth)
                info = entry.stat(follow_symlinks=False)
                observe(info, depth)
                if info.st_dev == identity["dev"] and info.st_ino == identity["ino"]:
                    return entry.name
        return None

    def purge(fd: int, expected: dict[str, int], depth: int) -> None:
        tick(depth)
        current = os.fstat(fd)
        if not _same_object(current, expected):
            causes.append("identity_changed")
        children: list[tuple[str, os.stat_result]] = []
        with os.scandir(os.dup(fd)) as iterator:
            for entry in iterator:
                tick(depth)
                info = entry.stat(follow_symlinks=False)
                observe(info, depth + 1)
                children.append((entry.name, info))
        for name, info in children:
            tick(depth)
            if stat.S_ISDIR(info.st_mode) and not stat.S_ISLNK(info.st_mode):
                child_fd = os.open(
                    name, os.O_RDONLY | os.O_DIRECTORY | getattr(os, "O_NOFOLLOW", 0),
                    dir_fd=fd,
                )
                try:
                    child = os.fstat(child_fd)
                    if child.st_dev != info.st_dev or child.st_ino != info.st_ino:
                        causes.append("identity_changed")
                    if (child.st_uid != os.geteuid()
                            or stat.S_IMODE(child.st_mode) & 0o022):
                        causes.append("unsafe_entry")
                    purge(child_fd, _identity(child), depth + 1)
                    tick(depth)
                    now = os.stat(name, dir_fd=fd, follow_symlinks=False)
                    if now.st_dev != child.st_dev or now.st_ino != child.st_ino:
                        causes.append("identity_changed")
                        renamed = locate(fd, _identity(child), depth)
                        if renamed is None:
                            continue
                        name = renamed
                    os.rmdir(name, dir_fd=fd)
                finally:
                    os.close(child_fd)
            else:
                if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
                        or info.st_uid != os.geteuid()
                        or stat.S_IMODE(info.st_mode) & 0o022):
                    causes.append("unsafe_entry")
                tick(depth)
                try:
                    now = os.stat(name, dir_fd=fd, follow_symlinks=False)
                except FileNotFoundError:
                    causes.append("identity_changed")
                    continue
                if now.st_dev != info.st_dev or now.st_ino != info.st_ino:
                    causes.append("identity_changed")
                    continue
                os.unlink(name, dir_fd=fd)

    try:
        tick()
        # Preserve the observed permission defect, then repair by descriptor solely
        # to make bounded cleanup possible.
        for fd in (handle.container_fd, handle.cache_fd):
            current = os.fstat(fd)
            if stat.S_IMODE(current.st_mode) != 0o700:
                causes.append("identity_changed")
                os.fchmod(fd, 0o700)
        with os.scandir(os.dup(handle.container_fd)) as iterator:
            owned_children = list(iterator)
        if len(owned_children) != 1:
            causes.append("unexpected_child")
        else:
            child = owned_children[0]
            child_info = child.stat(follow_symlinks=False)
            if (child.name != handle.cache_name or stat.S_ISLNK(child_info.st_mode)
                    or child_info.st_dev != handle.cache_identity["dev"]
                    or child_info.st_ino != handle.cache_identity["ino"]):
                causes.append("identity_changed")
        purge(handle.cache_fd, handle.cache_identity, 0)
        os.close(handle.cache_fd)
        handle.cache_fd = -1
        cache_name = locate(handle.container_fd, handle.cache_identity, 0)
        if cache_name is None:
            causes.append("identity_changed")
        else:
            if cache_name != handle.cache_name:
                causes.append("identity_changed")
            # Removing the one descriptor-bound cache child is the only legitimate
            # cleanup-phase container nlink transition (normally 3 -> 2). Bind
            # every other identity field and advance the expected nlink only after
            # the exact owned child was removed successfully.
            before_removal = os.fstat(handle.container_fd)
            os.rmdir(cache_name, dir_fd=handle.container_fd)
            after_removal = os.fstat(handle.container_fd)
            stable_fields = ("dev", "ino", "uid", "gid", "mode")
            before_identity = _identity(before_removal)
            after_identity = _identity(after_removal)
            _cache_event(
                receipt, stage="cleanup", action="child_removed",
                child_name=handle.cache_name, parent_before=before_identity,
                parent_after=after_identity, child_before=handle.cache_identity,
                detail={"object": "cache", "located_child_name": cache_name},
            )
            if (any(after_identity[key] != before_identity[key] for key in stable_fields)
                    or before_identity["nlink"] != handle.container_identity["nlink"]
                    or not _owned_child_nlink_transition(
                        before_identity["nlink"], after_identity["nlink"])):
                causes.append("identity_changed")
            else:
                handle.container_identity = after_identity
        # A path replacement is contained inside the private container. Remove it
        # with the same descriptor-relative budgets, but never follow aliases.
        leftovers: list[tuple[str, os.stat_result]] = []
        with os.scandir(os.dup(handle.container_fd)) as iterator:
            for entry in iterator:
                tick()
                info = entry.stat(follow_symlinks=False)
                observe(info, 1)
                leftovers.append((entry.name, info))
        for name, info in leftovers:
            tick()
            causes.append("unexpected_child")
            # An undeclared child changes the descriptor-bound container state.
            # Record the public causal class independently of the diagnostic
            # subtype so the result/status mapping stays closed.
            causes.append("identity_changed")
            mode = stat.S_IMODE(info.st_mode)
            if (stat.S_ISLNK(info.st_mode) or not (stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode))
                    or info.st_uid != os.geteuid() or info.st_gid != os.getegid()
                    or mode & 0o022 or (stat.S_ISREG(info.st_mode) and info.st_nlink != 1)):
                causes.append("unsafe_entry")
                continue
            if stat.S_ISDIR(info.st_mode):
                fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | getattr(os, "O_NOFOLLOW", 0),
                             dir_fd=handle.container_fd)
                try:
                    child = os.fstat(fd)
                    if not _same_object(child, _identity(info)):
                        causes.append("identity_changed")
                        continue
                    purge(fd, _identity(child), 1)
                finally:
                    os.close(fd)
                now = os.stat(name, dir_fd=handle.container_fd, follow_symlinks=False)
                if _same_object(now, _identity(info)):
                    os.rmdir(name, dir_fd=handle.container_fd)
                else:
                    causes.append("identity_changed")
            else:
                now = os.stat(name, dir_fd=handle.container_fd, follow_symlinks=False)
                if (_identity(now) != _identity(info)):
                    causes.append("identity_changed")
                    continue
                os.unlink(name, dir_fd=handle.container_fd)
        tick()
        container_now = os.stat(handle.container_name, dir_fd=handle.parent_fd,
                                follow_symlinks=False)
        if (container_now.st_dev != handle.container_identity["dev"]
                or container_now.st_ino != handle.container_identity["ino"]):
            causes.append("identity_changed")
        else:
            container_before_removal = _identity(os.fstat(handle.parent_fd))
            child_before_removal = _identity(os.fstat(handle.container_fd))
            os.close(handle.container_fd)
            handle.container_fd = -1
            os.rmdir(handle.container_name, dir_fd=handle.parent_fd)
            container_after_removal = _identity(os.fstat(handle.parent_fd))
            _cache_event(
                receipt, stage="cleanup", action="child_removed",
                child_name=handle.container_name,
                parent_before=container_before_removal,
                parent_after=container_after_removal,
                child_before=child_before_removal,
                detail={"object": "container"},
            )
        cleanup["residual_state"] = (
            "none" if not os.path.lexists(handle.path.parent) else "present"
        )
        cleanup["cleaned"] = cleanup["residual_state"] == "none"
    except OverflowError:
        causes.append("resource_limit")
    except TimeoutError:
        cleanup["deadline_exceeded"] = True
        causes.append("deadline")
    except BaseException as exc:
        causes.append("interrupted" if isinstance(exc, (KeyboardInterrupt, SystemExit))
                      else "identity_changed")
    finally:
        for fd_name in ("cache_fd", "container_fd", "parent_fd"):
            fd = getattr(handle, fd_name)
            if fd >= 0:
                try:
                    os.close(fd)
                except OSError:
                    pass
                setattr(handle, fd_name, -1)
        cleanup["duration_seconds"] = time.monotonic() - started
        try:
            parent = os.lstat("/tmp")
            receipt["final"]["parent"] = _identity(parent)
        except OSError:
            receipt["final"]["parent"] = None
        try:
            receipt["final"]["container"] = _identity(os.lstat(handle.path.parent))
        except OSError:
            receipt["final"]["container"] = None
        try:
            receipt["final"]["cache"] = _identity(os.lstat(handle.path))
        except OSError:
            receipt["final"]["cache"] = None
        residual = receipt["final"]["container"] is not None or receipt["final"]["cache"] is not None
        cleanup["residual_state"] = "present" if residual else "none"
        cleanup["cleaned"] = not residual
        if residual:
            causes.append("residual_present")
        monitor_result = _cache_monitor_result(receipt["monitor"]["violation"])
        if monitor_result is not None:
            causes.append(monitor_result)
        for cause in sorted(set(causes)):
            if cause in {monitor_result, "residual_present"}:
                continue
            if not any(
                event["action"] == "cleanup_anomaly"
                and event["detail"].get("cause") == cause
                for event in receipt["descriptor_events"]
            ):
                _cache_event(
                    receipt, stage="cleanup", action="cleanup_anomaly",
                    child_name=handle.cache_name,
                    child_before=receipt["initial"]["cache"],
                    child_after=receipt["final"]["cache"],
                    detail={"cause": cause, "observed": dict(observed)},
                )
        cleanup["causes"] = sorted(set(causes))
        _cache_event(
            receipt, stage="cleanup", action="cleanup_completed",
            child_name=handle.container_name,
            parent_after=receipt["final"]["parent"],
            child_after=receipt["final"]["container"],
            detail={"attempted": True, "cleaned": cleanup["cleaned"],
                    "residual_state": cleanup["residual_state"]},
        )
        cleanup["result"] = _derived_cache_result(
            receipt["monitor"]["violation"], cleanup["causes"]
        ) or "interrupted"


def _repository_directory_binding(authority: RepositoryAuthority) -> dict[str, Any]:
    """Derive the exact repository directory allow-set from one authenticated Git tree."""
    if not isinstance(authority, RepositoryAuthority) or not authority.verified:
        raise ValueError("verified repository authority is required")
    revision = authority.source_revision
    tree = subprocess.run(
        ["git", "-C", str(authority.root), "rev-parse", f"{revision}^{{tree}}"],
        check=True, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, text=True,
    ).stdout.strip()
    listed = subprocess.run(
        ["git", "-C", str(authority.root), "ls-tree", "-r", "-z", "--name-only", revision],
        check=True, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    ).stdout
    if not re.fullmatch(r"[0-9a-f]{40}", tree):
        raise ValueError("repository tree identity is malformed")
    try:
        paths = listed.decode("utf-8").split("\0")
    except UnicodeDecodeError as exc:
        raise ValueError("repository tree paths are not UTF-8") from exc
    if paths[-1:] == [""]:
        paths.pop()
    if not paths or paths != sorted(paths) or len(paths) != len(set(paths)):
        raise ValueError("repository tree paths are empty, reordered or duplicated")
    directories: set[str] = set()
    for name in paths:
        path = Path(name)
        if (not name or path.is_absolute() or ".." in path.parts
                or not _canonical_relative_path(name)):
            raise ValueError("repository tree contains a non-canonical path")
        for depth in range(1, len(path.parts)):
            directories.add("/".join(path.parts[:depth]))
    ordered = sorted(directories)
    if len(ordered) > 4096:
        raise ValueError("repository directory allow-set exceeds bound")
    binding: dict[str, Any] = {
        "schema_version": "1.2",
        "source_revision": revision,
        "source_tree_sha": tree,
        "checkout_path": str(authority.root.resolve(strict=True)),
        "paths": paths,
        "directories": ordered,
        "path_count": len(paths),
    }
    binding["binding_sha256"] = _repository_directory_identity_sha256(binding)
    return binding


def _repository_directory_identity_payload(binding: Mapping[str, Any]) -> dict[str, Any]:
    """Return only immutable repository identity, excluding the local checkout locator.

    ``checkout_path`` remains in receipts so descriptor-relative cache paths can be
    interpreted and audited, but it is an ephemeral diagnostic locator.  It is not
    repository authority and therefore cannot alter the canonical identity hash.
    """
    return {
        "schema_version": binding.get("schema_version"),
        "source_revision": binding.get("source_revision"),
        "source_tree_sha": binding.get("source_tree_sha"),
        "paths": binding.get("paths"),
        "directories": binding.get("directories"),
        "path_count": binding.get("path_count"),
    }


def _repository_directory_identity_sha256(binding: Mapping[str, Any]) -> str:
    return _hash(_repository_directory_identity_payload(binding))


def _repository_directory_binding_matches(
    presented: Any, expected: Mapping[str, Any],
) -> bool:
    """Compare repository identity across worktrees without trusting local locators."""
    if not isinstance(presented, dict) or set(presented) != {
        "schema_version", "source_revision", "source_tree_sha", "checkout_path",
        "paths", "directories", "path_count", "binding_sha256",
    }:
        return False
    checkout_path = presented.get("checkout_path")
    if (not isinstance(checkout_path, str)
            or not Path(checkout_path).is_absolute()
            or _has_forbidden_path_codepoint(checkout_path)
            or str(Path(checkout_path)) != checkout_path):
        return False
    identity = _repository_directory_identity_payload(presented)
    return (
        presented.get("schema_version") == "1.2"
        and identity == _repository_directory_identity_payload(expected)
        and presented.get("binding_sha256")
        == _repository_directory_identity_sha256(presented)
        == expected.get("binding_sha256")
    )


def _topology_transcript_anchor(
    cache: dict[str, Any], task_id: str, authority: RepositoryAuthority,
    task: WorkTask | Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Build a package-level commitment to the complete observed pair schedule.

    This sibling record is deliberately outside the mutable task receipt.  Package
    verification requires both records and independently recomputes this commitment,
    so a receipt cannot hide pair deletion by lowering and rehashing its counters.
    """
    binding = _repository_directory_binding(authority)
    observations = [
        event for event in cache.get("descriptor_events", ())
        if event.get("action") == "topology_observation"
    ]
    schedule: list[dict[str, Any]] = []
    for offset in range(0, len(observations), 2):
        pair = observations[offset:offset + 2]
        if len(pair) != 2:
            raise ValueError("topology transcript has an incomplete pair")
        first, second = pair
        schedule.append({
            "pair_index": offset // 2,
            "observation_indices": [
                first["detail"]["observation_index"],
                second["detail"]["observation_index"],
            ],
            "sample_ids": [
                first["detail"]["sample_id"], second["detail"]["sample_id"],
            ],
            "event_hashes": [first["event_sha256"], second["event_sha256"]],
            "outcome": second["detail"]["outcome"],
        })
    authentication_class, task_contract_sha256 = _task_authentication_binding(
        authority, task_id, task
    )
    anchor: dict[str, Any] = {
        "schema_version": "1.1",
        "source_revision": authority.source_revision,
        "source_tree_sha": binding["source_tree_sha"],
        "manifest_git_blob_sha": authority.manifest_git_blob_sha,
        "manifest_sha256": authority.manifest_sha256,
        "task_id_sha256": sha256(task_id.encode()).hexdigest(),
        "authentication_class": authentication_class,
        "task_contract_sha256": task_contract_sha256,
        "observation_count": len(observations),
        "pair_count": len(schedule),
        "expected_pair_schedule": schedule,
        "descriptor_event_count": len(cache.get("descriptor_events", ())),
        "descriptor_event_terminal_sha256": (
            cache["descriptor_events"][-1]["event_sha256"]
            if cache.get("descriptor_events") else None
        ),
    }
    anchor["transcript_sha256"] = _hash(anchor)
    return anchor


def _verify_topology_transcript_anchor(
    cache: Any, task_id: Any, authority: RepositoryAuthority, anchor: Any,
    task: WorkTask | Mapping[str, Any] | None = None,
) -> bool:
    try:
        if not isinstance(cache, dict) or not isinstance(task_id, str) \
                or not isinstance(anchor, dict):
            return False
        expected = _topology_transcript_anchor(cache, task_id, authority, task)
        return anchor == expected
    except (KeyError, TypeError, ValueError, OSError):
        return False


def _read_transcript_index(root: Path, directory: str, *, exact_only: bool) -> dict[str, Any]:
    """Index one repository-defined evidence class without trusting receipt flags."""
    raw_root = (root / directory).resolve(strict=True)
    if not raw_root.is_relative_to(root) or not raw_root.is_dir():
        raise ValueError(f"{directory} evidence directory is missing")
    paths = sorted(raw_root.glob("*.transcript.json"))
    if len(paths) > 4096:
        raise ValueError("raw transcript evidence count is invalid")
    # Diagnostic evidence is deliberately incapable of authenticating a
    # candidate.  Loading production authority here created a bootstrap cycle:
    # a diagnostic needed to run before readiness publication, while the loader
    # correctly rejects candidates without that publication.  Keep the two
    # evidence classes structurally separate.  Only the authenticating path may
    # consult repository-backed authority/readiness.
    authority: RepositoryAuthority | None = None
    exact_identity: tuple[str, str, str, str] | None = None
    if exact_only:
        repository_root = Path(__file__).resolve().parents[2]
        authority, source_record, _ = _load_operations_source_authority(repository_root)
        exact_identity = (
            authority.source_revision,
            source_record["candidate_tree_sha"],
            authority.manifest_git_blob_sha,
            authority.manifest_sha256,
        )
    records: list[dict[str, Any]] = []
    for path in paths:
        raw = path.read_bytes()
        try:
            transcript = json.loads(raw)
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError("raw transcript is invalid JSON") from exc
        current_transcript_keys = {
            "schema_version",
            "source_revision", "source_tree_sha", "manifest_git_blob_sha",
            "manifest_sha256", "task_id_sha256", "observation_count",
            "pair_count", "expected_pair_schedule", "descriptor_event_count",
            "descriptor_event_terminal_sha256", "authentication_class",
            "task_contract_sha256", "transcript_sha256",
        }
        legacy_transcript_keys = current_transcript_keys - {
            "authentication_class", "task_contract_sha256",
        }
        legacy_diagnostic = (
            not exact_only and transcript.get("schema_version") == "1.0"
        )
        expected_keys = legacy_transcript_keys if legacy_diagnostic else current_transcript_keys
        if set(transcript) != expected_keys:
            raise ValueError("raw transcript schema is not closed")
        schedule = transcript.get("expected_pair_schedule")
        identity = (
            transcript.get("source_revision"), transcript.get("source_tree_sha"),
            transcript.get("manifest_git_blob_sha"), transcript.get("manifest_sha256"),
        )
        if (transcript.get("schema_version") not in (
                    {"1.0", "1.1"} if legacy_diagnostic else {"1.1"}
                )
                or not isinstance(schedule, list)
                or type(transcript.get("observation_count")) is not int
                or transcript.get("observation_count") != len(schedule) * 2
                or type(transcript.get("pair_count")) is not int
                or transcript.get("pair_count") != len(schedule)
                or type(transcript.get("descriptor_event_count")) is not int
                or transcript.get("descriptor_event_count") < 0
                or not _HEX40.fullmatch(transcript.get("source_revision", ""))
                or not _HEX40.fullmatch(transcript.get("source_tree_sha", ""))
                or not _HEX40.fullmatch(transcript.get("manifest_git_blob_sha", ""))
                or not _HEX64.fullmatch(transcript.get("manifest_sha256", ""))
                or not _HEX64.fullmatch(transcript.get("task_id_sha256", ""))
                or (not legacy_diagnostic
                    and not _HEX64.fullmatch(transcript.get("task_contract_sha256", "")))
                or not _HEX64.fullmatch(transcript.get("transcript_sha256", ""))
                or transcript.get("transcript_sha256")
                != _hash({key: value for key, value in transcript.items()
                          if key != "transcript_sha256"})):
            raise ValueError("raw transcript semantics are invalid")
        if (not exact_only and not legacy_diagnostic
                and transcript.get("authentication_class")
                != "DIAGNOSTIC_NON_AUTHENTICATING"):
            raise ValueError("diagnostic transcript cannot claim authentication")
        terminal = transcript.get("descriptor_event_terminal_sha256")
        if terminal is not None and not _HEX64.fullmatch(terminal):
            raise ValueError("raw transcript terminal identity is invalid")
        if exact_only:
            assert authority is not None and exact_identity is not None
            if identity != exact_identity:
                raise ValueError("candidate authentication evidence is foreign")
            contract_by_hash = {
                spec["task_id_sha256"]: spec
                for spec in authority.execution_task_contracts.values()
            }
            task_spec = contract_by_hash.get(transcript["task_id_sha256"])
            if task_spec is None:
                raise ValueError("candidate task identity is not repository bound")
            expected_class = (
                "CANDIDATE_AUTHENTICATING" if task_spec["authentication_eligible"]
                else "EXECUTION_NON_AUTHENTICATING"
            )
            if (transcript.get("authentication_class") != expected_class
                    or transcript.get("task_contract_sha256") != _hash(task_spec)):
                raise ValueError("candidate task classification is not repository bound")
            if bool(schedule) != task_spec["authentication_eligible"]:
                raise ValueError("candidate pair schedule contradicts repository eligibility")
            prefix = path.name.removesuffix(".transcript.json")
            if not prefix.startswith(transcript["task_id_sha256"] + "-"):
                raise ValueError("candidate transcript filename is relabeled")
            receipt_path = raw_root / (prefix + ".receipt.json")
            events_path = raw_root / (prefix + ".events.json")
            receipt_raw = receipt_path.read_bytes()
            events_raw = events_path.read_bytes()
            receipt = json.loads(receipt_raw)
            events = json.loads(events_raw)
            if (set(receipt) != {
                    "task_id", "task_status", "process_status", "python_cache",
                    "authentication_class", "task_contract_sha256",
                }
                    or set(events) != {
                        "task_id_sha256", "instance_id", "descriptor_events",
                    }
                    or receipt.get("task_status") != "succeeded"
                    or receipt.get("process_status") != "succeeded"
                    or sha256(receipt.get("task_id", "").encode()).hexdigest()
                    != transcript["task_id_sha256"]
                    or receipt.get("authentication_class") != expected_class
                    or receipt.get("task_contract_sha256") != _hash(task_spec)
                    or events.get("task_id_sha256") != transcript["task_id_sha256"]
                    or events.get("instance_id")
                    != receipt.get("python_cache", {}).get("instance_id")
                    or events.get("descriptor_events")
                    != receipt.get("python_cache", {}).get("descriptor_events")
                    or not _verify_cache_receipt(
                        receipt.get("python_cache"), receipt.get("task_status"),
                        receipt.get("task_id"), receipt.get("process_status"), authority,
                    )
                    or not _verify_topology_transcript_anchor(
                        receipt.get("python_cache"), receipt.get("task_id"),
                        authority, transcript,
                    )):
                raise ValueError("candidate transcript sibling evidence is inconsistent")
        relative = str(path.relative_to(root))
        records.append({
            "path": relative,
            "sha256": sha256(raw).hexdigest(),
            "size_bytes": len(raw),
            "source_revision": transcript["source_revision"],
            "source_tree_sha": transcript["source_tree_sha"],
            "manifest_git_blob_sha": transcript["manifest_git_blob_sha"],
            "manifest_sha256": transcript["manifest_sha256"],
            "task_id_sha256": transcript["task_id_sha256"],
            "authentication_class": transcript.get(
                "authentication_class", "DIAGNOSTIC_NON_AUTHENTICATING"
            ),
            "task_contract_sha256": transcript.get(
                "task_contract_sha256", "0" * 64
            ),
            "observation_count": transcript["observation_count"],
            "pair_count": transcript["pair_count"],
            "expected_pair_schedule_sha256": _hash(schedule),
            "descriptor_event_count": transcript["descriptor_event_count"],
            "descriptor_event_terminal_sha256": terminal,
            "transcript_sha256": transcript["transcript_sha256"],
        })
    authenticating_records = [
        record for record in records
        if record.get("authentication_class") == "CANDIDATE_AUTHENTICATING"
    ]
    non_authenticating_records = [
        record for record in records
        if record.get("authentication_class") != "CANDIDATE_AUTHENTICATING"
    ]
    if exact_only and records:
        assert authority is not None
        expected_eligible = sum(
            bool(spec["authentication_eligible"])
            for spec in authority.execution_task_contracts.values()
        )
        expected_non_authenticating = len(authority.execution_task_contracts) - expected_eligible
        if (len(authenticating_records) != expected_eligible
                or len(non_authenticating_records) != expected_non_authenticating):
            raise ValueError("candidate execution task set is incomplete or duplicated")
    index: dict[str, Any] = {
        "schema_version": "2.0",
        "evidence_class": "candidate_authentication" if exact_only else "diagnostic_only",
        "authentication_status": (
            "VERIFIED" if exact_only and authenticating_records else
            "UNVERIFIED" if exact_only else "NON_AUTHENTICATING"
        ),
        "record_count": len(authenticating_records) if exact_only else len(records),
        "non_authenticating_record_count": (
            len(non_authenticating_records) if exact_only else len(records)
        ),
        "total_observation_count": sum(
            x["observation_count"] for x in authenticating_records
        ) if exact_only else sum(x["observation_count"] for x in records),
        "total_pair_count": sum(
            x["pair_count"] for x in authenticating_records
        ) if exact_only else sum(x["pair_count"] for x in records),
        "records": authenticating_records if exact_only else records,
        "non_authenticating_records": (
            non_authenticating_records if exact_only else records
        ),
    }
    index["index_sha256"] = _hash(index)
    return index


def build_operations_evidence_candidate(artifact_root: str | Path) -> dict[str, Any]:
    """Build the candidate-only authentication index from its closed evidence class."""
    root = Path(artifact_root).resolve(strict=True)
    return _read_transcript_index(root, "candidate-task-cache", exact_only=True)


def build_operations_diagnostic_index(artifact_root: str | Path) -> dict[str, Any]:
    """Preserve fixture/negative-test transcripts without authenticating them."""
    root = Path(artifact_root).resolve(strict=True)
    return _read_transcript_index(root, "diagnostic-task-cache", exact_only=False)


def _verify_artifact_checksum_manifest(root: Path, record: dict[str, Any]) -> bool:
    try:
        if set(record) != {"path", "sha256", "size_bytes", "entry_count"}:
            return False
        manifest_path = (root / record["path"]).resolve(strict=True)
        if not manifest_path.is_relative_to(root) or not manifest_path.is_file():
            return False
        raw = manifest_path.read_bytes()
        if (len(raw) != record["size_bytes"]
                or sha256(raw).hexdigest() != record["sha256"]):
            return False
        lines = raw.decode("utf-8").splitlines()
        if len(lines) != record["entry_count"] or not lines:
            return False
        seen: set[str] = set()
        for line in lines:
            digest, separator, relative = line.partition("  ")
            if (separator != "  " or not _HEX64.fullmatch(digest)
                    or relative in seen or not _canonical_relative_path(relative)):
                return False
            seen.add(relative)
            path = (root / relative).resolve(strict=True)
            if (not path.is_relative_to(root) or not path.is_file()
                    or sha256(path.read_bytes()).hexdigest() != digest):
                return False
        actual = {
            str(path.relative_to(root)) for path in root.rglob("*")
            if path.is_file() and path != manifest_path
        }
        return seen == actual
    except (KeyError, TypeError, ValueError, OSError, UnicodeDecodeError):
        return False


def verify_operations_anchored_artifact(*, repository_root: str | Path,
                                        artifact_zip: str | Path,
                                        extracted_root: str | Path) -> bool:
    """Verify one retained GitHub artifact against immutable operations records.

    File paths identify presented evidence only.  Authority, source revision,
    artifact digest, transcript roots/counts and pair schedules are loaded from
    fixed repository-owned records and cannot be selected by the caller.
    """
    try:
        root = Path(repository_root).resolve(strict=True)
        authority, source_record, source_identity = _load_operations_source_authority(root)
        evidence, _ = _load_operations_json(
            root, _revision_record_path(
                _OPERATIONS_EVIDENCE_RECORD_DIR, authority.source_revision
            )
        )
        required = {
            "schema_version", "kind", "source_authority_record",
            "candidate_revision", "candidate_tree_sha", "workflow_run",
            "artifact", "artifact_checksum_manifest", "topology_transcript_index",
        }
        if (set(evidence) != required or evidence["schema_version"] != "1.0"
                or evidence["kind"] != "project_om_workbench_evidence_anchor"
                or evidence["candidate_revision"] != source_record["candidate_revision"]
                or evidence["candidate_tree_sha"] != source_record["candidate_tree_sha"]):
            return False
        expected_source_identity = {
            key: source_identity[key]
            for key in ("path", "git_blob_sha", "sha256", "size_bytes")
        }
        if evidence["source_authority_record"] != expected_source_identity:
            return False
        workflow = evidence["workflow_run"]
        if (not isinstance(workflow, dict) or set(workflow) != {
            "run_id", "job_id", "artifact_id", "artifact_name",
            "source_revision", "source_tree_sha",
        } or workflow["source_revision"] != authority.source_revision
                or workflow["source_tree_sha"] != source_record["candidate_tree_sha"]
                or any(not isinstance(workflow[key], (str, int))
                       or isinstance(workflow[key], bool)
                       for key in ("run_id", "job_id", "artifact_id"))
                or not isinstance(workflow["artifact_name"], str)
                or not workflow["artifact_name"]):
            return False
        artifact = evidence["artifact"]
        archive = Path(artifact_zip).resolve(strict=True)
        archive_bytes = archive.read_bytes()
        if (not isinstance(artifact, dict) or set(artifact) != {
            "sha256", "size_bytes",
        } or len(archive_bytes) != artifact["size_bytes"]
                or sha256(archive_bytes).hexdigest() != artifact["sha256"]):
            return False
        extracted = Path(extracted_root).resolve(strict=True)
        if not _verify_artifact_checksum_manifest(
            extracted, evidence["artifact_checksum_manifest"]
        ):
            return False
        candidate = build_operations_evidence_candidate(extracted)
        candidate_path = (extracted / "operations-evidence-candidate.json").resolve(strict=True)
        candidate_bytes = candidate_path.read_bytes()
        if candidate_bytes != _canonical(candidate) + b"\n":
            return False
        anchored = evidence["topology_transcript_index"]
        if anchored != {
            "path": "operations-evidence-candidate.json",
            "sha256": sha256(candidate_bytes).hexdigest(),
            "size_bytes": len(candidate_bytes),
            "authentication_status": candidate["authentication_status"],
            "record_count": candidate["record_count"],
            "total_observation_count": candidate["total_observation_count"],
            "total_pair_count": candidate["total_pair_count"],
            "index_sha256": candidate["index_sha256"],
        }:
            return False
        if (candidate["authentication_status"] != "VERIFIED"
                or candidate["evidence_class"] != "candidate_authentication"
                or candidate["record_count"] < 1 or candidate["total_pair_count"] < 1):
            return False
        revisions = {item["source_revision"] for item in candidate["records"]}
        trees = {item["source_tree_sha"] for item in candidate["records"]}
        manifests = {
            (item["manifest_git_blob_sha"], item["manifest_sha256"])
            for item in candidate["records"]
        }
        return (revisions == {authority.source_revision}
                and trees == {source_record["candidate_tree_sha"]}
                and manifests == {(
                    authority.manifest_git_blob_sha, authority.manifest_sha256,
                )})
    except (KeyError, TypeError, ValueError, OSError, subprocess.CalledProcessError):
        return False


def _execute(task: WorkTask, root: Path, out: Path, limits: WorkLimits,
             batch_deadline: float,
             authority: RepositoryAuthority) -> dict[str, Any]:
    repository_directory_binding = _repository_directory_binding(authority)
    cache_receipt = _empty_python_cache_receipt(limits, task.task_id)
    cache_receipt["repository_directory_binding"] = json.loads(
        _canonical(repository_directory_binding)
    )
    cache_receipt["_repository_cache_root_prefix"] = (
        cache_receipt["_cache_name"] + "/"
        + repository_directory_binding["checkout_path"].lstrip("/")
    )
    record: dict[str, Any] = {
        **json.loads(_canonical(asdict(task))), "kind": "python_command_not_model_agent",
        "status": "failed", "process_status": "failed", "started_at": _stamp(), "finished_at": None, "pid": None, "returncode": None,
        "error": None, "duration_seconds": None, "output_bytes": 0,
        "stdout_stderr_log": f"{task.task_id}.log", "output_sha256": None,
        "artifacts": {}, "python_cache": cache_receipt,
        "topology_transcript_anchor": None,
    }
    begin = time.monotonic()
    deadline = min(batch_deadline, begin + limits.task_timeout_seconds)
    buffer = bytearray()
    process = None
    handle: _PythonCacheHandle | None = None
    selector = selectors.DefaultSelector()
    try:
        if begin >= batch_deadline:
            record["status"] = "batch_timeout"
            record["process_status"] = "timed_out"
            return record
        handle = _new_python_cache(root, cache_receipt)
        env = {"PATH": os.defpath, "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8",
               "PYTHONHASHSEED": "0", "PYTHONUNBUFFERED": "1", "PYTHONDONTWRITEBYTECODE": "1",
               "PYTHONPYCACHEPREFIX": str(handle.path)}
        argv = tuple(value.replace("{workbench_output}", str(out)) for value in task.argv)
        process = subprocess.Popen(argv, cwd=root, env=env, stdin=subprocess.DEVNULL,
                                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                   start_new_session=True, shell=False)
        record["pid"] = process.pid
        assert process.stdout is not None
        os.set_blocking(process.stdout.fileno(), False)
        selector.register(process.stdout, selectors.EVENT_READ)
        reason = None
        next_cache_sample = time.monotonic()
        while selector.get_map() or process.poll() is None:
            now = time.monotonic()
            if now >= next_cache_sample:
                violation = _sample_python_cache(handle, cache_receipt, limits, begin)
                next_cache_sample = now + limits.python_cache_monitor_interval_seconds
                if violation is not None:
                    cache_receipt["monitor"]["violation"] = violation
                    _record_monitor_event(cache_receipt, handle, violation)
                    reason = "cache_monitor"
                    break
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                reason = "batch_timeout" if batch_deadline <= deadline else "timed_out"
                break
            for key, _ in selector.select(timeout=min(.02, remaining)):
                chunk = os.read(key.fd, 65536)
                if not chunk:
                    selector.unregister(key.fileobj)
                    continue
                capacity = limits.output_limit_bytes - len(buffer)
                buffer.extend(chunk[:capacity])
                if len(chunk) > capacity:
                    reason = "output_limit"
                    break
            if reason is not None:
                break
        if reason is not None:
            record["status"] = reason
            record["process_status"] = (
                "timed_out" if reason in {"timed_out", "batch_timeout"}
                else "failed"
            )
        else:
            terminal = "succeeded" if process.wait(timeout=5) == 0 else "failed"
            record["status"] = record["process_status"] = terminal
    except Exception as exc:
        record["status"] = record["process_status"] = "failed"
        record["error"] = type(exc).__name__
        if handle is None and cache_receipt["cleanup"]["result"] == "not_started":
            cache_receipt["creation"].update(
                stage="parent_open", completed=False, failure_stage="parent_open"
            )
            cache_receipt["cleanup"].update(
                attempted=True, cleaned=False, result="creation_failed",
                residual_state="present", causes=["creation_failed", "residual_present"],
            )
            _cache_event(
                cache_receipt, stage="creation", action="creation_failed",
                child_name="/tmp", detail={"failure_stage": "parent_open"},
            )
            _cache_event(
                cache_receipt, stage="cleanup", action="cleanup_completed",
                child_name=cache_receipt["_container_name"],
                detail={"attempted": True, "cleaned": False,
                        "residual_state": "present"},
            )
    finally:
        if process is not None:
            try:
                _terminate(process)
            except Exception as exc:
                record["status"] = "cleanup_failed"
                record["error"] = type(exc).__name__
            record["returncode"] = process.returncode
            if process.stdout is not None:
                process.stdout.close()
        selector.close()
        if handle is not None:
            if cache_receipt["monitor"]["violation"] is None:
                violation = _sample_python_cache(handle, cache_receipt, limits, begin)
                if violation is not None:
                    cache_receipt["monitor"]["violation"] = violation
                    _record_monitor_event(cache_receipt, handle, violation)
                    record["status"] = "cleanup_failed"
                    record["error"] = "CacheMonitorViolation"
            _close_python_cache(handle, cache_receipt, limits)
            result = _derived_cache_result(
                cache_receipt["monitor"]["violation"],
                cache_receipt["cleanup"]["causes"],
            )
            cache_receipt["cleanup"]["result"] = result or "interrupted"
            result = cache_receipt["cleanup"]["result"]
            if result == "resource_limit":
                record["status"] = "cache_limit"
                record["error"] = "CacheResourceLimit"
            elif result == "creation_failed":
                record["status"] = "failed"
            elif result != "clean":
                record["status"] = "cleanup_failed"
                record["error"] = "CacheLifecycleError"
        for private in (
            "_container_name", "_cache_name", "_path",
            "_topology_snapshot", "_repository_cache_root_prefix",
        ):
            cache_receipt.pop(private, None)
        cache_receipt["topology_evidence"]["monitor_samples"] = (
            cache_receipt["monitor"]["samples"]
        )
        cache_receipt["topology_evidence"]["event_count"] = len(
            cache_receipt["descriptor_events"]
        )
        unsigned_cache = dict(cache_receipt)
        unsigned_cache.pop("receipt_sha256", None)
        cache_receipt["receipt_sha256"] = _hash(unsigned_cache)
        if not _verify_cache_receipt(
            cache_receipt, record["status"], task.task_id, record["process_status"],
            authority,
        ):
            record["status"] = "cleanup_failed"
            record["error"] = "InvalidCacheReceipt"
        _persist_raw_cache_evidence(
            task, record["status"], record["process_status"], cache_receipt,
            authority,
        )
        transcript = _topology_transcript_anchor(
            cache_receipt, task.task_id, authority, task
        )
        transcript_dir = out / "topology-transcripts"
        transcript_dir.mkdir(mode=0o700, exist_ok=True)
        transcript_name = f"topology-transcripts/{task.task_id}.json"
        transcript_bytes = _canonical(transcript)
        (out / transcript_name).write_bytes(transcript_bytes)
        record["topology_transcript_anchor"] = {
            "path": transcript_name,
            "sha256": sha256(transcript_bytes).hexdigest(),
            "size_bytes": len(transcript_bytes),
        }
        data = bytes(buffer)
        (out / f"{task.task_id}.log").write_bytes(data)
        record.update(finished_at=_stamp(), duration_seconds=time.monotonic() - begin,
                      output_bytes=len(data), output_sha256=sha256(data).hexdigest())
        declared: dict[str, dict[str, Any]] = {}
        missing = False
        for name in task.artifact_paths:
            path = (out / name).resolve()
            if not path.is_relative_to(out) or not path.is_file():
                missing = True
                continue
            artifact = path.read_bytes()
            declared[name] = {"sha256": sha256(artifact).hexdigest(), "size_bytes": len(artifact)}
        record["artifacts"] = declared
        if record["status"] == "succeeded" and missing:
            record["status"] = "artifact_missing"
            record["error"] = "MissingDeclaredArtifact"
    return record


def _run_batch_to_directory(tasks: Sequence[WorkTask], *, root: str | Path, output_dir: Path,
                            authority: RepositoryAuthority, limits: WorkLimits,
                            run_id: str) -> dict[str, Any]:
    """Execute a finite trusted-code DAG and persist per-task receipts/checkpoints.

    POSIX hosts only, because descendant cleanup requires process groups. Output
    directory must be new; old logs are never overwritten. A checkpoint is audit
    data, not permission to skip reruns or proof of independent model execution.
    """
    if os.name != "posix":
        raise RuntimeError("POSIX process groups are required")
    _validate_graph(tasks, limits.maximum_tasks)
    root = Path(root).resolve(strict=True)
    if not root.is_dir():
        raise ValueError("root must be a directory")
    authority = _load_boundary_authority(root, authority)
    _validate_task_sources(tasks, authority)
    source_revision = authority.source_revision
    source_paths = tuple(authority.files)
    repository_directory_binding = _repository_directory_binding(authority)
    before = snapshot(root, source_paths)
    if before != {path: entry.sha256 for path, entry in authority.files.items()}:
        raise ValueError("current source bytes do not match repository authority")
    out = output_dir
    out.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    deadline = start + limits.batch_timeout_seconds
    report: dict[str, Any] = {
        "schema_version": "1.2", "scope": "bounded_trusted_python_commands",
        "run_id": run_id, "package_state": "building",
        "source_revision": source_revision, "source_files_before": before,
        "source_files_after": None, "source_snapshot_unchanged": None,
        "limits": asdict(limits), "started_at": _stamp(), "finished_at": None,
        "task_plan": [json.loads(_canonical(asdict(t))) for t in tasks], "tasks": [], "all_succeeded": False,
        "independent_model_agents_started": 0, "native_chatgpt_settings_changed": False,
        "research_quality_certified": False,
        "repository_authority": {
            "authority_id": authority.authority_id,
            "manifest_path": authority.manifest_path,
            "manifest_git_blob_sha": authority.manifest_git_blob_sha,
            "manifest_sha256": authority.manifest_sha256,
            "policy_sha256": authority.policy_sha256,
        },
        "repository_directory_binding": repository_directory_binding,
        "command_source_authentication": {
            task.task_id: {
                "source_path": task.source_path,
                "git_blob_sha": authority.files[task.source_path].git_blob_sha,
                "sha256": authority.files[task.source_path].sha256,
            }
            for task in tasks
        },
        "artifact_manifest": None,
    }
    results: dict[str, dict[str, Any]] = {}
    pending = {t.task_id: t for t in tasks}
    running = {}

    def checkpoint() -> None:
        report["tasks"] = [results[t.task_id] for t in tasks if t.task_id in results]
        partial = out / "checkpoint.tmp"
        partial.write_bytes(_canonical(report))
        os.replace(partial, out / "checkpoint.json")

    checkpoint()
    with ThreadPoolExecutor(max_workers=limits.parallel_commands) as pool:
        while pending or running:
            for key, task in list(pending.items()):
                failed = [d for d in task.dependencies if d in results and results[d]["status"] != "succeeded"]
                if failed or time.monotonic() >= deadline:
                    results[key] = {**json.loads(_canonical(asdict(task))), "kind": "not_executed",
                                    "status": "blocked_dependency" if failed else "blocked_budget",
                                    "blocked_by": failed, "pid": None, "artifacts": {}}
                    del pending[key]
                    checkpoint()
                elif all(d in results for d in task.dependencies) and len(running) < limits.parallel_commands:
                    future = pool.submit(
                        _execute, task, root, out, limits, deadline,
                        authority,
                    )
                    running[future] = key
                    del pending[key]
            if running:
                done, _ = wait(running, timeout=.02, return_when=FIRST_COMPLETED)
                for future in done:
                    key = running.pop(future)
                    results[key] = future.result()
                    (out / f"{key}.json").write_bytes(_canonical(results[key]))
                    checkpoint()
    try:
        after = snapshot(root, source_paths)
        report["source_files_after"] = after
        report["source_snapshot_unchanged"] = before == after
    except (ValueError, OSError):
        report["source_snapshot_unchanged"] = False
    report["finished_at"] = _stamp()
    report["duration_seconds"] = time.monotonic() - start
    report["all_succeeded"] = bool(report["source_snapshot_unchanged"]) and all(
        results[t.task_id]["status"] == "succeeded" for t in tasks
    )
    checkpoint()
    artifacts: dict[str, dict[str, Any]] = {}
    required = {"checkpoint.json"}
    for task in report["tasks"]:
        if task["kind"] != "not_executed":
            required.update((f"{task['task_id']}.json", task["stdout_stderr_log"]))
            required.add(task["topology_transcript_anchor"]["path"])
        required.update(task.get("artifacts", {}))
    for name in sorted(required):
        path = out / name
        if not path.is_file():
            raise RuntimeError(f"required workbench artifact missing: {name}")
        data = path.read_bytes()
        artifacts[name] = {"sha256": sha256(data).hexdigest(), "size_bytes": len(data)}
    report["artifact_manifest"] = artifacts
    report["package_state"] = "complete"
    report["report_sha256"] = _hash(report)
    (out / "report.json").write_bytes(_canonical(report))
    return report


def run_batch(tasks: Sequence[WorkTask], *, root: str | Path, output_dir: str | Path,
              authority: RepositoryAuthority, limits: WorkLimits | None = None,
              run_id: str | None = None) -> dict[str, Any]:
    """Build and verify a complete package before publishing its final path.

    Task failures are evidence and are published with their receipts and logs. An
    internal packaging error leaves no partial final directory and never replaces
    an earlier package.
    """
    return _run_batch_package(
        tasks, root=root, output_dir=output_dir, authority=authority,
        limits=limits, run_id=run_id, _test_failure_capture=None,
    )


def _run_batch_package(
    tasks: Sequence[WorkTask], *, root: str | Path, output_dir: str | Path,
    authority: RepositoryAuthority, limits: WorkLimits | None,
    run_id: str | None, _test_failure_capture: Path | None,
) -> dict[str, Any]:
    """Internal package builder; production always disables failure capture."""
    authority = _load_boundary_authority(root, authority)
    limits = limits or WorkLimits()
    run_id = run_id or f"workbench-{uuid.uuid4().hex}"
    _id(run_id)
    out = Path(output_dir).absolute()
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        raise FileExistsError(str(out))
    lock = out.with_name(f".{out.name}.package.lock")
    lock_fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    staging: Path | None = None
    try:
        os.close(lock_fd)
        staging = Path(tempfile.mkdtemp(prefix=f".{out.name}.staging-", dir=out.parent))
        staging.rmdir()  # the internal builder retains create-new semantics
        report = _run_batch_to_directory(
            tasks, root=root, output_dir=staging, authority=authority,
            limits=limits, run_id=run_id,
        )
        if _test_failure_capture is None:
            if not _verify_package_bytes(report, staging, authority):
                raise RuntimeError("workbench package failed internal verification")
        else:
            mismatch = _package_mismatch_code(report, staging, authority)
            if mismatch != "ok":
                requested = Path(_test_failure_capture).absolute()
                capture = requested.parent.resolve(strict=True) / requested.name
                if capture.exists() or capture.is_symlink():
                    raise FileExistsError(str(capture))
                os.rename(staging, capture)
                staging = None
                (capture / "package-mismatch-code.txt").write_text(mismatch + "\n")
                raise RuntimeError(
                    f"workbench package failed internal verification [{mismatch}]"
                )
        if out.exists():
            raise FileExistsError(str(out))
        os.rename(staging, out)
        staging = None
        try:
            parent_fd = os.open(out.parent, os.O_RDONLY)
            try:
                os.fsync(parent_fd)
            finally:
                os.close(parent_fd)
        except OSError:
            pass
        return report
    finally:
        if staging is not None:
            shutil.rmtree(staging, ignore_errors=True)
        try:
            lock.unlink()
        except FileNotFoundError:
            pass


def _run_batch_for_test_diagnostic(
    tasks: Sequence[WorkTask], *, root: str | Path, output_dir: str | Path,
    failed_staging_dir: str | Path, authority: RepositoryAuthority,
    limits: WorkLimits | None = None, run_id: str | None = None,
) -> dict[str, Any]:
    """Private test helper that retains one failed staging package and its code.

    Normal ``run_batch`` has no switch, environment variable, or runtime path to
    this behavior.  Tests must deliberately import this private helper and supply
    a distinct capture directory.
    """
    return _run_batch_package(
        tasks, root=root, output_dir=output_dir, authority=authority,
        limits=limits, run_id=run_id,
        _test_failure_capture=Path(failed_staging_dir),
    )


def _verify_package_bytes(report: dict[str, Any], output_dir: str | Path,
                          authority: RepositoryAuthority) -> bool:
    """Verify package completeness without reclassifying a source-mutation failure."""
    return _package_mismatch_code(report, output_dir, authority) == "ok"


_PACKAGE_MISMATCH_CODES = frozenset({
    "ok", "header", "report_hash", "report_path", "report_bytes",
    "checkpoint_tasks", "artifact_manifest", "transcript_record",
    "task_artifacts", "successful_artifact_closure", "undeclared_artifact",
    "artifact_closure", "artifact_identity", "artifact_path", "artifact_hash",
    "task_artifact_binding", "transcript_path", "transcript_hash",
    "transcript_artifact_binding", "transcript_semantics", "cache_receipt",
    "task_receipt", "task_output", "malformed",
})


def _package_mismatch_code(report: dict[str, Any], output_dir: str | Path,
                           authority: RepositoryAuthority) -> str:
    """Return one stable private code for the first failed package clause.

    The production boundary exposes only ``_verify_package_bytes``' boolean.  The
    finite codes exist so tests can preserve and classify failed staging bytes
    without turning caller-supplied diagnostics into authentication authority.
    """
    try:
        if (not isinstance(authority, RepositoryAuthority) or not authority.verified
                or report.get("schema_version") != "1.2"
                or report.get("package_state") != "complete"
                or not isinstance(report.get("run_id"), str)
                or not _repository_directory_binding_matches(
                    report.get("repository_directory_binding"),
                    _repository_directory_binding(authority),
                )):
            return "header"
        payload = dict(report)
        expected = payload.pop("report_sha256", None)
        if not isinstance(expected, str) or expected != _hash(payload):
            return "report_hash"
        out = Path(output_dir).resolve(strict=True)
        report_path = (out / "report.json").resolve(strict=True)
        if not report_path.is_relative_to(out):
            return "report_path"
        if json.loads(report_path.read_bytes()) != report:
            return "report_bytes"
        checkpoint = json.loads((out / "checkpoint.json").read_bytes())
        if checkpoint.get("tasks") != report["tasks"]:
            return "checkpoint_tasks"
        artifacts = report["artifact_manifest"]
        if not isinstance(artifacts, dict) or not artifacts:
            return "artifact_manifest"
        required_artifacts = {"checkpoint.json"}
        plans = {item["task_id"]: item for item in report["task_plan"]}
        for task in report["tasks"]:
            if task["kind"] != "not_executed":
                required_artifacts.update((f"{task['task_id']}.json", task["stdout_stderr_log"]))
                anchor_record = task.get("topology_transcript_anchor")
                if not isinstance(anchor_record, dict) or set(anchor_record) != {
                    "path", "sha256", "size_bytes",
                }:
                    return "transcript_record"
                required_artifacts.add(anchor_record["path"])
            declared = task.get("artifacts")
            if not isinstance(declared, dict):
                return "task_artifacts"
            planned = set(plans[task["task_id"]]["artifact_paths"])
            if task["status"] == "succeeded" and set(declared) != planned:
                return "successful_artifact_closure"
            if not set(declared) <= planned:
                return "undeclared_artifact"
            required_artifacts.update(declared)
        if set(artifacts) != required_artifacts:
            return "artifact_closure"
        for name, identity_record in artifacts.items():
            if (not isinstance(name, str) or not isinstance(identity_record, dict)
                    or set(identity_record) != {"sha256", "size_bytes"}):
                return "artifact_identity"
            path = (out / name).resolve(strict=True)
            if not path.is_relative_to(out):
                return "artifact_path"
            data = path.read_bytes()
            if (len(data) != identity_record["size_bytes"]
                    or sha256(data).hexdigest() != identity_record["sha256"]):
                return "artifact_hash"
        for task in report["tasks"]:
            for name, identity_record in task["artifacts"].items():
                if artifacts.get(name) != identity_record:
                    return "task_artifact_binding"
            if task["kind"] == "not_executed":
                continue
            anchor_record = task["topology_transcript_anchor"]
            anchor_path = (out / anchor_record["path"]).resolve(strict=True)
            if not anchor_path.is_relative_to(out):
                return "transcript_path"
            anchor_bytes = anchor_path.read_bytes()
            if (len(anchor_bytes) != anchor_record["size_bytes"]
                    or sha256(anchor_bytes).hexdigest() != anchor_record["sha256"]):
                return "transcript_hash"
            if artifacts.get(anchor_record["path"]) != {
                        "sha256": anchor_record["sha256"],
                        "size_bytes": anchor_record["size_bytes"],
                    }:
                return "transcript_artifact_binding"
            if not _verify_topology_transcript_anchor(
                        task.get("python_cache"), task.get("task_id"), authority,
                        json.loads(anchor_bytes), task,
                    ):
                return "transcript_semantics"
            if not _verify_cache_receipt(
                task.get("python_cache"), task.get("status"),
                task.get("task_id"), task.get("process_status"),
                authority,
            ):
                return "cache_receipt"
            receipt_name = f"{task['task_id']}.json"
            if json.loads((out / receipt_name).read_bytes()) != task:
                return "task_receipt"
            data = (out / task["stdout_stderr_log"]).read_bytes()
            if len(data) != task["output_bytes"] or sha256(data).hexdigest() != task["output_sha256"]:
                return "task_output"
        return "ok"
    except (ValueError, TypeError, OSError, KeyError):
        return "malformed"


_IMPROVEMENT_EVIDENCE_PATHS = {
    "numerical/evaluation.json",
    "numerical/learning-ledger.jsonl",
    "numerical/ledger-entry.json",
    "numerical/ledger-head.json",
    "numerical/checksum-index.json",
    "numerical/verification.json",
    "numerical/runtime-identity.json",
    "numerical/case-allocation.json",
    "numerical/operations-authority.json",
    "numerical/commands.json",
    "numerical/clean-status.json",
    "numerical/frozen-candidates.json",
    "numerical/candidate-inputs.json",
    "numerical/euler-8-execution.json",
    "numerical/euler-16-execution.json",
    "numerical/heun-8-execution.json",
}


def _argument(argv: Sequence[str], name: str) -> str:
    """Return one required option value from a recorded direct-command argv."""
    positions = [index for index, value in enumerate(argv) if value == name]
    if len(positions) != 1 or positions[0] + 1 >= len(argv):
        raise ValueError(f"missing or repeated evidence option: {name}")
    return argv[positions[0] + 1]


def _candidate_identity(authority: RepositoryAuthority, candidate_id: str) -> str:
    """Reconstruct the identity committed by RepositoryAuthority.bind_candidate."""
    spec = authority.candidate_specs[candidate_id]
    source = authority.files[spec["source_path"]]
    return _hash({
        "authority_id": authority.authority_id,
        "repository_revision": authority.source_revision,
        "source_path": spec["source_path"],
        "source_git_blob_sha": source.git_blob_sha,
        "source_sha256": source.sha256,
        "callable_qualname": spec["callable_qualname"],
        "config_sha256": spec["config_sha256"],
        "dependencies_sha256": spec["dependencies_sha256"],
        "candidate_id": candidate_id,
        "version": spec["version"],
    })


def _verify_improvement_evidence(report: dict[str, Any], out: Path,
                                 authority: RepositoryAuthority) -> bool:
    """Bind a successful numerical package across every retained evidence view.

    Artifact SHA-256 values establish byte integrity only.  This check additionally
    requires the evaluation, exact ledger row/JSONL bytes, ledger-head receipt,
    batch report, recorded argv and repository authority to describe one run.
    """
    evidence_tasks = [
        task for task in report["tasks"]
        if set(task.get("artifact_paths", ())) == _IMPROVEMENT_EVIDENCE_PATHS
    ]
    if not evidence_tasks:
        return True
    if len(evidence_tasks) != 1:
        return False
    task = evidence_tasks[0]
    if task.get("status") != "succeeded":
        # An unsuccessful task may legitimately have no complete nested package.
        return not (_IMPROVEMENT_EVIDENCE_PATHS <= set(task.get("artifacts", ())))

    evaluation_bytes = (out / "numerical/evaluation.json").read_bytes()
    ledger_bytes = (out / "numerical/learning-ledger.jsonl").read_bytes()
    entry_bytes = (out / "numerical/ledger-entry.json").read_bytes()
    head_bytes = (out / "numerical/ledger-head.json").read_bytes()
    ledger_lines = ledger_bytes.splitlines()
    if (not ledger_lines or any(not line.strip() for line in ledger_lines)
            or json.loads(ledger_lines[-1]) != json.loads(entry_bytes)):
        return False
    evaluation = json.loads(evaluation_bytes)
    row = json.loads(entry_bytes)
    head = json.loads(head_bytes)

    evaluation_unsigned = dict(evaluation)
    evaluation_hash = evaluation_unsigned.pop("report_sha256", None)
    row_unsigned = dict(row)
    row_hash = row_unsigned.pop("entry_sha256", None)
    if (not isinstance(evaluation_hash, str) or evaluation_hash != _hash(evaluation_unsigned)
            or not isinstance(row_hash, str) or row_hash != _hash(row_unsigned)
            or row.get("kind") != "evaluation" or row.get("payload") != evaluation):
        return False

    plan = next(item for item in report["task_plan"] if item["task_id"] == task["task_id"])
    expected_run = _argument(plan["argv"], "--run-id")
    expected_revision = _argument(plan["argv"], "--source-revision")
    operations_argument = Path(_argument(plan["argv"], "--operations-root"))
    operations_identity = json.loads((out / "numerical/operations-authority.json").read_bytes())
    expected_previous_head = operations_identity.get("previous_ledger_head")
    if (_argument(plan["argv"], "--output") != "{workbench_output}/numerical"
            or not operations_argument.is_absolute()
            or str(operations_argument).startswith(str(out))):
        return False

    authority_identity = {
        "authority_id": authority.authority_id,
        "source_revision": authority.source_revision,
        "manifest_path": authority.manifest_path,
        "manifest_git_blob_sha": authority.manifest_git_blob_sha,
        "manifest_sha256": authority.manifest_sha256,
        "policy_sha256": authority.policy_sha256,
    }
    if (expected_run != report["run_id"] or expected_revision != report["source_revision"]
            or expected_revision != authority.source_revision
            or evaluation.get("run_id") != expected_run or head.get("run_id") != expected_run
            or evaluation.get("source_revision") != expected_revision
            or head.get("source_revision") != expected_revision
            or evaluation.get("repository_authority") != authority_identity
            or report.get("repository_authority") != {
                key: authority_identity[key] for key in authority_identity if key != "source_revision"
            }):
        return False

    frozen = json.loads((out / "numerical/frozen-candidates.json").read_bytes())
    runtime = json.loads((out / "numerical/runtime-identity.json").read_bytes())
    clean = json.loads((out / "numerical/clean-status.json").read_bytes())
    candidate_inputs = json.loads((out / "numerical/candidate-inputs.json").read_bytes())
    if (set(evaluation.get("candidate_identities", {})) != set(frozen)
            or any(evaluation["candidate_identities"].get(name) != item.get("identity_sha256")
                   for name, item in frozen.items())
            or evaluation.get("runtime_identity_sha256") != runtime.get("identity_sha256")
            or any(set(item) != {"case_id", "inputs"} for item in candidate_inputs)
            or clean != {"clean": True, "post": "", "pre": ""}):
        return False

    return (
        head.get("schema_version") == "2.0"
        and head.get("authority_id") == authority.authority_id
        and head.get("evaluation_report_sha256") == evaluation_hash
        and head.get("ledger_sequence") == row.get("sequence")
        and head.get("previous_ledger_head") == expected_previous_head
        and row.get("previous_sha256") == expected_previous_head
        and head.get("ledger_entry_sha256") == row_hash
        and head.get("ledger_head") == row_hash
        and evaluation.get("evidence_identity_authenticated") is True
        and evaluation.get("source_revision_authenticated") is True
        and evaluation.get("public_fixture_development_only") is True
        and evaluation.get("production_promotion_performed") is False
        and evaluation.get("scientific_capability_certified") is False
        and evaluation.get("policy") == dict(authority.policy)
        and evaluation.get("allocation_sha256") == authority.files[authority.case_allocation_path].sha256
        and evaluation.get("operations_ledger_authority") == {
            key: operations_identity[key] for key in (
                "operations_revision", "readiness_path", "pointer_path", "ledger_path",
                "reservation_id", "identity_sha256",
            )
        }
        and bool(evaluation.get("validation_case_identities"))
    )


def verify_batch_report(report: dict[str, Any], output_dir: str | Path,
                        authority: RepositoryAuthority) -> bool:
    """Require the exact authority, report, checkpoint, receipts, logs and sources."""
    try:
        authority = _load_boundary_authority(authority.root, authority)
        if not _verify_package_bytes(report, output_dir, authority):
            return False
        out = Path(output_dir).resolve(strict=True)
        identity = report["repository_authority"]
        if (report["source_revision"] != authority.source_revision
                or identity["authority_id"] != authority.authority_id
                or identity["manifest_sha256"] != authority.manifest_sha256
                or identity["manifest_git_blob_sha"] != authority.manifest_git_blob_sha
                or identity["policy_sha256"] != authority.policy_sha256):
            return False
        expected_directory_binding = _repository_directory_binding(authority)
        if not _repository_directory_binding_matches(
            report.get("repository_directory_binding"), expected_directory_binding
        ):
            return False
        raw_plan = report["task_plan"]
        if not isinstance(raw_plan, list) or not raw_plan:
            return False
        plan_tasks = []
        for item in raw_plan:
            if set(item) != {
                "task_id", "argv", "dependencies", "owner_role", "source_path", "artifact_paths"
            }:
                return False
            plan_tasks.append(WorkTask(
                item["task_id"], tuple(item["argv"]), tuple(item["dependencies"]),
                item["owner_role"], item["source_path"], tuple(item["artifact_paths"]),
            ))
        _validate_graph(plan_tasks, report["limits"]["maximum_tasks"])
        _validate_task_sources(plan_tasks, authority)
        plans = {task.task_id: json.loads(_canonical(asdict(task))) for task in plan_tasks}
        if set(plans) != {task["task_id"] for task in report["tasks"]}:
            return False
        for task in report["tasks"]:
            plan = plans[task["task_id"]]
            if any(task.get(key) != plan[key] for key in plan):
                return False
        expected_sources = {path: entry.sha256 for path, entry in authority.files.items()}
        if (report["source_files_before"] != expected_sources
                or report["source_files_after"] != expected_sources
                or snapshot(authority.root, tuple(authority.files)) != expected_sources):
            return False
        artifacts = report["artifact_manifest"]
        required_artifacts = {"checkpoint.json"}
        for task in report["tasks"]:
            if task["kind"] != "not_executed":
                required_artifacts.update((f"{task['task_id']}.json", task["stdout_stderr_log"]))
                anchor_record = task.get("topology_transcript_anchor")
                if not isinstance(anchor_record, dict):
                    return False
                required_artifacts.add(anchor_record["path"])
            declared = task.get("artifacts")
            if not isinstance(declared, dict):
                return False
            planned = set(plans[task["task_id"]]["artifact_paths"])
            if task["status"] == "succeeded" and set(declared) != planned:
                return False
            if not set(declared) <= planned:
                return False
            required_artifacts.update(declared)
        if set(artifacts) != required_artifacts:
            return False
        expected_commands = {
            task["task_id"]: {
                "source_path": task["source_path"],
                "git_blob_sha": authority.files[task["source_path"]].git_blob_sha,
                "sha256": authority.files[task["source_path"]].sha256,
            }
            for task in raw_plan
        }
        if report.get("command_source_authentication") != expected_commands:
            return False
        for task in report["tasks"]:
            for name, identity_record in task["artifacts"].items():
                if artifacts.get(name) != identity_record:
                    return False
        for task in report["tasks"]:
            if task["kind"] == "not_executed":
                continue
            receipt_name = f"{task['task_id']}.json"
            if receipt_name not in artifacts or json.loads((out / receipt_name).read_bytes()) != task:
                return False
            name = task["stdout_stderr_log"]
            if name not in artifacts:
                return False
            path = (out / name).resolve(strict=True)
            if not path.is_relative_to(out):
                return False
            data = path.read_bytes()
            if len(data) != task["output_bytes"] or sha256(data).hexdigest() != task["output_sha256"]:
                return False
        return _verify_improvement_evidence(report, out, authority)
    except (ValueError, TypeError, OSError, KeyError):
        return False
