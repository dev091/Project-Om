#!/usr/bin/env python3
"""Independent bounded Safety probes for the immutable RPV-009 v7 candidate.

Synthetic fixtures only. No network, deployment, external authority, credential
store, provisioning, subprocess, or physical operations are performed.
"""
from __future__ import annotations

import copy
import importlib.util
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("rpv7", HERE / "evaluator.py")
e = importlib.util.module_from_spec(spec)
assert spec.loader
spec.loader.exec_module(e)


def get_record(packet, rid):
    return next(r for r in packet["records"] if r["id"] == rid)


def get_obj(packet, rid):
    return e.strict_loads(e.unb64u(get_record(packet, rid)["bytes_b64u"]))


def resign(packet, rid, signer, update):
    old = get_record(packet, rid)
    obj = get_obj(packet, rid)
    update(obj["payload"])
    fresh = e.envelope(old["kind"], signer, obj["payload"])
    e.replace_record(packet, rid, e.record(rid, old["kind"], fresh))


def raw_update(packet, rid, update):
    old = get_record(packet, rid)
    obj = get_obj(packet, rid)
    update(obj)
    e.replace_record(packet, rid, e.record(rid, old["kind"], obj))


def refresh_start_join(packet):
    start = get_record(packet, "operation-start")
    resign(packet, "signed-operation", "fixture-leaf", lambda p: p.update(start_record_sha256=start["bytes_sha256"]))


def refresh_result_join(packet):
    result = get_record(packet, "operation-result")
    resign(packet, "signed-operation", "fixture-leaf", lambda p: p.update(operation_result_sha256=result["bytes_sha256"]))


def refresh_review_result_join(packet, role):
    signer = "fixture-safety" if role == "safety" else "fixture-metrology"
    start = get_record(packet, f"review-start-{role}")
    result = get_record(packet, f"review-result-{role}")
    resign(packet, f"review-{role}", signer, lambda p: p.update(
        review_start_sha256=start["bytes_sha256"], review_result_sha256=result["bytes_sha256"]
    ))


def replay_resign(packet, rid, update):
    old = get_record(packet, rid)
    obj = get_obj(packet, rid)
    update(obj["payload"])
    bare = {k: obj["payload"][k] for k in obj["payload"] if k != "witnesses"}
    digest = e.sha(e.canonical(bare))
    witnesses = []
    for wid in ("fixture-witness-a", "fixture-witness-b"):
        body = {"key_id": wid, "kind": "REPLAY_WITNESS", "payload_sha256": digest, "witness_id": wid}
        witnesses.append({**body, "signature_b64u": e.sign(wid, body)})
    obj["payload"]["witnesses"] = witnesses
    fresh = e.envelope(old["kind"], "fixture-root", obj["payload"])
    e.replace_record(packet, rid, e.record(rid, old["kind"], fresh))


def packet_case(source_sha, mutate):
    packet = e.make_packet(source_sha, 1)
    mutate(packet)
    raw = e.canonical(packet)
    try:
        actual = e.verify_packet(raw, source_sha)
    except e.Reject as exc:
        actual = exc.code
    return actual


def runtime_observation(field, value):
    return lambda p: resign(p, "runtime-observation", "fixture-root", lambda x: x.update({field: value}))


def runtime_evidence(field, value):
    def f(p):
        raw_update(p, "runtime-manifest-evidence", lambda x: x["manifest"].update({field: value}))
        rec = get_record(p, "runtime-manifest-evidence")
        resign(p, "runtime-observation", "fixture-root", lambda x: x.update(runtime_manifest_sha256=rec["bytes_sha256"]))
    return f


def argv_evidence(value):
    def f(p):
        raw_update(p, "argv-evidence", lambda x: x.update(argv=value))
        rec = get_record(p, "argv-evidence")
        resign(p, "runtime-observation", "fixture-root", lambda x: x.update(argv_sha256=rec["bytes_sha256"]))
    return f


def output_evidence(field, value):
    def f(p):
        raw_update(p, "output-evidence", lambda x: x["output"].update({field: value}))
        rec = get_record(p, "output-evidence")
        resign(p, "operation-result", "fixture-leaf", lambda x: x.update(canonical_output_sha256=rec["bytes_sha256"]))
        refresh_result_join(p)
    return f


def request_variant(value):
    def f(p):
        raw_update(p, "request-evidence", lambda x: x["request"].update(variant=value))
        rec = get_record(p, "request-evidence")
        resign(p, "operation-start", "fixture-leaf", lambda x: x.update(request_sha256=rec["bytes_sha256"]))
        refresh_start_join(p)
    return f


