"""Repository-authenticated evidence packages for the bounded Brahma contract."""

from __future__ import annotations

from hashlib import sha256
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import weakref

from .schemas import EvidenceState, _identifier, _linked_ids

_DIGEST = re.compile(r"(?!0{64})[0-9a-f]{64}")
_REVISION = re.compile(r"(?!0{40})[0-9a-f]{40}")
_MANIFEST_PATH = "src/brahma/evidence_package_manifest.v2.json"
_SOURCE_BODY_LIMIT = "EXTERNAL_RESPONSE_BYTES_NOT_AUTHENTICATED"
_CANONICAL_ORIGIN = "https://github.com/dev091/Project-Om.git"
_AUTHORIZED_BASIS_REVISION = "88f0617d4c6bed4fe08c279a6e823f4cc19a480c"
_OPERATIONS_TRUST_ANCHOR = "1522450e30dde7a07b91fbb2e34d9bc9e1212ee4"
_OPERATIONS_AUTHORITY_REF = "refs/heads/om-research-operations"
_AUTHORITY_PATH = (
    "research/operations/authorities/"
    "20260912T185656Z-pr22-b01-b04-remediation.json"
)
_AUTHORITY_KEYS = {
    "authority_branch", "disposition", "issued_from_checkpoint", "repository",
    "schema_version", "status", "target", "task_id",
}
_AUTHORITY_TARGET_KEYS = {
    "parent", "pull_request", "revision", "tree", "trusted_path_blobs",
}
_EXECUTED_CONTRACT_PATHS = {
    "src/brahma/__init__.py",
    "src/brahma/evidence_adapter.py",
    "src/brahma/legacy_guards.py",
    "src/brahma/resources.py",
    "src/brahma/safe_water.py",
    "src/brahma/schemas.py",
}
_TRUSTED_CURRENT_PATHS = _EXECUTED_CONTRACT_PATHS | {
    "research/evidence/packages/safe-water-cycle53.v1.json",
    "src/brahma/evidence_package_manifest.v2.json",
    "src/council/trusted_pr_observation.py",
}
_EXPECTED_RECORD_IDENTITIES = {
    "assumption_ids": ["ASM:WAT:EXISTING_FEEDSTOCK:v1"],
    "claim_ids": ["CLM:WAT:ANALYTICAL:v1"],
    "contradiction_ids": ["CTR:WAT:SOURCE_BODY:v1"],
    "source_ids": [
        "SRC:WAT:PNA:PERIODIC:v1",
        "SRC:WAT:PNA:ISOTOPE:v1",
        "SRC:WAT:TRANSCRIPTION:v1",
    ],
}
_MANIFEST_KEYS = {
    "authority", "code_blobs", "package_blob", "package_id", "package_path",
    "package_sha256", "record_identities", "repository", "revision_policy",
    "schema_version",
}
_PACKAGE_KEYS = {
    "package_id", "pna", "records", "schema_version", "scope", "source_body_limit",
}


def _canonical(payload: object) -> bytes:
    return json.dumps(payload, sort_keys=True, separators=(",", ":")).encode() + b"\n"


def _git(root: Path, *args: str) -> bytes:
    env = {
        "HOME": "/nonexistent", "LANG": "C", "LC_ALL": "C",
        "PATH": "/usr/bin:/bin", "GIT_CONFIG_GLOBAL": "/dev/null",
        "GIT_CONFIG_NOSYSTEM": "1", "GIT_NO_REPLACE_OBJECTS": "1",
        "GIT_TERMINAL_PROMPT": "0",
    }
    result = subprocess.run(("/usr/bin/git", "-C", str(root), *args),
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            timeout=5, check=False, env=env)
    if result.returncode:
        raise ValueError("repository authority could not authenticate the Git object")
    return result.stdout


