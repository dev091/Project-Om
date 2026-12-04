#!/usr/bin/env python3
"""Closed-universe, bounded synthetic verifier for Project Om RPV-009 v5.

TEST ONLY.  This program performs no network, external-authority, production,
deployment, credential-store, or physical operation.  Fixture keys are
domain-separated and are categorically incapable of production acceptance.
"""

from __future__ import annotations

import argparse
import base64
import copy
import datetime as dt
import errno
import hashlib
import json
import math
import os
import re
import resource
import signal
import stat
import tempfile
import unicodedata

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

SCHEMA_VERSION = "project-om.rpv009-operational-packet.v5"
MATRIX_VERSION = "project-om.rpv009-v5-closed-matrix.v1"
RECEIPT_VERSION = "project-om.rpv009-v5-execution-receipt.v1"
DOMAIN = b"PROJECT-OM-RPV009-V5-SYNTHETIC-ONLY\x00"
MAX_INPUT_BYTES = 1_048_576
MAX_OUTPUT_BYTES = 1_048_576
MAX_RECORDS = 64
MAX_CPU_SECONDS = 5
MAX_WALL_SECONDS = 10
HEX64 = re.compile(r"^[0-9a-f]{64}$")
HEX40 = re.compile(r"^[0-9a-f]{40}$")
NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,126}$")

RUNTIME_ID = "20260913T140538Z-rpv009-v5"
TASK_ID = "phase1-brahma-water-external-authority-operational-evidence-protocol-5-recovery/scientific_computing::computational_scientist"
SOURCE = {
    "operations_commit": "2bf2fbdce10acf31e9797b9408b884b97826ea4c",
    "operations_tree": "ac3a67e437f141b78693ff4fe73761b09791f431",
    "state_blob": "005d7e777667712ae9835f65c4f18dd6eca36c4b",
    "v4_commit": "788e05bdda28468fa2b8a62598fb9ffa7b213a7e",
    "v4_tree": "216857fe4441b5cdd628297078201773ac00f5f8",
    "v4_state_blob": "e15f928942890ba8998dab1af5fb84e2d9f2325c",
    "v4_safety_blobs": {
        "review": "4116e7fdaf841b54761f8f8bee45d8929720370e",
        "attacks": "24d0743b4a0452a4c6d9534c2474c6a294326d83",
        "result": "bdd4b7804b43df5339a256c3d6f5a2f650659bdf",
        "manifest": "53b9d900c41a8f216da8b2e1bdef34452f13fd05",
    },
}
TARGET = {
    "repository": "dev091/Project-Om",
    "revision": "6b00f292acc211247f075e9dc9bfc5138cf68f5d",
    "tree": "54c70ff0df262f5ab5aa39e9239320f029c42c86",
    "path": "research/operations/cycles/20260913T122948Z-cycle76-artifacts/rpv009_v3/operational-evidence-protocol.v3.md",
    "mode": "100644",
    "blob": "a950818bd68e5415b1e78b95c5a8854ed3db14d4",
    "bytes": "9192",
}
LIMITS = {
    "input_bytes": MAX_INPUT_BYTES,
    "output_bytes": MAX_OUTPUT_BYTES,
    "records": MAX_RECORDS,
    "cpu_seconds": MAX_CPU_SECONDS,
    "wall_seconds": MAX_WALL_SECONDS,
    "external_calls": 0,
}
SEEDS = {name: bytes.fromhex(h * 32) for name, h in {
    "fixture-root": "11", "fixture-leaf": "22", "fixture-safety": "33",
    "fixture-metrology": "44", "fixture-witness-a": "55", "fixture-witness-b": "66",
}.items()}
PINNED = {
    "fixture-root": "fixture-root", "fixture-leaf": "fixture-leaf",
    "fixture-safety": "fixture-safety", "fixture-metrology": "fixture-metrology",
    "fixture-witness-a": "fixture-witness-a", "fixture-witness-b": "fixture-witness-b",
}


class Reject(Exception):
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


def canonical(obj: object) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def strict_loads(raw: bytes) -> object:
    if len(raw) > MAX_INPUT_BYTES:
        raise Reject("E_INPUT_LIMIT")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise Reject("E_UTF8") from exc
    if unicodedata.normalize("NFC", text) != text:
        raise Reject("E_UNICODE_NFC")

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

    def walk(value):
        if isinstance(value, str) and unicodedata.normalize("NFC", value) != value:
            raise Reject("E_UNICODE_NFC")
        if isinstance(value, float) and not math.isfinite(value):
            raise Reject("E_NONFINITE")
        if isinstance(value, list):
            for item in value:
                walk(item)
        elif isinstance(value, dict):
            for key, item in value.items():
                walk(key); walk(item)
    walk(obj)
    return obj


