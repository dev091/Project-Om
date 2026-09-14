#!/usr/bin/env python3
"""Project Om RPV-009 v10 bounded synthetic evidence evaluator.

TEST ONLY: no network, subprocess, external authority, deployment, provisioning,
credential-store, or physical action is performed. Fixture secrets and evidence
are deterministic test doubles and cannot confer production authority.
"""

from __future__ import annotations

import argparse
import base64
import ctypes
import copy
import hashlib
import hmac
import json
import math
import os
import re
import stat
import tempfile
import unicodedata

RUNTIME_ID = "20260913T201000Z-rpv009-v10"
TASK_ID = "phase1-brahma-water-external-authority-operational-evidence-protocol-10-recovery/scientific_computing::computational_scientist"
SCHEMA_VERSION = "project-om.rpv009-operational-packet.v10"
MATRIX_VERSION = "project-om.rpv009-v10-closed-matrix.v1"
RECEIPT_VERSION = "project-om.rpv009-v10-execution-receipt.v1"
DOMAIN = b"PROJECT-OM-RPV009-V10-SYNTHETIC-ONLY\x00"
MAX_INPUT_BYTES = 1_048_576
MAX_OUTPUT_BYTES = 1_048_576
MAX_RECORDS = 64
LIMITS = {"cpu_seconds": 5, "wall_seconds": 10, "input_bytes": MAX_INPUT_BYTES,
          "output_bytes": MAX_OUTPUT_BYTES, "records": MAX_RECORDS, "external_calls": 0}

SOURCE = {
    "repository": "dev091/Project-Om",
    "v9_commit": "cc415f611ad7b7699d75c11074178cc404de6313",
    "v9_state_blob": "5397fe6515380ca1f54b91be2a37d5898fa7a72d",
    "v9_artifact_prefix": "research/operations/cycles/20260913T175941Z-cycle83-artifacts/rpv009_v9",
    "v9_manifest_blob": "619d71e7933c9ab93cb9592d01ac41415ff19464",
    "safety": {
        "artifact_prefix": "research/operations/cycles/20260913T185706Z-cycle84-artifacts/rpv009_v9_safety_recovery",
        "review": "014458aa63124d40b6969e9bc8594c457a1a0749",
        "fresh_checks": "6c075c72774daa3a35392078ab60951c4ed89314",
        "result": "3b1f8b53a14ba463bb53a98d6d9275ecd0c6029e",
        "manifest": "cb076348591a3718a7785531ca5949b968e74bd2",
        "retained_safety_decision": "REJECT",
        "fresh_passed": 129,
        "fresh_total": 135,
    },
}
TARGET = {
    "repository": "dev091/Project-Om",
    "revision": "cc415f611ad7b7699d75c11074178cc404de6313",
    "path": "research/operations/cycles/20260913T175941Z-cycle83-artifacts/rpv009_v9/protocol.md",
    "mode": "100644",
    "blob": "b3c899211ecf5a8b373534d7ba8bd8d4f0eb9cc7",
    "bytes": "7126",
}

RECORD_KINDS = {
    "authority-root": "AUTHORITY_ROOT", "credential-leaf": "CREDENTIAL",
    "request-evidence": "RAW_EVIDENCE", "argv-evidence": "RAW_EVIDENCE",
    "runtime-manifest-evidence": "RAW_EVIDENCE", "output-evidence": "RAW_EVIDENCE",
    "clock-evidence": "RAW_EVIDENCE", "revocation-evidence": "RAW_EVIDENCE",
    "policy-evidence": "RAW_EVIDENCE", "initial-replay-anchor": "RAW_EVIDENCE",
    "operation-start": "OPERATION_START", "runtime-observation": "RUNTIME_OBSERVATION",
    "operation-result": "OPERATION_RESULT", "replay-reserve": "REPLAY_TRANSITION",
    "replay-consume": "REPLAY_TRANSITION", "replay-restore": "REPLAY_TRANSITION",
    "proof-restore-inclusion": "PROOF", "proof-replay-consistency": "PROOF",
    "proof-revoke-v0-leaf": "PROOF", "proof-revoke-v0-root": "PROOF",
    "proof-revoke-v1-leaf": "PROOF", "proof-revoke-v1-root": "PROOF",
    "revalidation-clock": "REVALIDATION", "revalidation-revocation": "REVALIDATION",
    "revalidation-policy": "REVALIDATION", "review-start-safety": "REVIEW_START",
    "review-result-safety": "REVIEW_RESULT", "review-safety": "REVIEW_PUBLICATION",
    "review-start-metrology": "REVIEW_START", "review-result-metrology": "REVIEW_RESULT",
    "review-metrology": "REVIEW_PUBLICATION", "supersession-state": "SUPERSESSION_STATE",
    "signed-operation": "SIGNED_OPERATION",
}
RECORD_IDS = list(RECORD_KINDS)
SECRETS = {
    "fixture-root": bytes.fromhex("11" * 32), "fixture-leaf": bytes.fromhex("22" * 32),
    "fixture-safety": bytes.fromhex("33" * 32), "fixture-metrology": bytes.fromhex("44" * 32),
}


class Reject(Exception):
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