def _reject_url_rewrites(root: Path) -> None:
    """Fail closed when any Git configuration scope can rewrite transport URLs."""

    env = {
        "HOME": os.environ.get("HOME", "/nonexistent"),
        "LANG": "C", "LC_ALL": "C", "PATH": "/usr/bin:/bin",
        "GIT_CONFIG_NOSYSTEM": "0", "GIT_NO_REPLACE_OBJECTS": "1",
        "GIT_TERMINAL_PROMPT": "0",
    }
    result = subprocess.run(
        ("/usr/bin/git", "-C", str(root), "config", "--show-origin", "--get-regexp",
         r"^url\..*\.insteadOf$"),
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=5, check=False, env=env,
    )
    if result.returncode not in {0, 1}:
        raise ValueError("Git URL rewrite configuration could not be audited")
    if result.returncode == 0 and result.stdout.strip():
        raise ValueError("Git URL rewrite configuration is forbidden in every scope")


def _require_regular_repository_file(
    root: Path, path: str, head: str
) -> tuple[str, str, bytes]:
    """Bind one descriptor-read file to the authenticated Git mode, blob and bytes."""

    record = _git(root, "ls-tree", head, "--", path).decode().rstrip("\n")
    fields = record.split(None, 3)
    if len(fields) != 4 or fields[0] not in {"100644", "100755"} or fields[1] != "blob":
        raise ValueError("repository path must have an authenticated regular-file Git mode")
    if fields[3] != path:
        raise ValueError("repository path identity is ambiguous")
    required_flags = ("O_CLOEXEC", "O_DIRECTORY", "O_NOFOLLOW", "O_NONBLOCK")
    if any(not hasattr(os, name) for name in required_flags):
        raise ValueError("descriptor-relative no-follow repository access is unavailable")

    root_text = os.path.abspath(os.fspath(root))
    root_parts = PurePosixPath(root_text).parts
    if not root_parts or root_parts[0] != "/":
        raise ValueError("repository root must have an unambiguous absolute identity")
    directory_flags = os.O_RDONLY | os.O_CLOEXEC | os.O_DIRECTORY | os.O_NOFOLLOW
    file_flags = os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW | os.O_NONBLOCK

    def open_root() -> int:
        descriptor = os.open("/", directory_flags)
        try:
            for component in root_parts[1:]:
                next_descriptor = os.open(component, directory_flags, dir_fd=descriptor)
                os.close(descriptor)
                descriptor = next_descriptor
            return descriptor
        except BaseException:
            os.close(descriptor)
            raise

    def open_relative(root_descriptor: int) -> int:
        parts = PurePosixPath(path).parts
        if not parts or any(part in {"", ".", "..", "/"} for part in parts):
            raise ValueError("repository path identity is ambiguous")
        descriptor = os.dup(root_descriptor)
        try:
            for component in parts[:-1]:
                next_descriptor = os.open(component, directory_flags, dir_fd=descriptor)
                os.close(descriptor)
                descriptor = next_descriptor
            result = os.open(parts[-1], file_flags, dir_fd=descriptor)
            os.close(descriptor)
            return result
        except BaseException:
            os.close(descriptor)
            raise

    root_descriptor = -1
    file_descriptor = -1
    confirmation_descriptor = -1
    try:
        root_descriptor = open_root()
        root_metadata = os.fstat(root_descriptor)
        if not stat.S_ISDIR(root_metadata.st_mode):
            raise ValueError("repository root must be a real directory")
        file_descriptor = open_relative(root_descriptor)
        before = os.fstat(file_descriptor)
        if not stat.S_ISREG(before.st_mode):
            raise ValueError("repository path must be a regular non-symlink file")
        expected_executable = fields[0] == "100755"
        actual_executable = bool(stat.S_IMODE(before.st_mode) & 0o111)
        if actual_executable != expected_executable:
            raise ValueError("working file executable bits differ from authenticated Git mode")
        chunks: list[bytes] = []
        while True:
            chunk = os.read(file_descriptor, 65536)
            if not chunk:
                break
            chunks.append(chunk)
        working = b"".join(chunks)
        after = os.fstat(file_descriptor)
        stable = (
            before.st_dev, before.st_ino, before.st_mode, before.st_size,
            before.st_mtime_ns, before.st_ctime_ns,
        ) == (
            after.st_dev, after.st_ino, after.st_mode, after.st_size,
            after.st_mtime_ns, after.st_ctime_ns,
        )
        if not stable:
            raise ValueError("repository file changed while it was being authenticated")
        confirmation_descriptor = open_relative(root_descriptor)
        confirmed = os.fstat(confirmation_descriptor)
        if (confirmed.st_dev, confirmed.st_ino) != (before.st_dev, before.st_ino):
            raise ValueError("repository path changed while it was being authenticated")
    except (FileNotFoundError, NotADirectoryError, OSError, ValueError) as exc:
        if isinstance(exc, ValueError):
            raise
        raise ValueError("repository path is missing, linked, or ambiguous") from exc
    finally:
        for descriptor in (confirmation_descriptor, file_descriptor, root_descriptor):
            if descriptor >= 0:
                os.close(descriptor)

    blob = fields[2]
    committed = _git(root, "show", f"{head}:{path}")
    if working != committed:
        raise ValueError("working repository file differs from exact repository HEAD")
    return fields[0], blob, committed