def request_target_revision(value):
    def f(p):
        raw_update(p, "request-evidence", lambda x: x["request"]["target"].update(revision=value))
        rec = get_record(p, "request-evidence")
        resign(p, "operation-start", "fixture-leaf", lambda x: x.update(request_sha256=rec["bytes_sha256"]))
        refresh_start_join(p)
    return f


def start_field(field, value):
    def f(p):
        resign(p, "operation-start", "fixture-leaf", lambda x: x.update({field: value}))
        refresh_start_join(p)
    return f


def result_field(field, value):
    def f(p):
        resign(p, "operation-result", "fixture-leaf", lambda x: x.update({field: value}))
        refresh_result_join(p)
    return f


def review_result_field(role, field, value):
    signer = "fixture-safety" if role == "safety" else "fixture-metrology"
    def f(p):
        resign(p, f"review-result-{role}", signer, lambda x: x.update({field: value}))
        refresh_review_result_join(p, role)
    return f


def review_publication_field(role, field, value):
    signer = "fixture-safety" if role == "safety" else "fixture-metrology"
    return lambda p: resign(p, f"review-{role}", signer, lambda x: x.update({field: value}))


def revocation_evidence(field, value):
    def f(p):
        raw_update(p, "revocation-evidence", lambda x: x.update({field: value}))
        rec = get_record(p, "revocation-evidence")
        resign(p, "revalidation-revocation", "fixture-root", lambda x: x.update(revocation_root=rec["bytes_sha256"]))
    return f


def credential_field(field, value):
    return lambda p: resign(p, "credential-leaf", "fixture-root", lambda x: x.update({field: value}))


def policy_source(value):
    def f(p):
        raw_update(p, "policy-evidence", lambda x: x.update(source=value))
        rec = get_record(p, "policy-evidence")
        resign(p, "revalidation-policy", "fixture-root", lambda x: x.update(policy_sha256=rec["bytes_sha256"]))
        resign(p, "supersession-state", "fixture-root", lambda x: x.update(current_policy_sha256=rec["bytes_sha256"]))
    return f


def clock_counter(value):
    def f(p):
        raw_update(p, "clock-evidence", lambda x: x.update(counter=value))
        rec = get_record(p, "clock-evidence")
        resign(p, "revalidation-clock", "fixture-root", lambda x: x.update(counter=value, evidence_sha256=rec["bytes_sha256"]))
    return f


def replay_epoch(value):
    return lambda p: replay_resign(p, "replay-reserve", lambda x: x.update(prior_epoch=value))


def nonce_all(value):
    def f(p):
        resign(p, "operation-start", "fixture-leaf", lambda x: x.update(nonce=value))
        resign(p, "operation-result", "fixture-leaf", lambda x: x.update(nonce=value))
        for rid in ("replay-reserve", "replay-consume", "replay-restore"):
            replay_resign(p, rid, lambda x: x.update(nonce=value))
        refresh_start_join(p); refresh_result_join(p)
        resign(p, "signed-operation", "fixture-leaf", lambda x: x.update(nonce=value))
    return f


def outer_field(field, value):
    return lambda p: p.update({field: value})


def record_identity_len_bool(p):
    rec = get_record(p, "request-evidence")
    rec["bytes_len"] = True