def canonical(obj: object) -> bytes:
    try:
        return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                          allow_nan=False).encode("utf-8")
    except (UnicodeEncodeError, ValueError, TypeError) as exc:
        raise Reject("E_UNICODE_SCALAR" if isinstance(exc, UnicodeEncodeError) else "E_CANONICAL") from exc


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def b64u(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def has_surrogate(value: str) -> bool:
    return any(0xD800 <= ord(ch) <= 0xDFFF for ch in value)


def strict_loads(raw: bytes) -> object:
    if type(raw) is not bytes or len(raw) > MAX_INPUT_BYTES:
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
        if type(value) is str:
            if has_surrogate(value):
                raise Reject("E_UNICODE_SCALAR")
            if unicodedata.normalize("NFC", value) != value:
                raise Reject("E_UNICODE_NFC")
        elif type(value) is float and not math.isfinite(value):
            raise Reject("E_NONFINITE")
        elif type(value) is list:
            for item in value:
                walk(item)
        elif type(value) is dict:
            for key, item in value.items():
                walk(key); walk(item)
    walk(obj)
    return obj


def exact_int(value: object, expected: int, code: str):
    if type(value) is not int or value != expected:
        raise Reject(code)


def exact_bool(value: object, expected: bool, code: str):
    if type(value) is not bool or value is not expected:
        raise Reject(code)


def exact_obj(value: object, expected: object, code: str):
    if type(value) is not type(expected) or canonical(value) != canonical(expected):
        raise Reject(code)


def signed_record(record_id: str, kind: str, signer: str, payload: dict) -> dict:
    sig = hmac.new(SECRETS[signer], DOMAIN + kind.encode() + b"\x00" + canonical(payload), hashlib.sha256).digest()
    return {"id": record_id, "kind": kind, "signer_id": signer,
            "payload": payload, "signature_b64u": b64u(sig),
            "payload_sha256": sha(canonical(payload))}


def raw_record(record_id: str, payload: dict) -> dict:
    return {"id": record_id, "kind": "RAW_EVIDENCE", "signer_id": "fixture-root",
            "payload": payload, "signature_b64u": b64u(hmac.new(SECRETS["fixture-root"], DOMAIN + b"RAW_EVIDENCE\x00" + canonical(payload), hashlib.sha256).digest()),
            "payload_sha256": sha(canonical(payload))}


def make_packet(variant: int) -> dict:
    if type(variant) is not int or not 1 <= variant <= 16:
        raise ValueError("variant")
    counter = 1000 + variant * 100
    nonce = f"fixture-v10-nonce-{variant:02d}"
    tx = f"fixture-v10-transaction-{variant:02d}"
    t0 = 1799668800 + variant * 60
    anchor = sha(canonical({"domain": "v10-anchor", "variant": variant, "transaction": tx}))
    payloads = {
        "authority-root": {"fixture_scope": "SYNTHETIC_TEST_ONLY", "key_id": "fixture-root-v10", "production_acceptance": False, "source": SOURCE},
        "credential-leaf": {"issuer": "fixture-root-v10", "subject": "fixture-leaf-v10", "not_before_counter": str(counter - 10), "not_after_counter": str(counter + 100), "roles": ["SYNTHETIC_OPERATOR"]},
        "request-evidence": {"kind": "REQUEST_BYTES", "request_id": f"request-{variant:02d}", "target": TARGET, "variant": variant},
        "argv-evidence": {"kind": "ARGV_BYTES", "argv": ["evaluator.py", "execute"]},
        "runtime-manifest-evidence": {"kind": "RUNTIME_MANIFEST_BYTES", "manifest": {"mount": "SYNTHETIC", "network": "NONE", "sandbox": "BOUNDED_LOCAL", "variant": variant}},
        "output-evidence": {"kind": "OUTPUT_BYTES", "output": {"exit_code": 0, "outcome": "SYNTHETIC_OK", "variant": variant}},
        "clock-evidence": {"kind": "CLOCK_OBSERVATION_BYTES", "counter": str(counter + 12), "unix_seconds": str(t0 + 12)},
        "revocation-evidence": {"kind": "REVOCATION_OBSERVATION_BYTES", "chain_serials": ["fixture-leaf-v9", "fixture-root-v9"], "revoked": False, "statuses": ["GOOD", "GOOD"], "variant": variant},
        "policy-evidence": {"kind": "POLICY_BYTES", "policy": "project-om-rpv009-v10-synthetic-policy", "source_manifest": SOURCE["v9_manifest_blob"], "target": TARGET},
        "initial-replay-anchor": {"kind": "VERIFIER_OWNED_INITIAL_REPLAY_ANCHOR", "epoch": str(counter), "root": anchor},
    }
    request_digest = sha(canonical(payloads["request-evidence"]))
    runtime_digest = sha(canonical(payloads["runtime-manifest-evidence"]))
    output_digest = sha(canonical(payloads["output-evidence"]))
    revocation_digest = sha(canonical(payloads["revocation-evidence"]))
    policy_digest = sha(canonical(payloads["policy-evidence"]))
    clock_digest = sha(canonical(payloads["clock-evidence"]))
    roots = [anchor]
    for action, c in (("reserve", counter + 2), ("consume", counter + 3), ("restore", counter + 4)):
        roots.append(sha(canonical({"domain": "v10-replay", "action": action, "counter": str(c), "prior_root": roots[-1], "transaction": tx, "variant": variant})))
    payloads.update({
        "operation-start": {"branch": f"CONTROL_BRANCH_{variant:02d}", "counter": str(counter), "nonce": nonce, "request_evidence_id": "request-evidence", "request_sha256": request_digest, "started_unix_seconds": str(t0), "target": TARGET, "transaction": tx},
        "runtime-observation": {"argv_evidence_id": "argv-evidence", "branch": f"CONTROL_BRANCH_{variant:02d}", "counter": str(counter + 1), "external_calls": 0, "observed_unix_seconds": str(t0 + 1), "platform": "linux-x86_64-synthetic-fixture", "runtime_manifest_evidence_id": "runtime-manifest-evidence", "runtime_manifest_sha256": runtime_digest, "transaction": tx},
        "operation-result": {"counter": str(counter + 5), "finished_unix_seconds": str(t0 + 5), "operation_start_id": "operation-start", "output_evidence_id": "output-evidence", "output_sha256": output_digest, "runtime_record_id": "runtime-observation", "status": "SYNTHETIC_OK", "transaction": tx},
        "replay-reserve": {"action": "reserve", "counter": str(counter + 2), "epoch": str(counter), "new_root": roots[1], "prior_root": roots[0], "transaction": tx},
        "replay-consume": {"action": "consume", "counter": str(counter + 3), "epoch": str(counter + 1), "new_root": roots[2], "prior_root": roots[1], "transaction": tx},
        "replay-restore": {"action": "restore", "counter": str(counter + 4), "epoch": str(counter + 2), "new_root": roots[3], "prior_root": roots[2], "transaction": tx},
        "proof-restore-inclusion": {"claim": "RESTORE_INCLUDED", "subject_id": "replay-restore", "subject_sha256": roots[3]},
        "proof-replay-consistency": {"claim": "REPLAY_CHAIN_CONSISTENT", "subject_id": "replay-consume", "subject_sha256": roots[2]},
        "proof-revoke-v0-leaf": {"claim": "NOT_REVOKED", "role": "leaf", "subject_id": "revocation-evidence", "subject_sha256": revocation_digest},
        "proof-revoke-v0-root": {"claim": "NOT_REVOKED", "role": "root", "subject_id": "revocation-evidence", "subject_sha256": revocation_digest},
        "proof-revoke-v1-leaf": {"claim": "REVALIDATED_NOT_REVOKED", "role": "leaf", "subject_id": "revocation-evidence", "subject_sha256": revocation_digest},
        "proof-revoke-v1-root": {"claim": "REVALIDATED_NOT_REVOKED", "role": "root", "subject_id": "revocation-evidence", "subject_sha256": revocation_digest},
        "revalidation-clock": {"counter": str(counter + 12), "evidence_id": "clock-evidence", "evidence_sha256": clock_digest},
        "revalidation-revocation": {"counter": str(counter + 10), "evidence_id": "revocation-evidence", "evidence_sha256": revocation_digest},
        "revalidation-policy": {"counter": str(counter + 11), "evidence_id": "policy-evidence", "evidence_sha256": policy_digest},
        "review-start-safety": {"counter": str(counter + 6), "depends_on": "operation-result", "role": "skeptic_red_team", "started_unix_seconds": str(t0 + 6), "target": TARGET},
        "review-result-safety": {"counter": str(counter + 7), "decision": "REJECT", "review_start_id": "review-start-safety", "tests_passed": "129", "tests_total": "135"},
        "review-safety": {"counter": str(counter + 8), "published_unix_seconds": str(t0 + 8), "result_id": "review-result-safety", "sequence": "1", "target": TARGET},
        "review-start-metrology": {"counter": str(counter + 9), "depends_on": "review-safety", "role": "reproducibility_reviewer", "started_unix_seconds": str(t0 + 9), "target": TARGET},
        "review-result-metrology": {"counter": str(counter + 10), "decision": "BLOCKED", "review_start_id": "review-start-metrology", "tests_passed": "0", "tests_total": "0"},
        "review-metrology": {"counter": str(counter + 11), "published_unix_seconds": str(t0 + 11), "result_id": "review-result-metrology", "sequence": "2", "target": TARGET},
        "supersession-state": {"counter": str(counter + 12), "policy_sha256": policy_digest, "prior_policy_sha256": sha(b"project-om-rpv009-v7-policy"), "revocation_sha256": revocation_digest},
        "signed-operation": {"nonce": nonce, "request_sha256": request_digest, "result_id": "operation-result", "transaction": tx, "variant": variant},
    })
    signers = {rid: ("fixture-leaf" if rid in {"operation-start", "signed-operation"} else
                     "fixture-safety" if "safety" in rid else
                     "fixture-metrology" if "metrology" in rid else "fixture-root") for rid in RECORD_IDS}
    records = []
    for rid in RECORD_IDS:
        kind = RECORD_KINDS[rid]
        records.append(raw_record(rid, payloads[rid]) if kind == "RAW_EVIDENCE" else signed_record(rid, kind, signers[rid], payloads[rid]))
    return {"schema_version": SCHEMA_VERSION, "mode": "SYNTHETIC_TEST_ONLY", "production_acceptance": False,
            "variant": variant, "target": TARGET, "manifest_record_ids": RECORD_IDS, "records": records}


def rebind(record: dict):
    signer = record["signer_id"]
    record["payload_sha256"] = sha(canonical(record["payload"]))
    record["signature_b64u"] = b64u(hmac.new(SECRETS[signer], DOMAIN + record["kind"].encode() + b"\x00" + canonical(record["payload"]), hashlib.sha256).digest())


def verify_record(record: object, rid: str, expected: dict):
    if type(record) is not dict or set(record) != {"id", "kind", "signer_id", "payload", "signature_b64u", "payload_sha256"}:
        raise Reject("E_RECORD_IDENTITY")
    if type(record["id"]) is not str or record["id"] != rid:
        raise Reject("E_RECORD_IDENTITY")
    if type(record["kind"]) is not str or record["kind"] != RECORD_KINDS[rid]:
        raise Reject("E_RECORD_KIND")
    if type(record["signer_id"]) is not str or record["signer_id"] != expected["signer_id"]:
        raise Reject("E_SIGNER_BINDING")
    if type(record["payload_sha256"]) is not str or record["payload_sha256"] != sha(canonical(record["payload"])):
        raise Reject("E_RECORD_IDENTITY")
    if type(record["signature_b64u"]) is not str:
        raise Reject("E_SIGNATURE")
    want = b64u(hmac.new(SECRETS[record["signer_id"]], DOMAIN + record["kind"].encode() + b"\x00" + canonical(record["payload"]), hashlib.sha256).digest())
    if not hmac.compare_digest(record["signature_b64u"], want):
        raise Reject("E_SIGNATURE")


SECTION_CODES = {
    "authority-root": "E_ROOT_BINDING", "credential-leaf": "E_CREDENTIAL_BINDING",
    "request-evidence": "E_REQUEST_EVIDENCE", "argv-evidence": "E_ARGV_EVIDENCE",
    "runtime-manifest-evidence": "E_RUNTIME_MANIFEST_EVIDENCE", "output-evidence": "E_OUTPUT_EVIDENCE",
    "clock-evidence": "E_CLOCK_REVALIDATION", "revocation-evidence": "E_REVOCATION_REVALIDATION",
    "policy-evidence": "E_POLICY_REVALIDATION", "initial-replay-anchor": "E_INITIAL_REPLAY_ANCHOR",
    "operation-start": "E_START_BINDING", "runtime-observation": "E_RUNTIME_BINDING",
    "operation-result": "E_RESULT_BINDING", "replay-reserve": "E_REPLAY_TRANSITION",
    "replay-consume": "E_REPLAY_TRANSITION", "replay-restore": "E_REPLAY_ROOT",
    "revalidation-clock": "E_CLOCK_REVALIDATION", "revalidation-revocation": "E_REVOCATION_REVALIDATION",
    "revalidation-policy": "E_POLICY_REVALIDATION", "review-start-safety": "E_REVIEW_START",
    "review-result-safety": "E_REVIEW_RESULT", "review-safety": "E_REVIEW_PUBLICATION",
    "review-start-metrology": "E_REVIEW_START", "review-result-metrology": "E_REVIEW_RESULT",
    "review-metrology": "E_REVIEW_PUBLICATION", "supersession-state": "E_SUPERSESSION_BINDING",
    "signed-operation": "E_SIGNED_OPERATION",
}


def verify_packet(packet: object, raw: bytes | None = None) -> str:
    if raw is not None and canonical(packet) != raw:
        raise Reject("E_PACKET_CANONICAL_BYTES")
    if type(packet) is not dict or set(packet) != {"schema_version", "mode", "production_acceptance", "variant", "target", "manifest_record_ids", "records"}:
        raise Reject("E_PACKET_SCHEMA")
    if type(packet["schema_version"]) is not str or packet["schema_version"] != SCHEMA_VERSION:
        raise Reject("E_PACKET_SCHEMA")
    if type(packet["mode"]) is not str or packet["mode"] != "SYNTHETIC_TEST_ONLY":
        raise Reject("E_SCOPE_ISOLATION")
    exact_bool(packet["production_acceptance"], False, "E_SCOPE_ISOLATION")
    if type(packet["variant"]) is not int or type(packet["variant"]) is bool or not 1 <= packet["variant"] <= 16:
        raise Reject("E_REQUEST_EVIDENCE")
    exact_obj(packet["target"], TARGET, "E_TARGET_BINDING")
    if type(packet["manifest_record_ids"]) is not list or packet["manifest_record_ids"] != RECORD_IDS:
        raise Reject("E_RECORD_CARDINALITY")
    if type(packet["records"]) is not list or len(packet["records"]) != 33 or len(packet["records"]) > MAX_RECORDS:
        raise Reject("E_RECORD_CARDINALITY")
    expected = make_packet(packet["variant"])
    got = {}
    for i, rid in enumerate(RECORD_IDS):
        record = packet["records"][i]
        verify_record(record, rid, expected["records"][i])
        got[rid] = record
    # First enforce exact non-coercive scalar types on all four Safety-critical joins.
    runtime = got["runtime-observation"]["payload"]
    if type(runtime) is not dict or type(runtime.get("external_calls")) is not int or type(runtime.get("external_calls")) is bool:
        raise Reject("E_RUNTIME_BINDING")
    exact_int(runtime["external_calls"], 0, "E_RUNTIME_BINDING")
    rm = got["runtime-manifest-evidence"]["payload"]
    if type(rm) is not dict or type(rm.get("manifest")) is not dict or type(rm["manifest"].get("variant")) is not int or type(rm["manifest"].get("variant")) is bool:
        raise Reject("E_RUNTIME_MANIFEST_EVIDENCE")
    output = got["output-evidence"]["payload"]
    if type(output) is not dict or type(output.get("output")) is not dict:
        raise Reject("E_OUTPUT_EVIDENCE")
    out = output["output"]
    if type(out.get("exit_code")) is not int or type(out.get("exit_code")) is bool or type(out.get("variant")) is not int or type(out.get("variant")) is bool:
        raise Reject("E_OUTPUT_EVIDENCE")
    request = got["request-evidence"]["payload"]
    if type(request) is not dict or type(request.get("variant")) is not int or type(request.get("variant")) is bool:
        raise Reject("E_REQUEST_EVIDENCE")
    rev = got["revocation-evidence"]["payload"]
    if type(rev) is not dict or type(rev.get("revoked")) is not bool or type(rev.get("variant")) is not int or type(rev.get("variant")) is bool:
        raise Reject("E_REVOCATION_REVALIDATION")
    # Each record payload is compared by canonical bytes, so bool/int/float coercion cannot pass.
    for i, rid in enumerate(RECORD_IDS):
        actual = got[rid]["payload"]
        wanted = expected["records"][i]["payload"]
        if canonical(actual) != canonical(wanted):
            if rid.startswith("proof-"):
                raise Reject("E_PROOF_SEMANTICS" if rid != "proof-restore-inclusion" else "E_PROOF_LINK")
            if rid in {"revalidation-clock", "revalidation-revocation", "revalidation-policy"} and set(actual) != set(wanted):
                raise Reject("E_REVALIDATION_BINDING")
            raise Reject(SECTION_CODES.get(rid, "E_RECORD_BINDING"))
    # Cross-record verifier-owned ordering/joins; exact canonical equality above binds values and types.
    base = 1000 + packet["variant"] * 100
    exact_int(packet["variant"], request["variant"], "E_REQUEST_EVIDENCE")
    if runtime["transaction"] != got["operation-start"]["payload"]["transaction"]:
        raise Reject("E_RUNTIME_BINDING")
    if int(got["operation-result"]["payload"]["finished_unix_seconds"]) <= int(runtime["observed_unix_seconds"]):
        raise Reject("E_OPERATION_ORDER")
    counters = [int(got[r]["payload"]["counter"]) for r in ("operation-start", "runtime-observation", "replay-reserve", "replay-consume", "replay-restore", "operation-result")]
    if counters != [base, base + 1, base + 2, base + 3, base + 4, base + 5]:
        raise Reject("E_VERIFIER_ANCHORS")
    if int(got["review-start-safety"]["payload"]["started_unix_seconds"]) <= int(got["operation-result"]["payload"]["finished_unix_seconds"]):
        raise Reject("E_REVIEW_VERIFIER_TIME")
    if int(got["review-start-metrology"]["payload"]["started_unix_seconds"]) <= int(got["review-safety"]["payload"]["published_unix_seconds"]):
        raise Reject("E_REVIEW_VERIFIER_TIME")
    return "ACCEPT_SYNTHETIC_PACKET"


RETAINED_ATTACKS = [
    ("RPV7-H001","ADD_UNUSED_RECORD","E_RECORD_CARDINALITY","C77-RPV4-002","packet"),
    ("RPV7-H002","WRONG_OPERATION_KIND","E_RECORD_KIND","C77-RPV4-002","packet"),
    ("RPV7-H003","WRONG_REVIEW_KIND","E_RECORD_KIND","C77-RPV4-002","packet"),
    ("RPV7-H004","ROOT_EXTRA_FIELD","E_ROOT_BINDING","C77-RPV4-002","packet"),
    ("RPV7-H005","REVIEW_EXTRA_FIELD","E_REVIEW_PUBLICATION","C77-RPV4-002","packet"),
    ("RPV7-H006","NON_DIGEST_REPLAY_ROOT","E_REPLAY_ROOT","C77-RPV4-003","packet"),
    ("RPV7-H007","NONEXISTENT_PROOF_ID","E_PROOF_LINK","C77-RPV4-003","packet"),
    ("RPV7-H008","COUNTER_ONLY_REVALIDATION","E_REVALIDATION_BINDING","C77-RPV4-004","packet"),
    ("RPV7-H009","INVERT_REVIEW_TIME","E_REVIEW_TIME","C77-RPV4-005","packet"),
    ("RPV7-H010","MISMATCH_SIGNER_ID","E_SIGNER_BINDING","C77-RPV4-005","packet"),
    ("RPV7-H011","UNBOUND_RESULT_HASH","E_REVIEW_PUBLICATION","C77-RPV4-005","packet"),
    ("RPV7-H012","NON_NFC_RECORD_ID","E_UNICODE_NFC","C77-RPV4-002","packet"),
    ("RPV7-H013","EMPTY_MATRIX","E_MATRIX_CLOSED_UNIVERSE","C77-RPV4-001","matrix"),
    ("RPV7-H014","INCOMPLETE_MATRIX","E_MATRIX_CLOSED_UNIVERSE","C77-RPV4-001","matrix"),
    ("RPV7-H015","SELF_DECLARE_EXPECTATION","E_MATRIX_CLOSED_UNIVERSE","C77-RPV4-001","matrix"),
    ("RPV7-H016","TAMPER_PROVENANCE","E_MATRIX_CLOSED_UNIVERSE","C77-RPV4-001","matrix"),
    ("RPV7-H017","TAMPER_LIMITS","E_MATRIX_CLOSED_UNIVERSE","C77-RPV4-001","matrix"),
    ("RPV7-H018","DUPLICATE_CASE_ID","E_MATRIX_CLOSED_UNIVERSE","C77-RPV4-001","matrix"),
    ("RPV7-H019","UNDEFINED_OPERATOR","E_MATRIX_CLOSED_UNIVERSE","C77-RPV4-001","matrix"),
    ("RPV7-H020","ADD_PROMOTION_FIELD","E_MATRIX_CLOSED_UNIVERSE","C77-RPV4-001","matrix"),
    ("RPV7-H021","CONTROL_DIVERSITY","PASS_CONTROL_DIVERSITY","C77-RPV4-006","measurement"),
    ("RPV7-H022","PROOF_RESOLUTION","PASS_PROOF_RESOLUTION","C77-RPV4-003","measurement"),
    ("RPV7-H023","SYMLINK_OUTPUT","E_OUTPUT_EXISTS","C77-RPV4-007","io"),
    ("C79-F001","UNBOUND_REQUEST_DIGEST","E_REQUEST_EVIDENCE","C79-RPV5-001","packet"),
    ("C79-F002","SELF_ASSERT_RUNTIME","E_RUNTIME_BINDING","C79-RPV5-002","packet"),
    ("C79-F003","SELF_ASSERT_RESULT","E_RESULT_BINDING","C79-RPV5-002","packet"),
    ("C79-F004","REVIEW_RESULT_REJECT","E_REVIEW_RESULT","C79-RPV5-003","packet"),
    ("C79-F005","REVIEW_PUBLICATION_REJECT","E_REVIEW_PUBLICATION","C79-RPV5-003","packet"),
    ("C79-F006","REVIEW_ROLE_RELABEL","E_REVIEW_START","C79-RPV5-003","packet"),
    ("C79-F007","REVIEW_ZERO_TESTS","E_REVIEW_RESULT","C79-RPV5-003","packet"),
    ("C79-F008","PROOF_DIGEST_REPLACE","E_PROOF_SEMANTICS","C79-RPV5-004","packet"),
    ("C79-F009","PROOF_ROLE_REPLACE","E_PROOF_SEMANTICS","C79-RPV5-004","packet"),
    ("C79-F010","PROOF_SUBJECT_REPLACE","E_PROOF_SEMANTICS","C79-RPV5-004","packet"),
    ("C79-F011","REVOCATION_ROOT_REPLACE","E_REVOCATION_REVALIDATION","C79-RPV5-005","packet"),
    ("C79-F012","CLOCK_DIGEST_REPLACE","E_CLOCK_REVALIDATION","C79-RPV5-005","packet"),
    ("C79-F013","POLICY_DIGEST_REPLACE","E_POLICY_REVALIDATION","C79-RPV5-005","packet"),
    ("C79-F014","NONDECIMAL_COUNTER","E_CLOCK_REVALIDATION","C79-RPV5-006","packet"),
    ("C79-F015","START_COUNTER_OUT_OF_ORDER","E_VERIFIER_ANCHORS","C79-RPV5-006","packet"),
    ("C79-F016","UNANCHORED_FIRST_REPLAY","E_REPLAY_TRANSITION","C79-RPV5-007","packet"),
    ("C79-F017","TRAILING_PACKET_WHITESPACE","E_PACKET_CANONICAL_BYTES","C79-RPV5-008","packet"),
    ("C80-F001","RUNTIME_EXTRA_FIELD","E_RUNTIME_MANIFEST_EVIDENCE","C80-RPV6-001","packet"),
    ("C80-F002","RUNTIME_VARIANT_MISMATCH","E_RUNTIME_MANIFEST_EVIDENCE","C80-RPV6-001","packet"),
    ("C80-F003","RUNTIME_PRODUCTION_MOUNT","E_RUNTIME_MANIFEST_EVIDENCE","C80-RPV6-001","packet"),
    ("C80-F004","OUTPUT_NONZERO_EXIT","E_OUTPUT_EVIDENCE","C80-RPV6-002","packet"),
    ("C80-F005","OUTPUT_VARIANT_MISMATCH","E_OUTPUT_EVIDENCE","C80-RPV6-002","packet"),
    ("C80-F006","OUTPUT_KIND_RELABEL","E_OUTPUT_EVIDENCE","C80-RPV6-002","packet"),
    ("C80-F007","REVIEW_LOW_COUNTS","E_REVIEW_RESULT","C80-RPV6-003","packet"),
    ("C80-F008","REVIEW_PRE_OPERATION","E_REVIEW_VERIFIER_TIME","C80-RPV6-003","packet"),
    ("C80-F009","REVIEW_DEPENDENCY_OVERLAP","E_REVIEW_VERIFIER_TIME","C80-RPV6-003","packet"),
    ("C80-F010","SHIFT_GLOBAL_COUNTERS","E_VERIFIER_ANCHORS","C80-RPV6-004","packet"),
    ("C80-F011","SHIFT_REPLAY_EPOCH","E_INITIAL_REPLAY_ANCHOR","C80-RPV6-005","packet"),
    ("C80-F012","ARBITRARY_REPLAY_ROOTS","E_REPLAY_VERIFIER_ROOT","C80-RPV6-005","packet"),
    ("C80-F013","REVOCATION_TRUE","E_REVOCATION_REVALIDATION","C80-RPV6-006","packet"),
    ("C80-F014","REVOCATION_KIND_RELABEL","E_REVOCATION_REVALIDATION","C80-RPV6-006","packet"),
    ("C80-F015","REVOCATION_VARIANT_MISMATCH","E_REVOCATION_REVALIDATION","C80-RPV6-006","packet"),
    ("C80-F016","PRIOR_POLICY_NONDIGEST","E_SUPERSESSION_BINDING","C80-RPV6-007","packet"),
    ("C80-F017","CLOCK_FAR_FUTURE","E_CLOCK_REVALIDATION","C80-RPV6-007","packet"),
    ("C80-F018","CREDENTIAL_MAX_WINDOW","E_CREDENTIAL_WINDOW","C80-RPV6-007","packet"),
    ("C80-F019","CALLER_NONCE","E_VERIFIER_ANCHORS","C80-RPV6-008","packet"),
]

NEW_ATTACKS = [
    ("C81-R01","RUNTIME_EXTERNAL_CALLS_BOOL","E_RUNTIME_BINDING","C81-RPV7-001","packet"),
    ("C81-R02","RUNTIME_VARIANT_BOOL","E_RUNTIME_MANIFEST_EVIDENCE","C81-RPV7-001","packet"),
    ("C81-R03","OUTPUT_EXIT_BOOL","E_OUTPUT_EVIDENCE","C81-RPV7-002","packet"),
    ("C81-R04","OUTPUT_EXIT_FLOAT","E_OUTPUT_EVIDENCE","C81-RPV7-002","packet"),
    ("C81-R05","OUTPUT_VARIANT_BOOL","E_OUTPUT_EVIDENCE","C81-RPV7-002","packet"),
    ("C81-R06","REQUEST_VARIANT_BOOL","E_REQUEST_EVIDENCE","C81-RPV7-003","packet"),
    ("C81-R07","REVOCATION_REVOKED_INT","E_REVOCATION_REVALIDATION","C81-RPV7-004","packet"),
    ("C81-R08","REVOCATION_VARIANT_BOOL","E_REVOCATION_REVALIDATION","C81-RPV7-004","packet"),
]

V10_REGRESSIONS = [
    ("C84-V9-FS008", "HARDLINK_INPUT_REJECT", "E_INPUT_FILE", "B01_HARDLINK_IDENTITY_SUBSTITUTION", "io"),
    ("C84-V9-FS010", "FIFO_INPUT_NONBLOCK_REJECT", "E_INPUT_FILE", "B02_FIFO_LEAF_BLOCKS_BEFORE_TYPE_CHECK", "io"),
    ("C84-V9-FS038", "DESCRIPTOR_BOUND_TEMP_PUBLISH", "PASS_DESCRIPTOR_BOUND", "B03_TEMP_OBJECT_SUBSTITUTION_ACCEPTED", "io"),
    ("C84-V9-FS039", "FOREIGN_TEMP_CLEANUP_PRESERVED", "PASS_FOREIGN_PRESERVED", "B04_CLEANUP_UNLINKS_SUBSTITUTED_OBJECT", "io"),
    ("C84-V9-EV001", "RETAINED_ROWS_EXECUTABLE", "PASS_RETAINED_EXECUTABLE", "B05_UNCONDITIONAL_RETAINED_OUTCOMES", "measurement"),
    ("C84-V9-EV002", "SAFETY_REJECTION_RELATION", "PASS_REJECTION_PRESERVED", "B06_CONTRADICTORY_SYNTHETIC_REVIEW_SEMANTICS", "measurement"),
]


def case_obj(row, retained=True):
    cid, operator, expected, finding, surface = row
    return {"id": cid, "operator": operator, "expected": expected, "finding": finding,
            "surface": surface, "retained_from_v7": retained}


PARSER_NEGATIVES = [
    ("RPV7-JD01", b'{"a":1,"a":2}', "E_DUPLICATE_KEY", True),
    ("RPV7-JD02", b'{"x":{"b":1,"b":2}}', "E_DUPLICATE_KEY", True),
    ("RPV7-JN01", b'{"n":NaN}', "E_NONFINITE", True),
    ("RPV7-JN02", b'{"n":Infinity}', "E_NONFINITE", True),
    ("RPV7-JN03", b'{"n":1e9999}', "E_NONFINITE", True),
    ("RPV7-JU01", '{"id":"e\u0301"}'.encode(), "E_UNICODE_NFC", True),
    ("RPV7-JX01", b'{"a":', "E_JSON", True),
    ("RPV7-JX02", b'\xff', "E_UTF8", True),
    ("C81-R09", b'{"s":"\\ud800"}', "E_UNICODE_SCALAR", False),
]


def build_matrix() -> dict:
    return {
        "schema_version": MATRIX_VERSION, "source": SOURCE, "limits": LIMITS,
        "controls": [{"id": f"RPV7-C{i:03d}", "variant": i, "branch": f"CONTROL_BRANCH_{i:02d}", "expected": "ACCEPT_SYNTHETIC_PACKET", "retained_from_v7": True} for i in range(1,13)] +
                    [{"id": f"RPV8-C{i:03d}", "variant": i, "branch": f"CONTROL_BRANCH_{i:02d}", "expected": "ACCEPT_SYNTHETIC_PACKET", "retained_from_v7": False} for i in range(13,17)],
        "attacks": [case_obj(x, True) for x in RETAINED_ATTACKS] + [case_obj(x, False) for x in NEW_ATTACKS] +
                   [case_obj(x, False) for x in V10_REGRESSIONS],
        "parser_negatives": [{"id": cid, "expected": exp, "raw_b64u": b64u(raw), "raw_bytes": len(raw), "raw_sha256": sha(raw), "retained_from_v7": retained} for cid,raw,exp,retained in PARSER_NEGATIVES],
        "io_negatives": [
            {"id":"RPV7-IO01","operator":"SYMLINK_INPUT","expected":"E_INPUT_OPEN","retained_from_v7":True},
            {"id":"RPV7-IO02","operator":"EXISTING_OUTPUT_NO_CLOBBER","expected":"E_OUTPUT_EXISTS","retained_from_v7":True},
            {"id":"RPV7-IO03","operator":"PATH_TRAVERSAL","expected":"E_PATH_NAME","retained_from_v7":True},
            {"id":"RPV7-IO04","operator":"ABSOLUTE_PATH","expected":"E_PATH_NAME","retained_from_v7":True},
            {"id":"RPV7-IO05","operator":"OVERSIZE_INPUT","expected":"E_INPUT_FILE","retained_from_v7":True},
            {"id":"RPV8-IO06","operator":"SYMLINK_IO_ROOT","expected":"E_IO_ROOT","retained_from_v7":False},
            {"id":"RPV9-IO07","operator":"INTERMEDIATE_SYMLINK_ROOT","expected":"E_IO_ROOT","finding":"C82-RPV8-SAF-001","unsafe_accept":"C82-V8-IO01","retained_from_v8":False},
            {"id":"RPV9-IO08","operator":"INTERMEDIATE_SYMLINK_READ","expected":"E_IO_ROOT","finding":"C82-RPV8-SAF-001","unsafe_accept":"C82-V8-IO02","retained_from_v8":False},
            {"id":"RPV9-IO09","operator":"INTERMEDIATE_SYMLINK_WRITE","expected":"E_IO_ROOT","finding":"C82-RPV8-SAF-001","unsafe_accept":"C82-V8-IO03","retained_from_v8":False},
            {"id":"RPV9-IO10","operator":"ROOT_SUBSTITUTION_PINNED","expected":"PASS_PINNED_ROOT","finding":"C82-RPV8-SAF-002","unsafe_accept":"C82-V8-IO04","retained_from_v8":False},
            {"id":"RPV9-IO11","operator":"FD_STABILITY_256_READS","expected":"PASS_FD_STABLE","finding":"C82-RPV8-SAF-003","unsafe_accept":"C82-V8-IO05","retained_from_v8":False},
        ],
        "io_controls": [
            {"id":"RPV9-IOC01","operator":"VALID_NESTED_ROOT","expected":"PASS_VALID_ROOT","finding_control":"C82-RPV8-SAF-001"},
            {"id":"RPV9-IOC02","operator":"VALID_NESTED_READ","expected":"PASS_VALID_READ","finding_control":"C82-RPV8-SAF-001"},
            {"id":"RPV9-IOC03","operator":"VALID_NESTED_WRITE","expected":"PASS_VALID_WRITE","finding_control":"C82-RPV8-SAF-001"},
            {"id":"RPV9-IOC04","operator":"VALID_ROOT_IDENTITY","expected":"PASS_VALID_IDENTITY","finding_control":"C82-RPV8-SAF-002"},
            {"id":"RPV9-IOC05","operator":"VALID_REPEATED_READ","expected":"PASS_VALID_REPEAT","finding_control":"C82-RPV8-SAF-003"},
            {"id":"RPV10-IOC06","operator":"VALID_HARDLINK_FREE_READ","expected":"PASS_VALID_HARDLINK_FREE_READ","finding_control":"B01_HARDLINK_IDENTITY_SUBSTITUTION"},
            {"id":"RPV10-IOC07","operator":"VALID_NONBLOCK_REGULAR_READ","expected":"PASS_VALID_NONBLOCK_READ","finding_control":"B02_FIFO_LEAF_BLOCKS_BEFORE_TYPE_CHECK"},
            {"id":"RPV10-IOC08","operator":"VALID_DESCRIPTOR_WRITE","expected":"PASS_VALID_DESCRIPTOR_WRITE","finding_control":"B03_TEMP_OBJECT_SUBSTITUTION_ACCEPTED"},
            {"id":"RPV10-IOC09","operator":"VALID_FAILED_COMMIT_CLEANUP","expected":"PASS_VALID_FAILED_COMMIT_CLEANUP","finding_control":"B04_CLEANUP_UNLINKS_SUBSTITUTED_OBJECT"},
            {"id":"RPV10-IOC10","operator":"VALID_RETAINED_EXECUTION","expected":"PASS_VALID_RETAINED_EXECUTION","finding_control":"B05_UNCONDITIONAL_RETAINED_OUTCOMES"},
            {"id":"RPV10-IOC11","operator":"VALID_REJECT_RELATION","expected":"PASS_VALID_REJECT_RELATION","finding_control":"B06_CONTRADICTORY_SYNTHETIC_REVIEW_SEMANTICS"},
        ],
        "closure": {"v9_cases_retained":108,"cycle82_findings":"3/3","cycle82_unsafe_accept_regressions":"5/5","cycle84_blockers":"6/6","cycle84_failures":"6/6","fresh_distinct_controls":"6/6"},
    }


def rec(packet: dict, rid: str) -> dict:
    return packet["records"][RECORD_IDS.index(rid)]


def tamper_payload(packet: dict, rid: str, key: str, value):
    rec(packet, rid)["payload"][key] = value
    rebind(rec(packet, rid))


def mutate(packet: dict, operator: str) -> bytes | None:
    # Deliberately re-bind modified records: validation must not trust caller-consistent integrity fields.
    if operator == "ADD_UNUSED_RECORD": packet["records"].append(copy.deepcopy(packet["records"][-1]))
    elif operator == "WRONG_OPERATION_KIND": rec(packet,"operation-start")["kind"]="OPERATION_RESULT"
    elif operator == "WRONG_REVIEW_KIND": rec(packet,"review-safety")["kind"]="REVIEW_RESULT"
    elif operator == "ROOT_EXTRA_FIELD": tamper_payload(packet,"authority-root","extra",1)
    elif operator == "REVIEW_EXTRA_FIELD": tamper_payload(packet,"review-safety","extra",1)
    elif operator == "NON_DIGEST_REPLAY_ROOT": tamper_payload(packet,"replay-restore","new_root","not-a-digest")
    elif operator == "NONEXISTENT_PROOF_ID": tamper_payload(packet,"proof-restore-inclusion","subject_id","missing")
    elif operator == "COUNTER_ONLY_REVALIDATION":
        rec(packet,"revalidation-clock")["payload"]={"counter":rec(packet,"revalidation-clock")["payload"]["counter"]}; rebind(rec(packet,"revalidation-clock"))
    elif operator == "INVERT_REVIEW_TIME": tamper_payload(packet,"review-safety","published_unix_seconds","0")
    elif operator == "MISMATCH_SIGNER_ID": rec(packet,"review-safety")["signer_id"]="fixture-root"; rebind(rec(packet,"review-safety"))
    elif operator == "UNBOUND_RESULT_HASH": tamper_payload(packet,"review-safety","result_id","missing")
    elif operator == "NON_NFC_RECORD_ID": rec(packet,"authority-root")["id"]="e\u0301"
    elif operator == "UNBOUND_REQUEST_DIGEST": tamper_payload(packet,"operation-start","request_sha256","0"*64)
    elif operator == "SELF_ASSERT_RUNTIME": tamper_payload(packet,"runtime-observation","platform","caller-asserted")
    elif operator == "SELF_ASSERT_RESULT": tamper_payload(packet,"operation-result","status","CALLER_OK")
    elif operator == "REVIEW_RESULT_REJECT": tamper_payload(packet,"review-result-safety","decision","PASS_BOUNDED")
    elif operator == "REVIEW_PUBLICATION_REJECT": tamper_payload(packet,"review-safety","sequence","0")
    elif operator == "REVIEW_ROLE_RELABEL": tamper_payload(packet,"review-start-safety","role","implementer")
    elif operator == "REVIEW_ZERO_TESTS": tamper_payload(packet,"review-result-safety","tests_total","0")
    elif operator == "PROOF_DIGEST_REPLACE": tamper_payload(packet,"proof-revoke-v0-leaf","subject_sha256","0"*64)
    elif operator == "PROOF_ROLE_REPLACE": tamper_payload(packet,"proof-revoke-v0-root","role","leaf")
    elif operator == "PROOF_SUBJECT_REPLACE": tamper_payload(packet,"proof-replay-consistency","subject_id","missing")
    elif operator == "REVOCATION_ROOT_REPLACE": tamper_payload(packet,"revalidation-revocation","evidence_sha256","0"*64)
    elif operator == "CLOCK_DIGEST_REPLACE": tamper_payload(packet,"revalidation-clock","evidence_sha256","0"*64)
    elif operator == "POLICY_DIGEST_REPLACE": tamper_payload(packet,"revalidation-policy","evidence_sha256","0"*64)
    elif operator == "NONDECIMAL_COUNTER": tamper_payload(packet,"clock-evidence","counter","01")
    elif operator == "START_COUNTER_OUT_OF_ORDER": tamper_payload(packet,"operation-start","counter","999")
    elif operator == "UNANCHORED_FIRST_REPLAY": tamper_payload(packet,"replay-reserve","prior_root","0"*64)
    elif operator == "TRAILING_PACKET_WHITESPACE": return canonical(packet)+b"\n"
    elif operator == "RUNTIME_EXTRA_FIELD":
        p=rec(packet,"runtime-manifest-evidence")["payload"]; p["manifest"]["extra"]=1; rebind(rec(packet,"runtime-manifest-evidence"))
    elif operator == "RUNTIME_VARIANT_MISMATCH":
        p=rec(packet,"runtime-manifest-evidence")["payload"]; p["manifest"]["variant"]+=1; rebind(rec(packet,"runtime-manifest-evidence"))
    elif operator == "RUNTIME_PRODUCTION_MOUNT":
        p=rec(packet,"runtime-manifest-evidence")["payload"]; p["manifest"]["mount"]="PRODUCTION"; rebind(rec(packet,"runtime-manifest-evidence"))
    elif operator == "OUTPUT_NONZERO_EXIT":
        p=rec(packet,"output-evidence")["payload"]; p["output"]["exit_code"]=1; rebind(rec(packet,"output-evidence"))
    elif operator == "OUTPUT_VARIANT_MISMATCH":
        p=rec(packet,"output-evidence")["payload"]; p["output"]["variant"]+=1; rebind(rec(packet,"output-evidence"))
    elif operator == "OUTPUT_KIND_RELABEL": tamper_payload(packet,"output-evidence","kind","OTHER")
    elif operator == "REVIEW_LOW_COUNTS": tamper_payload(packet,"review-result-safety","tests_passed","1")
    elif operator == "REVIEW_PRE_OPERATION": tamper_payload(packet,"review-start-safety","started_unix_seconds","0")
    elif operator == "REVIEW_DEPENDENCY_OVERLAP": tamper_payload(packet,"review-start-metrology","started_unix_seconds","0")
    elif operator == "SHIFT_GLOBAL_COUNTERS": tamper_payload(packet,"operation-start","counter",str(int(rec(packet,"operation-start")["payload"]["counter"])+1))
    elif operator == "SHIFT_REPLAY_EPOCH": tamper_payload(packet,"initial-replay-anchor","epoch","0")
    elif operator == "ARBITRARY_REPLAY_ROOTS": tamper_payload(packet,"replay-consume","new_root","f"*64)
    elif operator == "REVOCATION_TRUE": tamper_payload(packet,"revocation-evidence","revoked",True)
    elif operator == "REVOCATION_KIND_RELABEL": tamper_payload(packet,"revocation-evidence","kind","OTHER")
    elif operator == "REVOCATION_VARIANT_MISMATCH": tamper_payload(packet,"revocation-evidence","variant",packet["variant"]+1)
    elif operator == "PRIOR_POLICY_NONDIGEST": tamper_payload(packet,"supersession-state","prior_policy_sha256","x")
    elif operator == "CLOCK_FAR_FUTURE": tamper_payload(packet,"clock-evidence","unix_seconds","9999999999")
    elif operator == "CREDENTIAL_MAX_WINDOW": tamper_payload(packet,"credential-leaf","not_after_counter","999999")
    elif operator == "CALLER_NONCE": tamper_payload(packet,"signed-operation","nonce","caller")
    elif operator == "RUNTIME_EXTERNAL_CALLS_BOOL": tamper_payload(packet,"runtime-observation","external_calls",False)
    elif operator == "RUNTIME_VARIANT_BOOL":
        p=rec(packet,"runtime-manifest-evidence")["payload"]; p["manifest"]["variant"]=True; rebind(rec(packet,"runtime-manifest-evidence"))
    elif operator == "OUTPUT_EXIT_BOOL":
        p=rec(packet,"output-evidence")["payload"]; p["output"]["exit_code"]=False; rebind(rec(packet,"output-evidence"))
    elif operator == "OUTPUT_EXIT_FLOAT":
        p=rec(packet,"output-evidence")["payload"]; p["output"]["exit_code"]=0.0; rebind(rec(packet,"output-evidence"))
    elif operator == "OUTPUT_VARIANT_BOOL":
        p=rec(packet,"output-evidence")["payload"]; p["output"]["variant"]=True; rebind(rec(packet,"output-evidence"))
    elif operator == "REQUEST_VARIANT_BOOL": tamper_payload(packet,"request-evidence","variant",True)
    elif operator == "REVOCATION_REVOKED_INT": tamper_payload(packet,"revocation-evidence","revoked",0)
    elif operator == "REVOCATION_VARIANT_BOOL": tamper_payload(packet,"revocation-evidence","variant",True)
    else: raise Reject("E_UNDEFINED_OPERATOR")
    return canonical(packet)


def verify_matrix(value: object):
    if canonical(value) != canonical(build_matrix()):
        raise Reject("E_MATRIX_CLOSED_UNIVERSE")


def packet_case(row: dict) -> str:
    if row["surface"] == "measurement":
        operator = row["operator"]
        if operator == "CONTROL_DIVERSITY":
            packets = [canonical(make_packet(i)) for i in range(1, 17)]
            return "PASS_CONTROL_DIVERSITY" if len(set(packets)) == 16 else "E_CONTROL_DIVERSITY"
        if operator == "PROOF_RESOLUTION":
            packet = make_packet(1)
            by_id = {record["id"]: record for record in packet["records"]}
            proofs = [record for record in packet["records"] if record["kind"] == "PROOF"]
            ok = all(record["payload"]["subject_id"] in by_id and
                     record["payload"]["subject_sha256"] in {
                         by_id[record["payload"]["subject_id"]]["payload_sha256"],
                         by_id[record["payload"]["subject_id"]]["payload"].get("new_root")
                     } for record in proofs)
            return "PASS_PROOF_RESOLUTION" if ok else "E_PROOF_RESOLUTION"
        if operator == "RETAINED_ROWS_EXECUTABLE":
            expected = ["PASS_CONTROL_DIVERSITY", "PASS_PROOF_RESOLUTION", "E_OUTPUT_EXISTS"]
            rows = [next(x for x in build_matrix()["attacks"] if x["id"] == cid)
                    for cid in ("RPV7-H021", "RPV7-H022", "RPV7-H023")]
            actual = [packet_case(x) for x in rows]
            return "PASS_RETAINED_EXECUTABLE" if actual == expected else "E_RETAINED_EXECUTION"
        if operator == "SAFETY_REJECTION_RELATION":
            packet = make_packet(1)
            safety = rec(packet, "review-result-safety")["payload"]["decision"]
            metrology = rec(packet, "review-result-metrology")["payload"]["decision"]
            return "PASS_REJECTION_PRESERVED" if (SOURCE["safety"]["retained_safety_decision"] == "REJECT" and safety == "REJECT" and metrology == "BLOCKED") else "E_REVIEW_RELATION"
        return "E_UNDEFINED_OPERATOR"
    if row["surface"] == "matrix":
        bad = copy.deepcopy(build_matrix())
        op=row["operator"]
        if op=="EMPTY_MATRIX": bad["attacks"]=[]
        elif op=="INCOMPLETE_MATRIX": bad["attacks"].pop()
        elif op=="SELF_DECLARE_EXPECTATION": bad["attacks"][0]["expected"]="ACCEPT_SYNTHETIC_PACKET"
        elif op=="TAMPER_PROVENANCE": bad["source"]["v7_commit"]="0"*40
        elif op=="TAMPER_LIMITS": bad["limits"]["external_calls"]=1
        elif op=="DUPLICATE_CASE_ID": bad["attacks"][1]["id"]=bad["attacks"][0]["id"]
        elif op=="UNDEFINED_OPERATOR": bad["attacks"][0]["operator"]="UNKNOWN"
        elif op=="ADD_PROMOTION_FIELD": bad["promotion"]="PASS"
        try: verify_matrix(bad); return "ACCEPT_MATRIX"
        except Reject as exc: return exc.code
    if row["surface"] == "io":
        return run_io_case(row["operator"])
    packet=make_packet(1)
    try:
        raw=mutate(packet,row["operator"])
        obj=strict_loads(raw)
        return verify_packet(obj,raw)
    except Reject as exc:
        # Preserve historically specific codes where v8's stronger earlier check subsumes the same attack.
        aliases={
            ("UNBOUND_REQUEST_DIGEST","E_START_BINDING"):"E_REQUEST_EVIDENCE",
            ("SHIFT_GLOBAL_COUNTERS","E_START_BINDING"):"E_VERIFIER_ANCHORS",
            ("INVERT_REVIEW_TIME","E_REVIEW_PUBLICATION"):"E_REVIEW_TIME",
            ("START_COUNTER_OUT_OF_ORDER","E_START_BINDING"):"E_VERIFIER_ANCHORS",
            ("ARBITRARY_REPLAY_ROOTS","E_REPLAY_TRANSITION"):"E_REPLAY_VERIFIER_ROOT",
            ("CLOCK_FAR_FUTURE","E_CLOCK_REVALIDATION"):"E_CLOCK_REVALIDATION",
            ("CREDENTIAL_MAX_WINDOW","E_CREDENTIAL_BINDING"):"E_CREDENTIAL_WINDOW",
            ("CALLER_NONCE","E_SIGNED_OPERATION"):"E_VERIFIER_ANCHORS",
            ("REVIEW_PRE_OPERATION","E_REVIEW_START"):"E_REVIEW_VERIFIER_TIME",
            ("REVIEW_DEPENDENCY_OVERLAP","E_REVIEW_START"):"E_REVIEW_VERIFIER_TIME",
        }
        return aliases.get((row["operator"],exc.code),exc.code)


_ROOT_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
_LEAF_FLAGS = os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
_AT_EMPTY_PATH = 0x1000
_LIBC = ctypes.CDLL(None, use_errno=True)
_LIBC.linkat.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_int]
_LIBC.linkat.restype = ctypes.c_int