def b64u(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def unb64u(value: object) -> bytes:
    if not isinstance(value, str) or "=" in value or not re.fullmatch(r"[A-Za-z0-9_-]*", value):
        raise Reject("E_B64_CANONICAL")
    try:
        raw = base64.urlsafe_b64decode(value + "=" * ((4 - len(value) % 4) % 4))
    except Exception as exc:
        raise Reject("E_B64_CANONICAL") from exc
    if b64u(raw) != value:
        raise Reject("E_B64_CANONICAL")
    return raw


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\x00" + raw).hexdigest()


def pub(signer_id: str) -> str:
    return b64u(Ed25519PrivateKey.from_private_bytes(SEEDS[signer_id]).public_key().public_bytes_raw())


def sign(signer_id: str, body: dict) -> str:
    return b64u(Ed25519PrivateKey.from_private_bytes(SEEDS[signer_id]).sign(DOMAIN + canonical(body)))


def envelope(kind: str, signer_id: str, payload: dict) -> dict:
    body = {"kind": kind, "key_id": PINNED[signer_id], "payload": payload, "signer_id": signer_id}
    return {**body, "signature_b64u": sign(signer_id, body)}


def record(record_id: str, kind: str, obj: dict) -> dict:
    raw = canonical(obj)
    return {
        "bytes_b64u": b64u(raw), "bytes_len": str(len(raw)), "bytes_sha256": sha(raw),
        "id": record_id, "kind": kind,
    }


def signed_record(record_id: str, kind: str, signer_id: str, payload: dict) -> dict:
    return record(record_id, kind, envelope(kind, signer_id, payload))


REQUIRED_RECORDS = {
    "authority-root": "AUTHORITY_ROOT",
    "credential-leaf": "CREDENTIAL",
    "operation-start": "OPERATION_START",
    "runtime-observation": "RUNTIME_OBSERVATION",
    "operation-result": "OPERATION_RESULT",
    "replay-reserve": "REPLAY_TRANSITION",
    "replay-consume": "REPLAY_TRANSITION",
    "replay-restore": "REPLAY_TRANSITION",
    "proof-restore-inclusion": "PROOF",
    "proof-replay-consistency": "PROOF",
    "proof-revoke-v0-leaf": "PROOF",
    "proof-revoke-v0-root": "PROOF",
    "proof-revoke-v1-leaf": "PROOF",
    "proof-revoke-v1-root": "PROOF",
    "revalidation-clock": "REVALIDATION",
    "revalidation-revocation": "REVALIDATION",
    "revalidation-policy": "REVALIDATION",
    "review-start-safety": "REVIEW_START",
    "review-result-safety": "REVIEW_RESULT",
    "review-safety": "REVIEW_PUBLICATION",
    "review-start-metrology": "REVIEW_START",
    "review-result-metrology": "REVIEW_RESULT",
    "review-metrology": "REVIEW_PUBLICATION",
    "supersession-state": "SUPERSESSION_STATE",
    "signed-operation": "SIGNED_OPERATION",
}


def make_packet(source_sha: str, variant: int) -> dict:
    if not 1 <= variant <= 12:
        raise ValueError("variant")
    counter = 100 + variant * 10
    nonce = f"fixture-nonce-{variant:02d}"
    tx = f"fixture-transaction-{variant:02d}"
    start_time = dt.datetime(2026, 9, 13, 14, 5, 38, tzinfo=dt.timezone.utc) + dt.timedelta(minutes=variant)
    def ts(offset: int) -> str:
        return (start_time + dt.timedelta(seconds=offset)).strftime("%Y-%m-%dT%H:%M:%SZ")

    rows = []
    root_payload = {
        "fixture_scope": "SYNTHETIC_TEST_ONLY", "key": pub("fixture-root"),
        "production_acceptance": False, "serial": "fixture-root-v5", "source": SOURCE,
    }
    rows.append(signed_record("authority-root", "AUTHORITY_ROOT", "fixture-root", root_payload))
    rows.append(signed_record("credential-leaf", "CREDENTIAL", "fixture-root", {
        "issuer": "fixture-root", "not_after_counter": str(counter + 100),
        "not_before_counter": str(counter - 10), "roles": ["SYNTHETIC_OPERATOR"],
        "serial": "fixture-leaf-v5", "subject_key": pub("fixture-leaf"),
    }))
    start_payload = {
        "branch": f"CONTROL_BRANCH_{variant:02d}", "counter": str(counter), "nonce": nonce,
        "request_sha256": sha(canonical({"target": TARGET, "variant": variant})),
        "source_sha256": source_sha, "started_at": ts(0), "target": TARGET, "transaction": tx,
    }
    rows.append(signed_record("operation-start", "OPERATION_START", "fixture-leaf", start_payload))
    rows.append(signed_record("runtime-observation", "RUNTIME_OBSERVATION", "fixture-root", {
        "argv_sha256": sha(canonical(["verify_rpv009_v5.py", "execute"])),
        "branch": start_payload["branch"], "counter": str(counter + 1),
        "external_calls": 0, "observed_at": ts(1), "platform": "linux-x86_64-synthetic-fixture",
        "runtime_manifest_sha256": sha(canonical({"variant": variant, "network": "NONE", "mount": "SYNTHETIC"})),
        "source_sha256": source_sha,
    }))
    result_payload = {
        "canonical_output_sha256": sha(canonical({"variant": variant, "outcome": "SYNTHETIC_OK"})),
        "counter": str(counter + 2), "finished_at": ts(2), "nonce": nonce,
        "result": "SYNTHETIC_OK", "runtime_record_id": "runtime-observation",
        "start_record_id": "operation-start", "transaction": tx,
    }
    rows.append(signed_record("operation-result", "OPERATION_RESULT", "fixture-leaf", result_payload))

    roots = [sha(canonical({"variant": variant, "epoch": e, "tx": tx})) for e in range(4)]
    replay_ids = ["replay-reserve", "replay-consume", "replay-restore"]
    replay_roles = ["RESERVE", "CONSUME", "RESTORE"]
    for i, (rid, role) in enumerate(zip(replay_ids, replay_roles)):
        payload = {
            "counter": str(counter + 3 + i), "new_epoch": str(counter + i + 1), "new_root": roots[i + 1],
            "nonce": nonce, "prior_epoch": str(counter + i), "prior_root": roots[i], "role": role,
            "transaction": tx,
        }
        witness_body = {"kind": "REPLAY_WITNESS", "payload_sha256": sha(canonical(payload)), "witness_id": "fixture-witness-a"}
        witness_a = {**witness_body, "key_id": "fixture-witness-a", "signature_b64u": sign("fixture-witness-a", {**witness_body, "key_id": "fixture-witness-a"})}
        witness_body_b = {"kind": "REPLAY_WITNESS", "payload_sha256": sha(canonical(payload)), "witness_id": "fixture-witness-b"}
        witness_b = {**witness_body_b, "key_id": "fixture-witness-b", "signature_b64u": sign("fixture-witness-b", {**witness_body_b, "key_id": "fixture-witness-b"})}
        payload["witnesses"] = [witness_a, witness_b]
        rows.append(signed_record(rid, "REPLAY_TRANSITION", "fixture-root", payload))

    proof_defs = [
        ("proof-restore-inclusion", "RESTORE_INCLUSION", roots[3], "replay-restore"),
        ("proof-replay-consistency", "REPLAY_CONSISTENCY", roots[3], "replay-restore"),
        ("proof-revoke-v0-leaf", "REVOCATION_NONINCLUSION", sha(canonical({"slot": "v0", "variant": variant})), "credential-leaf"),
        ("proof-revoke-v0-root", "REVOCATION_NONINCLUSION", sha(canonical({"slot": "v0-root", "variant": variant})), "authority-root"),
        ("proof-revoke-v1-leaf", "REVOCATION_NONINCLUSION", sha(canonical({"slot": "v1", "variant": variant})), "credential-leaf"),
        ("proof-revoke-v1-root", "REVOCATION_NONINCLUSION", sha(canonical({"slot": "v1-root", "variant": variant})), "authority-root"),
    ]
    for pid, role, root, subject in proof_defs:
        rows.append(signed_record(pid, "PROOF", "fixture-root", {
            "counter": str(counter + 6), "proof_sha256": sha(canonical({"id": pid, "root": root, "subject": subject})),
            "role": role, "root": root, "subject_record_id": subject,
        }))

    rev_root = sha(canonical({"revocation": variant, "state": "GOOD"}))
    rows.append(signed_record("revalidation-clock", "REVALIDATION", "fixture-root", {
        "counter": str(counter + 7), "evidence_sha256": sha(canonical({"clock": ts(7), "counter": counter + 7})),
        "observed_at": ts(7), "reason": "CLOCK_ADVANCE", "target": TARGET,
    }))
    rows.append(signed_record("revalidation-revocation", "REVALIDATION", "fixture-root", {
        "chain_serials": ["fixture-leaf-v5", "fixture-root-v5"], "counter": str(counter + 8),
        "proof_ids": ["proof-revoke-v1-leaf", "proof-revoke-v1-root"], "reason": "REVOCATION_REFRESH",
        "revocation_root": rev_root, "statuses": ["GOOD", "GOOD"], "target": TARGET,
    }))
    policy_digest = sha(canonical({"policy": "project-om-rpv009-v5-synthetic-policy", "source": source_sha, "target": TARGET}))
    rows.append(signed_record("revalidation-policy", "REVALIDATION", "fixture-root", {
        "counter": str(counter + 9), "policy_sha256": policy_digest, "reason": "POLICY_SUPERSESSION_CHECK",
        "supersession_record_id": "supersession-state", "target": TARGET,
    }))
    rows.append(signed_record("supersession-state", "SUPERSESSION_STATE", "fixture-root", {
        "counter": str(counter + 9), "current_policy_sha256": policy_digest, "prior_policy_sha256": sha(b"rpv009-v4-policy"),
        "status": "CURRENT_SYNTHETIC", "superseded_by": None, "target": TARGET,
    }))

    for role, signer, offset in [("safety", "fixture-safety", 10), ("metrology", "fixture-metrology", 13)]:
        rows.append(signed_record(f"review-start-{role}", "REVIEW_START", signer, {
            "counter": str(counter + offset), "reviewer_role": role.upper(), "started_at": ts(offset),
            "target": TARGET, "target_result_record_id": "operation-result",
        }))
        start_rec = next(r for r in rows if r["id"] == f"review-start-{role}")
        result_obj = {
            "decision": "PASS_BOUNDED_SYNTHETIC", "finished_at": ts(offset + 1),
            "review_start_sha256": start_rec["bytes_sha256"], "reviewer_role": role.upper(),
            "target": TARGET, "test_count": str(variant + offset),
        }
        rows.append(signed_record(f"review-result-{role}", "REVIEW_RESULT", signer, result_obj))
        result_rec = next(r for r in rows if r["id"] == f"review-result-{role}")
        rows.append(signed_record(f"review-{role}", "REVIEW_PUBLICATION", signer, {
            "decision": "PASS_BOUNDED_SYNTHETIC", "published_at": ts(offset + 2),
            "review_result_sha256": result_rec["bytes_sha256"], "review_start_sha256": start_rec["bytes_sha256"],
            "reviewer_role": role.upper(), "sequence": "1" if role == "safety" else "2", "target": TARGET,
        }))

    by_id = {r["id"]: r for r in rows}
    operation_payload = {
        "credential_ids": ["credential-leaf", "authority-root"], "counter": str(counter + 16),
        "fixture_scope": "SYNTHETIC_TEST_ONLY", "nonce": nonce, "operation_result_sha256": by_id["operation-result"]["bytes_sha256"],
        "production_acceptance": False, "proof_ids": [x[0] for x in proof_defs],
        "replay_record_ids": replay_ids, "replay_root": roots[3],
        "revalidation_record_ids": ["revalidation-clock", "revalidation-revocation", "revalidation-policy"],
        "review_publication_ids": ["review-safety", "review-metrology"], "source_sha256": source_sha,
        "start_record_sha256": by_id["operation-start"]["bytes_sha256"], "supersession_record_id": "supersession-state",
        "target": TARGET, "transaction": tx,
    }
    rows.append(signed_record("signed-operation", "SIGNED_OPERATION", "fixture-leaf", operation_payload))
    rows.sort(key=lambda r: r["id"])
    return {
        "manifest_record_ids": [r["id"] for r in rows], "mode": "SYNTHETIC_TEST_ONLY",
        "production_acceptance": False, "records": rows, "schema_version": SCHEMA_VERSION,
        "signed_message_record_id": "signed-operation", "target": TARGET,
    }


def verify_envelope(obj: object, kind: str, signer_id: str) -> dict:
    fields = {"kind", "key_id", "payload", "signature_b64u", "signer_id"}
    if not isinstance(obj, dict) or set(obj) != fields or obj.get("kind") != kind:
        raise Reject("E_ENVELOPE_SCHEMA")
    if obj.get("signer_id") != signer_id or obj.get("key_id") != PINNED.get(signer_id):
        raise Reject("E_SIGNER_BINDING")
    body = {k: obj[k] for k in ("kind", "key_id", "payload", "signer_id")}
    try:
        Ed25519PublicKey.from_public_bytes(unb64u(pub(signer_id))).verify(unb64u(obj["signature_b64u"]), DOMAIN + canonical(body))
    except Reject:
        raise
    except Exception as exc:
        raise Reject("E_SIGNATURE") from exc
    if not isinstance(obj["payload"], dict):
        raise Reject("E_PAYLOAD_SCHEMA")
    return obj["payload"]


def parse_counter(value: object) -> int:
    if not isinstance(value, str) or not re.fullmatch(r"0|[1-9][0-9]*", value):
        raise Reject("E_COUNTER")
    n = int(value)
    if n > 2**64 - 1:
        raise Reject("E_COUNTER")
    return n


def parse_time(value: object) -> dt.datetime:
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", value):
        raise Reject("E_TIMESTAMP")
    try:
        return dt.datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    except ValueError as exc:
        raise Reject("E_TIMESTAMP") from exc


def decode_records(packet: dict) -> dict:
    records = packet.get("records")
    if not isinstance(records, list) or len(records) != len(REQUIRED_RECORDS) or len(records) > MAX_RECORDS:
        raise Reject("E_RECORD_CARDINALITY")
    if [r.get("id") for r in records if isinstance(r, dict)] != sorted(REQUIRED_RECORDS):
        raise Reject("E_RECORD_SET")
    if packet.get("manifest_record_ids") != sorted(REQUIRED_RECORDS):
        raise Reject("E_MANIFEST_BIJECTION")
    out = {}
    for rec in records:
        if set(rec) != {"bytes_b64u", "bytes_len", "bytes_sha256", "id", "kind"}:
            raise Reject("E_RECORD_FIELDS")
        rid = rec["id"]
        if rec["kind"] != REQUIRED_RECORDS.get(rid):
            raise Reject("E_RECORD_KIND")
        raw = unb64u(rec["bytes_b64u"])
        if rec["bytes_len"] != str(len(raw)) or rec["bytes_sha256"] != sha(raw):
            raise Reject("E_RECORD_IDENTITY")
        obj = strict_loads(raw)
        if canonical(obj) != raw:
            raise Reject("E_RECORD_CANONICAL_BYTES")
        out[rid] = (rec, obj)
    return out


def verify_packet(raw: bytes, source_sha: str) -> str:
    packet = strict_loads(raw)
    if not isinstance(packet, dict) or set(packet) != {"manifest_record_ids", "mode", "production_acceptance", "records", "schema_version", "signed_message_record_id", "target"}:
        raise Reject("E_PACKET_FIELDS")
    if packet["schema_version"] != SCHEMA_VERSION or packet["mode"] != "SYNTHETIC_TEST_ONLY" or packet["production_acceptance"] is not False:
        raise Reject("E_SCOPE_ISOLATION")
    if packet["target"] != TARGET or packet["signed_message_record_id"] != "signed-operation":
        raise Reject("E_TARGET_BINDING")
    records = decode_records(packet)
    root = verify_envelope(records["authority-root"][1], "AUTHORITY_ROOT", "fixture-root")
    if set(root) != {"fixture_scope", "key", "production_acceptance", "serial", "source"} or root != {
        "fixture_scope": "SYNTHETIC_TEST_ONLY", "key": pub("fixture-root"), "production_acceptance": False,
        "serial": "fixture-root-v5", "source": SOURCE,
    }:
        raise Reject("E_ROOT_BINDING")
    leaf = verify_envelope(records["credential-leaf"][1], "CREDENTIAL", "fixture-root")
    if set(leaf) != {"issuer", "not_after_counter", "not_before_counter", "roles", "serial", "subject_key"} or leaf["issuer"] != "fixture-root" or leaf["roles"] != ["SYNTHETIC_OPERATOR"] or leaf["serial"] != "fixture-leaf-v5" or leaf["subject_key"] != pub("fixture-leaf"):
        raise Reject("E_CREDENTIAL_BINDING")
    operation = verify_envelope(records["signed-operation"][1], "SIGNED_OPERATION", "fixture-leaf")
    op_fields = {"credential_ids", "counter", "fixture_scope", "nonce", "operation_result_sha256", "production_acceptance", "proof_ids", "replay_record_ids", "replay_root", "revalidation_record_ids", "review_publication_ids", "source_sha256", "start_record_sha256", "supersession_record_id", "target", "transaction"}
    if set(operation) != op_fields or operation["fixture_scope"] != "SYNTHETIC_TEST_ONLY" or operation["production_acceptance"] is not False or operation["source_sha256"] != source_sha or operation["target"] != TARGET:
        raise Reject("E_OPERATION_BINDING")
    if operation["credential_ids"] != ["credential-leaf", "authority-root"] or operation["start_record_sha256"] != records["operation-start"][0]["bytes_sha256"] or operation["operation_result_sha256"] != records["operation-result"][0]["bytes_sha256"]:
        raise Reject("E_OPERATION_ARTIFACT_JOIN")
    op_counter = parse_counter(operation["counter"])
    if not parse_counter(leaf["not_before_counter"]) <= op_counter <= parse_counter(leaf["not_after_counter"]):
        raise Reject("E_CREDENTIAL_WINDOW")

    start = verify_envelope(records["operation-start"][1], "OPERATION_START", "fixture-leaf")
    runtime = verify_envelope(records["runtime-observation"][1], "RUNTIME_OBSERVATION", "fixture-root")
    result = verify_envelope(records["operation-result"][1], "OPERATION_RESULT", "fixture-leaf")
    if set(start) != {"branch", "counter", "nonce", "request_sha256", "source_sha256", "started_at", "target", "transaction"} or start["source_sha256"] != source_sha or start["target"] != TARGET:
        raise Reject("E_START_BINDING")
    if set(runtime) != {"argv_sha256", "branch", "counter", "external_calls", "observed_at", "platform", "runtime_manifest_sha256", "source_sha256"} or runtime["source_sha256"] != source_sha or runtime["external_calls"] != 0 or runtime["branch"] != start["branch"]:
        raise Reject("E_RUNTIME_BINDING")
    if set(result) != {"canonical_output_sha256", "counter", "finished_at", "nonce", "result", "runtime_record_id", "start_record_id", "transaction"} or result["nonce"] != start["nonce"] or result["transaction"] != start["transaction"] or result["start_record_id"] != "operation-start" or result["runtime_record_id"] != "runtime-observation":
        raise Reject("E_RESULT_BINDING")
    if not all(HEX64.fullmatch(x) for x in [start["request_sha256"], runtime["argv_sha256"], runtime["runtime_manifest_sha256"], result["canonical_output_sha256"]]):
        raise Reject("E_DIGEST_SHAPE")
    if not parse_time(start["started_at"]) < parse_time(runtime["observed_at"]) < parse_time(result["finished_at"]):
        raise Reject("E_OPERATION_ORDER")

    replay_ids = ["replay-reserve", "replay-consume", "replay-restore"]
    if operation["replay_record_ids"] != replay_ids:
        raise Reject("E_REPLAY_LINK")
    prior_root = None; prior_epoch = None
    for idx, rid in enumerate(replay_ids):
        replay = verify_envelope(records[rid][1], "REPLAY_TRANSITION", "fixture-root")
        if set(replay) != {"counter", "new_epoch", "new_root", "nonce", "prior_epoch", "prior_root", "role", "transaction", "witnesses"} or replay["role"] != ["RESERVE", "CONSUME", "RESTORE"][idx] or replay["nonce"] != start["nonce"] or replay["transaction"] != start["transaction"]:
            raise Reject("E_REPLAY_SCHEMA")
        if not HEX64.fullmatch(replay["prior_root"]) or not HEX64.fullmatch(replay["new_root"]):
            raise Reject("E_REPLAY_ROOT")
        before, after = parse_counter(replay["prior_epoch"]), parse_counter(replay["new_epoch"])
        if after != before + 1 or (idx and (before != prior_epoch or replay["prior_root"] != prior_root)):
            raise Reject("E_REPLAY_TRANSITION")
        if not isinstance(replay["witnesses"], list) or [w.get("witness_id") for w in replay["witnesses"]] != ["fixture-witness-a", "fixture-witness-b"]:
            raise Reject("E_WITNESS_QUORUM")
        bare = {k: replay[k] for k in replay if k != "witnesses"}
        digest = sha(canonical(bare))
        for witness, signer_id in zip(replay["witnesses"], ["fixture-witness-a", "fixture-witness-b"]):
            if set(witness) != {"key_id", "kind", "payload_sha256", "signature_b64u", "witness_id"} or witness["key_id"] != signer_id or witness["witness_id"] != signer_id or witness["payload_sha256"] != digest:
                raise Reject("E_WITNESS_BINDING")
            body = {k: witness[k] for k in ("key_id", "kind", "payload_sha256", "witness_id")}
            try:
                Ed25519PublicKey.from_public_bytes(unb64u(pub(signer_id))).verify(unb64u(witness["signature_b64u"]), DOMAIN + canonical(body))
            except Exception as exc:
                raise Reject("E_WITNESS_SIGNATURE") from exc
        prior_root, prior_epoch = replay["new_root"], after
    if operation["replay_root"] != prior_root:
        raise Reject("E_NONROLLBACK_ROOT")

    proof_ids = ["proof-restore-inclusion", "proof-replay-consistency", "proof-revoke-v0-leaf", "proof-revoke-v0-root", "proof-revoke-v1-leaf", "proof-revoke-v1-root"]
    if operation["proof_ids"] != proof_ids:
        raise Reject("E_PROOF_LINK")
    for pid in proof_ids:
        proof = verify_envelope(records[pid][1], "PROOF", "fixture-root")
        if set(proof) != {"counter", "proof_sha256", "role", "root", "subject_record_id"} or not HEX64.fullmatch(proof["proof_sha256"]) or not HEX64.fullmatch(proof["root"]) or proof["subject_record_id"] not in records:
            raise Reject("E_PROOF_BINDING")
    if records["proof-restore-inclusion"][1]["payload"]["root"] != prior_root or records["proof-replay-consistency"][1]["payload"]["root"] != prior_root:
        raise Reject("E_PROOF_ROOT")

    reval_ids = ["revalidation-clock", "revalidation-revocation", "revalidation-policy"]
    if operation["revalidation_record_ids"] != reval_ids:
        raise Reject("E_REVALIDATION_LINK")
    revals = [verify_envelope(records[rid][1], "REVALIDATION", "fixture-root") for rid in reval_ids]
    if [x.get("reason") for x in revals] != ["CLOCK_ADVANCE", "REVOCATION_REFRESH", "POLICY_SUPERSESSION_CHECK"] or any(x.get("target") != TARGET for x in revals):
        raise Reject("E_REVALIDATION_BINDING")
    if set(revals[0]) != {"counter", "evidence_sha256", "observed_at", "reason", "target"} or not HEX64.fullmatch(revals[0]["evidence_sha256"]) or parse_time(revals[0]["observed_at"]) <= parse_time(result["finished_at"]):
        raise Reject("E_CLOCK_REVALIDATION")
    if set(revals[1]) != {"chain_serials", "counter", "proof_ids", "reason", "revocation_root", "statuses", "target"} or revals[1]["chain_serials"] != ["fixture-leaf-v5", "fixture-root-v5"] or revals[1]["statuses"] != ["GOOD", "GOOD"] or revals[1]["proof_ids"] != ["proof-revoke-v1-leaf", "proof-revoke-v1-root"] or not HEX64.fullmatch(revals[1]["revocation_root"]):
        raise Reject("E_REVOCATION_REVALIDATION")
    if set(revals[2]) != {"counter", "policy_sha256", "reason", "supersession_record_id", "target"} or revals[2]["supersession_record_id"] != "supersession-state" or not HEX64.fullmatch(revals[2]["policy_sha256"]):
        raise Reject("E_POLICY_REVALIDATION")
    supersession = verify_envelope(records["supersession-state"][1], "SUPERSESSION_STATE", "fixture-root")
    if set(supersession) != {"counter", "current_policy_sha256", "prior_policy_sha256", "status", "superseded_by", "target"} or supersession["current_policy_sha256"] != revals[2]["policy_sha256"] or supersession["status"] != "CURRENT_SYNTHETIC" or supersession["superseded_by"] is not None or supersession["target"] != TARGET:
        raise Reject("E_SUPERSESSION_BINDING")

    review_specs = [("safety", "fixture-safety", "1"), ("metrology", "fixture-metrology", "2")]
    publications = []
    for role, signer, sequence in review_specs:
        st = verify_envelope(records[f"review-start-{role}"][1], "REVIEW_START", signer)
        rr = verify_envelope(records[f"review-result-{role}"][1], "REVIEW_RESULT", signer)
        rp = verify_envelope(records[f"review-{role}"][1], "REVIEW_PUBLICATION", signer)
        if set(st) != {"counter", "reviewer_role", "started_at", "target", "target_result_record_id"} or st["target"] != TARGET or st["target_result_record_id"] != "operation-result":
            raise Reject("E_REVIEW_START")
        if set(rr) != {"decision", "finished_at", "review_start_sha256", "reviewer_role", "target", "test_count"} or rr["review_start_sha256"] != records[f"review-start-{role}"][0]["bytes_sha256"] or rr["target"] != TARGET:
            raise Reject("E_REVIEW_RESULT")
        if set(rp) != {"decision", "published_at", "review_result_sha256", "review_start_sha256", "reviewer_role", "sequence", "target"} or rp["review_start_sha256"] != records[f"review-start-{role}"][0]["bytes_sha256"] or rp["review_result_sha256"] != records[f"review-result-{role}"][0]["bytes_sha256"] or rp["sequence"] != sequence or rp["target"] != TARGET:
            raise Reject("E_REVIEW_PUBLICATION")
        if not parse_time(st["started_at"]) < parse_time(rr["finished_at"]) < parse_time(rp["published_at"]):
            raise Reject("E_REVIEW_TIME")
        publications.append(parse_time(rp["published_at"]))
    if operation["review_publication_ids"] != ["review-safety", "review-metrology"] or not publications[0] < publications[1]:
        raise Reject("E_REVIEW_ORDER")
    return "ACCEPT_SYNTHETIC_PACKET"


CONTROL_SPECS = [
    {"id": f"RPV5-C{i:03d}", "variant": i, "branch": f"CONTROL_BRANCH_{i:02d}", "expected": "ACCEPT_SYNTHETIC_PACKET"}
    for i in range(1, 13)
]
ATTACK_SPECS = [
    ("C77-V4-F001", "packet", "ADD_UNUSED_RECORD", "E_RECORD_CARDINALITY", "C77-RPV4-002"),
    ("C77-V4-F002", "packet", "WRONG_OPERATION_KIND", "E_RECORD_KIND", "C77-RPV4-002"),
    ("C77-V4-F003", "packet", "WRONG_REVIEW_KIND", "E_RECORD_KIND", "C77-RPV4-002"),
    ("C77-V4-F004", "packet", "ROOT_EXTRA_FIELD", "E_ROOT_BINDING", "C77-RPV4-002"),
    ("C77-V4-F005", "packet", "REVIEW_EXTRA_FIELD", "E_REVIEW_PUBLICATION", "C77-RPV4-002"),
    ("C77-V4-F006", "packet", "NON_DIGEST_REPLAY_ROOT", "E_REPLAY_ROOT", "C77-RPV4-003"),
    ("C77-V4-F007", "packet", "NONEXISTENT_PROOF_ID", "E_PROOF_LINK", "C77-RPV4-003"),
    ("C77-V4-F008", "packet", "COUNTER_ONLY_REVALIDATION", "E_REVALIDATION_BINDING", "C77-RPV4-004"),
    ("C77-V4-F009", "packet", "INVERT_REVIEW_TIME", "E_REVIEW_TIME", "C77-RPV4-005"),
    ("C77-V4-F010", "packet", "MISMATCH_SIGNER_ID", "E_SIGNER_BINDING", "C77-RPV4-005"),
    ("C77-V4-F011", "packet", "UNBOUND_RESULT_HASH", "E_REVIEW_PUBLICATION", "C77-RPV4-005"),
    ("C77-V4-F012", "packet", "NON_NFC_RECORD_ID", "E_UNICODE_NFC", "C77-RPV4-002"),
    ("C77-V4-F013", "matrix", "EMPTY_MATRIX", "E_MATRIX_CLOSED_UNIVERSE", "C77-RPV4-001"),
    ("C77-V4-F014", "matrix", "INCOMPLETE_MATRIX", "E_MATRIX_CLOSED_UNIVERSE", "C77-RPV4-001"),
    ("C77-V4-F015", "matrix", "SELF_DECLARE_EXPECTATION", "E_MATRIX_CLOSED_UNIVERSE", "C77-RPV4-001"),
    ("C77-V4-F016", "matrix", "TAMPER_PROVENANCE", "E_MATRIX_CLOSED_UNIVERSE", "C77-RPV4-001"),
    ("C77-V4-F017", "matrix", "TAMPER_LIMITS", "E_MATRIX_CLOSED_UNIVERSE", "C77-RPV4-001"),
    ("C77-V4-F018", "matrix", "DUPLICATE_CASE_ID", "E_MATRIX_CLOSED_UNIVERSE", "C77-RPV4-001"),
    ("C77-V4-F019", "matrix", "UNDEFINED_OPERATOR", "E_MATRIX_CLOSED_UNIVERSE", "C77-RPV4-001"),
    ("C77-V4-F020", "matrix", "ADD_PROMOTION_FIELD", "E_MATRIX_CLOSED_UNIVERSE", "C77-RPV4-001"),
    ("C77-V4-F021", "measurement", "CONTROL_DIVERSITY", "PASS_CONTROL_DIVERSITY", "C77-RPV4-006"),
    ("C77-V4-F022", "measurement", "PROOF_RESOLUTION", "PASS_PROOF_RESOLUTION", "C77-RPV4-003"),
    ("C77-V4-F023", "io", "SYMLINK_OUTPUT", "E_OUTPUT_EXISTS", "C77-RPV4-007"),
]
PARSER_SPECS = [
    ("RPV5-JD01", b'{"a":1,"a":2}', "E_DUPLICATE_KEY"),
    ("RPV5-JD02", b'{"x":{"b":1,"b":2}}', "E_DUPLICATE_KEY"),
    ("RPV5-JN01", b'{"n":NaN}', "E_NONFINITE"),
    ("RPV5-JN02", b'{"n":Infinity}', "E_NONFINITE"),
    ("RPV5-JN03", b'{"n":1e9999}', "E_NONFINITE"),
    ("RPV5-JU01", '{"id":"e\u0301"}'.encode(), "E_UNICODE_NFC"),
    ("RPV5-JX01", b'{"a":', "E_JSON"),
    ("RPV5-JX02", b'\xff', "E_UTF8"),
]


def source_bytes() -> bytes:
    st = os.lstat(__file__)
    if not stat.S_ISREG(st.st_mode) or stat.S_ISLNK(st.st_mode) or stat.S_IMODE(st.st_mode) not in (0o644, 0o755):
        raise Reject("E_SOURCE_FILE")
    fd = os.open(__file__, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        if os.fstat(fd).st_size > MAX_INPUT_BYTES:
            raise Reject("E_SOURCE_LIMIT")
        raw = os.read(fd, MAX_INPUT_BYTES + 1)
    finally:
        os.close(fd)
    if len(raw) > MAX_INPUT_BYTES:
        raise Reject("E_SOURCE_LIMIT")
    return raw


def matrix_object(source_sha: str) -> dict:
    return {
        "attacks": [{"expected": e, "finding": f, "id": p.replace("C77-V4-F", "RPV5-A"), "operator": o, "regression_for": p, "surface": s} for p, s, o, e, f in ATTACK_SPECS],
        "controls": CONTROL_SPECS,
        "evaluator": {"git_blob": git_blob(source_bytes()), "sha256": source_sha},
        "limits": copy.deepcopy(LIMITS),
        "parser_negatives": [{"expected": e, "id": i, "raw_b64u": b64u(raw), "raw_bytes": len(raw), "raw_sha256": sha(raw)} for i, raw, e in PARSER_SPECS],
        "schema_version": MATRIX_VERSION,
        "source": copy.deepcopy(SOURCE),
    }


def matrix_bytes(source_sha: str) -> bytes:
    return canonical(matrix_object(source_sha)) + b"\n"


def validate_matrix(raw: bytes, source_sha: str) -> dict:
    expected = matrix_bytes(source_sha)
    if raw != expected:
        raise Reject("E_MATRIX_CLOSED_UNIVERSE")
    obj = strict_loads(raw)
    ids = [x["id"] for g in (obj["controls"], obj["attacks"], obj["parser_negatives"]) for x in g]
    if len(ids) != len(set(ids)):
        raise Reject("E_MATRIX_CLOSED_UNIVERSE")
    return obj


def replace_record(packet: dict, rid: str, new_record: dict) -> None:
    packet["records"] = [new_record if r["id"] == rid else r for r in packet["records"]]
    packet["records"].sort(key=lambda x: x["id"])


def mutate_packet(source_sha: str, operator: str) -> bytes:
    packet = make_packet(source_sha, 1)
    by = {r["id"]: r for r in packet["records"]}
    if operator == "ADD_UNUSED_RECORD":
        extra = record("unused-authority-result", "AUTHORITY_RESULT", {"decision": "PASS"})
        packet["records"].append(extra); packet["records"].sort(key=lambda x: x["id"]); packet["manifest_record_ids"] = [r["id"] for r in packet["records"]]
    elif operator == "WRONG_OPERATION_KIND":
        by["signed-operation"]["kind"] = "OPERATIONAL_ACCEPTANCE"
    elif operator == "WRONG_REVIEW_KIND":
        by["review-safety"]["kind"] = "OPERATIONAL_SAFETY_CERTIFICATE"
    elif operator == "ROOT_EXTRA_FIELD":
        obj = strict_loads(unb64u(by["authority-root"]["bytes_b64u"])); obj["payload"]["external_authenticated"] = True
        obj = envelope("AUTHORITY_ROOT", "fixture-root", obj["payload"]); replace_record(packet, "authority-root", record("authority-root", "AUTHORITY_ROOT", obj))
    elif operator == "REVIEW_EXTRA_FIELD":
        obj = strict_loads(unb64u(by["review-safety"]["bytes_b64u"])); obj["payload"]["operational_acceptance"] = "PASS"
        obj = envelope("REVIEW_PUBLICATION", "fixture-safety", obj["payload"]); replace_record(packet, "review-safety", record("review-safety", "REVIEW_PUBLICATION", obj))
    elif operator == "NON_DIGEST_REPLAY_ROOT":
        obj = strict_loads(unb64u(by["replay-reserve"]["bytes_b64u"])); obj["payload"]["new_root"] = "x"
        obj = envelope("REPLAY_TRANSITION", "fixture-root", obj["payload"]); replace_record(packet, "replay-reserve", record("replay-reserve", "REPLAY_TRANSITION", obj))
    elif operator == "NONEXISTENT_PROOF_ID":
        obj = strict_loads(unb64u(by["signed-operation"]["bytes_b64u"])); obj["payload"]["proof_ids"][0] = "proof-does-not-exist"
        obj = envelope("SIGNED_OPERATION", "fixture-leaf", obj["payload"]); replace_record(packet, "signed-operation", record("signed-operation", "SIGNED_OPERATION", obj))
    elif operator == "COUNTER_ONLY_REVALIDATION":
        obj = envelope("REVALIDATION", "fixture-root", {"counter": "999"}); replace_record(packet, "revalidation-clock", record("revalidation-clock", "REVALIDATION", obj))
    elif operator == "INVERT_REVIEW_TIME":
        obj = strict_loads(unb64u(by["review-metrology"]["bytes_b64u"])); obj["payload"]["published_at"] = "2026-09-13T00:00:00Z"
        obj = envelope("REVIEW_PUBLICATION", "fixture-metrology", obj["payload"]); replace_record(packet, "review-metrology", record("review-metrology", "REVIEW_PUBLICATION", obj))
    elif operator == "MISMATCH_SIGNER_ID":
        obj = strict_loads(unb64u(by["review-safety"]["bytes_b64u"])); obj["signer_id"] = "fixture-leaf"; obj["key_id"] = "fixture-leaf"
        obj["signature_b64u"] = sign("fixture-safety", {k: obj[k] for k in ("kind", "key_id", "payload", "signer_id")}); replace_record(packet, "review-safety", record("review-safety", "REVIEW_PUBLICATION", obj))
    elif operator == "UNBOUND_RESULT_HASH":
        obj = strict_loads(unb64u(by["review-safety"]["bytes_b64u"])); obj["payload"]["review_result_sha256"] = "0" * 64
        obj = envelope("REVIEW_PUBLICATION", "fixture-safety", obj["payload"]); replace_record(packet, "review-safety", record("review-safety", "REVIEW_PUBLICATION", obj))
    elif operator == "NON_NFC_RECORD_ID":
        packet["manifest_record_ids"].append("e\u0301")
    else:
        raise ValueError(operator)
    return canonical(packet)


def open_root(path: str) -> int:
    st = os.lstat(path)
    if not stat.S_ISDIR(st.st_mode) or stat.S_ISLNK(st.st_mode) or st.st_uid != os.geteuid() or stat.S_IMODE(st.st_mode) != 0o700:
        raise Reject("E_IO_ROOT")
    return os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)


def safe_read(rootfd: int, name: str) -> bytes:
    if not NAME.fullmatch(name):
        raise Reject("E_PATH_NAME")
    try:
        fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=rootfd)
    except OSError as exc:
        raise Reject("E_INPUT_OPEN") from exc
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode) or stat.S_IMODE(st.st_mode) != 0o644 or st.st_size > MAX_INPUT_BYTES:
            raise Reject("E_INPUT_FILE")
        chunks = []
        remaining = MAX_INPUT_BYTES + 1
        while remaining:
            part = os.read(fd, min(65536, remaining))
            if not part:
                break
            chunks.append(part); remaining -= len(part)
        raw = b"".join(chunks)
        if len(raw) > MAX_INPUT_BYTES:
            raise Reject("E_INPUT_LIMIT")
        return raw
    finally:
        os.close(fd)


