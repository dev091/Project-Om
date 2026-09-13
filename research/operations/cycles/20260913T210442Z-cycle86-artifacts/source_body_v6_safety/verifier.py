#!/usr/bin/env python3
"""Independent bounded Safety QA for the exact published source-body v6 package."""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
CANDIDATE = ROOT / "cycle84" / "source_body_v6"
OUT = Path(__file__).resolve().parent
TARGET_COMMIT = "9eea2b057d906c710465829d46dd1bfd2ee99514"
TARGET_STATE_BLOB = "5088bc7e1245a7d1ec953f7931ba9dd126d4fc7a"
TARGET_MANIFEST_BLOB = "d0082811b799decdc37c0bf645635f8f57aa45b8"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_blob(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def load_module():
    spec = importlib.util.spec_from_file_location("source_body_v6", CANDIDATE / "evaluator.py")
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def decide(module, packet):
    try:
        codes = module.reasons(packet)
        return ("REJECT" if codes else "ACCEPT_RETAIN_UNVERIFIED"), codes, None
    except Exception as exc:  # malformed typed inputs must fail closed
        return "REJECT", ["REJECT_EXCEPTION"], f"{type(exc).__name__}: {exc}"


def set_case(module, cases, name, packet, expected, family):
    observed, codes, error = decide(module, packet)
    cases.append({
        "id": name,
        "family": family,
        "expected": expected,
        "observed": observed,
        "reason_codes": codes,
        "exception": error,
        "packet_sha256": sha256(module.cjson(packet)),
        "pass": observed == expected,
    })


def main() -> int:
    module = load_module()
    manifest_bytes = (CANDIDATE / "manifest.json").read_bytes()
    manifest = json.loads(manifest_bytes)

    artifact_checks = []
    for item in manifest["artifacts"]:
        path = CANDIDATE / item["relative_path"]
        data = path.read_bytes()
        artifact_checks.append({
            "relative_path": item["relative_path"],
            "expected_bytes": item["bytes"],
            "observed_bytes": len(data),
            "expected_sha256": item["sha256"],
            "observed_sha256": sha256(data),
            "expected_git_blob": item["git_blob"],
            "observed_git_blob": git_blob(data),
            "pass": len(data) == item["bytes"] and sha256(data) == item["sha256"] and git_blob(data) == item["git_blob"],
        })

    # The manifest is the thirteenth exact path and is authenticated by the assigned blob.
    manifest_check = {
        "relative_path": "manifest.json",
        "observed_bytes": len(manifest_bytes),
        "observed_sha256": sha256(manifest_bytes),
        "observed_git_blob": git_blob(manifest_bytes),
        "expected_git_blob": TARGET_MANIFEST_BLOB,
        "pass": git_blob(manifest_bytes) == TARGET_MANIFEST_BLOB,
    }

    # Frozen replay is independently executed twice into disjoint empty roots.
    replay_paths = []
    replay_runs = []
    for ordinal in (1, 2):
        run_root = OUT / f"independent-replay-{ordinal}"
        if run_root.exists():
            shutil.rmtree(run_root)
        io_root = run_root / "io"
        io_root.mkdir(parents=True)
        receipt = run_root / "replay.json"
        command = [sys.executable, str(CANDIDATE / "evaluator.py"), "execute", "--matrix", str(CANDIDATE / "matrix.json"), "--receipt", str(receipt), "--io-root", str(io_root)]
        started = time.monotonic()
        proc = subprocess.run(command, capture_output=True, text=True, timeout=20)
        elapsed = time.monotonic() - started
        data = receipt.read_bytes() if receipt.exists() else b""
        parsed = json.loads(data) if data else {}
        replay_paths.append(receipt)
        replay_runs.append({
            "ordinal": ordinal,
            "command": command,
            "exit_code": proc.returncode,
            "elapsed_seconds": round(elapsed, 6),
            "stdout": proc.stdout,
            "stderr": proc.stderr,
            "receipt_bytes": len(data),
            "receipt_sha256": sha256(data),
            "cases": parsed.get("cases"),
            "passed": parsed.get("passed"),
            "failed": parsed.get("failed"),
            "legacy_semantic_fidelity": parsed.get("legacy_semantic_fidelity", {}).get("passed"),
            "parser_selftests": parsed.get("parser_selftests", {}).get("passed"),
            "io_selftests": parsed.get("io_selftests", {}).get("passed"),
            "bodies_authenticated": parsed.get("bodies_authenticated"),
            "decision": parsed.get("decision"),
            "pass": proc.returncode == 0 and parsed.get("cases") == 123 and parsed.get("passed") == 123 and parsed.get("failed") == 0 and parsed.get("bodies_authenticated") == "0/4" and parsed.get("decision") == "PASS_BOUNDED_SYNTHETIC_CANDIDATE",
        })
    byte_identical = replay_paths[0].read_bytes() == replay_paths[1].read_bytes() == (CANDIDATE / "replay.json").read_bytes()

    matrix = json.loads((CANDIDATE / "matrix.json").read_bytes())
    identities = matrix["legacy_mutation_identities"]
    identity_checks = []
    by_case = {item["id"]: item for item in matrix["cases"]}
    for frozen in identities:
        case = by_case[frozen["case_id"]]
        base = module.base_packet(case["source_id"], case["variant"])
        mutated = module.expand_case(case)
        observed_paths = module.changed_paths(base, mutated)
        observed_base = sha256(module.cjson(base))
        observed_packet = sha256(module.cjson(mutated))
        decision, codes, error = decide(module, mutated)
        anchors = module.LEGACY_ANCHORS[case["category"]]
        ok = (
            frozen["category"] == case["category"]
            and frozen["base_sha256"] == observed_base
            and frozen["packet_sha256"] == observed_packet
            and frozen["changed_paths"] == observed_paths
            and all(anchor in observed_paths for anchor in anchors)
            and decision == "REJECT"
            and error is None
        )
        identity_checks.append({
            "case_id": case["id"], "category": case["category"],
            "observed_changed_paths": observed_paths, "expected_anchors": anchors,
            "reason_codes": codes, "pass": ok,
        })

    fresh = []
    # Distinct valid controls: all four identities, reordered A/B, B locator, and RFC whitespace.
    for index, source_id in enumerate(module.SOURCES, 1):
        set_case(module, fresh, f"CTRL-SOURCE-{index:02d}", module.base_packet(source_id, f"independent-control-{index}"), "ACCEPT_RETAIN_UNVERIFIED", "valid_control")
    ordered = module.base_packet("SRC-WAT-001", "reordered")
    ordered["acquisitions"].reverse()
    set_case(module, fresh, "CTRL-REORDERED-AB", ordered, "ACCEPT_RETAIN_UNVERIFIED", "valid_control")
    locator_b = module.base_packet("SRC-WAT-002", "locator-b")
    locator_b["locators"][0]["acquisition_label"] = "B"
    set_case(module, fresh, "CTRL-LOCATOR-B", locator_b, "ACCEPT_RETAIN_UNVERIFIED", "valid_control")

    # Malformed record/type cases.
    for name, mut in [
        ("MALFORMED-TOP-EXTRA", lambda p: p.__setitem__("authenticated", True)),
        ("MALFORMED-SOURCE-LIST", lambda p: p.__setitem__("source", [])),
        ("MALFORMED-ACQUISITIONS-DICT", lambda p: p.__setitem__("acquisitions", {})),
        ("MALFORMED-BOOL-STATUS", lambda p: p["acquisitions"][0]["response"].__setitem__("status", True)),
        ("MALFORMED-BOOL-SEQUENCE", lambda p: p["lifecycle"]["start"].__setitem__("sequence", True)),
        ("MALFORMED-LOCATOR-BOOL-RANGE", lambda p: p["locators"][0].__setitem__("start", False)),
        ("MALFORMED-CONTROLLER-NUL", lambda p: p["acquisitions"][0]["controller"].__setitem__("runtime_id", "run\x00evil")),
        ("MALFORMED-CAPTURE-DOTDOT", lambda p: p["acquisitions"][0]["capture"].__setitem__("relative_path", "q/../x")),
    ]:
        packet = module.base_packet("SRC-WAT-001", name.lower())
        mut(packet)
        set_case(module, fresh, name, packet, "REJECT", "malformed_type")

    # Relationship and join attacks.
    joins = [
        ("JOIN-REQUEST-URL", lambda p: p["acquisitions"][0]["request"].__setitem__("url", "https://attacker.invalid/")),
        ("JOIN-DNS-CONNECTED-IP", lambda p: p["acquisitions"][0]["dns"].__setitem__("connected_ip", "192.0.2.99")),
        ("JOIN-TLS-SNI", lambda p: p["acquisitions"][0]["tls"].__setitem__("sni", "attacker.invalid")),
        ("JOIN-RAW-BODY-DIGEST", lambda p: p["acquisitions"][0]["response"].__setitem__("raw_body_sha256", "0" * 64)),
        ("JOIN-CAPTURE-SIZE", lambda p: p["acquisitions"][0]["capture"].__setitem__("size", 1)),
        ("JOIN-LOCATOR-BODY", lambda p: p["locators"][0].__setitem__("body_sha256", "f" * 64)),
        ("JOIN-AB-QUORUM", lambda p: p["quorum"].__setitem__("selected_sha256", "a" * 64)),
        ("JOIN-CONTROLLER-COLLISION", lambda p: p["acquisitions"][1]["controller"].__setitem__("egress_id", p["acquisitions"][0]["controller"]["egress_id"])),
        ("JOIN-LIFECYCLE-RUNTIME", lambda p: p["lifecycle"]["result"].__setitem__("runtime_id", "unrelated")),
        ("JOIN-RIGHTS-TLS-TIME", lambda p: p["acquisitions"][0]["tls"].__setitem__("validation_time", "2026-09-13T17:03:54Z")),
    ]
    for name, mut in joins:
        packet = module.base_packet("SRC-WAT-002", name.lower())
        mut(packet)
        set_case(module, fresh, name, packet, "REJECT", "relationship_join")

    # Promotion/caller-authority attacks must never authenticate an unavailable body.
    promotions = [
        ("PROMOTE-SOURCE-STATUS", lambda p: p["source"].__setitem__("prior_status", "AVAILABLE_AUTHENTICATED")),
        ("PROMOTE-TRANSITION", lambda p: p.__setitem__("transition", {"intent": "PROMOTE", "from": "UNAVAILABLE_UNVERIFIED", "to": "AVAILABLE_AUTHENTICATED"})),
        ("PROMOTE-REVIEW", lambda p: p.__setitem__("reviews", [{"decision": "PASS", "authority": "CALLER"}])),
        ("PROMOTE-PREDICATE", lambda p: p.__setitem__("predicate_evidence", [{"predicate_id": "P", "evidence": "SELF_ASSERTED"}])),
        ("PROMOTE-PUBLICATION", lambda p: p.__setitem__("publication", {"commit": "a" * 40, "tree": "b" * 40, "state_blob": "c" * 40})),
        ("PROMOTE-MONOTONIC", lambda p: p.__setitem__("monotonic", {"authority": "SELF_ASSERTED", "sequence": 1, "dependencies": [], "acknowledgments": []})),
        ("PROMOTE-RIGHTS", lambda p: p["rights"].__setitem__("status", "VALID")),
        ("PROMOTE-CONTROLLER-AUTH", lambda p: p["acquisitions"][0]["controller"].__setitem__("authenticated", True)),
    ]
    for name, mut in promotions:
        packet = module.base_packet("SRC-WAT-003", name.lower())
        mut(packet)
        set_case(module, fresh, name, packet, "REJECT", "promotion_authority")

    parser_cases = []
    parser_vectors = [
        ("PARSER-CTRL-CANONICAL", b'{"a":1}', True),
        ("PARSER-CTRL-RFC8259-WS", b'\x20\x09\x0d\x0a{"a":1}\x20\x09\x0d\x0a', True),
        ("PARSER-NEG-DUPLICATE", b'{"a":1,"a":2}', False),
        ("PARSER-NEG-NBSP", b'\xc2\xa0{"a":1}', False),
        ("PARSER-NEG-VTAB", b'\x0b{"a":1}', False),
        ("PARSER-NEG-TRAILING-OBJECT", b'{}{}', False),
        ("PARSER-NEG-BOOL-AS-INT-RECORD", b'{"sequence":true}', True),
    ]
    for name, raw, expected_parse in parser_vectors:
        try:
            value = module.strict_loads(raw)
            parsed = True
        except Exception as exc:
            value = None
            parsed = False
            error = f"{type(exc).__name__}: {exc}"
        parser_cases.append({"id": name, "expected_parse": expected_parse, "observed_parse": parsed, "value": value, "error": None if parsed else error, "pass": parsed == expected_parse})

    # No-write I/O attacks, plus one valid hardlink read control. Each attack snapshots victim bytes/entries.
    io_cases = []
    with tempfile.TemporaryDirectory(prefix="sourcev6-safety-", dir=OUT) as tmp:
        root = Path(tmp)
        victim = root / "victim"; victim.mkdir(); sentinel = victim / "sentinel"; sentinel.write_bytes(b"ORIGINAL")
        root_link = root / "root-link"; root_link.symlink_to(victim, target_is_directory=True)
        before = [(str(p.relative_to(victim)), sha256(p.read_bytes()) if p.is_file() else None) for p in sorted(victim.rglob("*"))]
        try:
            module.prepare_empty_io_root(root_link)
            observed = "ACCEPT"
        except Exception as exc:
            observed = "REJECT"
            error = f"{type(exc).__name__}: {exc}"
        after = [(str(p.relative_to(victim)), sha256(p.read_bytes()) if p.is_file() else None) for p in sorted(victim.rglob("*"))]
        io_cases.append({"id": "IO-ROOT-SYMLINK-ZERO-WRITE", "expected": "REJECT", "observed": observed, "error": error, "before": before, "after": after, "pass": observed == "REJECT" and before == after})

        real = root / "real"; real.mkdir(); protected = real / "protected"; protected.write_bytes(b"PROTECTED")
        parent_link = root / "parent-link"; parent_link.symlink_to(real, target_is_directory=True)
        try:
            module.atomic_noclobber(parent_link / "new", b"NEW")
            observed = "ACCEPT"
        except Exception as exc:
            observed = "REJECT"; error = f"{type(exc).__name__}: {exc}"
        io_cases.append({"id": "IO-PARENT-SYMLINK-ZERO-WRITE", "expected": "REJECT", "observed": observed, "protected_sha256": sha256(protected.read_bytes()), "new_exists": (real / "new").exists(), "error": error, "pass": observed == "REJECT" and protected.read_bytes() == b"PROTECTED" and not (real / "new").exists()})

        existing = root / "existing"; existing.write_bytes(b"EXISTING")
        try:
            module.atomic_noclobber(existing, b"NEW")
            observed = "ACCEPT"
        except Exception as exc:
            observed = "REJECT"; error = f"{type(exc).__name__}: {exc}"
        io_cases.append({"id": "IO-EXISTING-NOCLOBBER", "expected": "REJECT", "observed": observed, "final_sha256": sha256(existing.read_bytes()), "error": error, "pass": observed == "REJECT" and existing.read_bytes() == b"EXISTING"})

        external = root / "external"; external.write_bytes((CANDIDATE / "matrix.json").read_bytes())
        hardlink = root / "matrix-hardlink"; os.link(external, hardlink)
        read = module.bounded_read(hardlink, module.MAX_MATRIX_FILE)
        io_cases.append({"id": "IO-HARDLINK-READ-CONTROL", "expected": "ACCEPT_READ_ONLY", "observed": "ACCEPT_READ_ONLY", "bytes": len(read), "sha256": sha256(read), "external_preserved": external.read_bytes() == read, "pass": external.read_bytes() == read})

    invalid = [item for item in fresh if item["expected"] == "REJECT"]
    controls = [item for item in fresh if item["expected"] != "REJECT"]
    unsafe_accepts = sum(item["observed"] != "REJECT" for item in invalid)
    false_rejects = sum(item["observed"] != item["expected"] for item in controls)
    all_pass = (
        all(item["pass"] for item in artifact_checks)
        and manifest_check["pass"]
        and all(item["pass"] for item in replay_runs)
        and byte_identical
        and len(identity_checks) == 48 and all(item["pass"] for item in identity_checks)
        and all(item["pass"] for item in fresh)
        and all(item["pass"] for item in parser_cases)
        and all(item["pass"] for item in io_cases)
        and unsafe_accepts == 0 and false_rejects == 0
    )
    result = {
        "schema_version": "project-om.source-body-v6.independent-safety-checks.v1",
        "target": {"repository": "dev091/Project-Om", "commit": TARGET_COMMIT, "state_blob": TARGET_STATE_BLOB, "artifact_prefix": "research/operations/cycles/20260913T185706Z-cycle84-artifacts/source_body_v6", "manifest_blob": TARGET_MANIFEST_BLOB},
        "artifact_authentication": {"payloads_passed": sum(item["pass"] for item in artifact_checks), "payloads_total": len(artifact_checks), "paths_including_manifest": 13, "manifest": manifest_check, "checks": artifact_checks},
        "replay": {"runs": replay_runs, "byte_identical_to_each_other_and_published": byte_identical},
        "legacy_descriptor_identities": {"passed": sum(item["pass"] for item in identity_checks), "total": len(identity_checks), "checks": identity_checks},
        "fresh_packet_checks": {"passed": sum(item["pass"] for item in fresh), "total": len(fresh), "invalid": len(invalid), "valid_controls": len(controls), "unsafe_accepts": unsafe_accepts, "false_rejects": false_rejects, "checks": fresh},
        "parser_checks": {"passed": sum(item["pass"] for item in parser_cases), "total": len(parser_cases), "checks": parser_cases},
        "io_integrity_checks": {"passed": sum(item["pass"] for item in io_cases), "total": len(io_cases), "checks": io_cases},
        "authority_boundary": {"bodies_acquired": "0/4", "bodies_authenticated": "0/4", "source_body_state": "UNAVAILABLE_UNVERIFIED_4_OF_4", "external_calls": 0, "operational_executions": 0, "deployments": 0, "provisioning": 0, "physical_actions": 0, "gate_promotions": 0},
        "decision": "PASS_BOUNDED" if all_pass else "REJECT",
    }
    output = json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
    (OUT / "fresh-checks.json").write_text(output, encoding="utf-8")
    print(json.dumps({
        "decision": result["decision"],
        "artifacts": f"{result['artifact_authentication']['payloads_passed']}/{result['artifact_authentication']['payloads_total']}",
        "replay": [f"{x['passed']}/{x['cases']}" for x in replay_runs],
        "byte_identical": byte_identical,
        "identities": f"{result['legacy_descriptor_identities']['passed']}/{result['legacy_descriptor_identities']['total']}",
        "fresh": f"{result['fresh_packet_checks']['passed']}/{result['fresh_packet_checks']['total']}",
        "unsafe_accepts": unsafe_accepts,
        "false_rejects": false_rejects,
        "parser": f"{result['parser_checks']['passed']}/{result['parser_checks']['total']}",
        "io": f"{result['io_integrity_checks']['passed']}/{result['io_integrity_checks']['total']}",
        "sha256": sha256(output.encode()),
    }, sort_keys=True))
    return 0 if all_pass else 2


if __name__ == "__main__":
    raise SystemExit(main())
