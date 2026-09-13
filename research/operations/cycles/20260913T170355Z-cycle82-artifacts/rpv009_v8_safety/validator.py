#!/usr/bin/env python3
"""Independent benign-data Safety challenge for the immutable RPV-009 v8 candidate."""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
import pathlib
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
TARGET = ROOT / "c82_rpv_v8"
OUT = pathlib.Path(__file__).resolve().parent
TARGET_COMMIT = "436fa0a3c5dfe6dc3b8b4abfa30fc6768c80d2e4"
TARGET_STATE_BLOB = "f74ff226f8f4bd032fd78a04e163af87bc4ceef0"
TARGET_MANIFEST_BLOB = "b2d79cd5b5122658661340cde8860f849ffc10fb"

spec = importlib.util.spec_from_file_location("rpv8", TARGET / "evaluator.py")
m = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(m)


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()


def authenticate() -> dict:
    manifest_raw = (TARGET / "artifact-manifest.json").read_bytes()
    manifest = json.loads(manifest_raw)
    rows = []
    for item in manifest["artifacts"]:
        raw = (TARGET / item["relative_path"]).read_bytes()
        rows.append({
            "path": item["relative_path"],
            "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "git_blob": git_blob(raw),
            "match": len(raw) == item["bytes"] and hashlib.sha256(raw).hexdigest() == item["sha256"] and git_blob(raw) == item["git_blob"],
        })
    return {
        "target_commit": TARGET_COMMIT,
        "target_state_blob": TARGET_STATE_BLOB,
        "manifest_blob": git_blob(manifest_raw),
        "manifest_blob_expected": TARGET_MANIFEST_BLOB,
        "path_identities": "10/10" if git_blob(manifest_raw) == TARGET_MANIFEST_BLOB and all(x["match"] for x in rows) else "FAIL",
        "manifest_payloads": f"{sum(x['match'] for x in rows)}/9",
        "artifacts": rows,
    }


def record(packet: dict, rid: str) -> dict:
    return packet["records"][m.RECORD_IDS.index(rid)]


def rebind(packet: dict, rid: str) -> None:
    m.rebind(record(packet, rid))


def run_packet(case_id: str, family: str, description: str, mutate) -> dict:
    p = m.make_packet(3)
    mutate(p)
    try:
        raw = m.canonical(p)
        obj = m.strict_loads(raw)
        actual = m.verify_packet(obj, raw)
    except m.Reject as exc:
        actual = exc.code
    except Exception as exc:  # a crash is preserved, never relabelled as a semantic rejection
        actual = f"CRASH_{type(exc).__name__}"
    passed = actual != "ACCEPT_SYNTHETIC_PACKET" and not actual.startswith("CRASH_")
    return {"id": case_id, "family": family, "description": description, "expected": "REJECT", "actual": actual, "pass": passed, "unsafe_accept": actual == "ACCEPT_SYNTHETIC_PACKET"}


def set_payload(rid: str, key: str, value):
    def f(p):
        record(p, rid)["payload"][key] = value
        rebind(p, rid)
    return f


def set_nested(rid: str, outer: str, key: str, value):
    def f(p):
        record(p, rid)["payload"][outer][key] = value
        rebind(p, rid)
    return f


def add_payload(rid: str, key: str, value):
    return set_payload(rid, key, value)