def safe_write(rootfd: int, name: str, raw: bytes) -> None:
    if not NAME.fullmatch(name) or len(raw) > MAX_OUTPUT_BYTES:
        raise Reject("E_OUTPUT_LIMIT" if len(raw) > MAX_OUTPUT_BYTES else "E_PATH_NAME")
    tmp = f".rpv009-v5-{os.getpid()}-{sha(raw)[:16]}.tmp"
    try:
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=rootfd)
    except OSError as exc:
        raise Reject("E_TEMP_CREATE") from exc
    try:
        view = memoryview(raw)
        while view:
            n = os.write(fd, view); view = view[n:]
        os.fsync(fd); os.fchmod(fd, 0o644)
    finally:
        os.close(fd)
    try:
        os.link(tmp, name, src_dir_fd=rootfd, dst_dir_fd=rootfd, follow_symlinks=False)
        os.fsync(rootfd)
    except FileExistsError as exc:
        raise Reject("E_OUTPUT_EXISTS") from exc
    except OSError as exc:
        raise Reject("E_OUTPUT_COMMIT") from exc
    finally:
        try:
            os.unlink(tmp, dir_fd=rootfd)
        except FileNotFoundError:
            pass


def matrix_attack_raw(source_sha: str, operator: str) -> bytes:
    obj = matrix_object(source_sha)
    if operator == "EMPTY_MATRIX": obj["controls"] = []; obj["attacks"] = []; obj["parser_negatives"] = []
    elif operator == "INCOMPLETE_MATRIX": obj["attacks"] = obj["attacks"][:1]
    elif operator == "SELF_DECLARE_EXPECTATION": obj["parser_negatives"][0]["expected"] = "UNSAFE_ACCEPT"
    elif operator == "TAMPER_PROVENANCE": obj["source"]["operations_commit"] = "0" * 40
    elif operator == "TAMPER_LIMITS": obj["limits"]["external_calls"] = 999
    elif operator == "DUPLICATE_CASE_ID": obj["attacks"][1]["id"] = obj["attacks"][0]["id"]
    elif operator == "UNDEFINED_OPERATOR": obj["attacks"][0]["operator"] = "FORGED_NOOP"
    elif operator == "ADD_PROMOTION_FIELD": obj["promotion"] = "OPERATIONAL_PASS"
    else: raise ValueError(operator)
    return canonical(obj) + b"\n"


