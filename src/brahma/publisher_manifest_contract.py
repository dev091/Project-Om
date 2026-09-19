"""Closed-schema contract for a future publisher-signed exact-byte manifest.

This module performs syntax and policy validation only.  It intentionally does
not parse or verify CMS, certificates, revocation data, RFC 3161 tokens, source
bytes, or publisher identity.  A successful result is therefore always
``CONTRACT_VALID_ONLY`` and ``NON_AUTHENTICATING``.  It can never promote a
Project Om source or satisfy a scientific, safety, Vishnu, Mahesh, physical, or
Phase 1 gate.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
import json
import re
import unicodedata
from typing import Any
from urllib.parse import unquote, urlsplit


SCHEMA_VERSION = "project-om-publisher-exact-byte-manifest-v1"
POLICY_VERSION = "project-om-publisher-authentication-policy-v1"
CONTRACT_STATUS = "CONTRACT_VALID_ONLY"
CONTRACT_AUTHORITY = "NON_AUTHENTICATING"
DIGEST_TARGET = (
    "DOWNLOADED_XML_OCTETS_AFTER_HTTP_CONTENT_CODING_REMOVAL_BEFORE_"
    "PARSING_CANONICALIZATION_BOM_PROLOG_NEWLINE_CHANGES"
)
SIGNATURE_PROFILE = "CMS_DETACHED_RFC5652_WITH_RFC3161_AND_LTV"
SIGNATURE_ALGORITHM = "SHA256_WITH_RSA_PSS"
MAX_XML_BYTES = 2**63 - 1
MAX_TEXT_UTF8_BYTES = 1024
MAX_MANIFEST_JSON_BYTES = 65_536
REQUIRED_EXCLUSIONS = (
    "LEGAL_STATUS",
    "PDF_EQUIVALENCE",
    "SCIENTIFIC_CORRECTNESS",
    "VISHNU_ACCEPTANCE",
    "MAHESH_AUTHORIZATION",
    "PHYSICAL_AUTHORIZATION",
    "PHASE1_ACCEPTANCE",
)

_ID = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9._:-]{0,126}[A-Za-z0-9])?")
_KEY_ID = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9._:/+-]{0,254}[A-Za-z0-9])?")
_HEX64 = re.compile(r"[0-9a-f]{64}")
_FILENAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,253}\.xml")
_UTC_TIMESTAMP = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z")
_BIDI_CONTROLS = {
    "\u061c", "\u200e", "\u200f", "\u202a", "\u202b", "\u202c", "\u202d",
    "\u202e", "\u2066", "\u2067", "\u2068", "\u2069",
}
_RESULT_TOKEN = object()


@dataclass(frozen=True)
class Issuer:
    agency: str
    authorized_role: str
    key_id: str


@dataclass(frozen=True)
class ObjectIdentity:
    package_id: str
    granule_id: str
    premis_object_id: str
    premis_event_id: str


@dataclass(frozen=True)
class BibliographicIdentity:
    collection: str
    title: str
    volume: str
    edition: str
    revision: str


@dataclass(frozen=True)
class ResourceIdentity:
    canonical_uri: str
    filename: str
    mime_type: str
    charset: str
    content_encoding: str


@dataclass(frozen=True)
class ExactByteDigest:
    target: str
    algorithm: str
    value: str
    byte_count: int


@dataclass(frozen=True)
class Lifecycle:
    published_at: str
    reprocessed_at: str


@dataclass(frozen=True)
class Versioning:
    manifest_version: int
    supersedes_manifest_id: str | None
    supersedes_manifest_version: int | None


@dataclass(frozen=True)
class CMSRequirements:
    detached: bool
    signed_attrs_present: bool
    content_type_oid: str
    message_digest_attribute: str
    content_type_attribute: str


@dataclass(frozen=True)
class TimestampRequirements:
    profile: str
    required: bool
    timestamp_utc: str


@dataclass(frozen=True)
class ValidationMaterial:
    certificate_chain_embedded: bool
    ocsp_embedded: bool
    crl_embedded: bool
    custody_receipt_id: str
    signer_certificate_sha256: str


@dataclass(frozen=True)
class SignatureRequirements:
    profile: str
    algorithm: str
    cms: CMSRequirements
    timestamp: TimestampRequirements
    validation_material: ValidationMaterial


@dataclass(frozen=True)
class ScopeBoundary:
    purpose: str
    exclusions: tuple[str, ...]


@dataclass(frozen=True)
class ContractBoundary:
    status: str
    authority: str


@dataclass(frozen=True)
class PublisherManifestContract:
    schema_version: str
    policy_version: str
    manifest_id: str
    issuer: Issuer
    object_identity: ObjectIdentity
    bibliographic: BibliographicIdentity
    resource: ResourceIdentity
    digest: ExactByteDigest
    lifecycle: Lifecycle
    versioning: Versioning
    signature: SignatureRequirements
    scope: ScopeBoundary
    contract_boundary: ContractBoundary


@dataclass(frozen=True)
class ValidationContext:
    """External replay context; it is state, not publisher authentication."""

    observed_at: str
    latest_manifest_id: str | None = None
    latest_manifest_version: int | None = None
    latest_reprocessed_at: str | None = None


@dataclass(frozen=True, init=False)
class PublisherManifestValidation:
    """Non-authoritative result minted only by this module's validator."""

    manifest: PublisherManifestContract
    status: str = field(default=CONTRACT_STATUS, init=False)
    authority: str = field(default=CONTRACT_AUTHORITY, init=False)

    def __init__(self, *_: Any, **__: Any) -> None:
        raise TypeError("PublisherManifestValidation is minted only by contract validation")

    @classmethod
    def _mint(cls, manifest: PublisherManifestContract, token: object) -> "PublisherManifestValidation":
        if token is not _RESULT_TOKEN:
            raise TypeError("invalid contract validation token")
        result = object.__new__(cls)
        object.__setattr__(result, "manifest", manifest)
        object.__setattr__(result, "status", CONTRACT_STATUS)
        object.__setattr__(result, "authority", CONTRACT_AUTHORITY)
        return result

    @property
    def authenticated(self) -> bool:
        return False

    @property
    def accepted(self) -> bool:
        return False


