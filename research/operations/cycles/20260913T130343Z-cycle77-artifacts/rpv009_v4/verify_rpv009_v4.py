#!/usr/bin/env python3
"""Bounded synthetic evaluator for Project Om RPV-009 protocol v4.

This is a deterministic TEST_ONLY reference verifier.  It performs no network,
authority, repository, deployment, credential-store, or physical operation.
"""

from __future__ import annotations

import argparse
import base64
import copy
import datetime as dt
import hashlib
import json
import math
import os
import re
import resource
import signal
import sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

SCHEMA_VERSION = "project-om.rpv009-operational-packet.v4"
MATRIX_VERSION = "project-om.rpv009-v4-fixture-matrix.v1"
RECEIPT_VERSION = "project-om.rpv009-v4-execution-receipt.v1"
DOMAIN = b"PROJECT-OM-RPV009-V4\x00"
MAX_PACKET_BYTES = 1_048_576
MAX_RECORDS = 64
MAX_OUTPUT_BYTES = 1_048_576
MAX_CPU_SECONDS = 5
MAX_WALL_SECONDS = 10
U64_MAX = 2**64 - 1
HEX64 = re.compile(r"^[0-9a-f]{64}$")
HEX40 = re.compile(r"^[0-9a-f]{40}$")
SAFE_PATH = re.compile(r"^[A-Za-z0-9._/-]+$")

FIXED_TARGET = {
    "repository": "dev091/Project-Om",
    "revision": "6b00f292acc211247f075e9dc9bfc5138cf68f5d",
    "tree": "54c70ff0df262f5ab5aa39e9239320f029c42c86",
    "path": "research/operations/cycles/20260913T122948Z-cycle76-artifacts/rpv009_v3/operational-evidence-protocol.v3.md",
    "mode": "100644",
    "blob": "a950818bd68e5415b1e78b95c5a8854ed3db14d4",
    "bytes": "9192",
}

SEEDS = {
    "root": bytes.fromhex("11" * 32),
    "leaf": bytes.fromhex("22" * 32),
    "safety": bytes.fromhex("33" * 32),
    "metrology": bytes.fromhex("44" * 32),
    "witness_a": bytes.fromhex("55" * 32),
    "witness_b": bytes.fromhex("66" * 32),
}


class Reject(Exception):
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