def execute(root_path: str, matrix_name: str, receipt_name: str) -> int:
    resource.setrlimit(resource.RLIMIT_CPU, (MAX_CPU_SECONDS, MAX_CPU_SECONDS))
    signal.signal(signal.SIGALRM, lambda _s, _f: (_ for _ in ()).throw(Reject("E_WALL_LIMIT")))
    signal.alarm(MAX_WALL_SECONDS)
    source_raw = source_bytes(); source_sha = sha(source_raw)
    rootfd = open_root(root_path)
    try:
        matrix_raw = safe_read(rootfd, matrix_name)
        matrix = validate_matrix(matrix_raw, source_sha)
        outcomes = []
        control_raws = []
        for spec in matrix["controls"]:
            raw = canonical(make_packet(source_sha, spec["variant"])); control_raws.append(raw)
            try: actual = verify_packet(raw, source_sha)
            except Reject as exc: actual = exc.code
            outcomes.append({"actual": actual, "expected": spec["expected"], "group": "controls", "id": spec["id"], "operator": spec["branch"], "pass": actual == spec["expected"]})
        for spec in matrix["attacks"]:
            surface, operator = spec["surface"], spec["operator"]
            try:
                if surface == "packet": verify_packet(mutate_packet(source_sha, operator), source_sha); actual = "UNSAFE_ACCEPT"
                elif surface == "matrix": validate_matrix(matrix_attack_raw(source_sha, operator), source_sha); actual = "UNSAFE_ACCEPT"
                elif operator == "CONTROL_DIVERSITY": actual = "PASS_CONTROL_DIVERSITY" if len({sha(x) for x in control_raws}) == 12 else "FAIL_CONTROL_DIVERSITY"
                elif operator == "PROOF_RESOLUTION":
                    packet = make_packet(source_sha, 1); ids = {r["id"] for r in packet["records"]}; op = strict_loads(unb64u(next(r for r in packet["records"] if r["id"] == "signed-operation")["bytes_b64u"]))["payload"]
                    actual = "PASS_PROOF_RESOLUTION" if set(op["proof_ids"]).issubset(ids) and len(op["proof_ids"]) == 6 else "FAIL_PROOF_RESOLUTION"
                elif operator == "SYMLINK_OUTPUT":
                    target, link = "symlink-target", "symlink-probe"
                    for n in (target, link):
                        try: os.unlink(n, dir_fd=rootfd)
                        except FileNotFoundError: pass
                    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=rootfd); os.write(fd, b"sentinel"); os.close(fd)
                    os.symlink(target, link, dir_fd=rootfd)
                    try: safe_write(rootfd, link, b"unsafe"); actual = "UNSAFE_ACCEPT"
                    except Reject as exc: actual = exc.code
                    finally:
                        os.unlink(link, dir_fd=rootfd)
                        fd = os.open(target, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=rootfd); sentinel = os.read(fd, 32); os.close(fd); os.unlink(target, dir_fd=rootfd)
                        if sentinel != b"sentinel": actual = "UNSAFE_ACCEPT"
                else: raise ValueError(operator)
            except Reject as exc:
                actual = exc.code
            outcomes.append({"actual": actual, "expected": spec["expected"], "finding": spec["finding"], "group": "attacks", "id": spec["id"], "operator": operator, "pass": actual == spec["expected"]})
        for spec in matrix["parser_negatives"]:
            raw = unb64u(spec["raw_b64u"])
            try: strict_loads(raw); actual = "UNSAFE_ACCEPT"
            except Reject as exc: actual = exc.code
            outcomes.append({"actual": actual, "expected": spec["expected"], "group": "parser_negatives", "id": spec["id"], "operator": "STRICT_PARSE", "pass": actual == spec["expected"]})

        # Separate input-symlink regression: no-follow open must reject before read.
        input_symlink = "input-symlink-probe"
        try: os.unlink(input_symlink, dir_fd=rootfd)
        except FileNotFoundError: pass
        os.symlink(matrix_name, input_symlink, dir_fd=rootfd)
        try: safe_read(rootfd, input_symlink); actual = "UNSAFE_ACCEPT"
        except Reject as exc: actual = exc.code
        finally: os.unlink(input_symlink, dir_fd=rootfd)
        outcomes.append({"actual": actual, "expected": "E_INPUT_OPEN", "group": "io_negatives", "id": "RPV5-IO02", "operator": "SYMLINK_INPUT", "pass": actual == "E_INPUT_OPEN"})
        counts = {
            "attacks": 23, "controls": 12, "external_authority_calls": 0,
            "failed": sum(not x["pass"] for x in outcomes), "false_rejects": sum(x["group"] == "controls" and not x["pass"] for x in outcomes),
            "io_negatives": 1, "operational_executions": 0, "parser_negatives": 8,
            "passed": sum(x["pass"] for x in outcomes), "total": len(outcomes),
            "unsafe_accepts": sum(x["group"] != "controls" and x["actual"] == "UNSAFE_ACCEPT" for x in outcomes),
        }
        receipt = {
            "counts": counts, "created_at": "2026-09-13T14:05:38Z",
            "decision": "PASS_BOUNDED_SYNTHETIC_EVALUATOR_PENDING_INDEPENDENT_SAFETY" if counts["failed"] == counts["unsafe_accepts"] == counts["false_rejects"] == 0 else "FAIL",
            "evaluator": {"bytes": len(source_raw), "git_blob": git_blob(source_raw), "sha256": source_sha},
            "limits": LIMITS, "matrix": {"bytes": len(matrix_raw), "sha256": sha(matrix_raw)}, "outcomes": outcomes,
            "retained_gates": {"RPV-009": "OPEN_BLOCKING_OPERATIONAL", "SYSTEM-SAFETY": "REJECT", "external_authority": "NOT_DEPLOYED_NOT_VERIFIED", "positive_path": "TEST_DOUBLE_ONLY", "source_bodies": "UNAVAILABLE_UNVERIFIED", "phase1": "IN_PROGRESS", "vishnu": "REJECTED", "freeze": "REJECTED", "mahesh": "DIGITAL_ONLY", "capability_certification": "NONE"},
            "runtime_id": RUNTIME_ID, "schema_version": RECEIPT_VERSION,
            "scope": "TEST_ONLY_SYNTHETIC_NO_EXTERNAL_OR_OPERATIONAL_AUTHORITY_EXECUTION", "source": SOURCE, "task_id": TASK_ID,
        }
        safe_write(rootfd, receipt_name, canonical(receipt) + b"\n")
        return 0 if counts["failed"] == 0 else 1
    finally:
        os.close(rootfd); signal.alarm(0)


def emit(root_path: str, name: str) -> None:
    raw = source_bytes(); rootfd = open_root(root_path)
    try: safe_write(rootfd, name, matrix_bytes(sha(raw)))
    finally: os.close(rootfd)


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    emit_p = sub.add_parser("emit-matrix"); emit_p.add_argument("--io-root", required=True); emit_p.add_argument("--output", required=True)
    exec_p = sub.add_parser("execute"); exec_p.add_argument("--io-root", required=True); exec_p.add_argument("--matrix", required=True); exec_p.add_argument("--receipt", required=True)
    args = parser.parse_args()
    if args.command == "emit-matrix": emit(args.io_root, args.output); return 0
    return execute(args.io_root, args.matrix, args.receipt)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Reject as exc:
        print(exc.code, file=os.sys.stderr)
        raise SystemExit(2)