def _exact_dict(value: Any, keys: set[str], name: str) -> dict[str, Any]:
    if type(value) is not dict or set(value) != keys:
        raise ValueError(f"{name} has unknown or missing fields")
    return value


def _safe_text(value: Any, name: str, *, ascii_only: bool = False) -> str:
    if type(value) is not str or not value or value != value.strip():
        raise ValueError(f"{name} must be a nonempty canonical string")
    if unicodedata.normalize("NFC", value) != value:
        raise ValueError(f"{name} must already be NFC normalized")
    if ascii_only and not value.isascii():
        raise ValueError(f"{name} must be ASCII")
    # Bound both the parser's logical text size and its encoded representation.
    # The byte bound is intentionally checked without truncation or normalization.
    if len(value) > MAX_TEXT_UTF8_BYTES or len(value.encode("utf-8")) > MAX_TEXT_UTF8_BYTES:
        raise ValueError(f"{name} exceeds the {MAX_TEXT_UTF8_BYTES}-byte text bound")
    for character in value:
        code = ord(character)
        category = unicodedata.category(character)
        if character in _BIDI_CONTROLS or category in {"Cc", "Cf", "Cs", "Co", "Cn"}:
            raise ValueError(f"{name} contains forbidden control or ambiguous code points")
        if code & 0xFFFF in {0xFFFE, 0xFFFF}:
            raise ValueError(f"{name} contains a Unicode noncharacter")
    return value


def _identifier(value: Any, name: str, *, key: bool = False) -> str:
    value = _safe_text(value, name, ascii_only=True)
    pattern = _KEY_ID if key else _ID
    if not pattern.fullmatch(value):
        raise ValueError(f"{name} has an invalid identifier")
    return value


def _positive_int(value: Any, name: str, maximum: int = MAX_XML_BYTES) -> int:
    if type(value) is not int or not 1 <= value <= maximum:
        raise ValueError(f"{name} must be a bounded positive integer")
    return value


def _timestamp(value: Any, name: str) -> tuple[str, datetime]:
    if type(value) is not str or not _UTC_TIMESTAMP.fullmatch(value):
        raise ValueError(f"{name} must be second-precision RFC3339 UTC ending in Z")
    try:
        parsed = datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except ValueError as exc:
        raise ValueError(f"{name} is not a real UTC timestamp") from exc
    return value, parsed


