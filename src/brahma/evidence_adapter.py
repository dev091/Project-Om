"""Repository-authenticated evidence packages for the bounded Brahma contract."""

from __future__ import annotations

from hashlib import sha256
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess

from .schemas import EvidenceState, _identifier, _linked_ids

_DIGEST = re.compile(r"(?!0{64})[0-9a-f]{64}")
_REVISION = re.compile(r"(?!0{40})[0-9a-f]{40}")
_MANIFEST_PATH = "src/brahma/evidence_package_manifest.v2.json"
_SOURCE_BODY_LIMIT = "EXTERNAL_RESPONSE_BYTES_NOT_AUTHENTICATED"
_CANONICAL_ORIGIN = "https://github.com/dev091/Project-Om.git"
_AUTHORIZED_BASIS_REVISION = "c60e3c73caf693f6698973698999481d97a4a042"
_OPERATIONS_TRUST_ANCHOR = "1522450e30dde7a07b91fbb2e34d9bc9e1212ee4"
_OPERATIONS_AUTHORITY_REF = "refs/heads/om-research-operations"
_AUTHORITY_PREFIX = "research/operations/authorities/"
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


def _require_regular_repository_file(root: Path, path: str, head: str) -> tuple[str, bytes]:
    """Bind a working regular file to its authenticated Git mode, blob and bytes."""

    candidate = root / path
    try:
        metadata = candidate.lstat()
        resolved = candidate.resolve(strict=True)
        resolved.relative_to(root)
    except (FileNotFoundError, OSError, RuntimeError, ValueError) as exc:
        raise ValueError("repository path is missing, linked, or outside the repository") from exc
    if stat.S_ISLNK(metadata.st_mode) or not stat.S_ISREG(metadata.st_mode):
        raise ValueError("repository path must be a regular non-symlink file")
    record = _git(root, "ls-tree", head, "--", path).decode().rstrip("\n")
    fields = record.split(None, 3)
    if len(fields) != 4 or fields[0] != "100644" or fields[1] != "blob":
        raise ValueError("repository path must have authenticated regular-file Git mode 100644")
    if fields[3] != path:
        raise ValueError("repository path identity is ambiguous")
    blob = fields[2]
    committed = _git(root, "show", f"{head}:{path}")
    if candidate.read_bytes() != committed:
        raise ValueError("working repository file differs from exact repository HEAD")
    return blob, committed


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
    """Opaque facts that are re-authenticated at every consequential use."""

    __slots__ = (
        "repository", "canonical_repository_origin", "repository_root",
        "operations_authority_commit", "operations_authority_tree",
        "operations_authority_ref", "operations_authority_path",
        "operations_authority_blob", "operations_authority_sha256",
        "authorized_basis_revision", "authorized_target_revision",
        "authorized_target_tree", "authorized_target_pull_request",
        "authority_repository_root",
        "manifest_path", "manifest_revision",
        "manifest_blob", "manifest_sha256", "package_id", "package_path",
        "package_blob", "package_sha256", "source_revision", "code_revision",
        "code_blobs", "claim_ids", "source_ids", "assumption_ids",
        "contradiction_ids", "pna_benchmark_id", "pna_source_binding_ids",
        "derived_evidence_state", "source_body_limit", "receipt_sha256",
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
    authority_root = Path(authority_repository_root).resolve()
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

    target_head = _git(target_root, "rev-parse", "HEAD").decode().strip()
    target_tree = _git(target_root, "rev-parse", "HEAD^{tree}").decode().strip()
    target_parent = _git(target_root, "rev-parse", "HEAD^").decode().strip()
    names = _git(
        authority_root, "diff-tree", "--no-commit-id", "--name-only",
        "--diff-filter=AM", "-r", authority_head, "--", _AUTHORITY_PREFIX,
    ).decode().splitlines()
    matches: list[tuple[str, str, bytes, dict[str, object]]] = []
    for raw_path in names:
        path = _safe_path(raw_path, "operations authority path")
        if not path.startswith(_AUTHORITY_PREFIX) or not path.endswith(".json"):
            continue
        try:
            blob, authority_bytes = _require_regular_repository_file(
                authority_root, path, authority_head
            )
            authority = _load_json(authority_bytes, "operations authority")
            _require_keys(authority, _AUTHORITY_KEYS, "operations authority")
            target = authority.get("target")
            if not isinstance(target, dict):
                continue
            _require_keys(target, _AUTHORITY_TARGET_KEYS, "operations authority target")
        except (TypeError, ValueError):
            continue
        if target.get("revision") == target_head:
            matches.append((path, blob, authority_bytes, authority))
    if len(matches) != 1:
        raise ValueError("exactly one external authority must select the current candidate revision")

    authority_path, authority_blob, authority_bytes, authority = matches[0]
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
    if (
        target.get("revision") != target_head
        or target.get("tree") != target_tree
        or target.get("parent") != _AUTHORIZED_BASIS_REVISION
        or not isinstance(pull_request, int) or isinstance(pull_request, bool)
        or pull_request <= 18
    ):
        raise ValueError("operations authority does not select the exact candidate identity")
    trusted = target.get("trusted_path_blobs")
    if not isinstance(trusted, dict) or set(trusted) != _TRUSTED_CURRENT_PATHS:
        raise ValueError("operations authority must bind every trusted candidate path")
    actual_trusted = {
        path: _git(target_root, "rev-parse", f"{target_head}:{path}").decode().strip()
        for path in sorted(_TRUSTED_CURRENT_PATHS)
    }
    if trusted != actual_trusted:
        raise ValueError("operations authority candidate path/blob map mismatch")
    if target_parent != _AUTHORIZED_BASIS_REVISION:
        raise ValueError("candidate is not a direct remediation child of rejected PR #18")
    return {
        "payload": authority,
        "revision": authority_head,
        "tree": authority_tree,
        "ref": _OPERATIONS_AUTHORITY_REF,
        "path": authority_path,
        "blob": authority_blob,
        "sha256": sha256(authority_bytes).hexdigest(),
        "repository_root": str(authority_root),
        "target_tree": target_tree,
        "target_pull_request": pull_request,
    }


def load_evidence_package(
    repository_root: str | Path,
    *,
    authority_repository_root: str | Path,
) -> EvidencePackageReceipt:
    """Authenticate fixed manifest, exact HEAD, paths, blobs, bytes and identities."""

    root = Path(repository_root).resolve()
    canonical_origin = _repository_origin(root)
    operations_authority = _load_operations_authority(root, authority_repository_root)
    head = _git(root, "rev-parse", "HEAD").decode().strip()
    if not _REVISION.fullmatch(head):
        raise ValueError("repository HEAD must be an exact commit SHA")
    manifest_blob, manifest_bytes = _require_regular_repository_file(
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
        raise ValueError("repository HEAD is not a direct remediation child of rejected PR #15")
    expected_authority = {
        "canonical_repository_origin": _CANONICAL_ORIGIN,
        "operations_trust_anchor": _OPERATIONS_TRUST_ANCHOR,
        "operations_authority_ref": _OPERATIONS_AUTHORITY_REF,
        "authorized_basis_revision": _AUTHORIZED_BASIS_REVISION,
        "candidate_policy": "EXACT_EXTERNAL_AUTHORITY_SELECTS_CURRENT_REVISION",
    }
    if manifest.get("authority") != expected_authority or canonical_origin != _CANONICAL_ORIGIN:
        raise ValueError("manifest lacks the fixed operations-backed repository authority")

    package_path = _safe_path(manifest.get("package_path"), "package_path")
    package_blob, package_sha = manifest.get("package_blob"), manifest.get("package_sha256")
    if not isinstance(package_blob, str) or not re.fullmatch(r"[0-9a-f]{40}", package_blob):
        raise ValueError("package_blob must be an exact Git blob ID")
    if not isinstance(package_sha, str) or not _DIGEST.fullmatch(package_sha):
        raise ValueError("package_sha256 must be a nonzero digest")
    actual_blob, package_bytes = _require_regular_repository_file(root, package_path, head)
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
        actual, _committed = _require_regular_repository_file(root, path, head)
        if actual != expected_blob:
            raise ValueError("contract code revision/path/blob/bytes mismatch")
        checked_code.append((path, expected_blob))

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
        "operations_authority_blob": operations_authority["blob"],
        "operations_authority_sha256": operations_authority["sha256"],
        "authorized_basis_revision": _AUTHORIZED_BASIS_REVISION,
        "authorized_target_revision": head,
        "authorized_target_tree": operations_authority["target_tree"],
        "authorized_target_pull_request": operations_authority["target_pull_request"],
        "authority_repository_root": operations_authority["repository_root"],
        "manifest_path": _MANIFEST_PATH, "manifest_revision": head,
        "manifest_blob": manifest_blob, "manifest_sha256": sha256(manifest_bytes).hexdigest(),
        "package_id": package_id, "package_path": package_path, "package_blob": package_blob,
        "package_sha256": package_sha, "source_revision": head, "code_revision": head,
        "code_blobs": tuple(checked_code), "claim_ids": claims, "source_ids": sources,
        "assumption_ids": assumptions, "contradiction_ids": contradictions,
        "pna_benchmark_id": pna["benchmark_id"],
        "pna_source_binding_ids": tuple(pna["source_binding_ids"]),
        "derived_evidence_state": EvidenceState.FRONTIER,
        "source_body_limit": _SOURCE_BODY_LIMIT,
    }
    return _issue(values)


def verify_evidence_receipt(receipt: EvidencePackageReceipt) -> None:
    """Re-authenticate the full receipt against unchanged repository authority."""

    if not isinstance(receipt, EvidencePackageReceipt):
        raise TypeError("evidence receipt must be repository-loader issued")
    if receipt.derived_evidence_state is not EvidenceState.FRONTIER:
        raise ValueError("evidence receipt state was mutated or promoted")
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
