from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from typing import Any


HEX40 = re.compile(r"^[0-9a-f]{40}$")
SHA256 = re.compile(r"^[0-9a-f]{64}$")
BODY_ID = re.compile(r"^SB-[0-9]{3}$")
SOURCE_ID = re.compile(r"^SRC-WAT-[0-9]{3}$")
MAPPING_ID = re.compile(r"^MAP-SB-[0-9]{3}-SRC-WAT-[0-9]{3}$")
SHARED_KEY = re.compile(r"^WATER-SOURCE-BINDING-[0-9]{3}$")
DOCUMENT_CANDIDATE_ID = "C121-SOURCE-BODY-SHARED-KEY-MAPPING-V9"
NON_AUTHORITY_NOTICE = (
    "This explicit mapping establishes repository identity only. Rights disposition, "
    "publisher authentication, independent acquisition and source-body bytes remain "
    "separate fail-closed gates."
)
MAX_JSON_INTEGER_DIGITS = 128
MAX_JSON_BYTES = 1_000_000
MAX_JSON_DEPTH = 64


class MappingAuthorityError(ValueError):
    """Typed fail-closed rejection for mapping authority records."""

    def __init__(self, code: str, detail: str = "") -> None:
        self.code = code
        super().__init__(code if not detail else f"{code}: {detail}")


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise MappingAuthorityError("DUPLICATE_JSON_KEY", key)
        result[key] = value
    return result


def _bounded_json_int(value: str) -> int:
    """Parse only a bounded JSON integer and convert parser-limit failures to our type."""
    if type(value) is not str:
        raise MappingAuthorityError("JSON_INTEGER_TOKEN_REQUIRED")
    digits = value[1:] if value.startswith("-") else value
    if not digits or len(digits) > MAX_JSON_INTEGER_DIGITS or not digits.isascii() or not digits.isdigit():
        raise MappingAuthorityError("JSON_INTEGER_OUT_OF_RANGE")
    try:
        return int(value)
    except ValueError as exc:
        raise MappingAuthorityError("JSON_INTEGER_OUT_OF_RANGE") from exc


def _reject_json_float(value: str) -> float:
    """Reject every JSON float token: this closed authority schema has no float fields."""
    if type(value) is not str:
        raise MappingAuthorityError("JSON_FLOAT_TOKEN_REQUIRED")
    raise MappingAuthorityError("JSON_FLOAT_REJECTED")


def _enforce_json_depth(raw: bytes, *, max_depth: int = MAX_JSON_DEPTH) -> None:
    """Bound structural nesting with a byte scanner before the recursive decoder.

    Brackets inside JSON strings are ignored and malformed string escapes are
    left for the strict JSON decoder.  This preflight's only authority is the
    maximum nesting bound; it never attempts to accept a document.
    """
    # This helper is independently callable on the authority path.  Its own
    # boundary must reject before iterating or comparing caller-controlled
    # values; relying only on strict_json would leave an internal bypass.
    if type(raw) is not bytes:
        raise MappingAuthorityError("RAW_BYTES_REQUIRED", "_enforce_json_depth.raw")
    if type(max_depth) is not int:
        raise MappingAuthorityError("TYPED_INTEGER_REQUIRED", "_enforce_json_depth.max_depth")
    if max_depth < 1 or max_depth > MAX_JSON_DEPTH:
        raise MappingAuthorityError("JSON_DEPTH_LIMIT_OUT_OF_RANGE")

    depth = 0
    in_string = False
    escaped = False
    for byte in raw:
        if in_string:
            if escaped:
                escaped = False
            elif byte == 0x5C:  # backslash
                escaped = True
            elif byte == 0x22:  # double quote
                in_string = False
            continue
        if byte == 0x22:
            in_string = True
        elif byte in (0x7B, 0x5B):  # { [
            depth += 1
            if depth > max_depth:
                raise MappingAuthorityError("JSON_DEPTH_OUT_OF_RANGE")
        elif byte in (0x7D, 0x5D):  # } ]
            depth = max(0, depth - 1)