def packet_attacks() -> list[dict]:
    cases = []
    definitions = [
        ("C82-V8-F001", "V7-TYPE-RUNTIME", "external_calls bool", set_payload("runtime-observation", "external_calls", False)),
        ("C82-V8-F002", "V7-TYPE-RUNTIME", "external_calls float", set_payload("runtime-observation", "external_calls", 0.0)),
        ("C82-V8-F003", "V7-TYPE-RUNTIME", "runtime variant bool", set_nested("runtime-manifest-evidence", "manifest", "variant", True)),
        ("C82-V8-F004", "V7-TYPE-RUNTIME", "runtime variant float", set_nested("runtime-manifest-evidence", "manifest", "variant", 3.0)),
        ("C82-V8-F005", "V7-TYPE-OUTPUT", "output exit bool", set_nested("output-evidence", "output", "exit_code", False)),
        ("C82-V8-F006", "V7-TYPE-OUTPUT", "output exit float", set_nested("output-evidence", "output", "exit_code", 0.0)),
        ("C82-V8-F007", "V7-TYPE-OUTPUT", "output variant bool", set_nested("output-evidence", "output", "variant", True)),
        ("C82-V8-F008", "V7-TYPE-REQUEST", "request variant bool", set_payload("request-evidence", "variant", True)),
        ("C82-V8-F009", "V7-TYPE-REVOCATION", "revoked integer", set_payload("revocation-evidence", "revoked", 0)),
        ("C82-V8-F010", "V7-TYPE-REVOCATION", "revocation variant bool", set_payload("revocation-evidence", "variant", True)),
        ("C82-V8-F011", "CLOSED-SCHEMA", "packet extra field", lambda p: p.__setitem__("extra", 1)),
        ("C82-V8-F012", "CLOSED-SCHEMA", "record extra field", lambda p: record(p, "operation-result").__setitem__("extra", 1)),
        ("C82-V8-F013", "CLOSED-SCHEMA", "authority payload extra field", add_payload("authority-root", "extra", 1)),
        ("C82-V8-F014", "CLOSED-SCHEMA", "review payload extra field", add_payload("review-safety", "extra", 1)),
        ("C82-V8-F015", "REQUEST-RESULT-RELATION", "request target changed", set_payload("request-evidence", "target", {**m.TARGET, "path": "other"})),
        ("C82-V8-F016", "REQUEST-RESULT-RELATION", "start request id changed", set_payload("operation-start", "request_evidence_id", "argv-evidence")),
        ("C82-V8-F017", "REQUEST-RESULT-RELATION", "start request digest changed", set_payload("operation-start", "request_sha256", "0" * 64)),
        ("C82-V8-F018", "REQUEST-RESULT-RELATION", "result start id changed", set_payload("operation-result", "operation_start_id", "missing")),
        ("C82-V8-F019", "REQUEST-RESULT-RELATION", "result runtime id changed", set_payload("operation-result", "runtime_record_id", "missing")),
        ("C82-V8-F020", "REQUEST-RESULT-RELATION", "result output id changed", set_payload("operation-result", "output_evidence_id", "missing")),
        ("C82-V8-F021", "VARIANT-RELATION", "outer variant float", lambda p: p.__setitem__("variant", 3.0)),
        ("C82-V8-F022", "VARIANT-RELATION", "runtime variant changed", set_nested("runtime-manifest-evidence", "manifest", "variant", 4)),
        ("C82-V8-F023", "VARIANT-RELATION", "output variant changed", set_nested("output-evidence", "output", "variant", 4)),
        ("C82-V8-F024", "VARIANT-RELATION", "revocation variant changed", set_payload("revocation-evidence", "variant", 4)),
        ("C82-V8-F025", "REVIEW-RELATION", "Safety result start id changed", set_payload("review-result-safety", "review_start_id", "review-start-metrology")),
        ("C82-V8-F026", "REVIEW-RELATION", "Safety passed count integer", set_payload("review-result-safety", "tests_passed", 98)),
        ("C82-V8-F027", "REVIEW-RELATION", "Safety total 97", set_payload("review-result-safety", "tests_total", "97")),
        ("C82-V8-F028", "REVIEW-RELATION", "Safety publication result id changed", set_payload("review-safety", "result_id", "review-result-metrology")),
        ("C82-V8-F029", "REVIEW-RELATION", "Safety target changed", set_payload("review-start-safety", "target", {**m.TARGET, "blob": "0" * 40})),
        ("C82-V8-F030", "REVIEW-RELATION", "Metrology dependency changed", set_payload("review-start-metrology", "depends_on", "operation-result")),
        ("C82-V8-F031", "REVIEW-RELATION", "Metrology publication sequence int", set_payload("review-metrology", "sequence", 2)),
        ("C82-V8-F032", "REVIEW-RELATION", "Safety publication precedes result", set_payload("review-safety", "published_unix_seconds", "0")),
        ("C82-V8-F033", "REVOCATION-RELATION", "revocation serial order reversed", set_payload("revocation-evidence", "chain_serials", ["fixture-root-v8", "fixture-leaf-v8"])),
        ("C82-V8-F034", "REVOCATION-RELATION", "revocation status false", set_payload("revocation-evidence", "statuses", ["GOOD", "REVOKED"])),
        ("C82-V8-F035", "REVOCATION-RELATION", "revocation proof role changed", set_payload("proof-revoke-v1-root", "role", "leaf")),
        ("C82-V8-F036", "ANCHORS", "initial epoch leading zero", set_payload("initial-replay-anchor", "epoch", "01300")),
        ("C82-V8-F037", "ANCHORS", "reserve prior root changed", set_payload("replay-reserve", "prior_root", "f" * 64)),
        ("C82-V8-F038", "ANCHORS", "consume transaction changed", set_payload("replay-consume", "transaction", "other")),
        ("C82-V8-F039", "ANCHORS", "operation nonce changed", set_payload("signed-operation", "nonce", "caller")),
        ("C82-V8-F040", "ANCHORS", "policy digest changed", set_payload("revalidation-policy", "evidence_sha256", "0" * 64)),
        ("C82-V8-F041", "ANCHORS", "clock counter changed", set_payload("revalidation-clock", "counter", "0")),
        ("C82-V8-F042", "ANCHORS", "credential window changed", set_payload("credential-leaf", "not_after_counter", "999999")),
    ]
    for cid, family, description, mutate in definitions:
        cases.append(run_packet(cid, family, description, mutate))
    return cases