def _canonical_https_uri(value: Any) -> str:
    value = _safe_text(value, "resource.canonical_uri", ascii_only=True)
    parsed = urlsplit(value)
    if (
        parsed.scheme != "https" or not parsed.hostname or parsed.username is not None
        or parsed.password is not None or parsed.port is not None or parsed.query
        or parsed.fragment or parsed.hostname != parsed.hostname.lower()
        or parsed.netloc != parsed.hostname or not parsed.path.startswith("/")
        or "\\" in parsed.path or "%" in parsed.path or "//" in parsed.path
    ):
        raise ValueError("resource.canonical_uri must be canonical HTTPS without authority tricks")
    decoded = unquote(parsed.path)
    if decoded != parsed.path or any(part in {"", ".", ".."} for part in decoded.split("/")[1:]):
        raise ValueError("resource.canonical_uri path is not canonical")
    return value


def _filename(value: Any) -> str:
    value = _safe_text(value, "resource.filename", ascii_only=True)
    if not _FILENAME.fullmatch(value) or value in {".", ".."} or ".." in value:
        raise ValueError("resource.filename must be a safe XML basename")
    return value


def _hex64(value: Any, name: str) -> str:
    if type(value) is not str or not _HEX64.fullmatch(value):
        raise ValueError(f"{name} must be exactly 64 lowercase hexadecimal characters")
    return value


def _literal(value: Any, expected: Any, name: str) -> Any:
    if type(value) is not type(expected) or value != expected:
        raise ValueError(f"{name} must be {expected!r}")
    return value


def _context(value: ValidationContext | None) -> tuple[datetime, ValidationContext | None]:
    if value is None:
        return datetime.now(timezone.utc).replace(microsecond=0), None
    if type(value) is not ValidationContext:
        raise ValueError("context must be a ValidationContext")
    _, observed = _timestamp(value.observed_at, "context.observed_at")
    if (value.latest_manifest_id is None) != (value.latest_manifest_version is None):
        raise ValueError("context latest manifest identity and version must be provided together")
    if value.latest_manifest_id is not None:
        _identifier(value.latest_manifest_id, "context.latest_manifest_id")
        _positive_int(value.latest_manifest_version, "context.latest_manifest_version")
        if value.latest_reprocessed_at is None:
            raise ValueError("context.latest_reprocessed_at is required with latest manifest")
        _, latest_time = _timestamp(value.latest_reprocessed_at, "context.latest_reprocessed_at")
        if latest_time > observed:
            raise ValueError("context latest reprocessing time is in the future")
    elif value.latest_reprocessed_at is not None:
        raise ValueError("context latest reprocessing time is ambiguous without latest manifest")
    return observed, value


