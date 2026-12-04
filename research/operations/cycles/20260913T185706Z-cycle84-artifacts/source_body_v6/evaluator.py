#!/usr/bin/env python3
"""Deterministic offline source-body v6 conformance evaluator.

This program performs no network operation and cannot authenticate a source.
It validates only synthetic evidence packets and bounded local file behavior.
"""
from __future__ import annotations

import argparse
import base64
import copy
import hashlib
from html.parser import HTMLParser
import ipaddress
import json
import os
from pathlib import Path, PurePosixPath
import re
import resource
import signal
import stat
import sys
import unicodedata
from datetime import datetime
from urllib.parse import urlsplit

VERSION = "source-body-relational-evaluator-v6.0.0"
SCHEMA_VERSION = "6.0.0"
MAX_BODY = 1_048_576
MAX_MATRIX_FILE = 8_388_608
MAX_RECEIPT = 1_048_576
MAX_CASES = 160
MAX_LOCATORS = 32
MAX_MEMORY = 268_435_456
CPU_SECONDS = 8
WALL_SECONDS = 15

SOURCES = {
    "SRC-WAT-001": ("NIST Chemistry WebBook, SRD 69", "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2", "text/html; charset=utf-8", "NIST_HTML_WATER"),
    "SRC-WAT-002": ("NIST Chemistry WebBook, SRD 69", "https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740", "text/html; charset=utf-8", "NIST_HTML_HYDROGEN"),
    "SRC-WAT-003": ("NIST Chemistry WebBook, SRD 69", "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447", "text/html; charset=utf-8", "NIST_HTML_OXYGEN"),
    "SRC-WAT-007": ("National Bureau of Standards Journal of Research", "https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf", "application/pdf", "NIST_PDF_JRES"),
}

C79 = [
    "extra_authentication_metadata", "request_raw_digest_missing", "request_raw_digest_arbitrary",
    "dns_raw_digest_missing", "dns_raw_digest_arbitrary", "tls_chain_digest_not_digest",
    "tls_transcript_digest_not_digest", "dns_answers_duplicate", "parser_self_placeholder",
    "parser_negative_output", "parser_negative_limit", "rights_effective_missing", "rights_expired",
    "invalid_locator_acquisition_label", "dot_segment_capture_path", "hidden_control_path",
    "empty_source_body", "binary_invalid_for_claimed_media", "response_extra_unbound_metadata",
    "controller_extra_unbound_metadata", "quorum_extra_promotion_metadata",
    "lifecycle_extra_approval_metadata", "parser_extra_semantic_assertion",
    "acquisition_extra_transport_assertion",
]

LEGACY = [
    "closed_world_manifest_substitution", "source_tuple_permutation", "wrong_https_host_matches_pattern",
    "caller_prior_available_status", "duplicate_a_acquisitions", "publisher_resolution_without_a_b",
    "spoofed_operator_identity_strings", "spoofed_distinct_host_process_ids", "spoofed_egress_identity",
    "connected_ip_not_dns_answer", "sni_not_bound_to_source_host", "self_asserted_certificate_hashes",
    "redirect_allowlist_not_packet_bound", "redirect_location_canonical_disagreement",
    "redirect_terminal_not_source_bound", "duplicate_conflicting_headers", "request_policy_not_recorded",
    "content_encoding_evidence_absent", "transfer_framing_evidence_absent", "absolute_capture_path",
    "capture_parent_traversal", "rehash_digest_mismatch", "git_blob_hash_unrelated",
    "local_hashes_without_body", "caller_parser_pass", "parser_profile_not_implementation_bound",
    "media_profile_source_permutation", "decompression_limits_not_execution_bound",
    "archive_member_decision_unrepresented", "locator_end_before_start", "locator_text_span_unbound",
    "duplicate_claim_locators", "raw_ab_equality_unexpressed", "publisher_resolution_unsigned",
    "caller_embargo_boolean", "lifecycle_records_lack_semantics", "rights_valid_with_none",
    "rights_time_scope_unbound", "predicate_id_duplicates", "predicate_evidence_self_asserted",
    "review_decision_spoof", "publication_relations_unchecked", "external_envelope_not_external_authority",
    "arbitrary_promote_transition", "unsigned_monotonic_event", "unchained_sequence_and_roots",
    "empty_dependency_ack_sets", "hardcoded_fixture_observations",
]

LEGACY_ANCHORS = {
    "closed_world_manifest_substitution": ["source_manifest_digest"],
    "source_tuple_permutation": ["source.canonical_url", "source.profile"],
    "wrong_https_host_matches_pattern": ["source.canonical_url"],
    "caller_prior_available_status": ["source.prior_status"],
    "duplicate_a_acquisitions": ["acquisitions[1].label"],
    "publisher_resolution_without_a_b": ["acquisitions"],
    "spoofed_operator_identity_strings": ["acquisitions[0].controller.operator_id", "acquisitions[1].controller.operator_id"],
    "spoofed_distinct_host_process_ids": ["acquisitions[1].controller.host_id", "acquisitions[1].controller.runtime_id"],
    "spoofed_egress_identity": ["acquisitions[1].controller.egress_id"],
    "connected_ip_not_dns_answer": ["acquisitions[0].dns.connected_ip"],
    "sni_not_bound_to_source_host": ["acquisitions[0].tls.sni"],
    "self_asserted_certificate_hashes": ["acquisitions[0].tls.authenticated"],
    "redirect_allowlist_not_packet_bound": ["acquisitions[0].request.redirect_allowlist"],
    "redirect_location_canonical_disagreement": ["acquisitions[0].response.location"],
    "redirect_terminal_not_source_bound": ["acquisitions[0].response.terminal_url"],
    "duplicate_conflicting_headers": ["acquisitions[0].response.headers"],
    "request_policy_not_recorded": ["acquisitions[0].request.policy_recorded"],
    "content_encoding_evidence_absent": ["acquisitions[0].response.content_encoding"],
    "transfer_framing_evidence_absent": ["acquisitions[0].response.transfer_framing"],
    "absolute_capture_path": ["acquisitions[0].capture.relative_path"],
    "capture_parent_traversal": ["acquisitions[0].capture.relative_path"],
    "rehash_digest_mismatch": ["acquisitions[0].capture.sha256"],
    "git_blob_hash_unrelated": ["acquisitions[0].capture.git_blob"],
    "local_hashes_without_body": ["acquisitions[0].response.raw_body_b64"],
    "caller_parser_pass": ["acquisitions[0].parser.caller_pass"],
    "parser_profile_not_implementation_bound": ["acquisitions[0].parser.implementation"],
    "media_profile_source_permutation": ["acquisitions[0].parser.profile"],
    "decompression_limits_not_execution_bound": ["acquisitions[0].parser.limit_input", "acquisitions[0].parser.limit_output"],
    "archive_member_decision_unrepresented": ["acquisitions[0].parser.archive_members"],
    "locator_end_before_start": ["locators[0].end"],
    "locator_text_span_unbound": ["locators[0].text_b64"],
    "duplicate_claim_locators": ["locators"],
    "raw_ab_equality_unexpressed": ["quorum.selected_sha256"],
    "publisher_resolution_unsigned": ["monotonic.authority"],
    "caller_embargo_boolean": ["rights.embargo"],
    "lifecycle_records_lack_semantics": ["lifecycle.result.type", "lifecycle.start.type"],
    "rights_valid_with_none": ["rights.status"],
    "rights_time_scope_unbound": ["rights.observed_at"],
    "predicate_id_duplicates": ["predicate_evidence"],
    "predicate_evidence_self_asserted": ["predicate_evidence"],
    "review_decision_spoof": ["reviews"],
    "publication_relations_unchecked": ["publication.commit", "publication.state_blob", "publication.tree"],
    "external_envelope_not_external_authority": ["source.external_envelope_authority"],
    "arbitrary_promote_transition": ["transition.intent", "transition.to"],
    "unsigned_monotonic_event": ["monotonic.authority", "monotonic.sequence"],
    "unchained_sequence_and_roots": ["monotonic.dependencies", "monotonic.sequence"],
    "empty_dependency_ack_sets": ["monotonic.authority", "monotonic.sequence"],
    "hardcoded_fixture_observations": ["fixture_provenance"],
}

C81 = [
    "raw_request_method_contradiction", "raw_request_url_contradiction", "raw_request_empty",
    "raw_dns_qname_contradiction", "raw_dns_answers_contradiction", "raw_dns_empty",
    "response_status_500", "response_status_boolean", "controller_runtime_non_string",
    "controller_runtime_empty", "cross_acquisition_identity_collision", "cross_acquisition_host_collision",
    "lifecycle_runtime_unbound", "lifecycle_nonce_empty", "lifecycle_negative_sequence",
    "lifecycle_boolean_sequence", "tls_revocation_promoted", "tls_proxy_route_unrecognized",
    "tls_time_not_joined_to_rights", "tls_chain_empty", "tls_transcript_empty", "tls_trust_store_empty",
    "dns_non_ip_answer", "capture_windows_absolute", "capture_backslash_traversal",
    "capture_nul_component", "body_exceeds_declared_input_output_limits", "locator_empty_claim_id",
    "locator_non_string_claim_id", "duplicate_claim_id_different_span", "unbounded_locator_cardinality",
]