def _require_keys(value: dict[str, object], expected: set[str], name: str) -> None:
    if set(value) != expected:
        missing = sorted(expected - set(value))
        unknown = sorted(set(value) - expected)
        raise ValueError(f"{name} schema mismatch; missing={missing}, unknown={unknown}")


def _repository_origin(root: Path) -> str:
    _reject_url_rewrites(root)
    urls = _git(root, "remote", "get-url", "--all", "origin").decode().splitlines()
    if len(urls) != 1:
        raise ValueError("repository origin must have one unambiguous URL")
    raw = urls[0].strip()
    aliases = {
        _CANONICAL_ORIGIN: _CANONICAL_ORIGIN,
        "git@github.com:dev091/Project-Om.git": _CANONICAL_ORIGIN,
    }
    try:
        return aliases[raw]
    except KeyError as exc:
        raise ValueError("repository origin is not the fixed canonical Project Om origin") from exc


def _safe_path(value: object, name: str) -> str:
    if not isinstance(value, str) or not value or "\\" in value or "\x00" in value:
        raise ValueError(f"{name} must be a safe repository-relative path")
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"{name} must be a safe repository-relative path")
    return str(path)


def _load_json(raw: bytes, name: str) -> dict[str, object]:
    def reject_duplicates(pairs: list[tuple[str, object]]) -> dict[str, object]:
        result: dict[str, object] = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"{name} contains duplicate JSON key {key!r}")
            result[key] = value
        return result

    try:
        value = json.loads(raw, object_pairs_hook=reject_duplicates)
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise ValueError(f"{name} must be canonical JSON") from exc
    if not isinstance(value, dict) or _canonical(value) != raw:
        raise ValueError(f"{name} must be canonical JSON with one trailing newline")
    return value


class EvidencePackageReceipt:
    """Opaque local-consistency facts rechecked at every consequential use.

    Remote PR publication is intentionally outside this loader's trust boundary.
    """

    __slots__ = (
        "repository", "canonical_repository_origin", "repository_root",
        "operations_authority_commit", "operations_authority_tree",
        "operations_authority_ref", "operations_authority_path",
        "operations_authority_mode", "operations_authority_blob",
        "operations_authority_sha256",
        "authorized_basis_revision", "authorized_target_revision",
        "authorized_target_tree", "local_authority_pull_request_claim",
        "authority_repository_root",
        "manifest_path", "manifest_revision",
        "manifest_blob", "manifest_sha256", "package_id", "package_path",
        "package_blob", "package_sha256", "source_revision", "code_revision",
        "code_blobs", "trusted_path_bindings", "claim_ids", "source_ids", "assumption_ids",
        "contradiction_ids", "pna_benchmark_id", "pna_source_binding_ids",
        "derived_evidence_state", "source_body_limit", "authentication_state",
        "receipt_sha256",
    )

    def __new__(cls, *args: object, **kwargs: object) -> "EvidencePackageReceipt":
        raise TypeError("EvidencePackageReceipt is repository-loader issued")

    def __setattr__(self, name: str, value: object) -> None:
        raise AttributeError("EvidencePackageReceipt is immutable")


