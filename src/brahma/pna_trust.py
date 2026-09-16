"""Immutable repository-backed trust root for bounded PNA validation.

The loader authenticates the checked-in manifest before using it.  Manifest
entries bind repository revisions, paths, SHA-256 values and Git blob IDs.  A
caller-provided boolean or digest is therefore never sufficient to create a
trusted provenance result.
"""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha1, sha256
import json
from pathlib import Path, PurePosixPath
import re
from typing import Any


_MANIFEST_NAME = "pna_trust_manifest.v2.json"
_MANIFEST_SHA256 = "239cf83950286ccc26495baa84eea7c8e259fdff72a14f862a51e749000db56b"
_REPOSITORY = "dev091/Project-Om"
_HEX_40 = re.compile(r"^[0-9a-f]{40}$")
_HEX_64 = re.compile(r"^[0-9a-f]{64}$")
_TRUST_CLASSES = {
    "REPOSITORY_ARTIFACT_AUTHENTICATED",
    "LOCAL_TEST_CONTROL_NOT_RUNTIME_AUTHENTICATION",
    "LOCAL_TEST_CONTROL_NOT_SOURCE_AUTHENTICATION",
}


@dataclass(frozen=True)
class TrustedRunArtifact:
    run_id: str
    execution_reference: str
    source_revision: str
    artifact_path: str
    payload_sha256: str
    payload_git_blob_sha1: str
    trust_class: str


@dataclass(frozen=True)
class TrustedSourceArtifact:
    source_id: str
    canonical_url: str
    accessed_date: str
    repository_path: str | None
    source_revision: str | None
    payload_sha256: str
    payload_git_blob_sha1: str
    trust_class: str
    scientific_source_boundary: str


@dataclass(frozen=True)
class PNATrustManifest:
    repository: str
    authority: tuple[tuple[str, str], ...]
    run_artifacts: tuple[TrustedRunArtifact, ...]
    sources: tuple[TrustedSourceArtifact, ...]
    origin: str
    manifest_sha256: str


def git_blob_sha1(payload: bytes) -> str:
    """Return Git's blob object ID for exact bytes without requiring a checkout."""

    if not isinstance(payload, bytes):
        raise TypeError("trusted payload must be bytes")
    header = f"blob {len(payload)}\0".encode("ascii")
    return sha1(header + payload).hexdigest()


def _safe_repository_path(value: Any, field_name: str) -> str:
    if not isinstance(value, str) or not value or "\\" in value or "\x00" in value:
        raise ValueError(f"{field_name} must be a safe repository-relative POSIX path")
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts or str(path) != value:
        raise ValueError(f"{field_name} must be a safe repository-relative POSIX path")
    return value


def _hex(value: Any, pattern: re.Pattern[str], field_name: str) -> str:
    if not isinstance(value, str) or not pattern.fullmatch(value):
        raise ValueError(f"{field_name} has an invalid immutable digest")
    return value


def _exact_keys(value: Any, expected: set[str], field_name: str) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != expected:
        raise ValueError(f"{field_name} has unknown or missing fields")
    return value