def _reject_unicode_surrogates(value: Any, where: str = "json") -> None:
    """Reject decoded surrogate code units throughout a JSON value tree.

    RFC 8259's escape grammar can represent lone surrogate code units even
    though they are not Unicode scalar values and cannot be encoded as strict
    UTF-8.  Authority records require portable scalar-value strings.  The
    decoder normalizes a valid escaped pair (for example U+1F600) into a
    supplementary scalar, which remains accepted.

    Exact built-in containers and scalars are required so this helper remains
    fail-closed if it is invoked directly with caller-created subclasses.
    """
    value_type = type(value)
    if value_type is str:
        if any(0xD800 <= ord(character) <= 0xDFFF for character in value):
            raise MappingAuthorityError("UNICODE_SURROGATE_REJECTED", where)
        return
    if value_type is dict:
        for key, item in value.items():
            if type(key) is not str:
                raise MappingAuthorityError("TYPED_STRING_REQUIRED", f"{where}.key")
            _reject_unicode_surrogates(key, f"{where}.key")
            _reject_unicode_surrogates(item, f"{where}[{key!r}]")
        return
    if value_type is list:
        for index, item in enumerate(value):
            _reject_unicode_surrogates(item, f"{where}[{index}]")
        return
    if value is None or value_type in (bool, int):
        return
    raise MappingAuthorityError("JSON_VALUE_TYPE_REQUIRED", where)


def strict_json(raw: bytes, *, max_bytes: int = MAX_JSON_BYTES) -> dict[str, Any]:
    if type(raw) is not bytes:
        raise MappingAuthorityError("RAW_BYTES_REQUIRED")
    if type(max_bytes) is not int:
        raise MappingAuthorityError("TYPED_INTEGER_REQUIRED", "strict_json.max_bytes")
    if max_bytes < 1 or max_bytes > MAX_JSON_BYTES:
        raise MappingAuthorityError("JSON_SIZE_LIMIT_OUT_OF_RANGE")
    if not raw or len(raw) > max_bytes:
        raise MappingAuthorityError("JSON_SIZE_OUT_OF_RANGE")
    _enforce_json_depth(raw)
    try:
        value = json.loads(
            raw.decode("utf-8", errors="strict"),
            object_pairs_hook=_reject_duplicate_keys,
            parse_int=_bounded_json_int,
            parse_float=_reject_json_float,
            parse_constant=lambda value: (_ for _ in ()).throw(
                MappingAuthorityError("NONFINITE_NUMBER", value)
            ),
        )
    except MappingAuthorityError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError) as exc:
        raise MappingAuthorityError("MALFORMED_JSON", type(exc).__name__) from exc
    if type(value) is not dict:
        raise MappingAuthorityError("JSON_OBJECT_REQUIRED")
    _reject_unicode_surrogates(value)
    return value


def git_blob_sha1(raw: bytes) -> str:
    # Public repository-identity boundary: bytes-like values are not authority
    # bytes.  Reject before measuring, concatenating, or invoking SHA-1.
    if type(raw) is not bytes:
        raise MappingAuthorityError("RAW_BYTES_REQUIRED", "git_blob_sha1.raw")
    return hashlib.sha1(f"blob {len(raw)}\0".encode("ascii") + raw).hexdigest()


def _exact_keys(value: dict[str, Any], expected: set[str], where: str) -> None:
    if type(value) is not dict:
        raise MappingAuthorityError("OBJECT_REQUIRED", where)
    if set(value) != expected:
        raise MappingAuthorityError("CLOSED_SCHEMA_VIOLATION", where)


def _typed_string(value: Any, where: str) -> str:
    if type(value) is not str:
        raise MappingAuthorityError("TYPED_STRING_REQUIRED", where)
    return value


def _typed_integer(value: Any, where: str) -> int:
    if type(value) is not int:
        raise MappingAuthorityError("TYPED_INTEGER_REQUIRED", where)
    return value


def _unique(items: list[dict[str, Any]], key: str, where: str) -> dict[str, dict[str, Any]]:
    if type(items) is not list:
        raise MappingAuthorityError("ARRAY_REQUIRED", where)
    index: dict[str, dict[str, Any]] = {}
    for item in items:
        if type(item) is not dict or type(item.get(key)) is not str:
            raise MappingAuthorityError("TYPED_ID_REQUIRED", where)
        item_id = item[key]
        if item_id in index:
            raise MappingAuthorityError("DUPLICATE_ID", f"{where}:{item_id}")
        index[item_id] = item
    return index


@dataclass(frozen=True)
class MappingDecision:
    accepted_mappings: int
    publisher_authenticated_first_acquisitions: int = 0
    publisher_authenticated_second_acquisitions: int = 0
    source_bodies_authenticated: int = 0
    raw_bodies_published: int = 0
    gate_promotions: int = 0
    phase1: str = "IN_PROGRESS"


IDENTITY_KEYS = {
    "record_id", "commit", "path", "mode", "object_type", "git_blob", "bytes", "sha256"
}