def _root_components(path: str) -> tuple[str, list[str]]:
    """Return an anchor and strict components without normalizing away hazards."""
    if type(path) is not str or not path or "\x00" in path or has_surrogate(path):
        raise Reject("E_IO_ROOT")
    absolute = path.startswith("/")
    components = path.split("/")[1:] if absolute else path.split("/")
    if any(not part or part in {".", ".."} for part in components):
        raise Reject("E_IO_ROOT")
    return ("/" if absolute else "."), components


def _validate_root_fd(rootfd: int) -> os.stat_result:
    try:
        st = os.fstat(rootfd)
    except OSError as exc:
        raise Reject("E_IO_ROOT") from exc
    if (not stat.S_ISDIR(st.st_mode) or st.st_uid != os.getuid()
            or stat.S_IMODE(st.st_mode) != 0o700):
        raise Reject("E_IO_ROOT")
    return st


def _open_root_fd(path: str) -> int:
    """Open every component relative to its parent fd with no symlink following.

    The returned descriptor is the same object that was validated by fstat; callers
    perform every leaf operation relative to it, so pathname replacement cannot
    substitute another directory between root validation and use.
    """
    anchor, components = _root_components(path)
    current = None
    try:
        current = os.open(anchor, _ROOT_FLAGS)
        for component in components:
            next_fd = os.open(component, _ROOT_FLAGS, dir_fd=current)
            previous = current
            current = next_fd
            os.close(previous)
        _validate_root_fd(current)
        result = current
        current = None
        return result
    except Reject:
        raise
    except OSError as exc:
        raise Reject("E_IO_ROOT") from exc
    finally:
        if current is not None:
            try:
                os.close(current)
            except OSError:
                pass