def _decode_manifest(payload: bytes, *, origin: str) -> PNATrustManifest:
    if sha256(payload).hexdigest() != _MANIFEST_SHA256:
        raise ValueError("PNA trust manifest bytes do not match the compiled trust root")
    try:
        raw = json.loads(payload)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("PNA trust manifest is not valid UTF-8 JSON") from exc
    raw = _exact_keys(
        raw,
        {"schema_version", "repository", "authority", "run_artifacts", "sources"},
        "PNA trust manifest",
    )
    if raw["schema_version"] != "project-om-pna-trust-manifest-v2":
        raise ValueError("unsupported PNA trust manifest schema")
    if raw["repository"] != _REPOSITORY:
        raise ValueError("PNA trust manifest repository authority mismatch")
    authority = _exact_keys(
        raw["authority"],
        {
            "source_review_revision",
            "operations_artifact_revision",
            "failed_candidate_revision",
            "failed_candidate_terminal_blob",
            "failed_candidate_diff_blob",
        },
        "PNA trust manifest authority",
    )
    for key, value in authority.items():
        _hex(value, _HEX_40, f"authority.{key}")

    run_keys = {
        "run_id", "execution_reference", "source_revision", "artifact_path",
        "payload_sha256", "payload_git_blob_sha1", "trust_class",
    }
    run_artifacts: list[TrustedRunArtifact] = []
    for index, item in enumerate(raw["run_artifacts"]):
        item = _exact_keys(item, run_keys, f"run_artifacts[{index}]")
        if item["trust_class"] not in _TRUST_CLASSES:
            raise ValueError("unknown run artifact trust class")
        run_artifacts.append(TrustedRunArtifact(
            run_id=str(item["run_id"]),
            execution_reference=str(item["execution_reference"]),
            source_revision=_hex(item["source_revision"], _HEX_40, "source_revision"),
            artifact_path=_safe_repository_path(item["artifact_path"], "artifact_path"),
            payload_sha256=_hex(item["payload_sha256"], _HEX_64, "payload_sha256"),
            payload_git_blob_sha1=_hex(
                item["payload_git_blob_sha1"], _HEX_40, "payload_git_blob_sha1"
            ),
            trust_class=item["trust_class"],
        ))

    source_keys = {
        "source_id", "canonical_url", "accessed_date", "repository_path",
        "source_revision", "payload_sha256", "payload_git_blob_sha1",
        "trust_class", "scientific_source_boundary",
    }
    sources: list[TrustedSourceArtifact] = []
    for index, item in enumerate(raw["sources"]):
        item = _exact_keys(item, source_keys, f"sources[{index}]")
        trust_class = item["trust_class"]
        if trust_class not in _TRUST_CLASSES:
            raise ValueError("unknown source artifact trust class")
        repository_path = item["repository_path"]
        source_revision = item["source_revision"]
        if trust_class == "REPOSITORY_ARTIFACT_AUTHENTICATED":
            repository_path = _safe_repository_path(repository_path, "repository_path")
            source_revision = _hex(source_revision, _HEX_40, "source_revision")
            expected_url = (
                f"https://github.com/{_REPOSITORY}/blob/{source_revision}/{repository_path}"
            )
            if item["canonical_url"] != expected_url:
                raise ValueError("repository source URL does not bind its revision and path")
        elif repository_path is not None or source_revision is not None:
            raise ValueError("local control must not claim repository origin")
        sources.append(TrustedSourceArtifact(
            source_id=str(item["source_id"]),
            canonical_url=str(item["canonical_url"]),
            accessed_date=str(item["accessed_date"]),
            repository_path=repository_path,
            source_revision=source_revision,
            payload_sha256=_hex(item["payload_sha256"], _HEX_64, "payload_sha256"),
            payload_git_blob_sha1=_hex(
                item["payload_git_blob_sha1"], _HEX_40, "payload_git_blob_sha1"
            ),
            trust_class=trust_class,
            scientific_source_boundary=str(item["scientific_source_boundary"]),
        ))

    run_identities = {
        (item.run_id, item.payload_sha256, item.payload_git_blob_sha1)
        for item in run_artifacts
    }
    source_identities = {
        (item.source_id, item.payload_sha256, item.payload_git_blob_sha1)
        for item in sources
    }
    if len(run_identities) != len(run_artifacts) or len(source_identities) != len(sources):
        raise ValueError("duplicate immutable trust-manifest identity")
    # This is historical review provenance, not an assertion that the manifest
    # authenticates the code currently importing it.  Require it to name the
    # exact revision attached to a bounded, explicitly non-runtime-authenticating
    # review control so the field cannot drift into an unused self-attestation.
    source_review_revision = authority["source_review_revision"]
    bounded_review_revisions = {
        item.source_revision
        for item in run_artifacts
        if item.trust_class == "LOCAL_TEST_CONTROL_NOT_RUNTIME_AUTHENTICATION"
    }
    if source_review_revision not in bounded_review_revisions:
        raise ValueError(
            "authority.source_review_revision must bind a bounded historical "
            "review control; it does not authenticate the executing code"
        )
    return PNATrustManifest(
        repository=raw["repository"],
        authority=tuple(sorted(authority.items())),
        run_artifacts=tuple(run_artifacts),
        sources=tuple(sources),
        origin=origin,
        manifest_sha256=_MANIFEST_SHA256,
    )


def load_pna_trust_manifest() -> PNATrustManifest:
    """Load and authenticate the sole module-adjacent manifest.

    ``authority.source_review_revision`` identifies the historical source
    revision used by the bounded review control.  It never authenticates this
    loader, the importing checkout, or caller-supplied provenance.
    """

    path = Path(__file__).with_name(_MANIFEST_NAME)
    if path.is_symlink() or path.name != _MANIFEST_NAME:
        raise ValueError("PNA trust manifest origin is not the fixed module-adjacent file")
    return _decode_manifest(path.read_bytes(), origin=str(path.resolve()))


def authenticate_run_artifact(binding: Any, payload: bytes) -> str:
    """Authenticate a complete run tuple and bytes against the immutable manifest."""

    digest = sha256(payload).hexdigest()
    blob = git_blob_sha1(payload)
    observed = (
        binding.run_id,
        binding.execution_reference,
        binding.source_revision,
        binding.artifact_path,
        binding.artifact_sha256,
        digest,
        blob,
    )
    for item in load_pna_trust_manifest().run_artifacts:
        expected = (
            item.run_id,
            item.execution_reference,
            item.source_revision,
            item.artifact_path,
            item.payload_sha256,
            item.payload_sha256,
            item.payload_git_blob_sha1,
        )
        if observed == expected:
            return item.trust_class
    raise ValueError("run/revision/path/bytes are absent from authenticated immutable state")


def authenticate_source_artifact(binding: Any, payload: bytes) -> TrustedSourceArtifact:
    """Authenticate source identity and bytes; caller flags are never an authority."""

    digest = sha256(payload).hexdigest()
    blob = git_blob_sha1(payload)
    observed = (
        binding.source_id,
        binding.canonical_url,
        binding.accessed_date,
        binding.content_sha256,
        digest,
        blob,
    )
    for item in load_pna_trust_manifest().sources:
        expected = (
            item.source_id,
            item.canonical_url,
            item.accessed_date,
            item.payload_sha256,
            item.payload_sha256,
            item.payload_git_blob_sha1,
        )
        if observed == expected:
            return item
    raise ValueError("source identity/origin/revision/bytes are absent from authenticated state")