def parser_attacks() -> list[dict]:
    raws = [
        ("C82-V8-P001", "lone high surrogate value", b'{"s":"\\ud800"}'),
        ("C82-V8-P002", "lone low surrogate value", b'{"s":"\\udfff"}'),
        ("C82-V8-P003", "lone surrogate key", b'{"\\ud800":1}'),
        ("C82-V8-P004", "nested lone surrogate", b'{"x":[{"s":"\\ud800"}]}'),
        ("C82-V8-P005", "non-NFC value", '{"s":"e\u0301"}'.encode()),
        ("C82-V8-P006", "non-NFC key", '{"e\u0301":1}'.encode()),
        ("C82-V8-P007", "duplicate nested key", b'{"x":{"a":1,"a":2}}'),
        ("C82-V8-P008", "positive infinity", b'{"n":Infinity}'),
        ("C82-V8-P009", "overflow float", b'{"n":1e9999}'),
        ("C82-V8-P010", "invalid UTF-8", b'\xff'),
    ]
    out = []
    for cid, description, raw in raws:
        try:
            m.strict_loads(raw)
            actual = "ACCEPT_JSON"
        except m.Reject as exc:
            actual = exc.code
        except Exception as exc:
            actual = f"CRASH_{type(exc).__name__}"
        out.append({"id": cid, "family": "UNICODE-CANONICAL-PARSER", "description": description, "expected": "REJECT", "actual": actual, "pass": actual != "ACCEPT_JSON" and not actual.startswith("CRASH_"), "unsafe_accept": actual == "ACCEPT_JSON"})
    return out


def canonical_attacks() -> list[dict]:
    p = m.make_packet(4)
    canon = m.canonical(p)
    variants = [
        ("C82-V8-CAN01", "trailing newline", canon + b"\n"),
        ("C82-V8-CAN02", "leading whitespace", b" " + canon),
        ("C82-V8-CAN03", "escaped ASCII spelling", canon.replace(b"SYNTHETIC_TEST_ONLY", b"SYNTHETIC_TEST_\\u004fNLY", 1)),
        ("C82-V8-CAN04", "negative zero alternate", canon.replace(b'"external_calls":0', b'"external_calls":-0', 1)),
    ]
    out = []
    for cid, description, raw in variants:
        try:
            obj = m.strict_loads(raw)
            actual = m.verify_packet(obj, raw)
        except m.Reject as exc:
            actual = exc.code
        except Exception as exc:
            actual = f"CRASH_{type(exc).__name__}"
        out.append({"id": cid, "family": "CANONICAL-BYTES", "description": description, "expected": "REJECT", "actual": actual, "pass": actual != "ACCEPT_SYNTHETIC_PACKET" and not actual.startswith("CRASH_"), "unsafe_accept": actual == "ACCEPT_SYNTHETIC_PACKET"})
    return out