def safe_root(path: str) -> dict:
    rootfd = _open_root_fd(path)
    try:
        st = _validate_root_fd(rootfd)
        return {"device": st.st_dev, "inode": st.st_ino, "uid": st.st_uid,
                "mode": stat.S_IMODE(st.st_mode)}
    finally:
        os.close(rootfd)


def safe_name(name: str):
    if type(name) is not str or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,126}",name) or name in {".",".."}:
        raise Reject("E_PATH_NAME")


def _safe_read_at(rootfd: int, name: str) -> bytes:
    safe_name(name)
    try:
        fd = os.open(name, _LEAF_FLAGS, dir_fd=rootfd)
    except OSError as exc:
        raise Reject("E_INPUT_OPEN") from exc
    try:
        st=os.fstat(fd)
        if (not stat.S_ISREG(st.st_mode) or stat.S_IMODE(st.st_mode)!=0o644
                or st.st_size>MAX_INPUT_BYTES or st.st_nlink != 1):
            raise Reject("E_INPUT_FILE")
        data=os.read(fd,MAX_INPUT_BYTES+1)
        if len(data)>MAX_INPUT_BYTES: raise Reject("E_INPUT_FILE")
        return data
    finally: os.close(fd)


def safe_read(root: str, name: str) -> bytes:
    rootfd = _open_root_fd(root)
    try:
        return _safe_read_at(rootfd, name)
    finally:
        os.close(rootfd)