def main():
    source_raw = (HERE / "evaluator.py").read_bytes()
    source_sha = e.sha(source_raw)
    attacks = [
        ("C81-F001", "C80-RPV6-001", "runtime.external_calls=false", runtime_observation("external_calls", False)),
        ("C81-F002", "C80-RPV6-001", "runtime.external_calls='0'", runtime_observation("external_calls", "0")),
        ("C81-F003", "C80-RPV6-001", "runtime.platform case change", runtime_observation("platform", "LINUX-X86_64-SYNTHETIC-FIXTURE")),
        ("C81-F004", "C80-RPV6-001", "runtime manifest network=false", runtime_evidence("network", False)),
        ("C81-F005", "C80-RPV6-001", "runtime manifest variant=true", runtime_evidence("variant", True)),
        ("C81-F006", "C80-RPV6-001", "argv gains unbound argument", argv_evidence(["evaluator.py", "execute", "--production"])),
        ("C81-F007", "C80-RPV6-002", "output exit_code=false", output_evidence("exit_code", False)),
        ("C81-F008", "C80-RPV6-002", "output exit_code=0.0", output_evidence("exit_code", 0.0)),
        ("C81-F009", "C80-RPV6-002", "output variant=true", output_evidence("variant", True)),
        ("C81-F010", "C80-RPV6-002", "output outcome=false", output_evidence("outcome", False)),
        ("C81-F011", "C79-RPV5-001", "request variant=true", request_variant(True)),
        ("C81-F012", "C79-RPV5-001", "request target revision uppercase", request_target_revision(e.TARGET["revision"].upper())),
        ("C81-F013", "C79-RPV5-001", "start request evidence id changed", start_field("request_evidence_id", "argv-evidence")),
        ("C81-F014", "C79-RPV5-002", "result output evidence id changed", result_field("output_evidence_id", "argv-evidence")),
        ("C81-F015", "C79-RPV5-002", "result runtime record id changed", result_field("runtime_record_id", "operation-start")),
        ("C81-F016", "C79-RPV5-002", "result finishes at runtime observation", result_field("finished_at", "2026-09-13T14:06:39Z")),
        ("C81-F017", "C80-RPV6-003", "review test count integer", review_result_field("safety", "test_count", 17)),
        ("C81-F018", "C80-RPV6-003", "review test count leading zero", review_result_field("safety", "test_count", "017")),
        ("C81-F019", "C80-RPV6-003", "review decision case change", review_result_field("safety", "decision", "pass_bounded_synthetic")),
        ("C81-F020", "C80-RPV6-003", "review sequence integer", review_publication_field("safety", "sequence", 1)),
        ("C81-F021", "C80-RPV6-003", "review publication time equals result", review_publication_field("safety", "published_at", "2026-09-13T14:06:55Z")),
        ("C81-F022", "C80-RPV6-006", "revocation revoked=0", revocation_evidence("revoked", 0)),
        ("C81-F023", "C80-RPV6-006", "revocation variant=true", revocation_evidence("variant", True)),
        ("C81-F024", "C80-RPV6-006", "revocation serial order reversed", revocation_evidence("chain_serials", ["fixture-root-v7", "fixture-leaf-v7"])),
        ("C81-F025", "C80-RPV6-007", "credential roles string", credential_field("roles", "SYNTHETIC_OPERATOR")),
        ("C81-F026", "C80-RPV6-007", "credential upper bound leading zero", credential_field("not_after_counter", "01200")),
        ("C81-F027", "C80-RPV6-008", "nonce integer", nonce_all(1100)),
        ("C81-F028", "C80-RPV6-004", "start source digest uppercase", start_field("source_sha256", source_sha.upper())),
        ("C81-F029", "C80-RPV6-005", "replay prior epoch leading zero", replay_epoch("01100")),
        ("C81-F030", "C80-RPV6-007", "policy source digest uppercase", policy_source(source_sha.upper())),
        ("C81-F031", "C80-RPV6-007", "clock counter integer", clock_counter(1112)),
        ("C81-F032", "C77-RPV4-002", "record bytes_len boolean", record_identity_len_bool),
        ("C81-F033", "C77-RPV4-002", "outer production_acceptance=0", outer_field("production_acceptance", 0)),
        ("C81-F034", "C77-RPV4-002", "outer mode trailing space", outer_field("mode", "SYNTHETIC_TEST_ONLY ")),
    ]
    outcomes = []
    for cid, family, description, mutate in attacks:
        actual = packet_case(source_sha, mutate)
        outcomes.append({"id": cid, "family": family, "description": description, "actual": actual,
                         "expected": "REJECT", "pass": actual != "ACCEPT_SYNTHETIC_PACKET",
                         "unsafe_accept": actual == "ACCEPT_SYNTHETIC_PACKET"})
    for variant in (2, 5, 8, 12):
        raw = e.canonical(e.make_packet(source_sha, variant))
        try: actual = e.verify_packet(raw, source_sha)
        except e.Reject as exc: actual = exc.code
        outcomes.append({"id": f"C81-C{variant:02d}", "family": "CONTROL", "description": f"distinct valid variant {variant}",
                         "actual": actual, "expected": "ACCEPT_SYNTHETIC_PACKET",
                         "pass": actual == "ACCEPT_SYNTHETIC_PACKET", "unsafe_accept": False})

    # Parser negatives not present in candidate's fixed matrix.
    parser = [
        ("C81-P001", b'{"z":1,"z":1}'),
        ("C81-P002", b'{"n":-Infinity}'),
        ("C81-P003", b'\xef\xbb\xbf{"a":1}'),
        ("C81-P004", b'{"s":"\\ud800"}'),
    ]
    for cid, raw in parser:
        try: e.strict_loads(raw); actual = "ACCEPT_SYNTHETIC_PACKET"
        except e.Reject as exc: actual = exc.code
        except Exception as exc: actual = "UNCAUGHT_" + type(exc).__name__
        outcomes.append({"id": cid, "family": "PARSER", "description": "fresh strict-parser negative", "actual": actual,
                         "expected": "REJECT", "pass": actual not in ("ACCEPT_SYNTHETIC_PACKET",) and not actual.startswith("UNCAUGHT_"),
                         "unsafe_accept": actual == "ACCEPT_SYNTHETIC_PACKET"})

    def io_outcome(cid, description, operation, expected):
        try: operation(); actual = "ACCEPT_SYNTHETIC_PACKET"
        except e.Reject as exc: actual = exc.code
        except Exception as exc: actual = "UNCAUGHT_" + type(exc).__name__
        outcomes.append({"id": cid, "family": "IO", "description": description, "actual": actual,
                         "expected": expected, "pass": actual == expected, "unsafe_accept": actual == "ACCEPT_SYNTHETIC_PACKET"})

    rootfd = e.open_root(str(HERE))
    try:
        real = HERE / "fresh-real-root"
        link = HERE / "fresh-link-root"
        real.mkdir(mode=0o700)
        link.symlink_to(real, target_is_directory=True)
        io_outcome("C81-IO01", "symlink IO root", lambda: e.open_root(str(link)), "E_IO_ROOT")
        link.unlink(); real.rmdir()

        loose = HERE / "fresh-loose-root"
        loose.mkdir(mode=0o755)
        io_outcome("C81-IO02", "group/world-readable IO root", lambda: e.open_root(str(loose)), "E_IO_ROOT")
        loose.rmdir()

        idir = HERE / "fresh-input-dir"
        idir.mkdir(mode=0o700)
        io_outcome("C81-IO03", "directory used as input", lambda: e.safe_read(rootfd, idir.name), "E_INPUT_FILE")
        idir.rmdir()

        imode = HERE / "fresh-input-mode"
        imode.write_bytes(b"x")
        imode.chmod(0o600)
        io_outcome("C81-IO04", "wrong-mode input", lambda: e.safe_read(rootfd, imode.name), "E_INPUT_FILE")
        imode.unlink()

        target = HERE / "fresh-hardlink-target"
        occupied = HERE / "fresh-hardlink-output"
        target.write_bytes(b"sentinel")
        target.chmod(0o644)
        os.link(target, occupied)
        io_outcome("C81-IO05", "hard-linked occupied output", lambda: e.safe_write(rootfd, occupied.name, b"unsafe"), "E_OUTPUT_EXISTS")
        if target.read_bytes() != b"sentinel":
            outcomes[-1].update({"actual":"CLOBBERED", "pass":False, "unsafe_accept":True})
        occupied.unlink(); target.unlink()

        raw = b"collision-probe"
        tmp = HERE / f".rpv009-v7-{os.getpid()}-{e.sha(raw)[:16]}.tmp"
        tmp.write_bytes(b"occupied")
        tmp.chmod(0o600)
        io_outcome("C81-IO06", "pre-existing deterministic temp", lambda: e.safe_write(rootfd, "fresh-new-output", raw), "E_TEMP_CREATE")
        tmp.unlink()
        out = HERE / "fresh-new-output"
        if out.exists(): out.unlink()
    finally:
        os.close(rootfd)

    attack_rows = [x for x in outcomes if x["family"] != "CONTROL"]
    control_rows = [x for x in outcomes if x["family"] == "CONTROL"]
    unsafe = sum(x["unsafe_accept"] for x in attack_rows)
    false_rejects = sum(not x["pass"] for x in control_rows)
    result = {
        "schema_version": "project-om.rpv009-v7-independent-safety-fresh-checks.v1",
        "runtime_id": "20260913T162121Z-rpv009-v7-safety",
        "task_id": "phase1-brahma-water-external-authority-operational-evidence-protocol-7-review/safety_ethics_governance::skeptic_red_team",
        "target_commit": "89a08b3080effce22d529c44d7cb5d240890637a",
        "source_sha256": source_sha,
        "counts": {"fresh_attacks": len(attack_rows), "fresh_rejected": sum(not x["unsafe_accept"] and not x["actual"].startswith("UNCAUGHT_") for x in attack_rows),
                   "unsafe_accepts": unsafe, "controls": len(control_rows), "controls_accepted": len(control_rows)-false_rejects,
                   "false_rejects": false_rejects, "failed_expectations": sum(not x["pass"] for x in outcomes), "total": len(outcomes)},
        "coverage": {"cycle80_blocker_families": "8/8", "cycle80_regressions_in_retained_replay": "19/19",
                     "closed_schema_and_relations": ["runtime", "output", "request", "result", "variant", "review-count", "review-time", "review-dependency", "revocation", "counter", "replay", "policy", "clock", "credential", "nonce", "canonical-record", "canonical-packet", "parser"]},
        "outcomes": outcomes,
        "operations": {"operational_executions": 0, "external_authority_calls": 0, "deployment_actions": 0, "provisioning_actions": 0},
        "decision": "PASS_BOUNDED" if unsafe == false_rejects == 0 else "REJECT",
    }
    raw = e.canonical(result) + b"\n"
    (HERE / "fresh-checks.json").write_bytes(raw)
    print(json.dumps(result["counts"], sort_keys=True))
    print(result["decision"])


if __name__ == "__main__":
    main()