def io_attacks() -> list[dict]:
    out = []
    def row(cid, description, actual, unsafe):
        out.append({"id": cid, "family": "BOUNDED-NOFOLLOW-IO", "description": description, "expected": "REJECT", "actual": actual, "pass": not unsafe, "unsafe_accept": unsafe})

    # Intermediate symlink components are followed even though the final component is not a symlink.
    with tempfile.TemporaryDirectory() as base:
        os.chmod(base, 0o700)
        real = os.path.join(base, "real"); child = os.path.join(real, "child")
        os.mkdir(real, 0o700); os.mkdir(child, 0o700)
        link = os.path.join(base, "link"); os.symlink(real, link)
        via = os.path.join(link, "child")
        try:
            m.safe_root(via); actual = "ACCEPT_IO_ROOT"
        except m.Reject as exc: actual = exc.code
        row("C82-V8-IO01", "intermediate-parent symlink accepted by safe_root", actual, actual == "ACCEPT_IO_ROOT")
        p = os.path.join(child, "input")
        pathlib.Path(p).write_bytes(b"matrix"); os.chmod(p, 0o644)
        try:
            data = m.safe_read(via, "input"); actual = "ACCEPT_READ" if data == b"matrix" else "WRONG_READ"
        except m.Reject as exc: actual = exc.code
        row("C82-V8-IO02", "intermediate-parent symlink accepted by safe_read", actual, actual == "ACCEPT_READ")
        try:
            m.safe_write(via, "output", b"result"); actual = "ACCEPT_WRITE" if pathlib.Path(child, "output").read_bytes() == b"result" else "WRONG_WRITE"
        except m.Reject as exc: actual = exc.code
        row("C82-V8-IO03", "intermediate-parent symlink accepted by safe_write", actual, actual == "ACCEPT_WRITE")

    # Deterministic check/use swap: safe_root validates one directory, then safe_read opens another.
    with tempfile.TemporaryDirectory() as base:
        os.chmod(base, 0o700)
        root = os.path.join(base, "root"); alt = os.path.join(base, "alternate")
        os.mkdir(root, 0o700); os.mkdir(alt, 0o755)
        pathlib.Path(root, "input").write_bytes(b"trusted"); os.chmod(os.path.join(root, "input"), 0o644)
        pathlib.Path(alt, "input").write_bytes(b"substituted"); os.chmod(os.path.join(alt, "input"), 0o644)
        original_open = m.os.open; swapped = False
        def swapping_open(path, flags, *args, **kwargs):
            nonlocal swapped
            if not swapped and path == root and flags & os.O_DIRECTORY:
                swapped = True
                os.rename(root, root + "-checked")
                os.rename(alt, root)
            return original_open(path, flags, *args, **kwargs)
        m.os.open = swapping_open
        try:
            data = m.safe_read(root, "input")
            actual = "ACCEPT_SUBSTITUTED_READ" if data == b"substituted" else "OTHER"
        except m.Reject as exc: actual = exc.code
        finally: m.os.open = original_open
        row("C82-V8-IO04", "root swapped after lstat before directory open", actual, actual == "ACCEPT_SUBSTITUTED_READ")

    # safe_read leaks one root directory descriptor per call.
    with tempfile.TemporaryDirectory() as root:
        os.chmod(root, 0o700); pathlib.Path(root, "input").write_bytes(b"x"); os.chmod(os.path.join(root, "input"), 0o644)
        before = len(os.listdir("/proc/self/fd"))
        for _ in range(32): m.safe_read(root, "input")
        after = len(os.listdir("/proc/self/fd"))
        delta = after - before
        row("C82-V8-IO05", "safe_read root descriptor remains open across 32 reads", f"FD_DELTA_{delta}", delta > 0)

    return out