def _receipt_payload(receipt: EvidencePackageReceipt) -> dict[str, object]:
    return {name: getattr(receipt, name) for name in EvidencePackageReceipt.__slots__
            if name not in {"repository_root", "receipt_sha256"}}


def _issue(values: dict[str, object]) -> EvidencePackageReceipt:
    receipt = object.__new__(EvidencePackageReceipt)
    for name, value in values.items():
        object.__setattr__(receipt, name, value)
    digest = sha256(_canonical(_receipt_payload(receipt))).hexdigest()
    object.__setattr__(receipt, "receipt_sha256", digest)
    return receipt


def _load_operations_authority(
    target_root: Path,
    authority_repository_root: str | Path,
) -> dict[str, object]:
    authority_root = Path(os.path.abspath(os.fspath(authority_repository_root)))
    authority_head = _git(authority_root, "rev-parse", "HEAD").decode().strip()
    authority_tree = _git(authority_root, "rev-parse", "HEAD^{tree}").decode().strip()
    authority_ref = _git(authority_root, "symbolic-ref", "--quiet", "HEAD").decode().strip()
    authority_origin = _repository_origin(authority_root)
    selected_ref = _git(
        authority_root, "show-ref", "--hash", "--verify", _OPERATIONS_AUTHORITY_REF
    ).decode().strip()
    if (
        authority_ref != _OPERATIONS_AUTHORITY_REF
        or authority_origin != _CANONICAL_ORIGIN
        or selected_ref != authority_head
        or not _REVISION.fullmatch(authority_head)
    ):
        raise ValueError("operations authority commit/tree/ref/origin is not exact")
    ancestry = subprocess.run(
        ("/usr/bin/git", "-C", str(authority_root), "merge-base", "--is-ancestor",
         _OPERATIONS_TRUST_ANCHOR, authority_head),
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=5, check=False,
        env={"HOME": "/nonexistent", "LANG": "C", "LC_ALL": "C",
             "PATH": "/usr/bin:/bin", "GIT_CONFIG_GLOBAL": "/dev/null",
             "GIT_CONFIG_NOSYSTEM": "1", "GIT_NO_REPLACE_OBJECTS": "1",
             "GIT_TERMINAL_PROMPT": "0"},
    )
    if ancestry.returncode or authority_head == _OPERATIONS_TRUST_ANCHOR:
        raise ValueError("operations authority is not a descendant of the immutable rejection anchor")

    authority_parent = _git(authority_root, "rev-parse", "HEAD^").decode().strip()
    if authority_parent != _OPERATIONS_TRUST_ANCHOR:
        raise ValueError("operations authority must be issued directly from the rejection anchor")
    authority_path = _AUTHORITY_PATH
    authority_mode, authority_blob, authority_bytes = _require_regular_repository_file(
        authority_root, authority_path, authority_head
    )
    authority = _load_json(authority_bytes, "operations authority")
    _require_keys(authority, _AUTHORITY_KEYS, "operations authority")
    target = authority.get("target")
    if not isinstance(target, dict):
        raise ValueError("operations authority target must be an object")
    _require_keys(target, _AUTHORITY_TARGET_KEYS, "operations authority target")
    if authority.get("schema_version") != "project-om.brahma-water-authority.v1":
        raise ValueError("unsupported operations authority schema")
    expected_top = {
        "repository": "dev091/Project-Om",
        "authority_branch": "om-research-operations",
        "issued_from_checkpoint": _OPERATIONS_TRUST_ANCHOR,
        "task_id": "phase1-brahma-water-contract-7/ai_for_science::computational_scientist",
        "status": "AUTHORIZED_FOR_INDEPENDENT_REVIEW",
        "disposition": "CANDIDATE_ONLY",
    }
    if any(authority.get(key) != value for key, value in expected_top.items()):
        raise ValueError("operations authority policy fields mismatch")
    target = authority["target"]
    assert isinstance(target, dict)
    pull_request = target.get("pull_request")
    if not isinstance(pull_request, int) or isinstance(pull_request, bool) or pull_request <= 0:
        raise ValueError("operations authority PR claim must be a positive integer")
    for name in ("revision", "parent"):
        if not isinstance(target.get(name), str) or not _REVISION.fullmatch(target[name]):
            raise ValueError("operations authority target claim contains an invalid revision")
    if not isinstance(target.get("tree"), str) or not _REVISION.fullmatch(target["tree"]):
        raise ValueError("operations authority target claim contains an invalid tree")
    trusted = target.get("trusted_path_blobs")
    if not isinstance(trusted, dict):
        raise ValueError("operations authority target claim path map must be an object")
    for path, blob in trusted.items():
        _safe_path(path, "operations authority claimed path")
        if not isinstance(blob, str) or not _REVISION.fullmatch(blob):
            raise ValueError("operations authority target claim contains an invalid blob")
    return {
        "payload": authority,
        "revision": authority_head,
        "tree": authority_tree,
        "ref": _OPERATIONS_AUTHORITY_REF,
        "path": authority_path,
        "mode": authority_mode,
        "blob": authority_blob,
        "sha256": sha256(authority_bytes).hexdigest(),
        "repository_root": str(authority_root),
        # Audit-only historical claim. It is deliberately excluded from the
        # local comparison tuple and can never authenticate a remote PR.
        "target_pull_request_claim": pull_request,
    }