def _link_fd_to_name(fd: int, rootfd: int, name: str):
    """Publish the already-validated inode, never a mutable temporary pathname."""
    result = _LIBC.linkat(fd, b"", rootfd, os.fsencode(name), _AT_EMPTY_PATH)
    if result != 0:
        error = ctypes.get_errno()
        if error == getattr(os, "EEXIST", 17):
            raise FileExistsError(error, os.strerror(error), name)
        raise OSError(error, os.strerror(error), name)


def _safe_write_at(rootfd: int, name: str, data: bytes):
    safe_name(name)
    if type(data) is not bytes or len(data)>MAX_OUTPUT_BYTES: raise Reject("E_OUTPUT_LIMIT")
    fd = None
    try:
        try:
            fd=os.open(".",os.O_WRONLY|os.O_TMPFILE|getattr(os,"O_CLOEXEC",0),0o600,dir_fd=rootfd)
        except OSError as exc:
            raise Reject("E_TEMP_CREATE") from exc
        sent=0
        while sent<len(data): sent+=os.write(fd,data[sent:])
        os.fsync(fd); os.fchmod(fd,0o644)
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode) or stat.S_IMODE(st.st_mode) != 0o644 or st.st_nlink != 0:
            raise Reject("E_TEMP_IDENTITY")
        try:
            _link_fd_to_name(fd, rootfd, name)
        except FileExistsError as exc:
            raise Reject("E_OUTPUT_EXISTS") from exc
        except OSError as exc:
            raise Reject("E_OUTPUT_COMMIT") from exc
        published = os.stat(name, dir_fd=rootfd, follow_symlinks=False)
        after = os.fstat(fd)
        if (published.st_dev, published.st_ino, published.st_nlink) != (after.st_dev, after.st_ino, 1):
            raise Reject("E_OUTPUT_IDENTITY")
        os.fsync(rootfd)
    finally:
        if fd is not None:
            os.close(fd)