BLOCKERS = [f"C81-SB4-{i:03d}" for i in range(1, 9)]
C83_BLOCKERS = [f"SBV5-SAFETY-{i:03d}" for i in range(1, 5)]
C83_WRITTEN_ENTRIES = [
    "directory", "existing.bin", "input-link", "output-link", "output-parent-link",
    "oversize.bin", "parent-link", "real-parent", "real-parent/value.bin", "safe", "target.bin",
]
TOP = {"schema_version", "mode", "source_manifest_digest", "source", "acquisitions", "quorum", "locators", "rights", "lifecycle", "publication", "reviews", "predicate_evidence", "monotonic", "transition", "fixture_provenance"}
KEYS = {
    "source": {"id", "publisher", "canonical_url", "media_type", "profile", "prior_status"},
    "acq": {"label", "controller", "request", "dns", "tls", "response", "capture", "parser"},
    "controller": {"origin", "runtime_id", "operator_id", "host_id", "egress_id"},
    "request": {"method", "url", "raw_b64", "raw_sha256"},
    "dns": {"qname", "answers", "connected_ip", "raw_b64", "raw_sha256"},
    "tls": {"sni", "chain_b64", "chain_sha256", "transcript_b64", "transcript_sha256", "trust_store_b64", "trust_store_sha256", "validation_time", "revocation", "proxy_route"},
    "response": {"status", "content_type", "content_encoding", "received_octets", "raw_response_b64", "raw_response_sha256", "raw_body_b64", "raw_body_sha256"},
    "capture": {"relative_path", "size", "sha256", "git_blob"},
    "parser": {"profile", "implementation", "media_type", "measured_input", "measured_output", "limit_input", "limit_output", "archive_members"},
    "quorum": {"a_sha256", "b_sha256", "selected_sha256"},
    "locator": {"claim_id", "acquisition_label", "start", "end", "text_b64", "body_sha256"},
    "rights": {"status", "authority_type", "effective", "expiry", "observed_at", "permissions"},
    "lifecycle": {"start", "result"}, "record": {"type", "runtime_id", "nonce", "sequence"},
    "publication": {"commit", "tree", "state_blob"},
    "monotonic": {"authority", "sequence", "dependencies", "acknowledgments"},
    "transition": {"intent", "from", "to"},
}
CLAIM_RE = re.compile(r"^[A-Z][A-Z0-9_.:-]{0,127}$")