def load_evidence_package(
    repository_root: str | Path,
    *,
    authority_repository_root: str | Path,
) -> EvidencePackageReceipt:
    """Authenticate fixed manifest, exact HEAD, paths, blobs, bytes and identities."""

    root = Path(os.path.abspath(os.fspath(repository_root)))
    canonical_origin = _repository_origin(root)
    operations_authority = _load_operations_authority(root, authority_repository_root)
    head = _git(root, "rev-parse", "HEAD").decode().strip()
    if not _REVISION.fullmatch(head):
        raise ValueError("repository HEAD must be an exact commit SHA")
    manifest_mode, manifest_blob, manifest_bytes = _require_regular_repository_file(
        root, _MANIFEST_PATH, head
    )
    manifest = _load_json(manifest_bytes, "evidence manifest")
    _require_keys(manifest, _MANIFEST_KEYS, "evidence manifest")
    if manifest.get("schema_version") != "project-om.brahma-evidence-manifest.v3":
        raise ValueError("unsupported evidence manifest schema")
    if manifest.get("repository") != "dev091/Project-Om":
        raise ValueError("evidence manifest repository identity mismatch")
    if manifest.get("revision_policy") != "EXACT_CURRENT_HEAD":
        raise ValueError("manifest must bind the exact current repository revision")
    parent = _git(root, "rev-parse", f"{head}^").decode().strip()
    if parent != _AUTHORIZED_BASIS_REVISION:
        raise ValueError("repository HEAD is not a direct fixed-state child of rejected PR #26")
    expected_authority = {
        "canonical_repository_origin": _CANONICAL_ORIGIN,
        "operations_trust_anchor": _OPERATIONS_TRUST_ANCHOR,
        "operations_authority_ref": _OPERATIONS_AUTHORITY_REF,
        "authorized_basis_revision": _AUTHORIZED_BASIS_REVISION,
        "candidate_policy": "LOCAL_CONSISTENCY_ONLY_REMOTE_IDENTITY_EXCLUDED",
    }
    if manifest.get("authority") != expected_authority or canonical_origin != _CANONICAL_ORIGIN:
        raise ValueError("manifest lacks the fixed operations-backed repository authority")

    package_path = _safe_path(manifest.get("package_path"), "package_path")
    package_blob, package_sha = manifest.get("package_blob"), manifest.get("package_sha256")
    if not isinstance(package_blob, str) or not re.fullmatch(r"[0-9a-f]{40}", package_blob):
        raise ValueError("package_blob must be an exact Git blob ID")
    if not isinstance(package_sha, str) or not _DIGEST.fullmatch(package_sha):
        raise ValueError("package_sha256 must be a nonzero digest")
    package_mode, actual_blob, package_bytes = _require_regular_repository_file(
        root, package_path, head
    )
    if actual_blob != package_blob or sha256(package_bytes).hexdigest() != package_sha:
        raise ValueError("package revision/path/blob/bytes mismatch")
    package = _load_json(package_bytes, "evidence package")
    _require_keys(package, _PACKAGE_KEYS, "evidence package")
    if package.get("schema_version") != "project-om.safe-water-evidence-package.v2":
        raise ValueError("unsupported evidence package schema")
    if package.get("scope") != "DIGITAL_ANALYTICAL_ONLY":
        raise ValueError("evidence package scope must remain digital analytical only")

    code_blobs = manifest.get("code_blobs")
    if not isinstance(code_blobs, dict) or set(code_blobs) != _EXECUTED_CONTRACT_PATHS:
        raise ValueError("manifest must bind every imported/executed contract path")
    checked_code: list[tuple[str, str]] = []
    for raw_path, expected_blob in sorted(code_blobs.items()):
        path = _safe_path(raw_path, "code path")
        if not isinstance(expected_blob, str) or not re.fullmatch(r"[0-9a-f]{40}", expected_blob):
            raise ValueError("code blob identity must be exact")
        mode, actual, _committed = _require_regular_repository_file(root, path, head)
        if actual != expected_blob:
            raise ValueError("contract code revision/path/blob/bytes mismatch")
        checked_code.append((path, expected_blob))

    trusted_bindings = {
        _MANIFEST_PATH: (manifest_mode, manifest_blob),
        package_path: (package_mode, package_blob),
    }
    for path, blob in checked_code:
        mode = _git(root, "ls-tree", head, "--", path).decode().split(None, 1)[0]
        trusted_bindings[path] = (mode, blob)
    controller_path = "src/council/trusted_pr_observation.py"
    controller_mode, controller_blob, _controller_bytes = _require_regular_repository_file(
        root, controller_path, head
    )
    trusted_bindings[controller_path] = (controller_mode, controller_blob)

    package_id = _identifier(package.get("package_id"), "PKG", "package_id")
    if package_id != manifest.get("package_id"):
        raise ValueError("package identity differs from manifest")
    records = package.get("records")
    if not isinstance(records, dict):
        raise ValueError("package records must be explicit")
    _require_keys(records, set(_EXPECTED_RECORD_IDENTITIES), "package records")
    claims = _linked_ids(tuple(records.get("claim_ids", ())), "CLM", "claim_ids")
    sources = _linked_ids(tuple(records.get("source_ids", ())), "SRC", "source_ids")
    assumptions = _linked_ids(tuple(records.get("assumption_ids", ())), "ASM", "assumption_ids")
    contradictions = _linked_ids(tuple(records.get("contradiction_ids", ())), "CTR", "contradiction_ids")
    if not all((claims, sources, assumptions, contradictions)):
        raise ValueError("package must contain all four typed record sets")
    expected_ids = {"claim_ids": list(claims), "source_ids": list(sources),
                    "assumption_ids": list(assumptions),
                    "contradiction_ids": list(contradictions)}
    if expected_ids != _EXPECTED_RECORD_IDENTITIES:
        raise ValueError("package record identities are not operations-authorized")
    if manifest.get("record_identities") != _EXPECTED_RECORD_IDENTITIES:
        raise ValueError("manifest and package record identities disagree")
    if package.get("source_body_limit") != _SOURCE_BODY_LIMIT:
        raise ValueError("missing external source bodies must remain explicitly unverified")
    pna = package.get("pna")
    if not isinstance(pna, dict):
        raise ValueError("package PNA boundary must be a closed object")
    _require_keys(pna, {
        "benchmark_id", "derived_evidence_state", "isotope_identity",
        "nuclide_balance", "physical_execution", "source_binding_ids",
    }, "package PNA boundary")
    expected_pna = {"benchmark_id": "BENCH:PNA:WATER:v1",
                    "derived_evidence_state": "FRONTIER", "isotope_identity": "UNRESOLVED",
                    "nuclide_balance": "NOT_EVALUATED", "physical_execution": False,
                    "source_binding_ids": list(sources[:2])}
    if pna != expected_pna:
        raise ValueError("repository package PNA boundary is missing or promoted")

    values: dict[str, object] = {
        "repository": "dev091/Project-Om", "canonical_repository_origin": canonical_origin,
        "repository_root": str(root),
        "operations_authority_commit": operations_authority["revision"],
        "operations_authority_tree": operations_authority["tree"],
        "operations_authority_ref": operations_authority["ref"],
        "operations_authority_path": operations_authority["path"],
        "operations_authority_mode": operations_authority["mode"],
        "operations_authority_blob": operations_authority["blob"],
        "operations_authority_sha256": operations_authority["sha256"],
        "authorized_basis_revision": _AUTHORIZED_BASIS_REVISION,
        "authorized_target_revision": head,
        "authorized_target_tree": _git(root, "rev-parse", "HEAD^{tree}").decode().strip(),
        "local_authority_pull_request_claim": operations_authority["target_pull_request_claim"],
        "authority_repository_root": operations_authority["repository_root"],
        "manifest_path": _MANIFEST_PATH, "manifest_revision": head,
        "manifest_blob": manifest_blob, "manifest_sha256": sha256(manifest_bytes).hexdigest(),
        "package_id": package_id, "package_path": package_path, "package_blob": package_blob,
        "package_sha256": package_sha, "source_revision": head, "code_revision": head,
        "code_blobs": tuple(checked_code),
        "trusted_path_bindings": tuple(
            (path, mode, blob)
            for path, (mode, blob) in sorted(trusted_bindings.items())
        ),
        "claim_ids": claims, "source_ids": sources,
        "assumption_ids": assumptions, "contradiction_ids": contradictions,
        "pna_benchmark_id": pna["benchmark_id"],
        "pna_source_binding_ids": tuple(pna["source_binding_ids"]),
        "derived_evidence_state": EvidenceState.FRONTIER,
        "source_body_limit": _SOURCE_BODY_LIMIT,
        "authentication_state": "LOCAL_CONSISTENCY_PENDING_REMOTE_AUTH",
    }
    return _issue(values)