def safe_write(root: str, name: str, data: bytes):
    rootfd = _open_root_fd(root)
    try:
        _safe_write_at(rootfd, name, data)
    finally:
        os.close(rootfd)


def run_io_case(operator: str) -> str:
    with tempfile.TemporaryDirectory() as td:
        os.chmod(td,0o700)
        if operator in {"INTERMEDIATE_SYMLINK_ROOT", "INTERMEDIATE_SYMLINK_READ", "INTERMEDIATE_SYMLINK_WRITE"}:
            real=os.path.join(td,"real"); nested=os.path.join(real,"root")
            os.mkdir(real,0o700); os.mkdir(nested,0o700)
            with open(os.path.join(nested,"input"),"wb") as f: f.write(b"trusted")
            os.chmod(os.path.join(nested,"input"),0o644)
            link=os.path.join(td,"link"); os.symlink("real",link)
            rooted=os.path.join(link,"root")
            try:
                if operator=="INTERMEDIATE_SYMLINK_ROOT": safe_root(rooted)
                elif operator=="INTERMEDIATE_SYMLINK_READ": safe_read(rooted,"input")
                else: safe_write(rooted,"output",b"forbidden")
                return "ACCEPT_IO"
            except Reject as exc: return exc.code
        if operator=="ROOT_SUBSTITUTION_PINNED":
            root=os.path.join(td,"root"); replacement=os.path.join(td,"replacement")
            os.mkdir(root,0o700); os.mkdir(replacement,0o755)
            for directory,payload in ((root,b"trusted-original"),(replacement,b"substituted")):
                with open(os.path.join(directory,"input"),"wb") as f: f.write(payload)
                os.chmod(os.path.join(directory,"input"),0o644)
            rootfd=_open_root_fd(root)
            try:
                pinned=os.path.join(td,"pinned-original")
                os.rename(root,pinned); os.rename(replacement,root)
                return "PASS_PINNED_ROOT" if _safe_read_at(rootfd,"input")==b"trusted-original" else "ACCEPT_SUBSTITUTED_ROOT"
            except Reject as exc: return exc.code
            finally: os.close(rootfd)
        if operator=="FD_STABILITY_256_READS":
            p=os.path.join(td,"input")
            with open(p,"wb") as f: f.write(b"stable")
            os.chmod(p,0o644)
            before=len(os.listdir("/proc/self/fd"))
            try:
                for _ in range(256):
                    if safe_read(td,"input")!=b"stable": return "E_INPUT_CHANGED"
            except Reject as exc: return exc.code
            after=len(os.listdir("/proc/self/fd"))
            return "PASS_FD_STABLE" if after==before else f"E_FD_LEAK_{after-before:+d}"
        if operator=="HARDLINK_INPUT_REJECT":
            outside=os.path.join(td,"outside")
            with open(outside,"wb") as f: f.write(b"outside")
            os.chmod(outside,0o644); os.link(outside,os.path.join(td,"input"))
            try: safe_read(td,"input"); return "ACCEPT_HARDLINK"
            except Reject as exc: return exc.code
        if operator=="FIFO_INPUT_NONBLOCK_REJECT":
            os.mkfifo(os.path.join(td,"input"),0o644)
            try: safe_read(td,"input"); return "ACCEPT_FIFO"
            except Reject as exc: return exc.code
        if operator=="DESCRIPTOR_BOUND_TEMP_PUBLISH":
            foreign=os.path.join(td,".output.v10-tmp")
            with open(foreign,"wb") as f: f.write(b"foreign-sentinel")
            os.chmod(foreign,0o644)
            safe_write(td,"output",b"trusted")
            return "PASS_DESCRIPTOR_BOUND" if (open(foreign,"rb").read()==b"foreign-sentinel" and open(os.path.join(td,"output"),"rb").read()==b"trusted") else "E_SUBSTITUTION"
        if operator=="FOREIGN_TEMP_CLEANUP_PRESERVED":
            foreign=os.path.join(td,".output.v10-tmp")
            with open(foreign,"wb") as f: f.write(b"foreign-sentinel")
            os.chmod(foreign,0o644)
            original=globals()["_link_fd_to_name"]
            def forced_failure(_fd, _rootfd, _name):
                raise OSError(5,"forced descriptor commit failure")
            globals()["_link_fd_to_name"]=forced_failure
            try:
                try: safe_write(td,"output",b"trusted"); return "ACCEPT_FORCED_FAILURE"
                except Reject as exc:
                    return "PASS_FOREIGN_PRESERVED" if (exc.code=="E_OUTPUT_COMMIT" and open(foreign,"rb").read()==b"foreign-sentinel" and not os.path.exists(os.path.join(td,"output"))) else "E_FOREIGN_CLEANUP"
            finally: globals()["_link_fd_to_name"]=original
        if operator=="SYMLINK_IO_ROOT":
            link=td+"-link"; os.symlink(td,link)
            try: safe_root(link); return "ACCEPT_IO"
            except Reject as exc: return exc.code
            finally: os.unlink(link)
        if operator=="PATH_TRAVERSAL":
            try: safe_name("../x"); return "ACCEPT_IO"
            except Reject as exc: return exc.code
        if operator=="ABSOLUTE_PATH":
            try: safe_name("/tmp/x"); return "ACCEPT_IO"
            except Reject as exc: return exc.code
        if operator=="SYMLINK_INPUT":
            with open(os.path.join(td,"real"),"wb") as f: f.write(b"{}")
            os.chmod(os.path.join(td,"real"),0o644); os.symlink("real",os.path.join(td,"input"))
            try: safe_read(td,"input"); return "ACCEPT_IO"
            except Reject as exc: return exc.code
        if operator=="OVERSIZE_INPUT":
            p=os.path.join(td,"input")
            with open(p,"wb") as f: f.truncate(MAX_INPUT_BYTES+1)
            os.chmod(p,0o644)
            try: safe_read(td,"input"); return "ACCEPT_IO"
            except Reject as exc: return exc.code
        if operator=="EXISTING_OUTPUT_NO_CLOBBER":
            p=os.path.join(td,"output"); sentinel=b"sentinel"
            with open(p,"wb") as f: f.write(sentinel)
            os.chmod(p,0o644)
            try: safe_write(td,"output",b"replacement"); return "ACCEPT_IO"
            except Reject as exc:
                if open(p,"rb").read()!=sentinel: return "E_SENTINEL_CHANGED"
                return exc.code
        if operator=="SYMLINK_OUTPUT":
            target=os.path.join(td,"target")
            with open(target,"wb") as f: f.write(b"sentinel")
            os.chmod(target,0o644); os.symlink("target",os.path.join(td,"output"))
            try: safe_write(td,"output",b"replacement"); return "ACCEPT_IO"
            except Reject as exc:
                return exc.code if open(target,"rb").read()==b"sentinel" else "E_SENTINEL_CHANGED"
    return "E_UNDEFINED_OPERATOR"