def validate_publisher_manifest_contract(
    value: Any, *, context: ValidationContext | None = None
) -> PublisherManifestValidation:
    """Validate a closed schema without authenticating any publisher or bytes."""

    observed_at, context = _context(context)
    raw = _exact_dict(value, {
        "schema_version", "policy_version", "manifest_id", "issuer", "object_identity",
        "bibliographic", "resource", "digest", "lifecycle", "versioning", "signature",
        "scope", "contract_boundary",
    }, "manifest")
    schema_version = _literal(raw["schema_version"], SCHEMA_VERSION, "schema_version")
    policy_version = _literal(raw["policy_version"], POLICY_VERSION, "policy_version")
    manifest_id = _identifier(raw["manifest_id"], "manifest_id")

    issuer_raw = _exact_dict(raw["issuer"], {"agency", "authorized_role", "key_id"}, "issuer")
    issuer = Issuer(
        _safe_text(issuer_raw["agency"], "issuer.agency"),
        _safe_text(issuer_raw["authorized_role"], "issuer.authorized_role"),
        _identifier(issuer_raw["key_id"], "issuer.key_id", key=True),
    )

    object_raw = _exact_dict(raw["object_identity"], {
        "package_id", "granule_id", "premis_object_id", "premis_event_id",
    }, "object_identity")
    object_identity = ObjectIdentity(*(
        _identifier(object_raw[name], f"object_identity.{name}") for name in (
            "package_id", "granule_id", "premis_object_id", "premis_event_id"
        )
    ))

    bib_raw = _exact_dict(raw["bibliographic"], {
        "collection", "title", "volume", "edition", "revision",
    }, "bibliographic")
    bibliographic = BibliographicIdentity(*(
        _safe_text(bib_raw[name], f"bibliographic.{name}") for name in (
            "collection", "title", "volume", "edition", "revision"
        )
    ))

    resource_raw = _exact_dict(raw["resource"], {
        "canonical_uri", "filename", "mime_type", "charset", "content_encoding",
    }, "resource")
    resource = ResourceIdentity(
        _canonical_https_uri(resource_raw["canonical_uri"]),
        _filename(resource_raw["filename"]),
        _literal(resource_raw["mime_type"], "application/xml", "resource.mime_type"),
        _literal(resource_raw["charset"], "UTF-8", "resource.charset"),
        _literal(
            resource_raw["content_encoding"],
            "IDENTITY_AFTER_HTTP_CONTENT_CODING_REMOVAL",
            "resource.content_encoding",
        ),
    )
    if not urlsplit(resource.canonical_uri).path.endswith("/" + resource.filename):
        raise ValueError("resource filename must equal the canonical URI basename")

    digest_raw = _exact_dict(raw["digest"], {"target", "algorithm", "value", "byte_count"}, "digest")
    digest = ExactByteDigest(
        _literal(digest_raw["target"], DIGEST_TARGET, "digest.target"),
        _literal(digest_raw["algorithm"], "SHA-256", "digest.algorithm"),
        _hex64(digest_raw["value"], "digest.value"),
        _positive_int(digest_raw["byte_count"], "digest.byte_count"),
    )

    lifecycle_raw = _exact_dict(raw["lifecycle"], {"published_at", "reprocessed_at"}, "lifecycle")
    published_at, published = _timestamp(lifecycle_raw["published_at"], "lifecycle.published_at")
    reprocessed_at, reprocessed = _timestamp(lifecycle_raw["reprocessed_at"], "lifecycle.reprocessed_at")
    if published > reprocessed or reprocessed > observed_at:
        raise ValueError("lifecycle timestamps are out of order or in the future")
    lifecycle = Lifecycle(published_at, reprocessed_at)

    version_raw = _exact_dict(raw["versioning"], {
        "manifest_version", "supersedes_manifest_id", "supersedes_manifest_version",
    }, "versioning")
    manifest_version = _positive_int(version_raw["manifest_version"], "versioning.manifest_version")
    previous_id = version_raw["supersedes_manifest_id"]
    previous_version = version_raw["supersedes_manifest_version"]
    if manifest_version == 1:
        if previous_id is not None or previous_version is not None or context is not None and context.latest_manifest_id is not None:
            raise ValueError("initial manifest must not supersede or replay existing state")
    else:
        if previous_id is None:
            raise ValueError("later manifest requires an unambiguous predecessor")
        previous_id = _identifier(previous_id, "versioning.supersedes_manifest_id")
        previous_version = _positive_int(previous_version, "versioning.supersedes_manifest_version")
        if previous_version + 1 != manifest_version:
            raise ValueError("manifest versions must be monotonic and contiguous")
        if context is None or context.latest_manifest_id is None:
            raise ValueError("later manifest requires external replay context")
        if (
            context.latest_manifest_id != previous_id
            or context.latest_manifest_version != previous_version
            or context.latest_reprocessed_at is None
        ):
            raise ValueError("manifest does not supersede the latest observed state")
        _, latest_time = _timestamp(context.latest_reprocessed_at, "context.latest_reprocessed_at")
        if reprocessed <= latest_time:
            raise ValueError("reprocessed timestamp is stale or replayed")
    versioning = Versioning(manifest_version, previous_id, previous_version)

    signature_raw = _exact_dict(raw["signature"], {
        "profile", "algorithm", "cms", "timestamp", "validation_material",
    }, "signature")
    cms_raw = _exact_dict(signature_raw["cms"], {
        "detached", "signed_attrs_present", "content_type_oid",
        "message_digest_attribute", "content_type_attribute",
    }, "signature.cms")
    cms = CMSRequirements(
        _literal(cms_raw["detached"], True, "signature.cms.detached"),
        _literal(cms_raw["signed_attrs_present"], True, "signature.cms.signed_attrs_present"),
        _literal(cms_raw["content_type_oid"], "1.2.840.113549.1.7.1", "signature.cms.content_type_oid"),
        _literal(cms_raw["message_digest_attribute"], "REQUIRED", "signature.cms.message_digest_attribute"),
        _literal(cms_raw["content_type_attribute"], "REQUIRED", "signature.cms.content_type_attribute"),
    )
    timestamp_raw = _exact_dict(signature_raw["timestamp"], {
        "profile", "required", "timestamp_utc",
    }, "signature.timestamp")
    timestamp_utc, timestamp_value = _timestamp(
        timestamp_raw["timestamp_utc"], "signature.timestamp.timestamp_utc"
    )
    if timestamp_value < reprocessed or timestamp_value > observed_at:
        raise ValueError("signature timestamp is out of order or in the future")
    timestamp = TimestampRequirements(
        _literal(timestamp_raw["profile"], "RFC3161", "signature.timestamp.profile"),
        _literal(timestamp_raw["required"], True, "signature.timestamp.required"),
        timestamp_utc,
    )
    material_raw = _exact_dict(signature_raw["validation_material"], {
        "certificate_chain_embedded", "ocsp_embedded", "crl_embedded",
        "custody_receipt_id", "signer_certificate_sha256",
    }, "signature.validation_material")
    validation_material = ValidationMaterial(
        _literal(material_raw["certificate_chain_embedded"], True, "signature.validation_material.certificate_chain_embedded"),
        _literal(material_raw["ocsp_embedded"], True, "signature.validation_material.ocsp_embedded"),
        _literal(material_raw["crl_embedded"], True, "signature.validation_material.crl_embedded"),
        _identifier(material_raw["custody_receipt_id"], "signature.validation_material.custody_receipt_id"),
        _hex64(material_raw["signer_certificate_sha256"], "signature.validation_material.signer_certificate_sha256"),
    )
    signature = SignatureRequirements(
        _literal(signature_raw["profile"], SIGNATURE_PROFILE, "signature.profile"),
        _literal(signature_raw["algorithm"], SIGNATURE_ALGORITHM, "signature.algorithm"),
        cms, timestamp, validation_material,
    )

    scope_raw = _exact_dict(raw["scope"], {"purpose", "exclusions"}, "scope")
    exclusions = scope_raw["exclusions"]
    if type(exclusions) is not list or tuple(exclusions) != REQUIRED_EXCLUSIONS:
        raise ValueError("scope.exclusions must exactly enumerate all non-authorized gates")
    scope = ScopeBoundary(
        _literal(scope_raw["purpose"], "PUBLISHER_AUTHENTICATION_ONLY", "scope.purpose"),
        REQUIRED_EXCLUSIONS,
    )
    boundary_raw = _exact_dict(raw["contract_boundary"], {"status", "authority"}, "contract_boundary")
    boundary = ContractBoundary(
        _literal(boundary_raw["status"], CONTRACT_STATUS, "contract_boundary.status"),
        _literal(boundary_raw["authority"], CONTRACT_AUTHORITY, "contract_boundary.authority"),
    )

    manifest = PublisherManifestContract(
        schema_version, policy_version, manifest_id, issuer, object_identity, bibliographic,
        resource, digest, lifecycle, versioning, signature, scope, boundary,
    )
    return PublisherManifestValidation._mint(manifest, _RESULT_TOKEN)


def validate_publisher_manifest_json(
    payload: bytes, *, context: ValidationContext | None = None
) -> PublisherManifestValidation:
    """Decode strict UTF-8 JSON, rejecting duplicate keys and non-finite values."""

    if type(payload) is not bytes:
        raise TypeError("manifest JSON payload must be exact bytes")
    if len(payload) > MAX_MANIFEST_JSON_BYTES:
        raise ValueError(f"manifest JSON exceeds {MAX_MANIFEST_JSON_BYTES} bytes")
    if payload.startswith(b"\xef\xbb\xbf"):
        raise ValueError("manifest JSON must not contain a UTF-8 BOM")

    def pairs(items: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, item in items:
            if key in result:
                raise ValueError(f"duplicate JSON key: {key}")
            result[key] = item
        return result

    try:
        value = json.loads(
            payload.decode("utf-8", errors="strict"), object_pairs_hook=pairs,
            parse_constant=lambda constant: (_ for _ in ()).throw(
                ValueError(f"non-finite JSON number: {constant}")
            ),
        )
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("manifest must be strict UTF-8 JSON") from exc
    return validate_publisher_manifest_contract(value, context=context)