def local_comparison_tuple(receipt: EvidencePackageReceipt) -> dict[str, object]:
    """Return local facts for a trusted controller; never assert remote auth."""

    verify_evidence_receipt(receipt)
    return {
        "authentication_state": "LOCAL_CONSISTENCY_PENDING_REMOTE_AUTH",
        "repository": receipt.repository,
        "revision": receipt.authorized_target_revision,
        "tree": receipt.authorized_target_tree,
        "parent": receipt.authorized_basis_revision,
        "trusted_paths": {
            path: {"mode": mode, "blob": blob}
            for path, mode, blob in receipt.trusted_path_bindings
        },
    }


def verify_evidence_receipt(receipt: EvidencePackageReceipt) -> None:
    """Re-authenticate the full receipt against unchanged repository authority."""

    if not isinstance(receipt, EvidencePackageReceipt):
        raise TypeError("evidence receipt must be repository-loader issued")
    if receipt.derived_evidence_state is not EvidenceState.FRONTIER:
        raise ValueError("evidence receipt state was mutated or promoted")
    if receipt.authentication_state != "LOCAL_CONSISTENCY_PENDING_REMOTE_AUTH":
        raise ValueError("local evidence receipt cannot claim remote authentication")
    if sha256(_canonical(_receipt_payload(receipt))).hexdigest() != receipt.receipt_sha256:
        raise ValueError("evidence receipt integrity mismatch")
    current = load_evidence_package(
        receipt.repository_root,
        authority_repository_root=receipt.authority_repository_root,
    )
    if current.receipt_sha256 != receipt.receipt_sha256:
        raise ValueError("evidence receipt is stale, rebound, or unauthenticated")