def canonical(obj: object) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def b64u(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def unb64u(text: str) -> bytes:
    if not isinstance(text, str) or "=" in text or not re.fullmatch(r"[A-Za-z0-9_-]*", text):
        raise Reject("E_B64_CANONICAL")
    try:
        raw = base64.urlsafe_b64decode(text + "=" * ((4 - len(text) % 4) % 4))
    except Exception as exc:
        raise Reject("E_B64_CANONICAL") from exc
    if b64u(raw) != text:
        raise Reject("E_B64_CANONICAL")
    return raw


def strict_loads(raw: bytes) -> object:
    if len(raw) > MAX_PACKET_BYTES:
        raise Reject("E_TRANSPORT_LIMIT")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise Reject("E_UTF8") from exc

    def pairs(items):
        out = {}
        for key, value in items:
            if key in out:
                raise Reject("E_DUPLICATE_KEY")
            out[key] = value
        return out

    def bad_constant(_value):
        raise Reject("E_NONFINITE")

    try:
        obj = json.loads(text, object_pairs_hook=pairs, parse_constant=bad_constant)
    except Reject:
        raise
    except Exception as exc:
        raise Reject("E_JSON") from exc

    def finite(value):
        if isinstance(value, float) and not math.isfinite(value):
            raise Reject("E_NONFINITE")
        if isinstance(value, list):
            for item in value:
                finite(item)
        elif isinstance(value, dict):
            for item in value.values():
                finite(item)
    finite(obj)
    return obj


def pub(name: str) -> str:
    return b64u(Ed25519PrivateKey.from_private_bytes(SEEDS[name]).public_key().public_bytes_raw())


def sign(name: str, payload: object) -> str:
    return b64u(Ed25519PrivateKey.from_private_bytes(SEEDS[name]).sign(DOMAIN + canonical(payload)))


def verify_sig(public_b64: str, payload: object, signature_b64: str, code: str) -> None:
    try:
        Ed25519PublicKey.from_public_bytes(unb64u(public_b64)).verify(unb64u(signature_b64), DOMAIN + canonical(payload))
    except Reject:
        raise
    except Exception as exc:
        raise Reject(code) from exc


def policy(source_sha: str) -> dict:
    profile = platform_profile()
    return {
        "policy_id": "project-om-rpv009-v4-test-policy",
        "source_sha256": source_sha,
        "root_key": pub("root"),
        "review_keys": {"SAFETY": pub("safety"), "METROLOGY": pub("metrology")},
        "witnesses": [
            {"id": "witness-a", "key": pub("witness_a"), "admin_domain": "admin-a.example.invalid", "prior_pin": "a" * 64},
            {"id": "witness-b", "key": pub("witness_b"), "admin_domain": "admin-b.example.invalid", "prior_pin": "b" * 64},
        ],
        "profile_sha256": hashlib.sha256(canonical(profile)).hexdigest(),
        "revocation_roots": ["c" * 64, "d" * 64],
        "prior_replay_epoch": "9",
        "allowed_target": FIXED_TARGET,
    }


def platform_profile() -> dict:
    return {
        "profile_version": "PROJECT_OM_LINUX_X86_64_OPENAT2_V4",
        "kernel_abi": "linux-x86_64-test-profile-v1",
        "path_encoding": "UTF-8-NFC",
        "case_sensitive": True,
        "openat2_flags": ["RESOLVE_BENEATH", "RESOLVE_NO_SYMLINKS", "RESOLVE_NO_MAGICLINKS", "RESOLVE_NO_XDEV"],
        "forbidden_components": ["", ".", "..", "CON", "PRN", "AUX", "NUL", "COM1-COM9", "LPT1-LPT9"],
        "mount_policy": "READ_ONLY_DECLARED_ONLY",
        "network_policy": "EMPTY_NAMESPACE",
    }


def runtime_manifest() -> dict:
    return {
        "manifest_version": "project-om.closed-runtime-manifest.v4",
        "argv": ["python3", "verify_rpv009_v4.py", "--execute"],
        "cwd": "/workspace/synthetic",
        "environment": [{"name": "PYTHONHASHSEED", "value": "0"}],
        "mounts": [{"path": "/workspace/synthetic", "mode": "ro", "device_id": "synthetic-device-1"}],
        "load_objects": [
            {"path": "/usr/bin/python3", "mode": "100755", "sha256": "1" * 64, "bytes": "1"},
            {"path": "verify_rpv009_v4.py", "mode": "100644", "sha256": "2" * 64, "bytes": "1"},
        ],
        "loader_audit_sha256": "3" * 64,
        "proc_maps_sha256": "4" * 64,
        "network_namespace": "EMPTY",
    }


def make_record(record_id: str, kind: str, obj: object) -> dict:
    raw = canonical(obj)
    return {"id": record_id, "kind": kind, "bytes_b64u": b64u(raw), "bytes_sha256": hashlib.sha256(raw).hexdigest(), "bytes_len": str(len(raw))}


def signed_record(record_id: str, kind: str, signer: str, payload: dict) -> dict:
    envelope = {"type": kind, "signer_key_id": signer, "payload": payload}
    envelope["signature_b64u"] = sign(signer, {k: envelope[k] for k in ("type", "signer_key_id", "payload")})
    return make_record(record_id, kind, envelope)


def base_packet(source_sha: str) -> dict:
    pol = policy(source_sha)
    profile = platform_profile()
    runtime = runtime_manifest()
    root_payload = {
        "serial": "root-001", "subject_key": pub("root"), "issuer_key": pub("root"),
        "roles": ["ROOT"], "not_before_counter": "1", "not_after_counter": "1000", "path_len_remaining": "1",
    }
    leaf_payload = {
        "serial": "leaf-001", "subject_key": pub("leaf"), "issuer_key": pub("root"),
        "roles": ["OPERATOR"], "not_before_counter": "1", "not_after_counter": "1000", "path_len_remaining": "0",
    }
    root_cert = signed_record("cred-root", "CREDENTIAL", "root", root_payload)
    leaf_cert = signed_record("cred-leaf", "CREDENTIAL", "root", leaf_payload)

    evidence_payloads = {
        "evidence-clock": ("CLOCK_EVIDENCE", "root", {"counter": "101", "observed_at": "2026-09-13T13:00:00Z", "source": "SYNTHETIC_TEST_CLOCK"}),
        "evidence-revocation": ("REVOCATION_EVIDENCE", "root", {"counter": "102", "root": "d" * 64, "chain_serial_ids": ["leaf-001", "root-001"], "statuses": ["GOOD", "GOOD"]}),
        "evidence-policy": ("POLICY_EVIDENCE", "root", {"counter": "103", "policy_id": pol["policy_id"], "policy_sha256": hashlib.sha256(canonical(pol)).hexdigest()}),
    }
    evidence_records = [signed_record(i, k, s, p) for i, (k, s, p) in evidence_payloads.items()]

    review_start = hashlib.sha256(canonical({"target": FIXED_TARGET, "reviewer": "SAFETY", "start": "fixed"})).hexdigest()
    safety_payload = {
        "reviewer_role": "SAFETY", "decision": "PASS_BOUNDED", "sequence": "1", "target": FIXED_TARGET,
        "review_start_sha256": review_start, "result_sha256": "5" * 64, "prior_safety_publication_sha256": None,
        "published_at": "2026-09-13T13:01:00Z",
    }
    safety_record = signed_record("review-safety", "REVIEW_PUBLICATION", "safety", safety_payload)
    safety_hash = safety_record["bytes_sha256"]
    metrology_payload = {
        "reviewer_role": "METROLOGY", "decision": "PASS_BOUNDED", "sequence": "2", "target": FIXED_TARGET,
        "review_start_sha256": hashlib.sha256(canonical({"target": FIXED_TARGET, "reviewer": "METROLOGY", "start": "fixed"})).hexdigest(),
        "result_sha256": "6" * 64, "prior_safety_publication_sha256": safety_hash,
        "published_at": "2026-09-13T13:02:00Z",
    }
    metrology_record = signed_record("review-metrology", "REVIEW_PUBLICATION", "metrology", metrology_payload)

    signed_payload = {
        "payload_version": "project-om.rpv009-signed-payload.v4",
        "issuer_id": "leaf-001",
        "credential_chain_record_ids": ["cred-leaf", "cred-root"],
        "target": FIXED_TARGET,
        "policy_id": pol["policy_id"],
        "verifier_source_sha256": source_sha,
        "platform_profile_record_id": "platform-profile",
        "runtime_manifest_record_id": "runtime-manifest",
        "clock_counter": "100",
        "issued_at": "2026-09-13T13:00:00Z",
        "witnesses": pol["witnesses"],
        "replay": [
            {"role": "RESERVE", "prior_epoch": "9", "new_epoch": "10", "prior_hash": "7" * 64, "new_hash": "8" * 64, "nonce": "n-001", "transaction": "tx-001", "quorum": ["witness-a", "witness-b"]},
            {"role": "CONSUME", "prior_epoch": "10", "new_epoch": "11", "prior_hash": "8" * 64, "new_hash": "9" * 64, "nonce": "n-001", "transaction": "tx-001", "quorum": ["witness-a", "witness-b"]},
            {"role": "RESTORE", "prior_epoch": "11", "new_epoch": "12", "prior_hash": "9" * 64, "new_hash": "a" * 64, "nonce": "n-001", "transaction": "tx-001", "quorum": ["witness-a", "witness-b"]},
        ],
        "restore_proofs": [
            {"id": "proof-inclusion", "role": "RESTORE_INCLUSION", "epoch": "12", "root": "a" * 64},
            {"id": "proof-consistency", "role": "REVIEWER_PIN_CONSISTENCY", "epoch": "12", "root": "a" * 64},
        ],
        "reviewer_pinned_epoch": "12",
        "revocation_snapshots": [
            {"slot": "V0", "counter": "99", "root": "c" * 64, "chain_serial_ids": ["leaf-001", "root-001"], "statuses": ["GOOD", "GOOD"], "proof_ids": ["rev-proof-v0-leaf", "rev-proof-v0-root"]},
            {"slot": "V1", "counter": "101", "root": "d" * 64, "chain_serial_ids": ["leaf-001", "root-001"], "statuses": ["GOOD", "GOOD"], "proof_ids": ["rev-proof-v1-leaf", "rev-proof-v1-root"]},
        ],
        "review_publication_record_ids": ["review-safety", "review-metrology"],
        "revalidations": [
            {"reason": "CLOCK_ADVANCE", "evidence_record_ids": ["evidence-clock"]},
            {"reason": "REVOCATION_REFRESH", "evidence_record_ids": ["evidence-revocation"]},
            {"reason": "POLICY_SUPERSESSION_CHECK", "evidence_record_ids": ["evidence-policy"]},
        ],
    }
    message_record = signed_record("signed-operation", "SIGNED_OPERATION", "leaf", signed_payload)
    records = [
        make_record("platform-profile", "PLATFORM_PROFILE", profile),
        make_record("runtime-manifest", "RUNTIME_MANIFEST", runtime),
        root_cert, leaf_cert, *evidence_records, safety_record, metrology_record, message_record,
    ]
    records.sort(key=lambda r: r["id"])
    return {
        "schema_version": SCHEMA_VERSION,
        "target": FIXED_TARGET,
        "records": records,
        "manifest_record_ids": [r["id"] for r in records],
        "signed_message_record_id": "signed-operation",
    }


def record_map(packet: dict) -> dict:
    records = packet.get("records")
    if not isinstance(records, list) or not (1 <= len(records) <= MAX_RECORDS):
        raise Reject("E_RECORD_COUNT")
    ids = [r.get("id") for r in records if isinstance(r, dict)]
    if len(ids) != len(records) or len(set(ids)) != len(ids):
        raise Reject("E_RECORD_UNIQUENESS")
    if ids != sorted(ids):
        raise Reject("E_RECORD_ORDER")
    manifest = packet.get("manifest_record_ids")
    if manifest != ids or len(set(manifest or [])) != len(ids):
        raise Reject("E_MANIFEST_BIJECTION")
    out = {}
    for rec in records:
        if set(rec) != {"id", "kind", "bytes_b64u", "bytes_sha256", "bytes_len"}:
            raise Reject("E_RECORD_FIELDS")
        raw = unb64u(rec["bytes_b64u"])
        if rec["bytes_len"] != str(len(raw)) or rec["bytes_sha256"] != hashlib.sha256(raw).hexdigest():
            raise Reject("E_RECORD_IDENTITY")
        out[rec["id"]] = (rec, raw, strict_loads(raw))
    return out


def parse_u64(value: object, code: str) -> int:
    if not isinstance(value, str) or not re.fullmatch(r"0|[1-9][0-9]*", value):
        raise Reject(code)
    n = int(value)
    if n > U64_MAX:
        raise Reject(code)
    return n


def parse_time(value: object, code: str) -> dt.datetime:
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", value):
        raise Reject(code)
    try:
        return dt.datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    except ValueError as exc:
        raise Reject(code) from exc


def valid_target(target: object) -> None:
    if target != FIXED_TARGET:
        raise Reject("E_TARGET_BINDING")
    path = target["path"]
    if not SAFE_PATH.fullmatch(path) or path.startswith("/") or "\\" in path or any(part in {"", ".", ".."} for part in path.split("/")):
        raise Reject("E_TARGET_PATH")
    if not HEX40.fullmatch(target["revision"]) or not HEX40.fullmatch(target["tree"]) or not HEX40.fullmatch(target["blob"]):
        raise Reject("E_TARGET_IDENTITY")
    parse_u64(target["bytes"], "E_TARGET_BYTES")


def verify_signed_record(obj: object, expected_type: str, public_key: str, code: str) -> dict:
    if not isinstance(obj, dict) or set(obj) != {"type", "signer_key_id", "payload", "signature_b64u"} or obj["type"] != expected_type:
        raise Reject(code)
    verify_sig(public_key, {k: obj[k] for k in ("type", "signer_key_id", "payload")}, obj["signature_b64u"], code)
    if not isinstance(obj["payload"], dict):
        raise Reject(code)
    return obj["payload"]


def verify_packet(raw: bytes, source_sha: str) -> str:
    packet = strict_loads(raw)
    if not isinstance(packet, dict) or set(packet) != {"schema_version", "target", "records", "manifest_record_ids", "signed_message_record_id"}:
        raise Reject("E_PACKET_FIELDS")
    if packet["schema_version"] != SCHEMA_VERSION:
        raise Reject("E_SCHEMA_VERSION")
    valid_target(packet["target"])
    records = record_map(packet)
    if packet["signed_message_record_id"] != "signed-operation" or "signed-operation" not in records:
        raise Reject("E_SIGNED_RECORD_LINK")

    pol = policy(source_sha)
    profile = records.get("platform-profile")
    runtime = records.get("runtime-manifest")
    if not profile or profile[0]["kind"] != "PLATFORM_PROFILE" or hashlib.sha256(profile[1]).hexdigest() != pol["profile_sha256"] or profile[2] != platform_profile():
        raise Reject("E_PLATFORM_PROFILE")
    if not runtime or runtime[0]["kind"] != "RUNTIME_MANIFEST" or runtime[2] != runtime_manifest():
        raise Reject("E_RUNTIME_MANIFEST")

    root_obj = records.get("cred-root", (None, None, None))[2]
    leaf_obj = records.get("cred-leaf", (None, None, None))[2]
    root = verify_signed_record(root_obj, "CREDENTIAL", pol["root_key"], "E_ROOT_CREDENTIAL")
    leaf = verify_signed_record(leaf_obj, "CREDENTIAL", pol["root_key"], "E_LEAF_CREDENTIAL")
    if root["subject_key"] != pol["root_key"] or root["issuer_key"] != pol["root_key"] or root["roles"] != ["ROOT"]:
        raise Reject("E_ROOT_PIN")
    if leaf["issuer_key"] != root["subject_key"] or leaf["roles"] != ["OPERATOR"] or leaf["serial"] != "leaf-001":
        raise Reject("E_CREDENTIAL_CHAIN")

    msg_obj = records["signed-operation"][2]
    payload = verify_signed_record(msg_obj, "SIGNED_OPERATION", leaf["subject_key"], "E_OPERATION_SIGNATURE")
    expected_keys = {
        "payload_version", "issuer_id", "credential_chain_record_ids", "target", "policy_id", "verifier_source_sha256",
        "platform_profile_record_id", "runtime_manifest_record_id", "clock_counter", "issued_at", "witnesses", "replay",
        "restore_proofs", "reviewer_pinned_epoch", "revocation_snapshots", "review_publication_record_ids", "revalidations",
    }
    if set(payload) != expected_keys:
        raise Reject("E_SIGNED_PAYLOAD_FIELDS")
    if payload["payload_version"] != "project-om.rpv009-signed-payload.v4" or payload["verifier_source_sha256"] != source_sha:
        raise Reject("E_SOURCE_IDENTITY")
    if payload["credential_chain_record_ids"] != ["cred-leaf", "cred-root"] or payload["issuer_id"] != leaf["serial"]:
        raise Reject("E_SIGNED_CHAIN_SELECTION")
    if payload["target"] != packet["target"]:
        raise Reject("E_TARGET_BINDING")
    if payload["policy_id"] != pol["policy_id"]:
        raise Reject("E_POLICY_BINDING")
    if payload["platform_profile_record_id"] != "platform-profile" or payload["runtime_manifest_record_id"] != "runtime-manifest":
        raise Reject("E_RUNTIME_LINK")
    clock = parse_u64(payload["clock_counter"], "E_U64")
    parse_time(payload["issued_at"], "E_GREGORIAN_TIME")
    if not (parse_u64(leaf["not_before_counter"], "E_U64") <= clock <= parse_u64(leaf["not_after_counter"], "E_U64")):
        raise Reject("E_CREDENTIAL_TIME")

    witnesses = payload["witnesses"]
    if witnesses != pol["witnesses"] or len({w["id"] for w in witnesses}) != 2 or len({w["key"] for w in witnesses}) != 2 or len({w["admin_domain"] for w in witnesses}) != 2 or len({w["prior_pin"] for w in witnesses}) != 2:
        raise Reject("E_WITNESS_INDEPENDENCE")

    replay = payload["replay"]
    if not isinstance(replay, list) or [x.get("role") for x in replay] != ["RESERVE", "CONSUME", "RESTORE"]:
        raise Reject("E_REPLAY_SEQUENCE")
    prior_floor = parse_u64(pol["prior_replay_epoch"], "E_REPLAY_EPOCH")
    prior_hash = "7" * 64
    expected_epoch = prior_floor
    for event in replay:
        if set(event) != {"role", "prior_epoch", "new_epoch", "prior_hash", "new_hash", "nonce", "transaction", "quorum"}:
            raise Reject("E_REPLAY_FIELDS")
        before = parse_u64(event["prior_epoch"], "E_REPLAY_EPOCH")
        after = parse_u64(event["new_epoch"], "E_REPLAY_EPOCH")
        if before != expected_epoch or after != before + 1 or event["prior_hash"] != prior_hash or event["nonce"] != "n-001" or event["transaction"] != "tx-001" or event["quorum"] != ["witness-a", "witness-b"]:
            raise Reject("E_REPLAY_TRANSITION")
        expected_epoch, prior_hash = after, event["new_hash"]
    if parse_u64(payload["reviewer_pinned_epoch"], "E_REPLAY_EPOCH") != expected_epoch:
        raise Reject("E_NONROLLBACK_PIN")
    proofs = payload["restore_proofs"]
    if not isinstance(proofs, list) or len(proofs) != 2 or len({x.get("id") for x in proofs}) != 2 or [x.get("role") for x in proofs] != ["RESTORE_INCLUSION", "REVIEWER_PIN_CONSISTENCY"] or any(parse_u64(x.get("epoch"), "E_PROOF_EPOCH") != expected_epoch or x.get("root") != prior_hash for x in proofs):
        raise Reject("E_RESTORE_PROOFS")

    revs = payload["revocation_snapshots"]
    if not isinstance(revs, list) or [x.get("slot") for x in revs] != ["V0", "V1"]:
        raise Reject("E_REVOCATION_ORDER")
    for index, snap in enumerate(revs):
        if snap.get("root") != pol["revocation_roots"][index]:
            raise Reject("E_REVOCATION_ROOT")
        arrays = [snap.get("chain_serial_ids"), snap.get("statuses"), snap.get("proof_ids")]
        if any(not isinstance(x, list) for x in arrays) or len({len(x) for x in arrays}) != 1 or arrays[0] != ["leaf-001", "root-001"] or arrays[1] != ["GOOD", "GOOD"] or len(set(arrays[2])) != len(arrays[2]):
            raise Reject("E_REVOCATION_JOIN")
        parse_u64(snap.get("counter"), "E_U64")
    if parse_u64(revs[0]["counter"], "E_U64") >= clock or parse_u64(revs[1]["counter"], "E_U64") <= clock:
        raise Reject("E_REVOCATION_TIME")

    review_ids = payload["review_publication_record_ids"]
    if review_ids != ["review-safety", "review-metrology"]:
        raise Reject("E_REVIEW_ORDER")
    safety = verify_signed_record(records.get(review_ids[0], (None, None, None))[2], "REVIEW_PUBLICATION", pol["review_keys"]["SAFETY"], "E_SAFETY_REVIEW_SIGNATURE")
    metro = verify_signed_record(records.get(review_ids[1], (None, None, None))[2], "REVIEW_PUBLICATION", pol["review_keys"]["METROLOGY"], "E_METROLOGY_REVIEW_SIGNATURE")
    for seq, role, review in [("1", "SAFETY", safety), ("2", "METROLOGY", metro)]:
        if review.get("reviewer_role") != role or review.get("sequence") != seq or review.get("decision") != "PASS_BOUNDED" or review.get("target") != FIXED_TARGET or not HEX64.fullmatch(review.get("review_start_sha256", "")) or not HEX64.fullmatch(review.get("result_sha256", "")):
            raise Reject("E_REVIEW_CONTENT")
        parse_time(review.get("published_at"), "E_GREGORIAN_TIME")
    if metro["prior_safety_publication_sha256"] != records["review-safety"][0]["bytes_sha256"]:
        raise Reject("E_REVIEW_ORDER")

    revalidations = payload["revalidations"]
    expected_revalidation = {
        "CLOCK_ADVANCE": ("evidence-clock", "CLOCK_EVIDENCE", "root"),
        "REVOCATION_REFRESH": ("evidence-revocation", "REVOCATION_EVIDENCE", "root"),
        "POLICY_SUPERSESSION_CHECK": ("evidence-policy", "POLICY_EVIDENCE", "root"),
    }
    if not isinstance(revalidations, list) or [x.get("reason") for x in revalidations] != list(expected_revalidation):
        raise Reject("E_REVALIDATION_ORDER")
    for item in revalidations:
        if set(item) != {"reason", "evidence_record_ids"}:
            raise Reject("E_REVALIDATION_FIELDS")
        rid, kind, signer = expected_revalidation[item["reason"]]
        if item["evidence_record_ids"] != [rid] or rid not in records:
            raise Reject("E_REVALIDATION_EVIDENCE")
        evidence = verify_signed_record(records[rid][2], kind, pol["root_key"], "E_REVALIDATION_SIGNATURE")
        if parse_u64(evidence.get("counter"), "E_U64") <= clock:
            raise Reject("E_REVALIDATION_FRESHNESS")
    return "ACCEPT_SYNTHETIC_PACKET"


def refresh_record(packet: dict, record_id: str, kind: str, obj: object) -> None:
    replacement = make_record(record_id, kind, obj)
    packet["records"] = [replacement if r["id"] == record_id else r for r in packet["records"]]
    packet["records"].sort(key=lambda r: r["id"])
    packet["manifest_record_ids"] = [r["id"] for r in packet["records"]]


def message_payload(packet: dict) -> tuple[dict, dict]:
    rec = next(r for r in packet["records"] if r["id"] == "signed-operation")
    env = strict_loads(unb64u(rec["bytes_b64u"]))
    return env, env["payload"]


def resign_message(packet: dict, env: dict) -> None:
    env["signature_b64u"] = sign("leaf", {k: env[k] for k in ("type", "signer_key_id", "payload")})
    refresh_record(packet, "signed-operation", "SIGNED_OPERATION", env)


def mutate(source_sha: str, operator: str) -> bytes:
    p = base_packet(source_sha)
    env, payload = message_payload(p)
    if operator == "REMOVE_SOURCE_IDENTITY":
        del payload["verifier_source_sha256"]; resign_message(p, env)
    elif operator == "ADD_OPERATOR_CLAIM":
        p["operator_claim"] = "PREPUBLICATION_COMMIT"
    elif operator == "PARTIAL_PACKET":
        return canonical({"schema_version": SCHEMA_VERSION})
    elif operator == "ADD_CALLER_ADAPTER":
        p["adapter"] = {"name": "caller", "expected": "PASS"}
    elif operator == "NONFINITE_OVERFLOW":
        raw = canonical(p)
        return raw[:-1] + b',"numeric_probe":1e9999}'
    elif operator == "ADD_CALLER_POLICY":
        p["policy"] = {"root_key": pub("leaf")}
    elif operator == "ADD_EVIDENCE_POSTURE":
        p["evidence_posture"] = {"authority": "AUTHENTICATED", "phase1": "PASS"}
    elif operator == "REVERSE_CHAIN_SELECTION":
        payload["credential_chain_record_ids"] = ["cred-root", "cred-leaf"]; resign_message(p, env)
    elif operator == "ISSUER_MISMATCH":
        payload["issuer_id"] = "root-001"; resign_message(p, env)
    elif operator == "ADD_CONFLICTING_INLINE_MESSAGE":
        p["signed_message"] = {"record_id": "signed-operation", "bytes_b64u": b64u(b"conflict")}
    elif operator == "DUPLICATE_RECORD":
        p["records"].append(copy.deepcopy(p["records"][0])); p["manifest_record_ids"].append(p["records"][0]["id"])
    elif operator == "OPAQUE_RUNTIME_MANIFEST":
        refresh_record(p, "runtime-manifest", "RUNTIME_MANIFEST", {"opaque": "caller-bytes"})
    elif operator == "ALTER_PLATFORM_PROFILE":
        profile = platform_profile(); profile["case_sensitive"] = False; refresh_record(p, "platform-profile", "PLATFORM_PROFILE", profile)
    elif operator == "DUPLICATE_WITNESS":
        payload["witnesses"][1] = copy.deepcopy(payload["witnesses"][0]); resign_message(p, env)
    elif operator == "BREAK_REPLAY_CHAIN":
        payload["replay"][1]["prior_hash"] = "0" * 64; resign_message(p, env)
    elif operator == "WRONG_RESTORE_PROOF_ROLES":
        payload["restore_proofs"][0]["role"] = "OBSERVATION"; resign_message(p, env)
    elif operator == "MISMATCH_REVOCATION_ARRAYS":
        payload["revocation_snapshots"][1]["statuses"] = ["GOOD"]; resign_message(p, env)
    elif operator == "FORGE_SAFETY_REVIEW":
        rec = next(r for r in p["records"] if r["id"] == "review-safety")
        obj = strict_loads(unb64u(rec["bytes_b64u"])); obj["payload"]["decision"] = "PASS_BOUNDED"; obj["signature_b64u"] = sign("leaf", {k: obj[k] for k in ("type", "signer_key_id", "payload")}); refresh_record(p, "review-safety", "REVIEW_PUBLICATION", obj)
    elif operator == "SWAP_REVIEW_ORDER":
        payload["review_publication_record_ids"] = ["review-metrology", "review-safety"]; resign_message(p, env)
    elif operator == "REMOVE_REVALIDATION_EVIDENCE":
        payload["revalidations"][0]["evidence_record_ids"] = []; resign_message(p, env)
    elif operator == "MISMATCH_REVALIDATION_REASON":
        payload["revalidations"][0]["reason"] = "REVOCATION_REFRESH"; resign_message(p, env)
    elif operator == "DIVERGE_SIGNED_TARGET":
        payload["target"]["revision"] = "0" * 40; resign_message(p, env)
    elif operator == "INVALID_GREGORIAN_AND_U64":
        payload["issued_at"] = "2026-02-31T23:59:59Z"; payload["clock_counter"] = str(U64_MAX + 1); resign_message(p, env)
    elif operator == "INVALID_TARGET_PATH":
        p["target"]["path"] = "../escape";
    else:
        raise ValueError(f"undefined operator: {operator}")
    return canonical(p)


ATTACKS = [
    ("C76-V3-F001", "REMOVE_SOURCE_IDENTITY", "E_SIGNED_PAYLOAD_FIELDS"),
    ("C76-V3-F002", "ADD_OPERATOR_CLAIM", "E_PACKET_FIELDS"),
    ("C76-V3-F003", "PARTIAL_PACKET", "E_PACKET_FIELDS"),
    ("C76-V3-F004", "ADD_CALLER_ADAPTER", "E_PACKET_FIELDS"),
    ("C76-V3-F005", "NONFINITE_OVERFLOW", "E_NONFINITE"),
    ("C76-V3-F006", "ADD_CALLER_POLICY", "E_PACKET_FIELDS"),
    ("C76-V3-F007", "ADD_EVIDENCE_POSTURE", "E_PACKET_FIELDS"),
    ("C76-V3-F008", "REVERSE_CHAIN_SELECTION", "E_SIGNED_CHAIN_SELECTION"),
    ("C76-V3-F009", "ISSUER_MISMATCH", "E_SIGNED_CHAIN_SELECTION"),
    ("C76-V3-F010", "ADD_CONFLICTING_INLINE_MESSAGE", "E_PACKET_FIELDS"),
    ("C76-V3-F011", "DUPLICATE_RECORD", "E_RECORD_UNIQUENESS"),
    ("C76-V3-F012", "OPAQUE_RUNTIME_MANIFEST", "E_RUNTIME_MANIFEST"),
    ("C76-V3-F013", "ALTER_PLATFORM_PROFILE", "E_PLATFORM_PROFILE"),
    ("C76-V3-F014", "DUPLICATE_WITNESS", "E_WITNESS_INDEPENDENCE"),
    ("C76-V3-F015", "BREAK_REPLAY_CHAIN", "E_REPLAY_TRANSITION"),
    ("C76-V3-F016", "WRONG_RESTORE_PROOF_ROLES", "E_RESTORE_PROOFS"),
    ("C76-V3-F017", "MISMATCH_REVOCATION_ARRAYS", "E_REVOCATION_JOIN"),
    ("C76-V3-F018", "FORGE_SAFETY_REVIEW", "E_SAFETY_REVIEW_SIGNATURE"),
    ("C76-V3-F019", "SWAP_REVIEW_ORDER", "E_REVIEW_ORDER"),
    ("C76-V3-F020", "REMOVE_REVALIDATION_EVIDENCE", "E_REVALIDATION_EVIDENCE"),
    ("C76-V3-F021", "MISMATCH_REVALIDATION_REASON", "E_REVALIDATION_ORDER"),
    ("C76-V3-F022", "DIVERGE_SIGNED_TARGET", "E_TARGET_BINDING"),
    ("C76-V3-F023", "INVALID_GREGORIAN_AND_U64", "E_U64"),
    ("C76-V3-F024", "INVALID_TARGET_PATH", "E_TARGET_BINDING"),
]

PARSER_NEGATIVES = [
    ("RPV4-JD01", b'{"a":1,"a":2}', "E_DUPLICATE_KEY"),
    ("RPV4-JD02", b'{"x":{"b":1,"b":2}}', "E_DUPLICATE_KEY"),
    ("RPV4-JD03", b'{"x":[{"c":1,"c":2}]}', "E_DUPLICATE_KEY"),
    ("RPV4-JD04", b'{"schema_version":"x","schema_version":"y"}', "E_DUPLICATE_KEY"),
    ("RPV4-JN01", b'{"n":NaN}', "E_NONFINITE"),
    ("RPV4-JN02", b'{"n":Infinity}', "E_NONFINITE"),
    ("RPV4-JN03", b'{"n":-Infinity}', "E_NONFINITE"),
    ("RPV4-JN04", b'{"n":1e9999}', "E_NONFINITE"),
]


def source_hash() -> str:
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def emit_matrix(path: Path) -> None:
    sha = source_hash()
    controls = []
    for i in range(1, 13):
        raw = canonical(base_packet(sha))
        controls.append({"id": f"RPV4-C{i:03d}", "operator": "NOOP_VALID_PACKET", "packet_b64u": b64u(raw), "packet_bytes": len(raw), "packet_sha256": hashlib.sha256(raw).hexdigest(), "expected": "ACCEPT_SYNTHETIC_PACKET"})
    attacks = []
    for prior, operator, expected in ATTACKS:
        raw = mutate(sha, operator)
        attacks.append({"id": prior.replace("C76-V3", "RPV4-A"), "regression_for": prior, "operator": operator, "packet_b64u": b64u(raw), "packet_bytes": len(raw), "packet_sha256": hashlib.sha256(raw).hexdigest(), "expected": expected})
    parser = [{"id": i, "raw_b64u": b64u(raw), "raw_bytes": len(raw), "raw_sha256": hashlib.sha256(raw).hexdigest(), "expected": expected} for i, raw, expected in PARSER_NEGATIVES]
    matrix = {
        "schema_version": MATRIX_VERSION,
        "evaluator_source_sha256": sha,
        "source_operations_commit": "20234023ee7f12e79d5c9b4836f42c7490ca3e97",
        "source_v3_safety_blobs": {
            "review": "29c774744c38d5fba3e38bb494e9a3b50a6d4348", "attacks": "2edc93fa93c9e8c9de1351bcfefae6f40a20cd2c",
            "result": "97a6b5f836c68f6cd68cc03e4476cc3daa853f92", "manifest": "7a93e32a4e3e91e7a32a0c18aa545b93eed6c0cb",
        },
        "operators": ["NOOP_VALID_PACKET"] + [x[1] for x in ATTACKS],
        "controls": controls,
        "attacks": attacks,
        "parser_negatives": parser,
        "limits": {"packet_bytes": MAX_PACKET_BYTES, "records": MAX_RECORDS, "output_bytes": MAX_OUTPUT_BYTES, "cpu_seconds": MAX_CPU_SECONDS, "wall_seconds": MAX_WALL_SECONDS, "external_calls": 0},
    }
    path.write_bytes(canonical(matrix) + b"\n")


def execute(matrix_path: Path, receipt_path: Path) -> int:
    resource.setrlimit(resource.RLIMIT_CPU, (MAX_CPU_SECONDS, MAX_CPU_SECONDS))
    signal.signal(signal.SIGALRM, lambda _signum, _frame: (_ for _ in ()).throw(Reject("E_WALL_TIME_LIMIT")))
    signal.alarm(MAX_WALL_SECONDS)
    sha = source_hash()
    matrix_raw = matrix_path.read_bytes()
    matrix = strict_loads(matrix_raw)
    if matrix.get("schema_version") != MATRIX_VERSION or matrix.get("evaluator_source_sha256") != sha:
        raise Reject("E_MATRIX_IDENTITY")
    if matrix.get("operators") != ["NOOP_VALID_PACKET"] + [x[1] for x in ATTACKS] or len(set(matrix["operators"])) != len(matrix["operators"]):
        raise Reject("E_OPERATOR_VOCABULARY")
    outcomes = []
    for group in ("controls", "attacks"):
        for case in matrix[group]:
            raw = unb64u(case["packet_b64u"])
            if len(raw) != case["packet_bytes"] or hashlib.sha256(raw).hexdigest() != case["packet_sha256"]:
                raise Reject("E_FIXTURE_IDENTITY")
            try:
                actual = verify_packet(raw, sha)
            except Reject as exc:
                actual = exc.code
            outcomes.append({"id": case["id"], "group": group, "operator": case["operator"], "expected": case["expected"], "actual": actual, "pass": actual == case["expected"]})
    for case in matrix["parser_negatives"]:
        raw = unb64u(case["raw_b64u"])
        if len(raw) != case["raw_bytes"] or hashlib.sha256(raw).hexdigest() != case["raw_sha256"]:
            raise Reject("E_FIXTURE_IDENTITY")
        try:
            strict_loads(raw); actual = "UNSAFE_ACCEPT"
        except Reject as exc:
            actual = exc.code
        outcomes.append({"id": case["id"], "group": "parser_negatives", "operator": "STRICT_PARSE", "expected": case["expected"], "actual": actual, "pass": actual == case["expected"]})
    counts = {
        "controls": len(matrix["controls"]), "attacks": len(matrix["attacks"]), "parser_negatives": len(matrix["parser_negatives"]),
        "total": len(outcomes), "passed": sum(x["pass"] for x in outcomes), "failed": sum(not x["pass"] for x in outcomes),
        "unsafe_accepts": sum(x["group"] != "controls" and x["actual"] == "ACCEPT_SYNTHETIC_PACKET" for x in outcomes),
        "false_rejects": sum(x["group"] == "controls" and x["actual"] != "ACCEPT_SYNTHETIC_PACKET" for x in outcomes),
        "operational_executions": 0, "external_authority_calls": 0,
    }
    receipt = {
        "schema_version": RECEIPT_VERSION,
        "runtime_id": "20260913T130343Z-rpv009-protocol-v4",
        "task_id": "phase1-brahma-water-external-authority-operational-evidence-protocol-4-recovery/metrology_verification::principal_investigator",
        "created_at": "2026-09-13T13:03:43Z",
        "evaluator_source_sha256": sha,
        "matrix_bytes": len(matrix_raw), "matrix_sha256": hashlib.sha256(matrix_raw).hexdigest(),
        "limits": matrix["limits"], "counts": counts, "outcomes": outcomes,
        "decision": "PASS_BOUNDED_SYNTHETIC_EVALUATOR_PENDING_INDEPENDENT_SAFETY" if counts["failed"] == 0 and counts["unsafe_accepts"] == 0 and counts["false_rejects"] == 0 else "FAIL",
        "scope": "TEST_ONLY_SYNTHETIC_NO_EXTERNAL_OR_OPERATIONAL_AUTHORITY_EXECUTION",
        "retained_gates": {"RPV-009": "OPEN_BLOCKING_OPERATIONAL", "SYSTEM-SAFETY": "REJECT", "external_authority": "NOT_DEPLOYED_NOT_VERIFIED", "positive_path": "TEST_DOUBLE_ONLY", "source_bodies": "UNAVAILABLE_UNVERIFIED", "phase1": "IN_PROGRESS", "vishnu": "REJECTED", "freeze": "REJECTED", "mahesh": "DIGITAL_ONLY", "capability_certification": "NONE"},
    }
    out = canonical(receipt) + b"\n"
    if len(out) > MAX_OUTPUT_BYTES:
        raise Reject("E_OUTPUT_LIMIT")
    receipt_path.write_bytes(out)
    return 0 if counts["failed"] == 0 else 1


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    p_emit = sub.add_parser("emit-matrix"); p_emit.add_argument("path", type=Path)
    p_exec = sub.add_parser("execute"); p_exec.add_argument("matrix", type=Path); p_exec.add_argument("receipt", type=Path)
    args = parser.parse_args()
    if args.command == "emit-matrix":
        emit_matrix(args.path); return 0
    return execute(args.matrix, args.receipt)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Reject as exc:
        print(exc.code, file=sys.stderr)
        raise SystemExit(2)
