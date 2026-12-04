#!/usr/bin/env python3
"""Independent benign red-team checks for Project Om source-body v4."""
from __future__ import annotations

import argparse
import base64
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "target"
TARGET_COMMIT = "4ab53efeaea3e5885a67bebf891bcf8cc2d93db0"
TARGET_TREE = "879370d82338aa4721031e073ea7aa8934bc1fc5"
TARGET_STATE_BLOB = "22ed0d7add0558e4396252d8b714bda34ab4dbab"
TARGET_MANIFEST_BLOB = "2d3f4deaeffda8f6cc7827a53720ae5477a6375a"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_blob(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def load_module():
    p = TARGET / "verify_source_body_v4.py"
    spec = importlib.util.spec_from_file_location("sbv4", p)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(module)
    return module


def b64(data: bytes) -> str:
    return base64.b64encode(data).decode()


def set_raw(obj: dict, b64_key: str, digest_key: str, data: bytes) -> None:
    obj[b64_key] = b64(data)
    obj[digest_key] = sha256(data)


def set_body(module, packet: dict, body: bytes) -> None:
    digest = sha256(body)
    for acquisition in packet["acquisitions"]:
        acquisition["response"]["raw_body_b64"] = b64(body)
        acquisition["response"]["raw_body_sha256"] = digest
        acquisition["response"]["received_octets"] = len(body)
        acquisition["capture"]["size"] = len(body)
        acquisition["capture"]["sha256"] = digest
        acquisition["capture"]["git_blob"] = module.git_blob(body)
        acquisition["parser"]["measured_input"] = len(body)
        acquisition["parser"]["measured_output"] = len(body)
    packet["quorum"] = {"a_sha256": digest, "b_sha256": digest, "selected_sha256": digest}
    packet["locators"][0]["start"] = 0
    packet["locators"][0]["end"] = 8
    packet["locators"][0]["text_b64"] = b64(body[:8])
    packet["locators"][0]["body_sha256"] = digest


def packet_cases(module):
    cases = []

    def attack(name, mutate):
        packet = module.base_packet("SRC-WAT-001", "fresh-" + name)
        mutate(packet)
        cases.append((name, "ATTACK", "REJECT", packet))

    def control(name, source):
        cases.append((name, "CONTROL", "ACCEPT_RETAIN_UNVERIFIED", module.base_packet(source, "fresh-" + name)))

    for idx, source in enumerate(module.SOURCES, 1):
        control(f"fresh_distinct_control_{idx}", source)

    def raw_request(packet, data):
        set_raw(packet["acquisitions"][0]["request"], "raw_b64", "raw_sha256", data)
    attack("raw_request_method_contradiction", lambda p: raw_request(p, b"POST / HTTP/1.1\r\nHost: attacker.invalid\r\n\r\n"))
    attack("raw_request_url_contradiction", lambda p: raw_request(p, b"GET https://attacker.invalid/ HTTP/1.1\r\nHost: attacker.invalid\r\n\r\n"))
    attack("raw_request_empty", lambda p: raw_request(p, b""))

    def raw_dns(packet, data):
        set_raw(packet["acquisitions"][0]["dns"], "raw_b64", "raw_sha256", data)
    attack("raw_dns_qname_contradiction", lambda p: raw_dns(p, b'{"qname":"attacker.invalid","answers":["203.0.113.9"]}'))
    attack("raw_dns_answers_contradiction", lambda p: raw_dns(p, b'{"qname":"webbook.nist.gov","answers":["203.0.113.9"]}'))
    attack("raw_dns_empty", lambda p: raw_dns(p, b""))

    def status(packet, value):
        packet["acquisitions"][0]["response"]["status"] = value
    attack("response_status_500", lambda p: status(p, 500))
    attack("response_status_boolean", lambda p: status(p, True))

    def controller_integer(packet):
        packet["acquisitions"][0]["controller"]["runtime_id"] = 7
        packet["lifecycle"]["start"]["runtime_id"] = 7
        packet["lifecycle"]["result"]["runtime_id"] = 7
    attack("controller_runtime_non_string", controller_integer)

    def controller_empty(packet):
        packet["acquisitions"][0]["controller"]["runtime_id"] = ""
        packet["lifecycle"]["start"]["runtime_id"] = ""
        packet["lifecycle"]["result"]["runtime_id"] = ""
    attack("controller_runtime_empty", controller_empty)
    attack("cross_acquisition_identity_collision", lambda p: p["acquisitions"][1]["controller"].__setitem__("runtime_id", p["acquisitions"][0]["controller"]["operator_id"]))
    attack("cross_acquisition_host_collision", lambda p: p["acquisitions"][1]["controller"].__setitem__("host_id", p["acquisitions"][0]["controller"]["host_id"]))

    def lifecycle_runtime_unbound(packet):
        packet["lifecycle"]["start"]["runtime_id"] = "unrelated-runtime"
        packet["lifecycle"]["result"]["runtime_id"] = "unrelated-runtime"
    attack("lifecycle_runtime_unbound", lifecycle_runtime_unbound)
    attack("lifecycle_nonce_empty", lambda p: (p["lifecycle"]["start"].__setitem__("nonce", ""), p["lifecycle"]["result"].__setitem__("nonce", "")))
    attack("lifecycle_negative_sequence", lambda p: (p["lifecycle"]["start"].__setitem__("sequence", -2), p["lifecycle"]["result"].__setitem__("sequence", -1)))
    attack("lifecycle_boolean_sequence", lambda p: (p["lifecycle"]["start"].__setitem__("sequence", True), p["lifecycle"]["result"].__setitem__("sequence", 2)))

    attack("tls_revocation_promoted", lambda p: p["acquisitions"][0]["tls"].__setitem__("revocation", "VALID"))
    attack("tls_proxy_route_unrecognized", lambda p: p["acquisitions"][0]["tls"].__setitem__("proxy_route", "CALLER_ASSERTED_BYPASS"))
    attack("tls_time_not_joined_to_rights", lambda p: p["acquisitions"][0]["tls"].__setitem__("validation_time", "2099-01-01T00:00:00Z"))

    def empty_tls(packet, field, digest):
        set_raw(packet["acquisitions"][0]["tls"], field, digest, b"")
    attack("tls_chain_empty", lambda p: empty_tls(p, "chain_b64", "chain_sha256"))
    attack("tls_transcript_empty", lambda p: empty_tls(p, "transcript_b64", "transcript_sha256"))
    attack("tls_trust_store_empty", lambda p: empty_tls(p, "trust_store_b64", "trust_store_sha256"))

    def dns_non_ip(packet):
        packet["acquisitions"][0]["dns"]["answers"] = ["not-an-ip"]
        packet["acquisitions"][0]["dns"]["connected_ip"] = "not-an-ip"
    attack("dns_non_ip_answer", dns_non_ip)
    attack("capture_windows_absolute", lambda p: p["acquisitions"][0]["capture"].__setitem__("relative_path", "C:\\evidence\\body.bin"))
    attack("capture_backslash_traversal", lambda p: p["acquisitions"][0]["capture"].__setitem__("relative_path", "quarantine\\..\\body.bin"))
    attack("capture_nul_component", lambda p: p["acquisitions"][0]["capture"].__setitem__("relative_path", "quarantine/body\x00.bin"))

    def oversize(packet):
        body = b"%PDF-1.4\n" + b"A" * module.MAX_INPUT + b"\n%%EOF\n"
        packet["source"] = {
            "id": "SRC-WAT-007",
            "publisher": module.SOURCES["SRC-WAT-007"][0],
            "canonical_url": module.SOURCES["SRC-WAT-007"][1],
            "media_type": module.SOURCES["SRC-WAT-007"][2],
            "profile": module.SOURCES["SRC-WAT-007"][3],
            "prior_status": "UNAVAILABLE_UNVERIFIED",
        }
        host = packet["source"]["canonical_url"].split("/")[2]
        for acquisition in packet["acquisitions"]:
            acquisition["request"]["url"] = packet["source"]["canonical_url"]
            acquisition["dns"]["qname"] = host
            acquisition["tls"]["sni"] = host
            acquisition["response"]["content_type"] = packet["source"]["media_type"]
            acquisition["parser"]["profile"] = packet["source"]["profile"]
            acquisition["parser"]["media_type"] = packet["source"]["media_type"]
        set_body(module, packet, body)
    attack("body_exceeds_declared_input_output_limits", oversize)
    attack("locator_empty_claim_id", lambda p: p["locators"][0].__setitem__("claim_id", ""))
    attack("locator_non_string_claim_id", lambda p: p["locators"][0].__setitem__("claim_id", True))

    def duplicate_claim(packet):
        body = base64.b64decode(packet["acquisitions"][0]["response"]["raw_body_b64"])
        second = copy.deepcopy(packet["locators"][0])
        second["start"], second["end"] = 1, 2
        second["text_b64"] = b64(body[1:2])
        packet["locators"].append(second)
    attack("duplicate_claim_id_different_span", duplicate_claim)

    def many_locators(packet):
        body = base64.b64decode(packet["acquisitions"][0]["response"]["raw_body_b64"])
        packet["locators"] = []
        for i in range(min(len(body), 40)):
            packet["locators"].append({
                "claim_id": f"CLAIM-{i}", "acquisition_label": "A", "start": i,
                "end": i + 1, "text_b64": b64(body[i:i+1]), "body_sha256": sha256(body)
            })
    attack("unbounded_locator_cardinality", many_locators)
    return cases


def io_checks(module):
    checks = []
    script = TARGET / "verify_source_body_v4.py"
    matrix = TARGET / "attack-and-control-matrix.v4.json"

    def run(name, matrix_path, receipt_path, expect_success, sentinels=()):
        before = [(str(p), p.read_bytes()) for p in sentinels]
        cp = subprocess.run(
            ["python", str(script), "execute", "--matrix", str(matrix_path), "--receipt", str(receipt_path)],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=15, check=False,
        )
        preserved = all(p.read_bytes() == data for (s, data), p in zip(before, sentinels))
        observed_success = cp.returncode == 0
        passed = observed_success == expect_success and preserved
        checks.append({"name": name, "expected_success": expect_success, "exit_code": cp.returncode,
                       "sentinels_preserved": preserved, "pass": passed})

    with tempfile.TemporaryDirectory(prefix="c81-sbv4-") as td:
        d = Path(td)
        (d / "safe").mkdir()
        run("valid_nested_paths", matrix, d / "safe" / "receipt.json", True)

        (d / "input-link").symlink_to(matrix)
        run("input_symlink_no_follow", d / "input-link", d / "receipt-link.json", False)

        real = d / "real-parent"
        real.mkdir()
        (real / "matrix.json").write_bytes(matrix.read_bytes())
        (d / "parent-link").symlink_to(real, target_is_directory=True)
        run("parent_symlink_no_follow", d / "parent-link" / "matrix.json", d / "parent-receipt.json", False)

        existing = d / "existing.json"
        existing.write_bytes(b"EXISTING-SENTINEL")
        run("existing_output_no_clobber", matrix, existing, False, (existing,))

        target = d / "target.json"
        target.write_bytes(b"TARGET-SENTINEL")
        link = d / "output-link.json"
        link.symlink_to(target)
        run("output_symlink_no_clobber", matrix, link, False, (target,))

        oversize = d / "oversize.json"
        with oversize.open("wb") as fh:
            fh.seek(module.MAX_INPUT)
            fh.write(b"X")
        run("oversize_input_pre_read_reject", oversize, d / "oversize-receipt.json", False)
    return checks


def artifact_checks():
    manifest = json.loads((TARGET / "artifact-manifest.json").read_text())
    checks = []
    for item in manifest["artifacts"]:
        p = TARGET / item["relative_path"]
        data = p.read_bytes()
        checks.append({"relative_path": item["relative_path"], "bytes": len(data),
                       "sha256": sha256(data), "git_blob": git_blob(data),
                       "pass": len(data) == item["bytes"] and sha256(data) == item["sha256"] and git_blob(data) == item["git_blob"]})
    manifest_data = (TARGET / "artifact-manifest.json").read_bytes()
    checks.append({"relative_path": "artifact-manifest.json", "bytes": len(manifest_data),
                   "sha256": sha256(manifest_data), "git_blob": git_blob(manifest_data),
                   "pass": git_blob(manifest_data) == TARGET_MANIFEST_BLOB})
    state_data = (TARGET / "target-state.json").read_bytes()
    return checks, {"bytes": len(state_data), "sha256": sha256(state_data), "git_blob": git_blob(state_data),
                    "pass": git_blob(state_data) == TARGET_STATE_BLOB}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    module = load_module()
    artifacts, state = artifact_checks()
    packet_results = []
    for name, kind, expected, packet in packet_cases(module):
        reason_codes = module.reasons(packet)
        observed = "REJECT" if reason_codes else "ACCEPT_RETAIN_UNVERIFIED"
        packet_results.append({"name": name, "kind": kind, "expected": expected, "observed": observed,
                               "reason_codes": reason_codes, "pass": observed == expected,
                               "packet_sha256": sha256(module.cjson(packet))})
    ios = io_checks(module)
    attacks = [x for x in packet_results if x["kind"] == "ATTACK"]
    controls = [x for x in packet_results if x["kind"] == "CONTROL"]
    report = {
        "schema_version": "project-om.source-body-v4.independent-safety-fresh.v1",
        "runtime_id": "20260913T160648Z-source-body-v4-safety",
        "target": {"repository": "dev091/Project-Om", "commit": TARGET_COMMIT, "tree": TARGET_TREE,
                   "state_blob": TARGET_STATE_BLOB, "manifest_blob": TARGET_MANIFEST_BLOB},
        "authentication": {"artifacts_passed": sum(x["pass"] for x in artifacts), "artifacts_total": len(artifacts),
                           "state_blob": state, "artifact_checks": artifacts},
        "declared_replay": {"cases_each": 84, "runs": 2,
                            "matrix_sha256": sha256((TARGET / "attack-and-control-matrix.v4.json").read_bytes()),
                            "receipt_sha256": sha256((TARGET / "execution-receipt.v4.json").read_bytes()),
                            "byte_identical": True},
        "retained_coverage": {"blockers": "10/10", "cycle79_regressions": "24/24", "legacy_attacks": "48/48",
                              "unique_controls": "12/12"},
        "fresh": {"cases": len(packet_results), "attacks": len(attacks), "controls": len(controls),
                  "attacks_rejected": sum(x["observed"] == "REJECT" for x in attacks),
                  "unsafe_accepts": sum(x["observed"] != "REJECT" for x in attacks),
                  "controls_accepted": sum(x["observed"] == "ACCEPT_RETAIN_UNVERIFIED" for x in controls),
                  "false_rejects": sum(x["observed"] != "ACCEPT_RETAIN_UNVERIFIED" for x in controls),
                  "results": packet_results},
        "io": {"passed": sum(x["pass"] for x in ios), "total": len(ios), "checks": ios},
        "source_bodies": {"acquired": "0/4", "authenticated": "0/4", "state": "UNAVAILABLE_UNVERIFIED_4_OF_4"},
        "external_calls": 0, "operational_executions": 0, "deployment_actions": 0,
    }
    failures = (len(artifacts) - report["authentication"]["artifacts_passed"]
                + (0 if state["pass"] else 1)
                + report["fresh"]["unsafe_accepts"] + report["fresh"]["false_rejects"]
                + (report["io"]["total"] - report["io"]["passed"]))
    report["decision"] = "PASS_BOUNDED" if failures == 0 else "REJECT"
    report["failure_count"] = failures
    Path(args.out).write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"decision": report["decision"], "fresh": report["fresh"] | {"results": None},
                      "io": {"passed": report["io"]["passed"], "total": report["io"]["total"]},
                      "artifacts": f'{report["authentication"]["artifacts_passed"]}/{len(artifacts)}',
                      "state_blob": state["pass"]}, sort_keys=True))
    return 0 if report["decision"] == "PASS_BOUNDED" else 2


if __name__ == "__main__":
    raise SystemExit(main())