def validate_evidence_package(**_: object) -> EvidencePackageReceipt:
    """Reject the removed caller-bytes/caller-PNA authority path."""

    raise ValueError("caller-supplied package bytes or PNA reports cannot authenticate evidence")


class AuthenticatedEvidencePackage:
    """Composition-root receipt joining local bytes to controller-native evidence."""

    __slots__ = ("evidence", "observation", "receipt_sha256", "__weakref__")

    def __new__(cls, *_: object, **__: object) -> "AuthenticatedEvidencePackage":
        raise TypeError("AuthenticatedEvidencePackage is composition-root issued")

    def __setattr__(self, _name: str, _value: object) -> None:
        raise AttributeError("AuthenticatedEvidencePackage is immutable")


_PROCESS_EPOCH = object()
_AUTHENTICATED_PACKAGE_ISSUED: weakref.WeakKeyDictionary[
    AuthenticatedEvidencePackage, tuple[object, ...]
] = weakref.WeakKeyDictionary()


def _clear_inherited_authenticated_packages() -> None:
    """Remove inherited package authority after fork; never create authority."""

    global _PROCESS_EPOCH
    _PROCESS_EPOCH = object()
    _AUTHENTICATED_PACKAGE_ISSUED.clear()


if hasattr(os, "register_at_fork"):
    os.register_at_fork(after_in_child=_clear_inherited_authenticated_packages)