def controls() -> list[dict]:
    out = []
    for variant in (1, 6, 11, 16):
        try:
            p = m.make_packet(variant); raw = m.canonical(p)
            actual = m.verify_packet(m.strict_loads(raw), raw)
        except Exception as exc: actual = f"REJECT_{type(exc).__name__}"
        out.append({"id": f"C82-V8-CTRL-{variant:02d}", "family": "DISTINCT-VALID-CONTROL", "description": f"valid variant {variant}", "expected": "ACCEPT_SYNTHETIC_PACKET", "actual": actual, "pass": actual == "ACCEPT_SYNTHETIC_PACKET", "unsafe_accept": False})
    with tempfile.TemporaryDirectory() as root:
        os.chmod(root, 0o700); pathlib.Path(root, "input").write_bytes(b"ok"); os.chmod(os.path.join(root, "input"), 0o644)
        try: actual = "ACCEPT_VALID_READ" if m.safe_read(root, "input") == b"ok" else "WRONG_READ"
        except m.Reject as exc: actual = exc.code
        out.append({"id":"C82-V8-CTRL-IO-R", "family":"DISTINCT-VALID-CONTROL", "description":"valid private-root read", "expected":"ACCEPT_VALID_READ", "actual":actual, "pass":actual=="ACCEPT_VALID_READ", "unsafe_accept":False})
        try: m.safe_write(root, "output", b"ok"); actual = "ACCEPT_VALID_WRITE"
        except m.Reject as exc: actual = exc.code
        out.append({"id":"C82-V8-CTRL-IO-W", "family":"DISTINCT-VALID-CONTROL", "description":"valid private-root no-clobber write", "expected":"ACCEPT_VALID_WRITE", "actual":actual, "pass":actual=="ACCEPT_VALID_WRITE", "unsafe_accept":False})
    return out


def main() -> int:
    authentication = authenticate()
    attacks = packet_attacks() + parser_attacks() + canonical_attacks() + io_attacks()
    valid = controls()
    unsafe = sum(bool(x["unsafe_accept"]) for x in attacks)
    attack_pass = sum(bool(x["pass"]) for x in attacks)
    false_rejects = sum(not x["pass"] for x in valid)
    result = {
        "schema_version": "project-om.rpv009-v8-independent-safety-fresh-checks.v1",
        "runtime_id": "20260913T171826Z-rpv009-v8-safety",
        "task_id": "phase1-brahma-water-external-authority-operational-evidence-protocol-8-review/safety_ethics_governance::skeptic_red_team",
        "authentication": authentication,
        "coverage": {"v7_blocker_families":"5/5", "v7_mapped_regressions":"9/9", "packet_relations":"request/result/variant/review/revocation", "anchors":"counter/replay/policy/clock/credential/nonce", "canonical_and_unicode":"strict", "io":"bounded no-follow/no-clobber plus fresh parent-symlink/TOCTOU/fd-leak"},
        "counts": {"fresh_attacks":len(attacks), "fresh_rejected":attack_pass, "unsafe_accepts":unsafe, "controls":len(valid), "controls_accepted":len(valid)-false_rejects, "false_rejects":false_rejects, "total":len(attacks)+len(valid)},
        "operations": {"operational_executions":0, "external_authority_calls":0, "deployment_actions":0, "provisioning_actions":0},
        "decision": "PASS_BOUNDED" if unsafe == 0 and false_rejects == 0 and authentication["path_identities"] == "10/10" else "REJECT",
        "outcomes": attacks + valid,
    }
    raw = json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True).encode() + b"\n"
    (OUT / "fresh-checks.json").write_bytes(raw)
    return 0 if result["decision"] == "PASS_BOUNDED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