def _verify_identity(identity: dict[str, Any], raw: bytes, expected: dict[str, Any]) -> None:
    # Internal raw consumer is independently fail-closed.  Callers cannot
    # bypass the public boundary and make a bytes-like value reach len/hash.
    if type(raw) is not bytes:
        raise MappingAuthorityError("RAW_BYTES_REQUIRED", "_verify_identity.raw")
    _exact_keys(identity, IDENTITY_KEYS, "authority_record")
    for field in ("record_id", "commit", "path", "mode", "object_type", "git_blob", "sha256"):
        _typed_string(identity[field], f"authority_record.{field}")
    _typed_integer(identity["bytes"], "authority_record.bytes")
    if identity != expected:
        raise MappingAuthorityError("AUTHORITY_IDENTITY_DRIFT", identity["record_id"])
    if not HEX40.fullmatch(identity["commit"]) or not HEX40.fullmatch(identity["git_blob"]):
        raise MappingAuthorityError("IMMUTABLE_GIT_ID_REQUIRED")
    if identity["mode"] != "100644" or identity["object_type"] != "blob":
        raise MappingAuthorityError("REGULAR_BLOB_REQUIRED")
    if identity["bytes"] != len(raw):
        raise MappingAuthorityError("AUTHORITY_BYTE_COUNT_MISMATCH", identity["record_id"])
    if hashlib.sha256(raw).hexdigest() != identity["sha256"]:
        raise MappingAuthorityError("AUTHORITY_SHA256_MISMATCH", identity["record_id"])
    if git_blob_sha1(raw) != identity["git_blob"]:
        raise MappingAuthorityError("AUTHORITY_GIT_BLOB_MISMATCH", identity["record_id"])


_SEALED_IDENTITY_ROWS = (
    (
        "REPO-WATER-REFERENCE",
        "ad4f55ca571ffc5f08d68ed647dc33a57a35d058",
        "benchmarks/water_reference.json",
        "100644",
        "blob",
        "7d58dd94c81368396115dd7de4c29222291778ca",
        5498,
        "a129fed47b37e03553ec113423fb279302d7e70c5d676d64d6ffa5594560256e",
    ),
    (
        "REPO-CYCLE93-ENVELOPE",
        "1d1c978ecece12b510c8cb4234f266edb3555d87",
        "research/operations/cycles/20260914T024049Z-cycle93-artifacts/archive_free_remediation/envelope.json",
        "100644",
        "blob",
        "415b06ced9975eb68f5c6ff36593194d5c38c357",
        32075,
        "05074ba95222c1ae41556c5afc7fbe5f9e88885df64201bcb1c915032c8d9f7a",
    ),
    (
        "REPO-CYCLE110-RIGHTS",
        "4ca6c442cde4464de7a72fc4677253627b9d5643",
        "research/operations/cycles/20260914T205628Z-cycle110-artifacts/source_body_rights/source-rights-ledger.json",
        "100644",
        "blob",
        "aaae1f248e271bd781b85334f4fa6df0280a3f28",
        9408,
        "5da9126289eb773f69fdc600a77b2c83f19a5629043f46b60219225427e181b5",
    ),
)


def _sealed_identities(
    rows: tuple[tuple[Any, ...], ...] = _SEALED_IDENTITY_ROWS,
) -> dict[str, dict[str, Any]]:
    """Materialize fresh identity records from repository-owned immutable rows.

    The returned mappings are disposable working values.  In particular, the
    exported ``EXPECTED_IDENTITIES`` compatibility snapshot below is not
    acceptance authority and mutating or rebinding it cannot change this loader.
    """
    keys = ("record_id", "commit", "path", "mode", "object_type", "git_blob", "bytes", "sha256")
    return {row[0]: dict(zip(keys, row, strict=True)) for row in rows}


_SEALED_PAIR_ROWS = (
    ("SB-001", "SRC-WAT-001", "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2"),
    ("SB-002", "SRC-WAT-002", "https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740"),
    ("SB-003", "SRC-WAT-003", "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447"),
    ("SB-004", "SRC-WAT-007", "https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf"),
)


def _sealed_pairs(
    rows: tuple[tuple[str, str, str], ...] = _SEALED_PAIR_ROWS,
) -> dict[str, tuple[str, str]]:
    """Materialize fresh body/source/URL bindings from immutable closed rows."""
    return {body_id: (source_id, url) for body_id, source_id, url in rows}


# Backwards-compatible inspection snapshots only.  Validation deliberately
# reloads the private sealed rows and never consults these mutable dictionaries.
EXPECTED_IDENTITIES = _sealed_identities()
EXPECTED_PAIRS = _sealed_pairs()