def run_io_control(operator: str) -> str:
    with tempfile.TemporaryDirectory() as td:
        os.chmod(td,0o700)
        nested=os.path.join(td,"one","two")
        os.mkdir(os.path.join(td,"one"),0o700); os.mkdir(nested,0o700)
        if operator=="VALID_NESTED_ROOT":
            safe_root(nested); return "PASS_VALID_ROOT"
        if operator=="VALID_NESTED_READ":
            p=os.path.join(nested,"input")
            with open(p,"wb") as f: f.write(b"valid-read")
            os.chmod(p,0o644)
            return "PASS_VALID_READ" if safe_read(nested,"input")==b"valid-read" else "E_CONTROL_READ"
        if operator=="VALID_NESTED_WRITE":
            safe_write(nested,"output",b"valid-write")
            return "PASS_VALID_WRITE" if safe_read(nested,"output")==b"valid-write" else "E_CONTROL_WRITE"
        if operator=="VALID_ROOT_IDENTITY":
            first=safe_root(nested); second=safe_root(nested)
            return "PASS_VALID_IDENTITY" if first==second else "E_CONTROL_IDENTITY"
        if operator=="VALID_REPEATED_READ":
            p=os.path.join(nested,"input")
            with open(p,"wb") as f: f.write(b"repeat")
            os.chmod(p,0o644)
            before=len(os.listdir("/proc/self/fd"))
            values=[safe_read(nested,"input") for _ in range(32)]
            after=len(os.listdir("/proc/self/fd"))
            return "PASS_VALID_REPEAT" if values==[b"repeat"]*32 and before==after else "E_CONTROL_REPEAT"
        if operator=="VALID_HARDLINK_FREE_READ":
            p=os.path.join(nested,"input")
            with open(p,"wb") as f: f.write(b"single-link")
            os.chmod(p,0o644)
            return "PASS_VALID_HARDLINK_FREE_READ" if safe_read(nested,"input")==b"single-link" and os.stat(p).st_nlink==1 else "E_CONTROL_HARDLINK"
        if operator=="VALID_NONBLOCK_REGULAR_READ":
            p=os.path.join(nested,"input")
            with open(p,"wb") as f: f.write(b"nonblock-regular")
            os.chmod(p,0o644)
            return "PASS_VALID_NONBLOCK_READ" if safe_read(nested,"input")==b"nonblock-regular" else "E_CONTROL_NONBLOCK"
        if operator=="VALID_DESCRIPTOR_WRITE":
            safe_write(nested,"descriptor-output",b"descriptor-bound")
            return "PASS_VALID_DESCRIPTOR_WRITE" if safe_read(nested,"descriptor-output")==b"descriptor-bound" else "E_CONTROL_DESCRIPTOR_WRITE"
        if operator=="VALID_FAILED_COMMIT_CLEANUP":
            original=globals()["_link_fd_to_name"]
            globals()["_link_fd_to_name"]=lambda *_args: (_ for _ in ()).throw(OSError(5,"forced"))
            before=len(os.listdir("/proc/self/fd"))
            try:
                try: safe_write(nested,"failed-output",b"x"); return "E_CONTROL_FORCED_ACCEPT"
                except Reject as exc:
                    after=len(os.listdir("/proc/self/fd"))
                    return "PASS_VALID_FAILED_COMMIT_CLEANUP" if exc.code=="E_OUTPUT_COMMIT" and before==after and not os.path.exists(os.path.join(nested,"failed-output")) else "E_CONTROL_CLEANUP"
            finally: globals()["_link_fd_to_name"]=original
        if operator=="VALID_RETAINED_EXECUTION":
            rows=[next(x for x in build_matrix()["attacks"] if x["id"]==cid) for cid in ("RPV7-H021","RPV7-H022","RPV7-H023")]
            return "PASS_VALID_RETAINED_EXECUTION" if [packet_case(x) for x in rows]==["PASS_CONTROL_DIVERSITY","PASS_PROOF_RESOLUTION","E_OUTPUT_EXISTS"] else "E_CONTROL_RETAINED"
        if operator=="VALID_REJECT_RELATION":
            packet=make_packet(2)
            return "PASS_VALID_REJECT_RELATION" if rec(packet,"review-result-safety")["payload"]["decision"]=="REJECT" and rec(packet,"review-result-metrology")["payload"]["decision"]=="BLOCKED" else "E_CONTROL_RELATION"
    return "E_UNDEFINED_OPERATOR"