def _authenticated_payload(receipt: AuthenticatedEvidencePackage) -> dict[str, object]:
    observation = receipt.observation
    return {
        "evidence_receipt_sha256": receipt.evidence.receipt_sha256,
        "observation": {
            "anchor_sha256": observation.anchor_sha256,
            "authentication_state": observation.authentication_state,
            "base": observation.base,
            "content_sha256": observation.content_sha256,
            "head": observation.head,
            "observed_at": observation.observed_at,
            "operations_commit": observation.operations_commit,
            "pull_request": observation.pull_request,
            "replay_generation": observation.replay_generation,
            "semantic_digest": observation.semantic_digest,
            "repository": observation.repository,
            "repository_id": observation.repository_id,
            "tree": observation.tree,
        },
    }


def load_authenticated_evidence_package(
    repository_root: str | Path,
    *,
    authority_repository_root: str | Path,
) -> AuthenticatedEvidencePackage:
    """Production root using only fixed controller inputs and external CAS state.

    There are deliberately no caller parameters for anchor bytes, observation
    bytes, a state root, authority pins, or a clock. Missing controller
    provisioning or the external monotonic service fails closed.
    """

    from src.council.trusted_pr_observation import TrustedPrObservationVerifier

    evidence = load_evidence_package(
        repository_root, authority_repository_root=authority_repository_root
    )
    observation = TrustedPrObservationVerifier.production().verify_evidence(evidence)
    receipt = object.__new__(AuthenticatedEvidencePackage)
    object.__setattr__(receipt, "evidence", evidence)
    object.__setattr__(receipt, "observation", observation)
    object.__setattr__(
        receipt, "receipt_sha256",
        sha256(_canonical(_authenticated_payload(receipt))).hexdigest(),
    )
    _AUTHENTICATED_PACKAGE_ISSUED[receipt] = (
        os.getpid(), _PROCESS_EPOCH,
        id(receipt.evidence), id(receipt.observation), receipt.receipt_sha256,
    )
    return receipt


def verify_authenticated_evidence_package(receipt: AuthenticatedEvidencePackage) -> None:
    if not isinstance(receipt, AuthenticatedEvidencePackage):
        raise TypeError("composition-root authenticated evidence package required")
    from src.council.trusted_pr_observation import verify_observation_receipt

    try:
        observation = receipt.observation
        expected = sha256(_canonical(_authenticated_payload(receipt))).hexdigest()
        issued = _AUTHENTICATED_PACKAGE_ISSUED.get(receipt)
    except (AttributeError, TypeError, ValueError):
        raise ValueError("authenticated evidence package was not controller-issued") from None
    if issued != (
        os.getpid(), _PROCESS_EPOCH,
        id(receipt.evidence), id(observation), expected,
    ):
        raise ValueError("authenticated evidence package was not controller-issued")
    verify_evidence_receipt(receipt.evidence)
    verify_observation_receipt(observation)
    if (
        observation.authentication_state != "REMOTE_AUTHENTICATED"
        or observation.head != receipt.evidence.authorized_basis_revision
        or observation.repository != receipt.evidence.repository
    ):
        raise ValueError("controller observation and local evidence basis disagree")
    if receipt.receipt_sha256 != expected:
        raise ValueError("authenticated evidence package integrity mismatch")