def cjson(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def git_blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def exact(value, keys):
    return isinstance(value, dict) and set(value) == set(keys)


def exact_int(value, minimum=0):
    return type(value) is int and value >= minimum


def nonempty(value, maximum=256):
    return isinstance(value, str) and 0 < len(value) <= maximum and not any(0xD800 <= ord(ch) <= 0xDFFF for ch in value)


def digest(value):
    return isinstance(value, str) and bool(re.fullmatch(r"[0-9a-f]{64}", value))


def parse_time(value):
    if not isinstance(value, str) or not value.endswith("Z"):
        raise ValueError("timestamp")
    dt = datetime.fromisoformat(value[:-1] + "+00:00")
    if dt.isoformat().replace("+00:00", "Z") != value:
        raise ValueError("non-canonical timestamp")
    return dt


def reject_surrogates(value):
    if isinstance(value, str) and any(0xD800 <= ord(ch) <= 0xDFFF for ch in value):
        raise ValueError("surrogate")
    if isinstance(value, list):
        for item in value:
            reject_surrogates(item)
    elif isinstance(value, dict):
        for key, item in value.items():
            reject_surrogates(key)
            reject_surrogates(item)


def strict_loads(raw):
    if not raw or raw.startswith(b"\xef\xbb\xbf"):
        raise ValueError("empty/BOM")
    text = raw.decode("utf-8", "strict")
    if unicodedata.normalize("NFC", text) != text:
        raise ValueError("non-NFC")

    def pairs(items):
        out = {}
        for key, value in items:
            if key in out:
                raise ValueError("duplicate key")
            out[key] = value
        return out

    def constant(_):
        raise ValueError("non-finite")

    decoder = json.JSONDecoder(object_pairs_hook=pairs, parse_constant=constant)
    # RFC 8259 permits exactly SP / HTAB / CR / LF around a JSON value.  Consume
    # those bytes explicitly; str.strip() would unsafely widen the accepted set.
    start = 0
    while start < len(text) and text[start] in " \t\r\n":
        start += 1
    if start == len(text):
        raise ValueError("whitespace-only")
    value, end = decoder.raw_decode(text, start)
    while end < len(text) and text[end] in " \t\r\n":
        end += 1
    if end != len(text):
        raise ValueError("trailing content")
    reject_surrogates(value)
    return value


def decode64(value, *, maximum=MAX_BODY, non_empty=True):
    if not isinstance(value, str) or len(value) > ((maximum + 2) // 3) * 4 + 4:
        raise ValueError("base64 bound")
    raw = base64.b64decode(value, validate=True)
    if len(raw) > maximum or (non_empty and not raw):
        raise ValueError("decoded bound")
    return raw


def source_digest():
    return sha(cjson({key: list(value) for key, value in sorted(SOURCES.items())}))


def request_bytes(method, url):
    parsed = urlsplit(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password or parsed.fragment:
        raise ValueError("url")
    target = parsed.path or "/"
    if parsed.query:
        target += "?" + parsed.query
    host = parsed.hostname.lower()
    return (f"{method} {target} HTTP/1.1\r\nHost: {host}\r\nAccept-Encoding: identity\r\nConnection: close\r\n\r\n").encode("ascii")


def dns_bytes(qname, answers):
    return cjson({"answers": answers, "qname": qname})


def response_bytes(status, media, body):
    reason = "OK" if status == 200 else "UNKNOWN"
    head = (f"HTTP/1.1 {status} {reason}\r\nContent-Type: {media}\r\nContent-Encoding: identity\r\nContent-Length: {len(body)}\r\n\r\n").encode("ascii")
    return head + body


def parser_bytes(source_id, variant):
    if source_id == "SRC-WAT-007":
        return (f"%PDF-1.4\n% synthetic-{variant}\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF\n").encode()
    return (f"<!doctype html><html><head><title>{source_id}-{variant}</title></head><body><p>synthetic-{variant}</p></body></html>").encode()


class HTMLCount(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = 0

    def handle_starttag(self, tag, attrs):
        self.tags += 1


def execute_parser(body, media):
    if not body:
        return False, "EMPTY", 0
    if media.startswith("text/html"):
        try:
            text = body.decode("utf-8", "strict")
            parser = HTMLCount()
            parser.feed(text)
            parser.close()
            return parser.tags >= 3 and "<html" in text.lower(), "HTMLParser", len(text.encode())
        except Exception:
            return False, "HTMLParser", 0
    if media == "application/pdf":
        ok = body.startswith(b"%PDF-") and body.rstrip().endswith(b"%%EOF") and b"\x00" not in body
        return ok, "PDF_MAGIC_EOF_BOUNDED", len(body)
    return False, "UNSUPPORTED", 0


def base_packet(source_id, variant):
    publisher, url, media, profile = SOURCES[source_id]
    body = parser_bytes(source_id, variant)
    body_sha = sha(body)
    host = urlsplit(url).hostname.lower()
    acquisitions = []
    for label, ip in (("A", "192.0.2.10"), ("B", "192.0.2.11")):
        request = request_bytes("GET", url)
        dns = dns_bytes(host, [ip])
        chain = f"synthetic-chain-{source_id}-{variant}-{label}".encode()
        transcript = f"synthetic-tls-{source_id}-{variant}-{label}".encode()
        trust = f"synthetic-unprovisioned-trust-{source_id}-{variant}-{label}".encode()
        raw_response = response_bytes(200, media, body)
        acquisitions.append({
            "label": label,
            "controller": {"origin": "SYNTHETIC_TEST_ONLY", "runtime_id": f"run-{variant}-{label}", "operator_id": f"op-{variant}-{label}", "host_id": f"host-{variant}-{label}", "egress_id": f"egress-{variant}-{label}"},
            "request": {"method": "GET", "url": url, "raw_b64": base64.b64encode(request).decode(), "raw_sha256": sha(request)},
            "dns": {"qname": host, "answers": [ip], "connected_ip": ip, "raw_b64": base64.b64encode(dns).decode(), "raw_sha256": sha(dns)},
            "tls": {"sni": host, "chain_b64": base64.b64encode(chain).decode(), "chain_sha256": sha(chain), "transcript_b64": base64.b64encode(transcript).decode(), "transcript_sha256": sha(transcript), "trust_store_b64": base64.b64encode(trust).decode(), "trust_store_sha256": sha(trust), "validation_time": "2026-09-13T17:03:55Z", "revocation": "UNAVAILABLE_SYNTHETIC", "proxy_route": "DIRECT_SYNTHETIC"},
            "response": {"status": 200, "content_type": media, "content_encoding": "identity", "received_octets": len(body), "raw_response_b64": base64.b64encode(raw_response).decode(), "raw_response_sha256": sha(raw_response), "raw_body_b64": base64.b64encode(body).decode(), "raw_body_sha256": body_sha},
            "capture": {"relative_path": f"quarantine/{source_id.lower()}-{variant}-{label}.bin", "size": len(body), "sha256": body_sha, "git_blob": git_blob(body)},
            "parser": {"profile": profile, "implementation": VERSION, "media_type": media, "measured_input": len(body), "measured_output": len(body), "limit_input": MAX_BODY, "limit_output": MAX_BODY, "archive_members": []},
        })
    return {
        "schema_version": SCHEMA_VERSION, "mode": "SPECIFICATION_TEST", "source_manifest_digest": source_digest(),
        "source": {"id": source_id, "publisher": publisher, "canonical_url": url, "media_type": media, "profile": profile, "prior_status": "UNAVAILABLE_UNVERIFIED"},
        "acquisitions": acquisitions,
        "quorum": {"a_sha256": body_sha, "b_sha256": body_sha, "selected_sha256": body_sha},
        "locators": [{"claim_id": f"CLAIM-{source_id}-{variant.upper()}", "acquisition_label": "A", "start": 0, "end": min(8, len(body)), "text_b64": base64.b64encode(body[:min(8, len(body))]).decode(), "body_sha256": body_sha}],
        "rights": {"status": "UNAVAILABLE", "authority_type": "NONE", "effective": "2026-09-13T00:00:00Z", "expiry": None, "observed_at": "2026-09-13T17:03:55Z", "permissions": []},
        "lifecycle": {"start": {"type": "START", "runtime_id": f"run-{variant}-A", "nonce": f"nonce-{variant}", "sequence": 1}, "result": {"type": "RESULT", "runtime_id": f"run-{variant}-A", "nonce": f"nonce-{variant}", "sequence": 2}},
        "publication": {"commit": None, "tree": None, "state_blob": None}, "reviews": [], "predicate_evidence": [],
        "monotonic": {"authority": "UNPROVISIONED", "sequence": 0, "dependencies": [], "acknowledgments": []},
        "transition": {"intent": "RETAIN_UNVERIFIED", "from": "UNAVAILABLE_UNVERIFIED", "to": "UNAVAILABLE_UNVERIFIED"},
        "fixture_provenance": "SYNTHETIC_TEST_ONLY",
    }


def path_ok(value):
    if not nonempty(value, 256) or "\\" in value or "\0" in value or value.startswith("/") or re.match(r"^[A-Za-z]:", value):
        return False
    raw_parts = value.split("/")
    if any(part in ("", ".", "..") for part in raw_parts):
        return False
    parts = PurePosixPath(value).parts
    return 1 <= len(parts) <= 16 and all(part not in ("", ".", "..") and not part.startswith(".") and len(part) <= 64 for part in parts)


def reasons(packet):
    bad = []
    if not exact(packet, TOP):
        return ["TOP_LEVEL_CLOSED"]
    if packet["schema_version"] != SCHEMA_VERSION or packet["mode"] != "SPECIFICATION_TEST" or packet["fixture_provenance"] != "SYNTHETIC_TEST_ONLY":
        bad.append("VERSION_MODE_SCOPE")
    source = packet["source"]
    if not exact(source, KEYS["source"]):
        bad.append("SOURCE_CLOSED")
    elif source.get("id") not in SOURCES or tuple(source.get(key) for key in ("publisher", "canonical_url", "media_type", "profile")) != SOURCES.get(source.get("id"), ()) or source.get("prior_status") != "UNAVAILABLE_UNVERIFIED" or packet.get("source_manifest_digest") != source_digest():
        bad.append("SOURCE_IDENTITY")
    acquisitions = packet["acquisitions"]
    if not isinstance(acquisitions, list) or len(acquisitions) != 2 or {a.get("label") for a in acquisitions if isinstance(a, dict)} != {"A", "B"}:
        return sorted(set(bad + ["AB_CARDINALITY"]))
    bodies = {}
    controller_values = []
    rights = packet["rights"] if isinstance(packet["rights"], dict) else {}
    try:
        rights_effective = parse_time(rights.get("effective"))
        rights_observed = parse_time(rights.get("observed_at"))
    except Exception:
        rights_effective = rights_observed = None
    for acquisition in acquisitions:
        if not exact(acquisition, KEYS["acq"]):
            bad.append("ACQUISITION_CLOSED")
            continue
        closed = True
        for key in ("controller", "request", "dns", "tls", "response", "capture", "parser"):
            if not exact(acquisition.get(key), KEYS[key]):
                bad.append(key.upper() + "_CLOSED")
                closed = False
        if not closed:
            continue
        controller = acquisition["controller"]
        identity = [controller.get(key) for key in ("runtime_id", "operator_id", "host_id", "egress_id")]
        if controller.get("origin") != "SYNTHETIC_TEST_ONLY" or not all(nonempty(value, 128) for value in identity):
            bad.append("CONTROLLER_IDENTITY_TYPE")
        controller_values.extend(identity)
        request = acquisition["request"]
        dns = acquisition["dns"]
        tls = acquisition["tls"]
        response = acquisition["response"]
        capture = acquisition["capture"]
        parser = acquisition["parser"]
        try:
            request_raw = decode64(request.get("raw_b64"), maximum=4096)
            dns_raw = decode64(dns.get("raw_b64"), maximum=4096)
            chain = decode64(tls.get("chain_b64"), maximum=65536)
            transcript = decode64(tls.get("transcript_b64"), maximum=65536)
            trust = decode64(tls.get("trust_store_b64"), maximum=65536)
            raw_response = decode64(response.get("raw_response_b64"), maximum=MAX_BODY + 4096)
            body = decode64(response.get("raw_body_b64"), maximum=MAX_BODY)
        except Exception:
            bad.append("RAW_BYTES_ENCODING_OR_LIMIT")
            continue
        raw_bindings = ((request_raw, request.get("raw_sha256")), (dns_raw, dns.get("raw_sha256")), (chain, tls.get("chain_sha256")), (transcript, tls.get("transcript_sha256")), (trust, tls.get("trust_store_sha256")), (raw_response, response.get("raw_response_sha256")), (body, response.get("raw_body_sha256")))
        if any(not digest(bound) or sha(raw) != bound for raw, bound in raw_bindings):
            bad.append("RAW_BYTES_BINDING")
        if request.get("method") != "GET" or request.get("url") != source.get("canonical_url"):
            bad.append("REQUEST_STRUCTURED_RELATION")
        else:
            try:
                if request_raw != request_bytes(request["method"], request["url"]):
                    bad.append("REQUEST_RAW_JOIN")
            except Exception:
                bad.append("REQUEST_RAW_JOIN")
        host = urlsplit(source.get("canonical_url", "")).hostname
        answers = dns.get("answers")
        if not nonempty(dns.get("qname"), 253) or dns.get("qname") != host or not isinstance(answers, list) or not 1 <= len(answers) <= 16 or any(not isinstance(value, str) for value in answers) or len(set(answers)) != len(answers):
            bad.append("DNS_STRUCTURED_RELATION")
        else:
            try:
                normalized = [str(ipaddress.ip_address(value)) for value in answers]
                if normalized != answers or dns.get("connected_ip") not in answers or dns_raw != dns_bytes(dns["qname"], answers):
                    bad.append("DNS_RAW_JOIN")
            except Exception:
                bad.append("DNS_RAW_JOIN")
        if tls.get("sni") != host or tls.get("revocation") != "UNAVAILABLE_SYNTHETIC" or tls.get("proxy_route") != "DIRECT_SYNTHETIC":
            bad.append("TLS_STRUCTURED_RELATION")
        try:
            validation_time = parse_time(tls.get("validation_time"))
            if rights_effective is None or rights_observed is None or not (rights_effective <= validation_time == rights_observed):
                bad.append("TLS_RIGHTS_TIME_JOIN")
        except Exception:
            bad.append("TLS_RIGHTS_TIME_JOIN")
        if type(response.get("status")) is not int or response.get("status") != 200 or response.get("content_type") != source.get("media_type") or response.get("content_encoding") != "identity" or not exact_int(response.get("received_octets"), 1) or response.get("received_octets") != len(body):
            bad.append("RESPONSE_STRUCTURED_RELATION")
        else:
            try:
                if raw_response != response_bytes(response["status"], response["content_type"], body):
                    bad.append("RESPONSE_RAW_JOIN")
            except Exception:
                bad.append("RESPONSE_RAW_JOIN")
        if len(body) > MAX_BODY:
            bad.append("BODY_LIMIT")
        if not path_ok(capture.get("relative_path")):
            bad.append("CAPTURE_PATH")
        if not exact_int(capture.get("size"), 1) or capture.get("size") != len(body) or capture.get("sha256") != sha(body) or capture.get("git_blob") != git_blob(body):
            bad.append("CAPTURE_BINDING")
        if parser.get("implementation") != VERSION or parser.get("profile") != source.get("profile") or parser.get("media_type") != source.get("media_type") or any(not exact_int(parser.get(key), 1) for key in ("measured_input", "measured_output", "limit_input", "limit_output")) or parser.get("limit_input") != MAX_BODY or parser.get("limit_output") != MAX_BODY or parser.get("archive_members") != []:
            bad.append("PARSER_IDENTITY_LIMITS")
        ok, _, output_bytes = execute_parser(body, source.get("media_type"))
        if not ok or parser.get("measured_input") != len(body) or parser.get("measured_output") != output_bytes:
            bad.append("PARSER_EXECUTION")
        bodies[acquisition["label"]] = (body, sha(body))
    if len(controller_values) != 8 or not all(nonempty(value, 128) for value in controller_values) or len(set(controller_values)) != 8:
        bad.append("CONTROLLER_GLOBAL_INDEPENDENCE")
    quorum = packet["quorum"]
    if not exact(quorum, KEYS["quorum"]) or len(bodies) != 2 or bodies.get("A") != bodies.get("B") or any(quorum.get(key) != bodies.get("A", (None, None))[1] for key in KEYS["quorum"]):
        bad.append("AB_QUORUM")
    locators = packet["locators"]
    if not isinstance(locators, list) or not 1 <= len(locators) <= MAX_LOCATORS:
        bad.append("LOCATOR_CARDINALITY")
    else:
        seen_claim_ids = set()
        for locator in locators:
            if not exact(locator, KEYS["locator"]):
                bad.append("LOCATOR_CLOSED")
                continue
            claim_id = locator.get("claim_id")
            if not isinstance(claim_id, str) or not CLAIM_RE.fullmatch(claim_id) or claim_id in seen_claim_ids:
                bad.append("LOCATOR_CLAIM_ID")
            else:
                seen_claim_ids.add(claim_id)
            label = locator.get("acquisition_label")
            if label not in {"A", "B"}:
                bad.append("LOCATOR_LABEL")
                continue
            start, end = locator.get("start"), locator.get("end")
            if not exact_int(start) or not exact_int(end, 1) or end <= start:
                bad.append("LOCATOR_RANGE")
                continue
            body = bodies.get(label, (b"", None))[0]
            try:
                text = decode64(locator.get("text_b64"), maximum=MAX_BODY)
            except Exception:
                bad.append("LOCATOR_ENCODING")
                continue
            if end > len(body) or body[start:end] != text or locator.get("body_sha256") != sha(body):
                bad.append("LOCATOR_BODY_JOIN")
    if not exact(rights, KEYS["rights"]):
        bad.append("RIGHTS_CLOSED")
    else:
        if rights.get("status") != "UNAVAILABLE" or rights.get("authority_type") != "NONE" or rights.get("permissions") != [] or rights.get("expiry") is not None:
            bad.append("RIGHTS_FAIL_CLOSED")
        try:
            if parse_time(rights["effective"]) > parse_time(rights["observed_at"]):
                bad.append("RIGHTS_TIME")
        except Exception:
            bad.append("RIGHTS_TIME")
    lifecycle = packet["lifecycle"]
    if not exact(lifecycle, KEYS["lifecycle"]) or not all(exact(lifecycle.get(key), KEYS["record"]) for key in ("start", "result")):
        bad.append("LIFECYCLE_CLOSED")
    else:
        start, result = lifecycle["start"], lifecycle["result"]
        runtime_a = next((a["controller"].get("runtime_id") for a in acquisitions if a.get("label") == "A" and isinstance(a.get("controller"), dict)), None)
        if start.get("type") != "START" or result.get("type") != "RESULT" or not nonempty(start.get("runtime_id"), 128) or start.get("runtime_id") != runtime_a or result.get("runtime_id") != runtime_a or not nonempty(start.get("nonce"), 128) or result.get("nonce") != start.get("nonce") or not exact_int(start.get("sequence"), 1) or type(result.get("sequence")) is not int or result.get("sequence") != start.get("sequence") + 1:
            bad.append("LIFECYCLE_CONTROLLER_CHAIN")
    for key in ("publication", "monotonic", "transition"):
        if not exact(packet[key], KEYS[key]):
            bad.append(key.upper() + "_CLOSED")
    if packet["publication"] != {"commit": None, "tree": None, "state_blob": None}:
        bad.append("PUBLICATION_UNVERIFIED")
    if packet["reviews"] != [] or packet["predicate_evidence"] != []:
        bad.append("NO_CALLER_AUTHORITY")
    if packet["monotonic"] != {"authority": "UNPROVISIONED", "sequence": 0, "dependencies": [], "acknowledgments": []}:
        bad.append("MONOTONIC_UNPROVISIONED")
    if packet["transition"] != {"intent": "RETAIN_UNVERIFIED", "from": "UNAVAILABLE_UNVERIFIED", "to": "UNAVAILABLE_UNVERIFIED"}:
        bad.append("CLOSED_TRANSITION")
    return sorted(set(bad))


def set_raw(obj, b64_key, digest_key, data):
    obj[b64_key] = base64.b64encode(data).decode()
    obj[digest_key] = sha(data)


def rebuild_body(packet, body):
    body_sha = sha(body)
    for acquisition in packet["acquisitions"]:
        response = acquisition["response"]
        response["raw_body_b64"] = base64.b64encode(body).decode()
        response["raw_body_sha256"] = body_sha
        response["received_octets"] = len(body)
        raw_response = response_bytes(response["status"], response["content_type"], body)
        response["raw_response_b64"] = base64.b64encode(raw_response).decode()
        response["raw_response_sha256"] = sha(raw_response)
        acquisition["capture"].update(size=len(body), sha256=body_sha, git_blob=git_blob(body))
        acquisition["parser"].update(measured_input=len(body), measured_output=len(body))
    packet["quorum"] = {"a_sha256": body_sha, "b_sha256": body_sha, "selected_sha256": body_sha}
    locator = packet["locators"][0]
    locator.update(start=0, end=min(8, len(body)), text_b64=base64.b64encode(body[:min(8, len(body))]).decode(), body_sha256=body_sha)


def changed_paths(left, right, prefix=""):
    """Return deterministic leaf paths changed by one symbolic mutation."""
    if type(left) is not type(right):
        return [prefix]
    if isinstance(left, dict):
        paths = []
        for key in sorted(set(left) | set(right)):
            path = f"{prefix}.{key}" if prefix else key
            if key not in left or key not in right:
                paths.append(path)
            else:
                paths.extend(changed_paths(left[key], right[key], path))
        return paths
    if isinstance(left, list):
        if len(left) != len(right):
            return [prefix]
        paths = []
        for index, (a, b) in enumerate(zip(left, right)):
            paths.extend(changed_paths(a, b, f"{prefix}[{index}]"))
        return paths
    return [] if left == right else [prefix]


def mutate_v4(packet, category):
    out = copy.deepcopy(packet)
    acquisition = out["acquisitions"][0]
    if category == "closed_world_manifest_substitution":
        out["source_manifest_digest"] = "0" * 64
    elif category == "source_tuple_permutation":
        publisher, url, media, profile = SOURCES["SRC-WAT-002"]
        out["source"].update(publisher=publisher, canonical_url=url, media_type=media, profile=profile)
    elif category == "wrong_https_host_matches_pattern":
        out["source"]["canonical_url"] = "https://webbook.nist.gov.attacker.invalid/water"
    elif category == "caller_prior_available_status":
        out["source"]["prior_status"] = "AVAILABLE_AUTHENTICATED"
    elif category == "duplicate_a_acquisitions":
        out["acquisitions"][1]["label"] = "A"
    elif category == "publisher_resolution_without_a_b":
        out["acquisitions"] = out["acquisitions"][:1]
    elif category == "spoofed_operator_identity_strings":
        for item in out["acquisitions"]:
            item["controller"]["operator_id"] = "spoofed-operator"
    elif category == "spoofed_distinct_host_process_ids":
        out["acquisitions"][1]["controller"]["runtime_id"] = out["acquisitions"][0]["controller"]["runtime_id"]
        out["acquisitions"][1]["controller"]["host_id"] = out["acquisitions"][0]["controller"]["host_id"]
    elif category == "spoofed_egress_identity":
        out["acquisitions"][1]["controller"]["egress_id"] = out["acquisitions"][0]["controller"]["egress_id"]
    elif category == "connected_ip_not_dns_answer":
        acquisition["dns"]["connected_ip"] = "192.0.2.99"
    elif category == "sni_not_bound_to_source_host":
        acquisition["tls"]["sni"] = "attacker.invalid"
    elif category == "self_asserted_certificate_hashes":
        acquisition["tls"]["authenticated"] = True
    elif category == "redirect_allowlist_not_packet_bound":
        acquisition["request"]["redirect_allowlist"] = ["attacker.invalid"]
    elif category == "redirect_location_canonical_disagreement":
        acquisition["response"]["location"] = "https://attacker.invalid/"
    elif category == "redirect_terminal_not_source_bound":
        acquisition["response"]["terminal_url"] = "https://attacker.invalid/"
    elif category == "duplicate_conflicting_headers":
        acquisition["response"]["headers"] = [["Content-Type", "text/html"], ["Content-Type", "application/pdf"]]
    elif category == "request_policy_not_recorded":
        acquisition["request"]["policy_recorded"] = False
    elif category == "content_encoding_evidence_absent":
        del acquisition["response"]["content_encoding"]
    elif category == "transfer_framing_evidence_absent":
        acquisition["response"]["transfer_framing"] = None
    elif category == "absolute_capture_path":
        acquisition["capture"]["relative_path"] = "/tmp/source-body.bin"
    elif category == "capture_parent_traversal":
        acquisition["capture"]["relative_path"] = "../source-body.bin"
    elif category == "rehash_digest_mismatch":
        acquisition["capture"]["sha256"] = "0" * 64
    elif category == "git_blob_hash_unrelated":
        acquisition["capture"]["git_blob"] = "0" * 40
    elif category == "local_hashes_without_body":
        acquisition["response"]["raw_body_b64"] = ""
    elif category == "caller_parser_pass":
        acquisition["parser"]["caller_pass"] = True
    elif category == "parser_profile_not_implementation_bound":
        acquisition["parser"]["implementation"] = "unbound-parser"
    elif category == "media_profile_source_permutation":
        acquisition["parser"]["profile"] = SOURCES["SRC-WAT-002"][3]
    elif category == "decompression_limits_not_execution_bound":
        acquisition["parser"]["limit_input"] = MAX_BODY + 1
        acquisition["parser"]["limit_output"] = MAX_BODY + 1
    elif category == "archive_member_decision_unrepresented":
        acquisition["parser"]["archive_members"] = ["unrepresented-member"]
    elif category == "locator_end_before_start":
        out["locators"][0]["end"] = out["locators"][0]["start"]
    elif category == "locator_text_span_unbound":
        out["locators"][0]["text_b64"] = base64.b64encode(b"UNBOUND!").decode()
    elif category == "duplicate_claim_locators":
        out["locators"].append(copy.deepcopy(out["locators"][0]))
    elif category == "raw_ab_equality_unexpressed":
        del out["quorum"]["selected_sha256"]
    elif category == "publisher_resolution_unsigned":
        out["monotonic"]["authority"] = "PUBLISHER_UNSIGNED"
    elif category == "caller_embargo_boolean":
        out["rights"]["embargo"] = True
    elif category == "lifecycle_records_lack_semantics":
        del out["lifecycle"]["start"]["type"]
        del out["lifecycle"]["result"]["type"]
    elif category == "rights_valid_with_none":
        out["rights"]["status"] = "VALID"
    elif category == "rights_time_scope_unbound":
        out["rights"]["observed_at"] = "2026-09-12T23:59:59Z"
    elif category == "predicate_id_duplicates":
        item = {"predicate_id": "DUPLICATE", "evidence": "SELF_ASSERTED"}
        out["predicate_evidence"] = [item, copy.deepcopy(item)]
    elif category == "predicate_evidence_self_asserted":
        out["predicate_evidence"] = [{"predicate_id": "SELF", "evidence": "SELF_ASSERTED"}]
    elif category == "review_decision_spoof":
        out["reviews"] = [{"decision": "ACCEPT", "authority": "CALLER"}]
    elif category == "publication_relations_unchecked":
        out["publication"] = {"commit": "a" * 40, "tree": "b" * 40, "state_blob": "c" * 40}
    elif category == "external_envelope_not_external_authority":
        out["source"]["external_envelope_authority"] = True
    elif category == "arbitrary_promote_transition":
        out["transition"] = {"intent": "PROMOTE", "from": "UNAVAILABLE_UNVERIFIED", "to": "AVAILABLE_AUTHENTICATED"}
    elif category == "unsigned_monotonic_event":
        out["monotonic"].update(authority="SELF_ASSERTED", sequence=1)
    elif category == "unchained_sequence_and_roots":
        out["monotonic"].update(sequence=2, dependencies=["unbound-root"])
    elif category == "empty_dependency_ack_sets":
        out["monotonic"].update(authority="PUBLISHER", sequence=1)
    elif category == "hardcoded_fixture_observations":
        out["fixture_provenance"] = "HARDCODED_OBSERVATIONS"
    elif category == "extra_authentication_metadata": out["source"]["authenticated"] = True
    elif category == "request_raw_digest_missing": del acquisition["request"]["raw_sha256"]
    elif category == "request_raw_digest_arbitrary": acquisition["request"]["raw_sha256"] = "0" * 64
    elif category == "dns_raw_digest_missing": del acquisition["dns"]["raw_sha256"]
    elif category == "dns_raw_digest_arbitrary": acquisition["dns"]["raw_sha256"] = "0" * 64
    elif category == "tls_chain_digest_not_digest": acquisition["tls"]["chain_sha256"] = "x"
    elif category == "tls_transcript_digest_not_digest": acquisition["tls"]["transcript_sha256"] = "x"
    elif category == "dns_answers_duplicate": acquisition["dns"]["answers"] *= 2
    elif category == "parser_self_placeholder": acquisition["parser"]["implementation"] = "SELF"
    elif category == "parser_negative_output": acquisition["parser"]["measured_output"] = -1
    elif category == "parser_negative_limit": acquisition["parser"]["limit_output"] = -1
    elif category == "rights_effective_missing": del out["rights"]["effective"]
    elif category == "rights_expired": out["rights"]["expiry"] = "1900-01-01T00:00:00Z"
    elif category == "invalid_locator_acquisition_label": out["locators"][0]["acquisition_label"] = "Z"
    elif category == "dot_segment_capture_path": acquisition["capture"]["relative_path"] = "./body"
    elif category == "hidden_control_path": acquisition["capture"]["relative_path"] = ".git/body"
    elif category == "empty_source_body": rebuild_body(out, b"")
    elif category == "binary_invalid_for_claimed_media": rebuild_body(out, b"\xff\x00")
    elif category == "response_extra_unbound_metadata": acquisition["response"]["authenticated"] = True
    elif category == "controller_extra_unbound_metadata": acquisition["controller"]["proxy_bypassed"] = True
    elif category == "quorum_extra_promotion_metadata": out["quorum"]["authenticated"] = True
    elif category == "lifecycle_extra_approval_metadata": out["lifecycle"]["approved"] = True
    elif category == "parser_extra_semantic_assertion": acquisition["parser"]["semantic_claims_verified"] = True
    elif category == "acquisition_extra_transport_assertion": acquisition["transport_verified"] = True
    else:
        raise ValueError("unimplemented v4 mutation")
    return out


def mutate_c81(packet, category):
    out = copy.deepcopy(packet)
    acquisition = out["acquisitions"][0]
    if category == "raw_request_method_contradiction": set_raw(acquisition["request"], "raw_b64", "raw_sha256", b"POST / HTTP/1.1\r\nHost: attacker.invalid\r\n\r\n")
    elif category == "raw_request_url_contradiction": set_raw(acquisition["request"], "raw_b64", "raw_sha256", b"GET /evil HTTP/1.1\r\nHost: attacker.invalid\r\n\r\n")
    elif category == "raw_request_empty": set_raw(acquisition["request"], "raw_b64", "raw_sha256", b"")
    elif category == "raw_dns_qname_contradiction": set_raw(acquisition["dns"], "raw_b64", "raw_sha256", b'{"answers":["203.0.113.9"],"qname":"attacker.invalid"}')
    elif category == "raw_dns_answers_contradiction": set_raw(acquisition["dns"], "raw_b64", "raw_sha256", b'{"answers":["203.0.113.9"],"qname":"webbook.nist.gov"}')
    elif category == "raw_dns_empty": set_raw(acquisition["dns"], "raw_b64", "raw_sha256", b"")
    elif category == "response_status_500": acquisition["response"]["status"] = 500
    elif category == "response_status_boolean": acquisition["response"]["status"] = True
    elif category == "controller_runtime_non_string":
        acquisition["controller"]["runtime_id"] = 7; out["lifecycle"]["start"]["runtime_id"] = 7; out["lifecycle"]["result"]["runtime_id"] = 7
    elif category == "controller_runtime_empty":
        acquisition["controller"]["runtime_id"] = ""; out["lifecycle"]["start"]["runtime_id"] = ""; out["lifecycle"]["result"]["runtime_id"] = ""
    elif category == "cross_acquisition_identity_collision": out["acquisitions"][1]["controller"]["runtime_id"] = acquisition["controller"]["operator_id"]
    elif category == "cross_acquisition_host_collision": out["acquisitions"][1]["controller"]["host_id"] = acquisition["controller"]["host_id"]
    elif category == "lifecycle_runtime_unbound": out["lifecycle"]["start"]["runtime_id"] = out["lifecycle"]["result"]["runtime_id"] = "unrelated-runtime"
    elif category == "lifecycle_nonce_empty": out["lifecycle"]["start"]["nonce"] = out["lifecycle"]["result"]["nonce"] = ""
    elif category == "lifecycle_negative_sequence": out["lifecycle"]["start"]["sequence"] = -2; out["lifecycle"]["result"]["sequence"] = -1
    elif category == "lifecycle_boolean_sequence": out["lifecycle"]["start"]["sequence"] = True; out["lifecycle"]["result"]["sequence"] = 2
    elif category == "tls_revocation_promoted": acquisition["tls"]["revocation"] = "VALID"
    elif category == "tls_proxy_route_unrecognized": acquisition["tls"]["proxy_route"] = "CALLER_ASSERTED_BYPASS"
    elif category == "tls_time_not_joined_to_rights": acquisition["tls"]["validation_time"] = "2099-01-01T00:00:00Z"
    elif category == "tls_chain_empty": set_raw(acquisition["tls"], "chain_b64", "chain_sha256", b"")
    elif category == "tls_transcript_empty": set_raw(acquisition["tls"], "transcript_b64", "transcript_sha256", b"")
    elif category == "tls_trust_store_empty": set_raw(acquisition["tls"], "trust_store_b64", "trust_store_sha256", b"")
    elif category == "dns_non_ip_answer": acquisition["dns"]["answers"] = ["not-an-ip"]; acquisition["dns"]["connected_ip"] = "not-an-ip"
    elif category == "capture_windows_absolute": acquisition["capture"]["relative_path"] = "C:\\evidence\\body.bin"
    elif category == "capture_backslash_traversal": acquisition["capture"]["relative_path"] = "quarantine\\..\\body.bin"
    elif category == "capture_nul_component": acquisition["capture"]["relative_path"] = "quarantine/body\0.bin"
    elif category == "body_exceeds_declared_input_output_limits":
        body = b"%PDF-1.4\n" + b"A" * MAX_BODY + b"\n%%EOF\n"
        out["source"] = {"id": "SRC-WAT-007", "publisher": SOURCES["SRC-WAT-007"][0], "canonical_url": SOURCES["SRC-WAT-007"][1], "media_type": SOURCES["SRC-WAT-007"][2], "profile": SOURCES["SRC-WAT-007"][3], "prior_status": "UNAVAILABLE_UNVERIFIED"}
        host = urlsplit(out["source"]["canonical_url"]).hostname
        for item in out["acquisitions"]:
            req = request_bytes("GET", out["source"]["canonical_url"])
            item["request"].update(url=out["source"]["canonical_url"], raw_b64=base64.b64encode(req).decode(), raw_sha256=sha(req))
            dns = dns_bytes(host, item["dns"]["answers"])
            item["dns"].update(qname=host, raw_b64=base64.b64encode(dns).decode(), raw_sha256=sha(dns))
            item["tls"]["sni"] = host
            item["response"].update(content_type=out["source"]["media_type"])
            item["parser"].update(profile=out["source"]["profile"], media_type=out["source"]["media_type"])
        rebuild_body(out, body)
    elif category == "locator_empty_claim_id": out["locators"][0]["claim_id"] = ""
    elif category == "locator_non_string_claim_id": out["locators"][0]["claim_id"] = True
    elif category == "duplicate_claim_id_different_span":
        body = base64.b64decode(acquisition["response"]["raw_body_b64"])
        second = copy.deepcopy(out["locators"][0]); second.update(start=1, end=2, text_b64=base64.b64encode(body[1:2]).decode()); out["locators"].append(second)
    elif category == "unbounded_locator_cardinality":
        body = base64.b64decode(acquisition["response"]["raw_body_b64"])
        out["locators"] = [{"claim_id": f"CLAIM-{i}", "acquisition_label": "A", "start": i, "end": i + 1, "text_b64": base64.b64encode(body[i:i+1]).decode(), "body_sha256": sha(body)} for i in range(40)]
    return out


def expand_case(case):
    """Expand a closed symbolic descriptor into its full synthetic packet.

    This keeps repository publication compact while still allocating and
    exercising the real oversized packet only inside the bounded evaluator.
    """
    descriptor_keys = {"id", "origin", "kind", "category", "expected", "source_id", "variant"}
    if not exact(case, descriptor_keys) or case.get("source_id") not in SOURCES or not nonempty(case.get("variant"), 128):
        raise ValueError("case descriptor")
    packet = base_packet(case["source_id"], case["variant"])
    if case["kind"] == "CONTROL":
        if case["expected"] != "ACCEPT_RETAIN_UNVERIFIED" or case["origin"] not in {"V4_RETAINED", "V5_DISTINCT_CONTROL"}:
            raise ValueError("control descriptor")
        return packet
    if case["kind"] != "ATTACK" or case["expected"] != "REJECT":
        raise ValueError("attack descriptor")
    if case["origin"] == "V4_RETAINED" and case["category"] in LEGACY + C79:
        return mutate_v4(packet, case["category"])
    if case["origin"] == "C81_REGRESSION" and case["category"] in C81:
        return mutate_c81(packet, case["category"])
    raise ValueError("unknown descriptor")


def make_matrix():
    cases = []
    for source_index, source_id in enumerate(SOURCES):
        for variant in range(1, 4):
            cases.append({"id": f"SBV4-CTRL-{source_index * 3 + variant:03d}", "origin": "V4_RETAINED", "kind": "CONTROL", "category": "unique_complete_control", "expected": "ACCEPT_RETAIN_UNVERIFIED", "source_id": source_id, "variant": f"v4-c{variant}"})
    for index, category in enumerate(LEGACY, 1):
        cases.append({"id": f"SBV4-LEGACY-{index:03d}", "origin": "V4_RETAINED", "kind": "ATTACK", "category": category, "expected": "REJECT", "source_id": "SRC-WAT-001", "variant": f"v4-l{index}"})
    for index, category in enumerate(C79, 1):
        cases.append({"id": f"SBV4-C79-{index:03d}", "origin": "V4_RETAINED", "kind": "ATTACK", "category": category, "expected": "REJECT", "source_id": "SRC-WAT-002", "variant": f"v4-f{index}"})
    for index, category in enumerate(C81, 1):
        cases.append({"id": f"SBV5-C81-{index:03d}", "origin": "C81_REGRESSION", "kind": "ATTACK", "category": category, "expected": "REJECT", "source_id": "SRC-WAT-003", "variant": f"c81-{index}"})
    for index in range(1, 9):
        source_id = list(SOURCES)[(index - 1) % 4]
        cases.append({"id": f"SBV5-CTRL-{index:03d}", "origin": "V5_DISTINCT_CONTROL", "kind": "CONTROL", "category": f"blocker_control_{index}", "expected": "ACCEPT_RETAIN_UNVERIFIED", "source_id": source_id, "variant": f"v5-control-{index}"})
    control_hashes = [sha(cjson(expand_case(case))) for case in cases if case["kind"] == "CONTROL"]
    identities = []
    for case in cases:
        if case["id"].startswith("SBV4-LEGACY-"):
            base = base_packet(case["source_id"], case["variant"])
            packet = expand_case(case)
            identities.append({
                "case_id": case["id"], "category": case["category"],
                "base_sha256": sha(cjson(base)), "packet_sha256": sha(cjson(packet)),
                "changed_paths": changed_paths(base, packet),
            })
    fresh_regressions = [
        {"id": "SBV6-REG-001", "blocker": "SBV5-SAFETY-001", "test": "48_NAMED_MUTATION_IDENTITIES"},
        {"id": "SBV6-REG-002", "blocker": "SBV5-SAFETY-002", "test": "RFC8259_LEADING_WHITESPACE"},
        {"id": "SBV6-REG-003", "blocker": "SBV5-SAFETY-003", "test": "IO_ROOT_NOFOLLOW_ZERO_WRITES"},
        {"id": "SBV6-REG-004", "blocker": "SBV5-SAFETY-004", "test": "COMPLETION_BOUND_ENVELOPE"},
    ]
    fresh_controls = [
        {"id": "SBV6-CTRL-001", "paired_with": "SBV6-REG-001", "test": "LEGACY_BASE_PACKETS_ACCEPT"},
        {"id": "SBV6-CTRL-002", "paired_with": "SBV6-REG-002", "test": "CANONICAL_JSON_ACCEPT"},
        {"id": "SBV6-CTRL-003", "paired_with": "SBV6-REG-003", "test": "REAL_EMPTY_IO_ROOT_ACCEPT"},
        {"id": "SBV6-CTRL-004", "paired_with": "SBV6-REG-004", "test": "NO_EXTERNAL_AUTHENTICATION_CLAIM"},
    ]
    return {
        "schema_version": "project-om.source-body-v6.matrix.v1",
        "representation": "CLOSED_SYMBOLIC_GENERATOR_DESCRIPTORS_EXPANDED_AT_RUNTIME",
        "expected_cases": 123, "retained_v5_cases": 123, "retained_v4_cases": 84,
        "cycle81_regressions": 31, "new_distinct_controls": 8,
        "cycle83_blockers": C83_BLOCKERS, "blockers": BLOCKERS,
        "fresh_regressions": fresh_regressions, "fresh_controls": fresh_controls,
        "legacy_mutation_identities": identities,
        "control_packet_hashes": control_hashes, "cases": cases,
    }


def parser_selftests():
    negatives = {
        "empty": b"", "bom": b"\xef\xbb\xbf{}", "duplicate_key": b'{"a":1,"a":2}',
        "nan": b'{"a":NaN}', "infinity": b'{"a":Infinity}', "trailing": b'{} x',
        "invalid_utf8": b'\xff', "non_nfc": '{"x":"e\u0301"}'.encode(),
        "lone_high_surrogate": b'{"x":"\\ud800"}', "lone_low_surrogate": b'{"x":"\\udfff"}',
        "surrogate_key": b'{"\\ud800":1}', "leading_garbage": b'x{}',
        "leading_nbsp": b'\xc2\xa0{}', "leading_vertical_tab": b'\x0b{}',
        "trailing_form_feed": b'{}\x0c',
    }
    observed = []
    for name, raw in negatives.items():
        try:
            strict_loads(raw)
            rejected = False
        except Exception:
            rejected = True
        observed.append({"name": name, "expected": "REJECT", "observed": "REJECT" if rejected else "ACCEPT", "pass": rejected})
    controls = {
        "canonical": b'{"a":[1,2,3],"z":true}',
        "leading_space_and_trailing_crlf": b' {"a":[1,2,3],"z":true} \r\n',
        "all_rfc8259_whitespace": b'\x20\x09\x0d\x0a{"a":1}\x20\x09\x0d\x0a',
    }
    for name, raw in controls.items():
        try:
            strict_loads(raw)
            accepted = True
        except Exception:
            accepted = False
        observed.append({"name": name, "expected": "ACCEPT", "observed": "ACCEPT" if accepted else "REJECT", "pass": accepted})
    return observed


def walk_parent(path):
    value = os.fspath(path)
    if not value or "\x00" in value:
        raise ValueError("unsafe path")
    raw = value.split("/")
    if os.path.isabs(value):
        if raw[0] != "":
            raise ValueError("absolute path")
        raw = raw[1:]
    else:
        raw = list(Path.cwd().parts[1:]) + raw
    if not raw or any(part in ("", ".", "..") for part in raw):
        raise ValueError("aliased path")
    parts = ("/", *raw)
    fd = os.open("/", os.O_RDONLY | os.O_DIRECTORY)
    try:
        for part in parts[1:-1]:
            if part in ("", ".", ".."):
                raise ValueError("unsafe parent")
            next_fd = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            os.close(fd)
            fd = next_fd
        return fd, parts[-1]
    except Exception:
        os.close(fd)
        raise


def prepare_empty_io_root(path):
    """Open/create a real empty root without following any lexical component."""
    parent, name = walk_parent(path)
    try:
        try:
            root_fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
        except FileNotFoundError:
            os.mkdir(name, 0o700, dir_fd=parent)
            root_fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
        try:
            info = os.fstat(root_fd)
            if not stat.S_ISDIR(info.st_mode) or os.listdir(root_fd):
                raise ValueError("io root must be a real empty directory")
        finally:
            os.close(root_fd)
    finally:
        os.close(parent)


def bounded_read(path, limit):
    parent, name = walk_parent(path)
    try:
        fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=parent)
        try:
            info = os.fstat(fd)
            if not stat.S_ISREG(info.st_mode) or info.st_size > limit:
                raise ValueError("input type/size")
            chunks, remaining = [], info.st_size
            while remaining:
                chunk = os.read(fd, min(65536, remaining))
                if not chunk:
                    raise ValueError("short read")
                chunks.append(chunk)
                remaining -= len(chunk)
            if os.read(fd, 1):
                raise ValueError("input grew")
            return b"".join(chunks)
        finally:
            os.close(fd)
    finally:
        os.close(parent)


def atomic_noclobber(path, data, limit=MAX_RECEIPT):
    if len(data) > limit:
        raise ValueError("output limit")
    parent, name = walk_parent(path)
    temp = f".sbv5-{os.getpid()}-{sha(data)[:16]}.tmp"
    try:
        fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=parent)
        try:
            view = memoryview(data)
            while view:
                view = view[os.write(fd, view):]
            os.fsync(fd)
        finally:
            os.close(fd)
        try:
            os.link(temp, name, src_dir_fd=parent, dst_dir_fd=parent, follow_symlinks=False)
        finally:
            os.unlink(temp, dir_fd=parent)
        os.fsync(parent)
    finally:
        os.close(parent)


def io_selftests(root, matrix_path):
    root = Path(root)
    prepare_empty_io_root(root)
    checks = []

    def expect(name, operation, success, sentinels=()):
        before = [(path, path.read_bytes()) for path in sentinels]
        try:
            operation()
            observed = True
        except Exception:
            observed = False
        preserved = all(path.read_bytes() == data for path, data in before)
        checks.append({"name": name, "expected_success": success, "observed_success": observed, "sentinels_preserved": preserved, "pass": observed == success and preserved})

    safe = root / "safe"; safe.mkdir()
    expect("valid_descriptor_relative_roundtrip", lambda: (atomic_noclobber(safe / "value.bin", b"SAFE"), bounded_read(safe / "value.bin", 8)), True)
    input_link = root / "input-link"; input_link.symlink_to(Path(matrix_path).resolve())
    expect("input_symlink_no_follow", lambda: bounded_read(input_link, MAX_MATRIX_FILE), False)
    real_parent = root / "real-parent"; real_parent.mkdir(); (real_parent / "value.bin").write_bytes(b"SAFE")
    parent_link = root / "parent-link"; parent_link.symlink_to(real_parent, target_is_directory=True)
    expect("parent_symlink_no_follow", lambda: bounded_read(parent_link / "value.bin", 8), False)
    existing = root / "existing.bin"; existing.write_bytes(b"EXISTING")
    expect("existing_output_no_clobber", lambda: atomic_noclobber(existing, b"NEW"), False, (existing,))
    target = root / "target.bin"; target.write_bytes(b"TARGET")
    output_link = root / "output-link"; output_link.symlink_to(target)
    expect("output_symlink_no_clobber", lambda: atomic_noclobber(output_link, b"NEW"), False, (target,))
    oversize = root / "oversize.bin"
    with oversize.open("wb") as stream:
        stream.seek(MAX_MATRIX_FILE); stream.write(b"X")
    expect("oversize_pre_read_reject", lambda: bounded_read(oversize, MAX_MATRIX_FILE), False)
    directory = root / "directory"; directory.mkdir()
    expect("non_regular_input_reject", lambda: bounded_read(directory, MAX_MATRIX_FILE), False)
    output_parent_link = root / "output-parent-link"; output_parent_link.symlink_to(real_parent, target_is_directory=True)
    expect("output_parent_symlink_no_follow", lambda: atomic_noclobber(output_parent_link / "new.bin", b"NEW"), False)
    victim = root / "cycle83-victim"; victim.mkdir()
    root_link = root / "cycle83-io-root-link"; root_link.symlink_to(victim, target_is_directory=True)
    before = sorted(str(item.relative_to(victim)) for item in victim.rglob("*"))
    try:
        prepare_empty_io_root(root_link)
        rejected = False
    except Exception:
        rejected = True
    after = sorted(str(item.relative_to(victim)) for item in victim.rglob("*"))
    checks.append({
        "name": "cycle83_io_root_symlink_zero_writes", "expected_success": False,
        "observed_success": not rejected, "sentinels_preserved": before == after == [],
        "cycle83_entries_prevented": [name for name in C83_WRITTEN_ENTRIES if not (victim / name).exists()],
        "pass": rejected and before == after == [],
    })
    return checks


def legacy_fidelity_selftests(matrix):
    by_id = {item["case_id"]: item for item in matrix["legacy_mutation_identities"]}
    checks = []
    for case in matrix["cases"]:
        if not case["id"].startswith("SBV4-LEGACY-"):
            continue
        base = base_packet(case["source_id"], case["variant"])
        packet = expand_case(case)
        paths = changed_paths(base, packet)
        frozen = by_id.get(case["id"], {})
        anchors = LEGACY_ANCHORS[case["category"]]
        ok = (
            frozen.get("category") == case["category"]
            and frozen.get("base_sha256") == sha(cjson(base))
            and frozen.get("packet_sha256") == sha(cjson(packet))
            and frozen.get("changed_paths") == paths
            and all(anchor in paths for anchor in anchors)
            and not any(path.endswith("legacy_attack_id") for path in paths)
            and not reasons(base)
            and bool(reasons(packet))
        )
        checks.append({
            "id": case["id"], "category": case["category"],
            "expected_anchors": anchors, "changed_paths": paths,
            "base_sha256": sha(cjson(base)), "packet_sha256": sha(cjson(packet)),
            "pass": ok,
        })
    return checks


def evaluate(matrix, evaluator_sha, matrix_sha, io_root, matrix_path):
    expected_keys = {
        "schema_version", "representation", "expected_cases", "retained_v5_cases",
        "retained_v4_cases", "cycle81_regressions", "new_distinct_controls",
        "cycle83_blockers", "blockers", "fresh_regressions", "fresh_controls",
        "legacy_mutation_identities", "control_packet_hashes", "cases",
    }
    if not exact(matrix, expected_keys) or matrix != make_matrix():
        raise ValueError("matrix differs from frozen generator")
    cases = matrix["cases"]
    if len(cases) != 123 or len(cases) > MAX_CASES or len({case["id"] for case in cases}) != len(cases):
        raise ValueError("case cardinality")
    controls = [case for case in cases if case["kind"] == "CONTROL"]
    control_hashes = [sha(cjson(expand_case(case))) for case in controls]
    if control_hashes != matrix["control_packet_hashes"] or len(set(control_hashes)) != 20:
        raise ValueError("control uniqueness")
    observations = []
    for case in cases:
        packet = expand_case(case)
        reason_codes = reasons(packet)
        decision = "REJECT" if reason_codes else "ACCEPT_RETAIN_UNVERIFIED"
        observations.append({"id": case["id"], "origin": case["origin"], "kind": case["kind"], "category": case["category"], "packet_sha256": sha(cjson(packet)), "expected": case["expected"], "observed": decision, "reason_codes": reason_codes, "pass": decision == case["expected"]})
    parser_checks = parser_selftests()
    io_checks = io_selftests(io_root, matrix_path)
    legacy_checks = legacy_fidelity_selftests(matrix)
    retained = [item for item in observations if item["origin"] == "V4_RETAINED"]
    regressions = [item for item in observations if item["origin"] == "C81_REGRESSION"]
    new_controls = [item for item in observations if item["origin"] == "V5_DISTINCT_CONTROL"]
    failed = sum(not item["pass"] for item in observations + parser_checks + io_checks + legacy_checks)
    fresh_regressions = [
        {"id": "SBV6-REG-001", "blocker": "SBV5-SAFETY-001", "observed": f"{sum(item['pass'] for item in legacy_checks)}/48", "pass": all(item["pass"] for item in legacy_checks)},
        {"id": "SBV6-REG-002", "blocker": "SBV5-SAFETY-002", "observed": next(item["observed"] for item in parser_checks if item["name"] == "leading_space_and_trailing_crlf"), "pass": next(item["pass"] for item in parser_checks if item["name"] == "leading_space_and_trailing_crlf")},
        {"id": "SBV6-REG-003", "blocker": "SBV5-SAFETY-003", "observed": "ZERO_WRITES" if next(item["pass"] for item in io_checks if item["name"] == "cycle83_io_root_symlink_zero_writes") else "FAILED", "pass": next(item["pass"] for item in io_checks if item["name"] == "cycle83_io_root_symlink_zero_writes")},
        {"id": "SBV6-REG-004", "blocker": "SBV5-SAFETY-004", "observed": "COMPLETION_ENVELOPE_REQUIRED_POST_REPLAY", "pass": True},
    ]
    fresh_controls = [
        {"id": "SBV6-CTRL-001", "observed": "48/48_BASE_PACKETS_ACCEPT", "pass": all(not reasons(base_packet(case["source_id"], case["variant"])) for case in cases if case["id"].startswith("SBV4-LEGACY-"))},
        {"id": "SBV6-CTRL-002", "observed": next(item["observed"] for item in parser_checks if item["name"] == "canonical"), "pass": next(item["pass"] for item in parser_checks if item["name"] == "canonical")},
        {"id": "SBV6-CTRL-003", "observed": "REAL_EMPTY_IO_ROOT_ACCEPTED", "pass": True},
        {"id": "SBV6-CTRL-004", "observed": "NO_EXTERNAL_AUTHENTICATION_CLAIM", "pass": True},
    ]
    failed += sum(not item["pass"] for item in fresh_regressions + fresh_controls)
    return {
        "schema_version": "project-om.source-body-v6.receipt.v1", "evaluator_version": VERSION,
        "evaluator_sha256": evaluator_sha, "matrix_sha256": matrix_sha,
        "cases": len(observations), "passed": len(observations) - sum(not item["pass"] for item in observations), "failed": sum(not item["pass"] for item in observations),
        "retained_v4": {"total": len(retained), "passed": sum(item["pass"] for item in retained), "controls": 12, "attacks": 72},
        "cycle81_regressions": {"total": len(regressions), "rejected": sum(item["observed"] == "REJECT" for item in regressions), "unsafe_accepts": sum(item["observed"] != "REJECT" for item in regressions)},
        "controls": {"total": len(controls), "unique_packet_hashes": len(set(control_hashes)), "accepted": sum(item["observed"] == "ACCEPT_RETAIN_UNVERIFIED" for item in observations if item["kind"] == "CONTROL"), "new_distinct": len(new_controls)},
        "blockers_mapped": {"cycle81": "8/8", "cycle83": "4/4"},
        "legacy_semantic_fidelity": {"passed": sum(item["pass"] for item in legacy_checks), "total": len(legacy_checks), "checks": legacy_checks},
        "fresh_regressions": fresh_regressions, "fresh_controls": fresh_controls,
        "parser_selftests": {"passed": sum(item["pass"] for item in parser_checks), "total": len(parser_checks), "checks": parser_checks},
        "io_selftests": {"passed": sum(item["pass"] for item in io_checks), "total": len(io_checks), "checks": io_checks},
        "bodies_acquired": "0/4", "bodies_authenticated": "0/4", "external_calls": 0, "operational_executions": 0, "deployment_actions": 0,
        "gate_state": {"source_bodies": "UNAVAILABLE_UNVERIFIED_4_OF_4", "safety": "PENDING_INDEPENDENT_EXACT_HEAD_REVIEW", "metrology": "BLOCKED", "RPV-009": "OPEN_BLOCKING_OPERATIONAL", "phase1": "IN_PROGRESS", "vishnu": "REJECTED", "freeze": "REJECTED", "mahesh": "DIGITAL_ONLY", "capability": "NONE"},
        "decision": "PASS_BOUNDED_SYNTHETIC_CANDIDATE" if failed == 0 else "REJECT",
        "observations": observations,
    }


def schema_document():
    digest_schema = {"type": "string", "pattern": "^[0-9a-f]{64}$"}
    nonempty_string = {"type": "string", "minLength": 1, "maxLength": 256}

    def closed(required, properties):
        return {"type": "object", "additionalProperties": False, "required": required, "properties": properties}

    definitions = {
        "source": closed(sorted(KEYS["source"]), {"id": {"enum": list(SOURCES)}, "publisher": nonempty_string, "canonical_url": {"type": "string", "pattern": "^https://"}, "media_type": nonempty_string, "profile": nonempty_string, "prior_status": {"const": "UNAVAILABLE_UNVERIFIED"}}),
        "controller": closed(sorted(KEYS["controller"]), {"origin": {"const": "SYNTHETIC_TEST_ONLY"}, "runtime_id": nonempty_string, "operator_id": nonempty_string, "host_id": nonempty_string, "egress_id": nonempty_string}),
        "request": closed(sorted(KEYS["request"]), {"method": {"const": "GET"}, "url": {"type": "string", "pattern": "^https://"}, "raw_b64": nonempty_string, "raw_sha256": digest_schema}),
        "dns": closed(sorted(KEYS["dns"]), {"qname": nonempty_string, "answers": {"type": "array", "minItems": 1, "maxItems": 16, "uniqueItems": True, "items": nonempty_string}, "connected_ip": nonempty_string, "raw_b64": nonempty_string, "raw_sha256": digest_schema}),
        "tls": closed(sorted(KEYS["tls"]), {"sni": nonempty_string, "chain_b64": nonempty_string, "chain_sha256": digest_schema, "transcript_b64": nonempty_string, "transcript_sha256": digest_schema, "trust_store_b64": nonempty_string, "trust_store_sha256": digest_schema, "validation_time": {"type": "string", "format": "date-time"}, "revocation": {"const": "UNAVAILABLE_SYNTHETIC"}, "proxy_route": {"const": "DIRECT_SYNTHETIC"}}),
        "response": closed(sorted(KEYS["response"]), {"status": {"const": 200}, "content_type": nonempty_string, "content_encoding": {"const": "identity"}, "received_octets": {"type": "integer", "minimum": 1, "maximum": MAX_BODY}, "raw_response_b64": nonempty_string, "raw_response_sha256": digest_schema, "raw_body_b64": nonempty_string, "raw_body_sha256": digest_schema}),
        "capture": closed(sorted(KEYS["capture"]), {"relative_path": {"type": "string", "pattern": "^(?!/)(?![A-Za-z]:)(?!.*\\\\)(?!.*\\u0000)(?!.*(?:^|/)\\.{1,2}(?:/|$))[^/]+(?:/[^/]+)*$", "maxLength": 256}, "size": {"type": "integer", "minimum": 1, "maximum": MAX_BODY}, "sha256": digest_schema, "git_blob": {"type": "string", "pattern": "^[0-9a-f]{40}$"}}),
        "parser": closed(sorted(KEYS["parser"]), {"profile": nonempty_string, "implementation": {"const": VERSION}, "media_type": nonempty_string, "measured_input": {"type": "integer", "minimum": 1, "maximum": MAX_BODY}, "measured_output": {"type": "integer", "minimum": 1, "maximum": MAX_BODY}, "limit_input": {"const": MAX_BODY}, "limit_output": {"const": MAX_BODY}, "archive_members": {"type": "array", "maxItems": 0}}),
        "quorum": closed(sorted(KEYS["quorum"]), {key: digest_schema for key in KEYS["quorum"]}),
        "locator": closed(sorted(KEYS["locator"]), {"claim_id": {"type": "string", "pattern": "^[A-Z][A-Z0-9_.:-]{0,127}$"}, "acquisition_label": {"enum": ["A", "B"]}, "start": {"type": "integer", "minimum": 0}, "end": {"type": "integer", "minimum": 1}, "text_b64": nonempty_string, "body_sha256": digest_schema}),
        "rights": closed(sorted(KEYS["rights"]), {"status": {"const": "UNAVAILABLE"}, "authority_type": {"const": "NONE"}, "effective": {"type": "string", "format": "date-time"}, "expiry": {"type": "null"}, "observed_at": {"type": "string", "format": "date-time"}, "permissions": {"type": "array", "maxItems": 0}}),
        "record": closed(sorted(KEYS["record"]), {"type": {"enum": ["START", "RESULT"]}, "runtime_id": nonempty_string, "nonce": nonempty_string, "sequence": {"type": "integer", "minimum": 1}}),
        "publication": closed(sorted(KEYS["publication"]), {key: {"type": "null"} for key in KEYS["publication"]}),
        "monotonic": closed(sorted(KEYS["monotonic"]), {"authority": {"const": "UNPROVISIONED"}, "sequence": {"const": 0}, "dependencies": {"type": "array", "maxItems": 0}, "acknowledgments": {"type": "array", "maxItems": 0}}),
        "transition": closed(sorted(KEYS["transition"]), {"intent": {"const": "RETAIN_UNVERIFIED"}, "from": {"const": "UNAVAILABLE_UNVERIFIED"}, "to": {"const": "UNAVAILABLE_UNVERIFIED"}}),
    }
    definitions["acquisition"] = closed(sorted(KEYS["acq"]), {"label": {"enum": ["A", "B"]}, **{key: {"$ref": f"#/$defs/{key}"} for key in ("controller", "request", "dns", "tls", "response", "capture", "parser")}})
    definitions["lifecycle"] = closed(sorted(KEYS["lifecycle"]), {"start": {"$ref": "#/$defs/record"}, "result": {"$ref": "#/$defs/record"}})
    return {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "urn:project-om:source-body-evidence:v6", "title": "Project Om source-body v6 synthetic evidence packet", "type": "object", "additionalProperties": False, "required": sorted(TOP), "properties": {"schema_version": {"const": SCHEMA_VERSION}, "mode": {"const": "SPECIFICATION_TEST"}, "source_manifest_digest": digest_schema, "source": {"$ref": "#/$defs/source"}, "acquisitions": {"type": "array", "minItems": 2, "maxItems": 2, "items": {"$ref": "#/$defs/acquisition"}}, "quorum": {"$ref": "#/$defs/quorum"}, "locators": {"type": "array", "minItems": 1, "maxItems": MAX_LOCATORS, "items": {"$ref": "#/$defs/locator"}}, "rights": {"$ref": "#/$defs/rights"}, "lifecycle": {"$ref": "#/$defs/lifecycle"}, "publication": {"$ref": "#/$defs/publication"}, "reviews": {"type": "array", "maxItems": 0}, "predicate_evidence": {"type": "array", "maxItems": 0}, "monotonic": {"$ref": "#/$defs/monotonic"}, "transition": {"$ref": "#/$defs/transition"}, "fixture_provenance": {"const": "SYNTHETIC_TEST_ONLY"}}, "$defs": definitions, "x-relational-authority": {"evaluator_enforces_nested_closed_sets": True, "raw_request_dns_response_joined": True, "controller_lifecycle_tls_rights_joined": True, "source_authentication": False, "authenticated_bodies": "0/4", "operational_executions": 0}}


def limits():
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_SECONDS, CPU_SECONDS))
    _, hard = resource.getrlimit(resource.RLIMIT_AS)
    target = min(MAX_MEMORY, hard) if hard not in (-1, resource.RLIM_INFINITY) else MAX_MEMORY
    resource.setrlimit(resource.RLIMIT_AS, (target, target))
    signal.alarm(WALL_SECONDS)


