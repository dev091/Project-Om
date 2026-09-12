"""Repository-authenticated evidence packages for the bounded Brahma contract."""

from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import re
import subprocess

from .schemas import EvidenceState, _identifier, _linked_ids

_DIGEST = re.compile(r"(?!0{64})[0-9a-f]{64}")
_REVISION = re.compile(r"(?!0{40})[0-9a-f]{40}")
_MANIFEST_PATH = "src/brahma/evidence_package_manifest.v2.json"
_SOURCE_BODY_LIMIT = "EXTERNAL_RESPONSE_BYTES_NOT_AUTHENTICATED"
_CANONICAL_ORIGIN = "https://github.com/dev091/Project-Om.git"
_OPERATIONS_AUTHORITY_COMMIT = "e23c4f6648775981c1f74f57e9b9e8a26ff258f6"
_AUTHORIZED_BASIS_REVISION = "56a90f32a3c31e1f2178a5e3daa1f0e0f4e8f2a1"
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


def _require_keys(value: dict[str, object], expected: set[str], name: str) -> None:
    if set(value) != expected:
        missing = sorted(expected - set(value))
        unknown = sorted(set(value) - expected)
        raise ValueError(f"{name} schema mismatch; missing={missing}, unknown={unknown}")


def _repository_origin(root: Path) -> str:
    raw = _git(root, "config", "--local", "--get", "remote.origin.url").decode().strip()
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
    try:
        value = json.loads(raw)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"{name} must be canonical JSON") from exc
    if not isinstance(value, dict) or _canonical(value) != raw:
        raise ValueError(f"{name} must be canonical JSON with one trailing newline")
    return value


class EvidencePackageReceipt:
    """Opaque facts that are re-authenticated at every consequential use."""

    __slots__ = (
        "repository", "canonical_repository_origin", "repository_root",
        "operations_authority_commit", "authorized_basis_revision",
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


def load_evidence_package(repository_root: str | Path) -> EvidencePackageReceipt:
    """Authenticate fixed manifest, exact HEAD, paths, blobs, bytes and identities."""

    root = Path(repository_root).resolve()
    canonical_origin = _repository_origin(root)
    manifest_bytes = (root / _MANIFEST_PATH).read_bytes()
    head = _git(root, "rev-parse", "HEAD").decode().strip()
    if not _REVISION.fullmatch(head):
        raise ValueError("repository HEAD must be an exact commit SHA")
    if _git(root, "show", f"{head}:{_MANIFEST_PATH}") != manifest_bytes:
        raise ValueError("working manifest differs from exact repository HEAD")
    manifest_blob = _git(root, "rev-parse", f"{head}:{_MANIFEST_PATH}").decode().strip()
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
        raise ValueError("repository HEAD is not a direct descendant of the authorized basis")
    expected_authority = {
        "canonical_repository_origin": _CANONICAL_ORIGIN,
        "operations_authority_commit": _OPERATIONS_AUTHORITY_COMMIT,
        "authorized_basis_revision": _AUTHORIZED_BASIS_REVISION,
        "candidate_policy": "DIRECT_SEPARATELY_VERSIONED_DESCENDANT",
    }
    if manifest.get("authority") != expected_authority or canonical_origin != _CANONICAL_ORIGIN:
        raise ValueError("manifest lacks the fixed operations-backed repository authority")

    package_path = _safe_path(manifest.get("package_path"), "package_path")
    package_blob, package_sha = manifest.get("package_blob"), manifest.get("package_sha256")
    if not isinstance(package_blob, str) or not re.fullmatch(r"[0-9a-f]{40}", package_blob):
        raise ValueError("package_blob must be an exact Git blob ID")
    if not isinstance(package_sha, str) or not _DIGEST.fullmatch(package_sha):
        raise ValueError("package_sha256 must be a nonzero digest")
    package_bytes = _git(root, "show", f"{head}:{package_path}")
    actual_blob = _git(root, "rev-parse", f"{head}:{package_path}").decode().strip()
    if actual_blob != package_blob or sha256(package_bytes).hexdigest() != package_sha:
        raise ValueError("package revision/path/blob/bytes mismatch")
    if (root / package_path).read_bytes() != package_bytes:
        raise ValueError("working package differs from exact repository HEAD")
    package = _load_json(package_bytes, "evidence package")
    _require_keys(package, _PACKAGE_KEYS, "evidence package")
    if package.get("schema_version") != "project-om.safe-water-evidence-package.v2":
        raise ValueError("unsupported evidence package schema")
    if package.get("scope") != "DIGITAL_ANALYTICAL_ONLY":
        raise ValueError("evidence package scope must remain digital analytical only")

    code_blobs = manifest.get("code_blobs")
    if not isinstance(code_blobs, dict) or not code_blobs:
        raise ValueError("manifest must bind contract code blobs")
    checked_code: list[tuple[str, str]] = []
    for raw_path, expected_blob in sorted(code_blobs.items()):
        path = _safe_path(raw_path, "code path")
        if not isinstance(expected_blob, str) or not re.fullmatch(r"[0-9a-f]{40}", expected_blob):
            raise ValueError("code blob identity must be exact")
        actual = _git(root, "rev-parse", f"{head}:{path}").decode().strip()
        committed = _git(root, "show", f"{head}:{path}")
        if actual != expected_blob or (root / path).read_bytes() != committed:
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
        "operations_authority_commit": _OPERATIONS_AUTHORITY_COMMIT,
        "authorized_basis_revision": _AUTHORIZED_BASIS_REVISION,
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
    current = load_evidence_package(receipt.repository_root)
    if current.receipt_sha256 != receipt.receipt_sha256:
        raise ValueError("evidence receipt is stale, rebound, or unauthenticated")


def validate_evidence_package(**_: object) -> EvidencePackageReceipt:
    """Reject the removed caller-bytes/caller-PNA authority path."""

    raise ValueError("caller-supplied package bytes or PNA reports cannot authenticate evidence")