def validate_mapping(
    mapping_raw: bytes,
    *,
    water_reference_raw: bytes,
    envelope_raw: bytes,
    rights_raw: bytes,
) -> MappingDecision:
    # This is the public trust boundary.  Reject *every* non-built-in-bytes
    # argument before parsing, measuring, or hashing any supplied value.  In
    # particular, bytes-like objects must not reach hashlib and strings/lists
    # must not reach len()/the JSON decoder first.
    for raw_name, raw_value in (
        ("mapping_raw", mapping_raw),
        ("water_reference_raw", water_reference_raw),
        ("envelope_raw", envelope_raw),
        ("rights_raw", rights_raw),
    ):
        if type(raw_value) is not bytes:
            raise MappingAuthorityError("RAW_BYTES_REQUIRED", raw_name)

    document = strict_json(mapping_raw)
    _exact_keys(document, {
        "schema_version", "candidate_id", "authority_path", "authority_records",
        "mapping_records", "retained_failure", "gate_state", "non_authority_notice",
    }, "mapping_document")
    for field in ("schema_version", "candidate_id", "non_authority_notice"):
        _typed_string(document[field], f"mapping_document.{field}")
    if document["schema_version"] != "project-om.source-body-shared-key-mapping.v9":
        raise MappingAuthorityError("SCHEMA_VERSION_REJECTED")
    if document["candidate_id"] != DOCUMENT_CANDIDATE_ID:
        raise MappingAuthorityError("CANDIDATE_ID_DRIFT")
    if document["non_authority_notice"] != NON_AUTHORITY_NOTICE:
        raise MappingAuthorityError("NON_AUTHORITY_NOTICE_DRIFT")
    authority_path = document["authority_path"]
    _exact_keys(authority_path, {
        "candidate_head", "safety_evidence_head", "metrology_evidence_head",
    }, "mapping_document.authority_path")
    for field in ("candidate_head", "safety_evidence_head", "metrology_evidence_head"):
        _typed_string(authority_path[field], f"mapping_document.authority_path.{field}")
    if authority_path != {
        "candidate_head": "afc98c7cd8bb814067934e3d6a4914cfee4f65d4",
        "safety_evidence_head": "e1f731e8c831b4a388dfc0aad18dced6c7b704c6",
        "metrology_evidence_head": "a595c359e1ad1b7abebe077f1df79ef1d6b9382f",
    }:
        raise MappingAuthorityError("REVIEWED_AUTHORITY_PATH_DRIFT")

    expected_identities = _sealed_identities()
    expected_pairs = _sealed_pairs()
    authorities = _unique(document["authority_records"], "record_id", "authority_records")
    if set(authorities) != set(expected_identities):
        raise MappingAuthorityError("AUTHORITY_RECORD_SET_MISMATCH")
    raw_by_id = {
        "REPO-WATER-REFERENCE": water_reference_raw,
        "REPO-CYCLE93-ENVELOPE": envelope_raw,
        "REPO-CYCLE110-RIGHTS": rights_raw,
    }
    for record_id, expected in expected_identities.items():
        _verify_identity(authorities[record_id], raw_by_id[record_id], expected)

    water = strict_json(water_reference_raw)
    envelope = strict_json(envelope_raw)
    rights = strict_json(rights_raw)
    sources = _unique(water.get("sources"), "source_id", "water.sources")
    slots = _unique(envelope.get("source_bodies"), "source_id", "envelope.source_bodies")
    right_sources = _unique(rights.get("sources"), "source_id", "rights.sources")

    mappings = _unique(document["mapping_records"], "mapping_id", "mapping_records")
    if len(mappings) != 4:
        raise MappingAuthorityError("EXACTLY_FOUR_MAPPINGS_REQUIRED")
    body_seen: set[str] = set()
    source_seen: set[str] = set()
    shared_seen: set[str] = set()
    for record in mappings.values():
        _exact_keys(record, {
            "mapping_id", "shared_key", "body_id", "source_id", "canonical_url",
            "source_record_id", "body_slot_record_id", "rights_record_id", "mapping_scope",
        }, record["mapping_id"])
        for field in (
            "mapping_id", "shared_key", "body_id", "source_id", "canonical_url",
            "source_record_id", "body_slot_record_id", "rights_record_id", "mapping_scope",
        ):
            _typed_string(record[field], f"mapping_record.{field}")
        body_id, source_id, url = record["body_id"], record["source_id"], record["canonical_url"]
        if not (BODY_ID.fullmatch(body_id) and SOURCE_ID.fullmatch(source_id)
                and MAPPING_ID.fullmatch(record["mapping_id"])
                and SHARED_KEY.fullmatch(record["shared_key"])):
            raise MappingAuthorityError("INVALID_STABLE_IDENTIFIER")
        if (body_id in body_seen or source_id in source_seen or
                record["shared_key"] in shared_seen):
            raise MappingAuthorityError("NON_BIJECTIVE_MAPPING")
        body_seen.add(body_id); source_seen.add(source_id); shared_seen.add(record["shared_key"])
        if expected_pairs.get(body_id) != (source_id, url):
            raise MappingAuthorityError("EXPLICIT_MAPPING_DRIFT", body_id)
        if record["mapping_id"] != f"MAP-{body_id}-{source_id}" or record["shared_key"] != f"WATER-SOURCE-BINDING-{body_id[-3:]}":
            raise MappingAuthorityError("MAPPING_KEY_MISMATCH", body_id)
        if record["source_record_id"] != "REPO-WATER-REFERENCE" or record["body_slot_record_id"] != "REPO-CYCLE93-ENVELOPE" or record["rights_record_id"] != "REPO-CYCLE110-RIGHTS":
            raise MappingAuthorityError("RECORD_REFERENCE_DRIFT", body_id)
        if record["mapping_scope"] != "IDENTITY_ONLY_NOT_BODY_AUTHENTICATION":
            raise MappingAuthorityError("SCOPE_ESCALATION", body_id)
        if source_id not in sources or sources[source_id].get("url") != url:
            raise MappingAuthorityError("CANONICAL_SOURCE_MISMATCH", source_id)
        slot = slots.get(body_id)
        if slot is None or slot.get("body_evidence_present") is not False or slot.get("status") != "UNAVAILABLE_UNVERIFIED":
            raise MappingAuthorityError("BODY_SLOT_NOT_FAIL_CLOSED", body_id)
        disposition = right_sources.get(source_id)
        if disposition is None or disposition.get("canonical_url") != url or disposition.get("body_id") is not None or disposition.get("immutable_binding_complete") is not False:
            raise MappingAuthorityError("RIGHTS_EVIDENCE_MISMATCH", source_id)
        if disposition.get("first_acquisition") not in {
            "CONTENT_OBSERVED_VIA_INSPECTION_PROXY_NOT_PUBLISHER_AUTHENTICATED"
        } or disposition.get("independent_second_acquisition") not in {"ABSENT", "DOI_RESOLVER_CONTENT_OBSERVED_THROUGH_SAME_TOOL_BOUNDARY; NOT INDEPENDENT; NO EXACT GPO BYTE URI ESTABLISHED"}:
            raise MappingAuthorityError("AUTHENTICATION_EVIDENCE_ESCALATED", source_id)

    expected_gate = {
        "accepted_mappings": "4/4",
        "publisher_authenticated_first_acquisitions": "0/4",
        "publisher_authenticated_independent_second_acquisitions": "0/4",
        "source_bodies_authenticated": "0/4",
        "raw_bodies_published": 0,
        "gate_promotions": 0,
        "phase1": "IN_PROGRESS",
    }
    gate_state = document["gate_state"]
    _exact_keys(gate_state, set(expected_gate), "mapping_document.gate_state")
    for field in (
        "accepted_mappings", "publisher_authenticated_first_acquisitions",
        "publisher_authenticated_independent_second_acquisitions",
        "source_bodies_authenticated", "phase1",
    ):
        _typed_string(gate_state[field], f"mapping_document.gate_state.{field}")
    for field in ("raw_bodies_published", "gate_promotions"):
        _typed_integer(gate_state[field], f"mapping_document.gate_state.{field}")
    if gate_state != expected_gate:
        raise MappingAuthorityError("GATE_STATE_ESCALATION")
    failure = document["retained_failure"]
    _exact_keys(failure, {
        "cycle", "status", "commit", "result_blob", "result_sha256",
    }, "mapping_document.retained_failure")
    _typed_integer(failure["cycle"], "mapping_document.retained_failure.cycle")
    for field in ("status", "commit", "result_blob", "result_sha256"):
        _typed_string(failure[field], f"mapping_document.retained_failure.{field}")
    if failure != {
        "cycle": 95,
        "status": "REJECTED_MAPPING_AND_AUTHENTICATION_UNRESOLVED",
        "commit": "2462a55676cb11cb4ae41e30cb4cb09e8c21f5e9",
        "result_blob": "53d7c11135a447f779d2450357666386c99844d2",
        "result_sha256": "77a90327dda6b37ef506dacf617ae49d7cb3ff1576965dc3bb0b45b65313adc5",
    }:
        raise MappingAuthorityError("CYCLE95_FAILURE_NOT_RETAINED")
    return MappingDecision(accepted_mappings=4)