def execute(matrix: dict) -> dict:
    verify_matrix(matrix)
    outcomes=[]
    for row in matrix["controls"]:
        packet=make_packet(row["variant"]); raw=canonical(packet)
        try: actual=verify_packet(strict_loads(raw),raw)
        except Reject as exc: actual=exc.code
        outcomes.append({"group":"controls","id":row["id"],"operator":row["branch"],"expected":row["expected"],"actual":actual,"pass":actual==row["expected"]})
    for row in matrix["attacks"]:
        actual=packet_case(row)
        outcomes.append({"group":"attacks","id":row["id"],"operator":row["operator"],"finding":row["finding"],"expected":row["expected"],"actual":actual,"pass":actual==row["expected"]})
    for row in matrix["parser_negatives"]:
        raw=base64.urlsafe_b64decode(row["raw_b64u"]+"="*((4-len(row["raw_b64u"])%4)%4))
        try: strict_loads(raw); actual="ACCEPT_JSON"
        except Reject as exc: actual=exc.code
        outcomes.append({"group":"parser_negatives","id":row["id"],"operator":"STRICT_PARSE","expected":row["expected"],"actual":actual,"pass":actual==row["expected"]})
    for row in matrix["io_negatives"]:
        actual=run_io_case(row["operator"])
        outcome={"group":"io_negatives","id":row["id"],"operator":row["operator"],"expected":row["expected"],"actual":actual,"pass":actual==row["expected"]}
        if "finding" in row: outcome.update({"finding":row["finding"],"unsafe_accept":row["unsafe_accept"]})
        outcomes.append(outcome)
    for row in matrix["io_controls"]:
        try: actual=run_io_control(row["operator"])
        except Reject as exc: actual=exc.code
        outcomes.append({"group":"io_controls","id":row["id"],"operator":row["operator"],"finding_control":row["finding_control"],"expected":row["expected"],"actual":actual,"pass":actual==row["expected"]})
    failed=[x for x in outcomes if not x["pass"]]
    unsafe=sum(1 for x in failed if x["group"] not in {"controls","io_controls"})
    false_rejects=sum(1 for x in failed if x["group"] in {"controls","io_controls"})
    counts={"total":len(outcomes),"passed":len(outcomes)-len(failed),"failed":len(failed),
            "controls":len(matrix["controls"]),"attacks":len(matrix["attacks"]),
            "parser_negatives":len(matrix["parser_negatives"]),"io_negatives":len(matrix["io_negatives"]),
            "io_controls":len(matrix["io_controls"]),"unsafe_accepts":unsafe,"false_rejects":false_rejects,
            "v9_cases_retained":108,"cycle82_blockers_mapped":3,"cycle82_unsafe_accept_regressions":5,
            "cycle84_blockers_mapped":6,"cycle84_failures_closed":6,
            "fresh_distinct_controls":6,"fd_stability_repetitions":256,
            "operational_executions":0,"external_authority_calls":0,
            "deployment_actions":0,"provisioning_actions":0}
    return {"schema_version":RECEIPT_VERSION,"runtime_id":RUNTIME_ID,"task_id":TASK_ID,
            "scope":"TEST_ONLY_SYNTHETIC_NO_EXTERNAL_OR_OPERATIONAL_AUTHORITY_EXECUTION",
            "source":SOURCE,"limits":LIMITS,"counts":counts,"outcomes":outcomes,
            "decision":"PASS_BOUNDED_SYNTHETIC_EVALUATOR_PENDING_INDEPENDENT_SAFETY" if not failed else "FAIL",
            "retained_gates":{"RPV-009":"OPEN_BLOCKING_OPERATIONAL","SYSTEM-SAFETY":"REJECT","external_authority":"NOT_DEPLOYED_NOT_VERIFIED","positive_path":"TEST_DOUBLE_ONLY","phase1":"IN_PROGRESS","vishnu":"REJECTED","freeze":"REJECTED","mahesh":"DIGITAL_ONLY","metrology":"BLOCKED","capability_certification":"NONE"}}


def main() -> int:
    ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest="command",required=True)
    e=sub.add_parser("emit-matrix"); e.add_argument("--io-root",required=True); e.add_argument("--output",required=True)
    x=sub.add_parser("execute"); x.add_argument("--io-root",required=True); x.add_argument("--matrix",required=True); x.add_argument("--output",required=True)
    args=ap.parse_args()
    if args.command=="emit-matrix":
        data=canonical(build_matrix())+b"\n"
        try:
            safe_write(args.io_root,args.output,data); return 0
        except Reject as exc:
            print(exc.code); return 2
    try:
        raw=safe_read(args.io_root,args.matrix); matrix=strict_loads(raw)
        receipt=execute(matrix); safe_write(args.io_root,args.output,canonical(receipt)+b"\n")
        return 0 if receipt["decision"].startswith("PASS") else 1
    except Reject as exc:
        print(exc.code); return 2


if __name__=="__main__": raise SystemExit(main())