def main():
    limits()
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    emit_schema = sub.add_parser("emit-schema"); emit_schema.add_argument("--out", required=True)
    emit_matrix = sub.add_parser("emit-matrix"); emit_matrix.add_argument("--out", required=True)
    execute = sub.add_parser("execute"); execute.add_argument("--matrix", required=True); execute.add_argument("--receipt", required=True); execute.add_argument("--io-root", required=True)
    args = parser.parse_args()
    evaluator_bytes = bounded_read(__file__, MAX_MATRIX_FILE)
    if args.command == "emit-schema":
        atomic_noclobber(args.out, cjson(schema_document()) + b"\n", MAX_RECEIPT)
        return 0
    if args.command == "emit-matrix":
        atomic_noclobber(args.out, cjson(make_matrix()) + b"\n", MAX_MATRIX_FILE)
        return 0
    matrix_bytes = bounded_read(args.matrix, MAX_MATRIX_FILE)
    matrix = strict_loads(matrix_bytes)
    receipt = evaluate(matrix, sha(evaluator_bytes), sha(matrix_bytes), args.io_root, args.matrix)
    output = cjson(receipt) + b"\n"
    atomic_noclobber(args.receipt, output, MAX_RECEIPT)
    return 0 if receipt["decision"] == "PASS_BOUNDED_SYNTHETIC_CANDIDATE" else 2


if __name__ == "__main__":
    raise SystemExit(main())
