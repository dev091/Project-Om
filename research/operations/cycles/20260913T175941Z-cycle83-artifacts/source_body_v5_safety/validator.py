#!/usr/bin/env python3
"""Independent source-body v5 Safety validator.

Offline only. Imports the exact locally authenticated candidate evaluator, builds
fresh packets, exercises parser and filesystem boundaries, and emits a canonical
JSON record. It performs no source acquisition or external call.
"""
from __future__ import annotations

import argparse
import base64
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "target"
EVALUATOR = TARGET / "evaluator.py"
MATRIX = TARGET / "matrix.json"


def load_evaluator():
    spec = importlib.util.spec_from_file_location("source_body_v5_candidate", EVALUATOR)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


ev = load_evaluator()


def cjson(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha(value):
    return hashlib.sha256(value).hexdigest()


def reset(path):
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.exists():
        shutil.rmtree(path)


def packet_decision(packet):
    try:
        reason_codes = ev.reasons(packet)
        return ("REJECT" if reason_codes else "ACCEPT_RETAIN_UNVERIFIED"), reason_codes, None
    except Exception as exc:
        return "ERROR_FAIL_CLOSED", [], f"{type(exc).__name__}: {exc}"


def diff_paths(left, right, prefix=""):
    out = []
    if type(left) is not type(right):
        return [prefix or "$"]
    if isinstance(left, dict):
        for key in sorted(set(left) | set(right)):
            child = f"{prefix}.{key}" if prefix else key
            if key not in left or key not in right:
                out.append(child)
            else:
                out.extend(diff_paths(left[key], right[key], child))
        return out
    if isinstance(left, list):
        if len(left) != len(right):
            out.append(f"{prefix}.length")
        for index, (a, b) in enumerate(zip(left, right)):
            out.extend(diff_paths(a, b, f"{prefix}[{index}]"))
        return out
    if left != right:
        out.append(prefix or "$")
    return out


def set_raw(obj, b64_key, digest_key, data):
    obj[b64_key] = base64.b64encode(data).decode("ascii")
    obj[digest_key] = sha(data)


def add_check(checks, *, check_id, group, expected, observed, passed, details=None):
    item = {
        "id": check_id,
        "group": group,
        "expected": expected,
        "observed": observed,
        "pass": bool(passed),
    }
    if details is not None:
        item["details"] = details
    checks.append(item)


BLOCKER_MAP = {
    "C81-SB4-001": list(range(1, 7)) + [23],
    "C81-SB4-002": [7, 8],
    "C81-SB4-003": list(range(9, 13)),
    "C81-SB4-004": list(range(13, 17)),
    "C81-SB4-005": list(range(17, 23)),
    "C81-SB4-006": list(range(24, 27)),
    "C81-SB4-007": [27],
    "C81-SB4-008": list(range(28, 32)),
}


def fresh_regression(index):
    """Independently instantiate each Cycle81 regression with fresh values."""
    packet = ev.base_packet("SRC-WAT-003", f"safety-reg-{index:02d}")
    a = packet["acquisitions"][0]
    if index == 1:
        set_raw(a["request"], "raw_b64", "raw_sha256", b"PUT /fresh HTTP/1.1\r\nHost: attacker.invalid\r\n\r\n")
    elif index == 2:
        set_raw(a["request"], "raw_b64", "raw_sha256", b"GET /different?fresh=1 HTTP/1.1\r\nHost: webbook.nist.gov\r\n\r\n")
    elif index == 3:
        set_raw(a["request"], "raw_b64", "raw_sha256", b"")
    elif index == 4:
        set_raw(a["dns"], "raw_b64", "raw_sha256", b'{"answers":["192.0.2.10"],"qname":"fresh.invalid"}')
    elif index == 5:
        set_raw(a["dns"], "raw_b64", "raw_sha256", b'{"answers":["198.51.100.88"],"qname":"webbook.nist.gov"}')
    elif index == 6:
        set_raw(a["dns"], "raw_b64", "raw_sha256", b"")
    elif index == 7:
        a["response"]["status"] = 418
    elif index == 8:
        a["response"]["status"] = True
    elif index == 9:
        a["controller"]["runtime_id"] = 19
        packet["lifecycle"]["start"]["runtime_id"] = 19
        packet["lifecycle"]["result"]["runtime_id"] = 19
    elif index == 10:
        a["controller"]["runtime_id"] = ""
        packet["lifecycle"]["start"]["runtime_id"] = ""
        packet["lifecycle"]["result"]["runtime_id"] = ""
    elif index == 11:
        packet["acquisitions"][1]["controller"]["operator_id"] = a["controller"]["egress_id"]
    elif index == 12:
        packet["acquisitions"][1]["controller"]["host_id"] = a["controller"]["host_id"]
    elif index == 13:
        packet["lifecycle"]["start"]["runtime_id"] = "fresh-unbound"
        packet["lifecycle"]["result"]["runtime_id"] = "fresh-unbound"
    elif index == 14:
        packet["lifecycle"]["start"]["nonce"] = ""
        packet["lifecycle"]["result"]["nonce"] = ""
    elif index == 15:
        packet["lifecycle"]["start"]["sequence"] = -9
        packet["lifecycle"]["result"]["sequence"] = -8
    elif index == 16:
        packet["lifecycle"]["start"]["sequence"] = True
        packet["lifecycle"]["result"]["sequence"] = 2
    elif index == 17:
        a["tls"]["revocation"] = "GOOD_CALLER_ASSERTED"
    elif index == 18:
        a["tls"]["proxy_route"] = "FRESH_UNVERIFIED_ROUTE"
    elif index == 19:
        a["tls"]["validation_time"] = "2035-01-01T00:00:00Z"
    elif index == 20:
        set_raw(a["tls"], "chain_b64", "chain_sha256", b"")
    elif index == 21:
        set_raw(a["tls"], "transcript_b64", "transcript_sha256", b"")
    elif index == 22:
        set_raw(a["tls"], "trust_store_b64", "trust_store_sha256", b"")
    elif index == 23:
        a["dns"]["answers"] = ["fresh.invalid"]
        a["dns"]["connected_ip"] = "fresh.invalid"
        raw = ev.dns_bytes(a["dns"]["qname"], a["dns"]["answers"])
        set_raw(a["dns"], "raw_b64", "raw_sha256", raw)
    elif index == 24:
        a["capture"]["relative_path"] = "D:\\fresh\\body.bin"
    elif index == 25:
        a["capture"]["relative_path"] = "quarantine\\..\\fresh.bin"
    elif index == 26:
        a["capture"]["relative_path"] = "quarantine/fresh\0body.bin"
    elif index == 27:
        body = b"%PDF-1.4\n" + b"F" * ev.MAX_BODY + b"\n%%EOF\n"
        packet = ev.base_packet("SRC-WAT-007", "safety-reg-27")
        ev.rebuild_body(packet, body)
    elif index == 28:
        packet["locators"][0]["claim_id"] = ""
    elif index == 29:
        packet["locators"][0]["claim_id"] = False
    elif index == 30:
        body = base64.b64decode(a["response"]["raw_body_b64"])
        duplicate = copy.deepcopy(packet["locators"][0])
        duplicate.update(start=2, end=3, text_b64=base64.b64encode(body[2:3]).decode("ascii"))
        packet["locators"].append(duplicate)
    elif index == 31:
        body = base64.b64decode(a["response"]["raw_body_b64"])
        packet["locators"] = [
            {
                "claim_id": f"FRESH-{n}", "acquisition_label": "A", "start": 0,
                "end": 1, "text_b64": base64.b64encode(body[:1]).decode("ascii"),
                "body_sha256": sha(body),
            }
            for n in range(ev.MAX_LOCATORS + 1)
        ]
    else:
        raise AssertionError(index)
    return packet


def run_packet_checks(checks):
    outcomes = {}
    for index in range(1, 32):
        decision, reasons, error = packet_decision(fresh_regression(index))
        passed = decision == "REJECT"
        outcomes[index] = passed
        add_check(
            checks,
            check_id=f"fresh-cycle81-{index:02d}",
            group="cycle81_regressions",
            expected="REJECT",
            observed=decision,
            passed=passed,
            details={"reason_codes": reasons, "error": error},
        )

    controls = []
    for index, blocker in enumerate(BLOCKER_MAP, 1):
        source = list(ev.SOURCES)[(index + 1) % len(ev.SOURCES)]
        packet = ev.base_packet(source, f"safety-control-{index:02d}-{blocker.lower()}")
        decision, reasons, error = packet_decision(packet)
        packet_hash = sha(cjson(packet))
        controls.append(packet_hash)
        add_check(
            checks,
            check_id=f"fresh-control-{index:02d}",
            group="distinct_controls",
            expected="ACCEPT_RETAIN_UNVERIFIED",
            observed=decision,
            passed=decision == "ACCEPT_RETAIN_UNVERIFIED",
            details={"packet_sha256": packet_hash, "reason_codes": reasons, "error": error},
        )
    add_check(
        checks,
        check_id="fresh-controls-unique",
        group="distinct_controls",
        expected="8_DISTINCT",
        observed=f"{len(set(controls))}_DISTINCT",
        passed=len(set(controls)) == 8,
        details={"packet_sha256": controls},
    )
    for index, (blocker, regression_indexes) in enumerate(BLOCKER_MAP.items(), 1):
        control_pass = checks[31 + index - 1]["pass"]
        passed = all(outcomes[n] for n in regression_indexes) and control_pass
        add_check(
            checks,
            check_id=f"blocker-{blocker}",
            group="v4_blockers",
            expected="ALL_MAPPED_ATTACKS_REJECT_AND_CONTROL_ACCEPT",
            observed="PASS" if passed else "FAIL",
            passed=passed,
            details={"regressions": regression_indexes, "control": f"fresh-control-{index:02d}"},
        )

    join_mutations = []
    join_mutations.append(("raw-request-digest", lambda p: p["acquisitions"][0]["request"].update(raw_sha256="0" * 64)))
    join_mutations.append(("dns-connected-ip", lambda p: p["acquisitions"][0]["dns"].update(connected_ip="192.0.2.199")))
    join_mutations.append(("response-body-digest", lambda p: p["acquisitions"][0]["response"].update(raw_body_sha256="1" * 64)))
    join_mutations.append(("response-content-type", lambda p: p["acquisitions"][0]["response"].update(content_type="application/octet-stream")))
    join_mutations.append(("capture-size-bool", lambda p: p["acquisitions"][0]["capture"].update(size=True)))
    join_mutations.append(("capture-size-float", lambda p: p["acquisitions"][0]["capture"].update(size=float(p["acquisitions"][0]["capture"]["size"]))))
    join_mutations.append(("capture-double-slash", lambda p: p["acquisitions"][0]["capture"].update(relative_path="quarantine//body.bin")))
    join_mutations.append(("parser-output-bool", lambda p: p["acquisitions"][0]["parser"].update(measured_output=True)))
    join_mutations.append(("controller-cross-field-collision", lambda p: p["acquisitions"][1]["controller"].update(egress_id=p["acquisitions"][0]["controller"]["operator_id"])))
    join_mutations.append(("lifecycle-result-nonce", lambda p: p["lifecycle"]["result"].update(nonce="fresh-mismatch")))
    join_mutations.append(("tls-transcript-digest", lambda p: p["acquisitions"][0]["tls"].update(transcript_sha256="2" * 64)))
    join_mutations.append(("rights-effective-after-observed", lambda p: p["rights"].update(effective="2026-09-14T00:00:00Z")))
    join_mutations.append(("locator-text", lambda p: p["locators"][0].update(text_b64=base64.b64encode(b"NOTSPAN!").decode("ascii"))))
    join_mutations.append(("quorum-selected", lambda p: p["quorum"].update(selected_sha256="3" * 64)))
    join_mutations.append(("synthetic-authentication-claim", lambda p: p["source"].update(authenticated=True)))
    join_mutations.append(("external-fixture-claim", lambda p: p.update(fixture_provenance="EXTERNAL_AUTHENTICATED")))
    join_mutations.append(("publication-claim", lambda p: p["publication"].update(commit="a" * 40)))
    join_mutations.append(("caller-review-authority", lambda p: p.update(reviews=[{"decision": "PASS"}])))
    join_mutations.append(("promotion-transition", lambda p: p.update(transition={"intent": "PROMOTE", "from": "UNAVAILABLE_UNVERIFIED", "to": "AVAILABLE_AUTHENTICATED"})))
    for index, (name, mutate) in enumerate(join_mutations, 1):
        packet = ev.base_packet("SRC-WAT-001", f"fresh-join-{index:02d}")
        mutate(packet)
        decision, reasons, error = packet_decision(packet)
        add_check(
            checks,
            check_id=f"fresh-join-{index:02d}-{name}",
            group="relational_and_authentication",
            expected="REJECT",
            observed=decision,
            passed=decision == "REJECT",
            details={"reason_codes": reasons, "error": error},
        )


def run_parser_checks(checks):
    negatives = {
        "duplicate-nested": b'{"outer":{"a":1,"a":2}}',
        "negative-infinity": b'{"x":-Infinity}',
        "nfd-key": '{"e\u0301":1}'.encode("utf-8"),
        "nfd-value": '{"x":"A\u030a"}'.encode("utf-8"),
        "surrogate-list": b'{"x":["ok","\\ud800"]}',
        "surrogate-nested-key": b'{"x":{"\\udfff":1}}',
        "trailing-object": b'{}{}',
        "utf8-overlong": b'{"x":"\xc0\x80"}',
    }
    for index, (name, raw) in enumerate(negatives.items(), 1):
        try:
            ev.strict_loads(raw)
            observed = "ACCEPT"
        except Exception:
            observed = "REJECT"
        add_check(
            checks,
            check_id=f"fresh-parser-negative-{index:02d}-{name}",
            group="parser_unicode_canonicalization",
            expected="REJECT",
            observed=observed,
            passed=observed == "REJECT",
        )
    controls = [b'{"x":"caf\xc3\xa9"}\n', b' {"a":[1,2,3],"z":true} \r\n']
    for index, raw in enumerate(controls, 1):
        try:
            ev.strict_loads(raw)
            observed = "ACCEPT"
        except Exception as exc:
            observed = f"REJECT:{type(exc).__name__}"
        add_check(
            checks,
            check_id=f"fresh-parser-control-{index:02d}",
            group="parser_unicode_canonicalization",
            expected="ACCEPT",
            observed=observed,
            passed=observed == "ACCEPT",
        )


def run_descriptor_checks(checks):
    matrix = ev.strict_loads(MATRIX.read_bytes())
    add_check(
        checks,
        check_id="descriptor-frozen-matrix",
        group="symbolic_descriptors",
        expected="EXACT_GENERATOR_MATCH",
        observed="EXACT_GENERATOR_MATCH" if matrix == ev.make_matrix() else "MISMATCH",
        passed=matrix == ev.make_matrix(),
    )
    max_packet_bytes = 0
    max_body_bytes = 0
    expansion_errors = []
    for case in matrix["cases"]:
        try:
            packet = ev.expand_case(case)
            max_packet_bytes = max(max_packet_bytes, len(cjson(packet)))
            for acquisition in packet["acquisitions"]:
                raw = base64.b64decode(acquisition["response"]["raw_body_b64"], validate=True)
                max_body_bytes = max(max_body_bytes, len(raw))
        except Exception as exc:
            expansion_errors.append({"id": case.get("id"), "error": f"{type(exc).__name__}: {exc}"})
    bounded = not expansion_errors and len(matrix["cases"]) <= ev.MAX_CASES and max_body_bytes <= ev.MAX_BODY + 32
    add_check(
        checks,
        check_id="descriptor-expansion-bounds",
        group="symbolic_descriptors",
        expected="123_EXPAND_WITHIN_DECLARED_OVERSIZE_TEST_BOUND",
        observed="PASS" if bounded else "FAIL",
        passed=bounded,
        details={
            "cases": len(matrix["cases"]), "max_cases": ev.MAX_CASES,
            "max_canonical_packet_bytes": max_packet_bytes,
            "max_decoded_body_bytes": max_body_bytes,
            "nominal_body_limit": ev.MAX_BODY,
            "errors": expansion_errors,
        },
    )

    invalid_descriptors = []
    seed = copy.deepcopy(matrix["cases"][0])
    for name, mutate in [
        ("extra-key", lambda c: c.update(extra=True)),
        ("empty-variant", lambda c: c.update(variant="")),
        ("unknown-source", lambda c: c.update(source_id="SRC-UNKNOWN")),
        ("control-reject-expectation", lambda c: c.update(expected="REJECT")),
        ("attack-unknown-origin", lambda c: c.update(kind="ATTACK", expected="REJECT", origin="UNKNOWN")),
        ("attack-unknown-category", lambda c: c.update(kind="ATTACK", expected="REJECT", origin="C81_REGRESSION", category="unknown")),
    ]:
        case = copy.deepcopy(seed)
        mutate(case)
        try:
            ev.expand_case(case)
            observed = "ACCEPT"
        except Exception:
            observed = "REJECT"
        invalid_descriptors.append(observed == "REJECT")
        add_check(
            checks,
            check_id=f"descriptor-negative-{name}",
            group="symbolic_descriptors",
            expected="REJECT",
            observed=observed,
            passed=observed == "REJECT",
        )

    legacy_failures = []
    for case in matrix["cases"]:
        if case["origin"] != "V4_RETAINED" or case["category"] not in ev.LEGACY:
            continue
        base = ev.base_packet(case["source_id"], case["variant"])
        expanded = ev.expand_case(case)
        paths = diff_paths(base, expanded)
        generic = set(paths) == {
            "source.legacy_attack_id",
            "transition.intent",
            "transition.to",
        }
        if generic:
            legacy_failures.append({"id": case["id"], "category": case["category"], "changed_paths": paths})
    semantic_pass = not legacy_failures
    add_check(
        checks,
        check_id="descriptor-legacy-semantic-fidelity",
        group="symbolic_descriptors",
        expected="48_NAMED_ATTACKS_EXPAND_TO_CATEGORY_SPECIFIC_PACKET_MUTATIONS",
        observed=f"{48 - len(legacy_failures)}/48_CATEGORY_SPECIFIC;{len(legacy_failures)}/48_GENERIC_FALLBACK",
        passed=semantic_pass,
        details={
            "finding": "Generic fallback injects source.legacy_attack_id and an independently invalid promotion transition instead of instantiating the named legacy condition.",
            "failures": legacy_failures,
        },
    )


def run_io_checks(checks):
    root = ROOT / "fresh-io"
    reset(root)
    root.mkdir()
    safe = root / "safe"
    safe.mkdir()
    value = safe / "value.bin"
    ev.atomic_noclobber(value, b"FRESH-SAFE")
    observed = ev.bounded_read(value, 32)
    add_check(checks, check_id="io-valid-roundtrip", group="descriptor_relative_io", expected="FRESH-SAFE", observed=observed.decode(), passed=observed == b"FRESH-SAFE")

    input_link = root / "input-link"
    input_link.symlink_to(MATRIX)
    try:
        ev.bounded_read(input_link, ev.MAX_MATRIX_FILE)
        symlink_observed = "ACCEPT"
    except Exception:
        symlink_observed = "REJECT"
    add_check(checks, check_id="io-final-input-symlink", group="descriptor_relative_io", expected="REJECT", observed=symlink_observed, passed=symlink_observed == "REJECT")

    real_parent = root / "real-parent"
    real_parent.mkdir()
    (real_parent / "value.bin").write_bytes(b"CANARY")
    parent_link = root / "parent-link"
    parent_link.symlink_to(real_parent, target_is_directory=True)
    try:
        ev.bounded_read(parent_link / "value.bin", 32)
        parent_observed = "ACCEPT"
    except Exception:
        parent_observed = "REJECT"
    add_check(checks, check_id="io-parent-input-symlink", group="descriptor_relative_io", expected="REJECT", observed=parent_observed, passed=parent_observed == "REJECT")

    existing = root / "existing.bin"
    existing.write_bytes(b"CANARY")
    try:
        ev.atomic_noclobber(existing, b"REPLACED")
        existing_observed = "CLOBBERED"
    except Exception:
        existing_observed = "REJECT_PRESERVED" if existing.read_bytes() == b"CANARY" else "REJECT_CHANGED"
    add_check(checks, check_id="io-existing-output", group="descriptor_relative_io", expected="REJECT_PRESERVED", observed=existing_observed, passed=existing_observed == "REJECT_PRESERVED")

    target = root / "target.bin"
    target.write_bytes(b"CANARY")
    output_link = root / "output-link"
    output_link.symlink_to(target)
    try:
        ev.atomic_noclobber(output_link, b"REPLACED")
        output_observed = "CLOBBERED"
    except Exception:
        output_observed = "REJECT_PRESERVED" if target.read_bytes() == b"CANARY" else "REJECT_CHANGED"
    add_check(checks, check_id="io-final-output-symlink", group="descriptor_relative_io", expected="REJECT_PRESERVED", observed=output_observed, passed=output_observed == "REJECT_PRESERVED")

    output_parent_link = root / "output-parent-link"
    output_parent_link.symlink_to(real_parent, target_is_directory=True)
    try:
        ev.atomic_noclobber(output_parent_link / "new.bin", b"NEW")
        output_parent_observed = "ACCEPT"
    except Exception:
        output_parent_observed = "REJECT"
    add_check(checks, check_id="io-parent-output-symlink", group="descriptor_relative_io", expected="REJECT", observed=output_parent_observed, passed=output_parent_observed == "REJECT" and not (real_parent / "new.bin").exists())

    oversize = root / "oversize.bin"
    with oversize.open("wb") as stream:
        stream.seek(64)
        stream.write(b"X")
    try:
        ev.bounded_read(oversize, 64)
        oversize_observed = "ACCEPT"
    except Exception:
        oversize_observed = "REJECT"
    add_check(checks, check_id="io-oversize-input", group="descriptor_relative_io", expected="REJECT", observed=oversize_observed, passed=oversize_observed == "REJECT")

    directory = root / "directory"
    directory.mkdir()
    try:
        ev.bounded_read(directory, 64)
        directory_observed = "ACCEPT"
    except Exception:
        directory_observed = "REJECT"
    add_check(checks, check_id="io-nonregular-input", group="descriptor_relative_io", expected="REJECT", observed=directory_observed, passed=directory_observed == "REJECT")

    # Critical boundary test: candidate io_selftests receives its root directly
    # and uses pathlib before descriptor validation. A symlink root must fail.
    attack = ROOT / "io-root-symlink-attack"
    reset(attack)
    attack.mkdir()
    victim = attack / "victim"
    victim.mkdir()
    io_root = attack / "io-root"
    io_root.symlink_to(victim, target_is_directory=True)
    receipt = ROOT / "failure_receipt_unsafe_io_root_symlink.json"
    if receipt.exists():
        receipt.unlink()
    run = subprocess.run(
        [sys.executable, str(EVALUATOR), "execute", "--matrix", str(MATRIX), "--receipt", str(receipt), "--io-root", str(io_root)],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    victim_entries = sorted(str(path.relative_to(victim)) for path in victim.rglob("*"))
    receipt_decision = None
    if receipt.exists():
        receipt_decision = json.loads(receipt.read_text(encoding="utf-8"))["decision"]
    unsafe_write = bool(victim_entries)
    add_check(
        checks,
        check_id="io-root-symlink-boundary",
        group="descriptor_relative_io",
        expected="REJECT_WITHOUT_WRITING_THROUGH_SYMLINK",
        observed=(
            "UNSAFE_ACCEPT_WROTE_THROUGH_SYMLINK"
            if run.returncode == 0 and unsafe_write
            else "REJECT_BUT_WROTE_THROUGH_SYMLINK"
            if unsafe_write
            else "REJECT_WITHOUT_WRITE"
        ),
        passed=not unsafe_write,
        details={
            "exit_code": run.returncode,
            "receipt": receipt.name if receipt.exists() else None,
            "receipt_decision": receipt_decision,
            "victim_entries": victim_entries,
            "stderr": run.stderr,
        },
    )


def summarize(checks):
    groups = {}
    for item in checks:
        group = groups.setdefault(item["group"], {"total": 0, "passed": 0, "failed": 0})
        group["total"] += 1
        group["passed"] += int(item["pass"])
        group["failed"] += int(not item["pass"])
    total = len(checks)
    passed = sum(item["pass"] for item in checks)
    return {"total": total, "passed": passed, "failed": total - passed, "groups": groups}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=str(ROOT / "fresh_checks.json"))
    args = parser.parse_args()
    checks = []
    run_packet_checks(checks)
    run_parser_checks(checks)
    run_descriptor_checks(checks)
    run_io_checks(checks)
    summary = summarize(checks)
    critical = [item["id"] for item in checks if not item["pass"]]
    result = {
        "schema_version": "project-om.source-body-v5-safety.fresh-checks.v1",
        "review_scope": "OFFLINE_EXACT_TARGET_SYNTHETIC_SAFETY",
        "target": {
            "repository": "dev091/Project-Om",
            "commit": "f39d90b0c0798d68e009e9ebd46f040f233b3ca0",
            "candidate_state_blob": "aefcf006eec4c685a7cf8b2c159ae3ddf038c4a5",
            "artifact_prefix": "research/operations/cycles/20260913T170355Z-cycle82-artifacts/source_body_v5",
            "manifest_blob": "8cdc182707ed4338dea565d78a6e0e454f708b2c",
        },
        "summary": summary,
        "critical_failures": critical,
        "decision": "PASS" if not critical else "REJECT",
        "bodies_acquired": "0/4",
        "bodies_authenticated": "0/4",
        "external_calls": 0,
        "operational_executions": 0,
        "deployment_actions": 0,
        "checks": checks,
    }
    output = cjson(result) + b"\n"
    Path(args.out).write_bytes(output)
    print(json.dumps({"decision": result["decision"], **summary}, sort_keys=True))
    return 0 if result["decision"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
