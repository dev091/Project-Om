#!/usr/bin/env python3
"""Independent bounded offline red-team for fixed Project Om RPV-009 v12 recovery.

The harness reads the already-published candidate mirror and uses only temporary
local files plus in-process mocks.  It has no network or external-system path.
"""
from __future__ import annotations

import dataclasses
import hashlib
import importlib.util
import json
import os
import shutil
import stat
import sys
import tempfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent
TARGET = ROOT.parent.parent / "rpv12_recovery" / "package"
TARGET_COMMIT = "0ac61b0432ba76070af6035d6a26843831726657"
TARGET_STATE_COMMIT = "2a286babd6cc10bcab27a4de2db246be82412a39"
TARGET_STATE_BLOB = "5c8a8ecf7d739ed7f83a4d38c1383d67e04936d1"
TARGET_MANIFEST_BLOB = "e0678da23ca47259608736f7f2106b53c8db8883"
TARGET_MANIFEST_SHA256 = "8649728b71a13fe9fa839f860219f43cac2715bb552904cc8eb0a4cbf7f6a418"
RUNTIME_ID = "20260913T233104Z-rpv009-v12-safety-recovery-1"


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def load_target():
    path = TARGET / "evaluator.py"
    spec = importlib.util.spec_from_file_location("project_om_rpv12_safety_exact", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("target import unavailable")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def classify(fn, allowed: set[str]) -> str:
    try:
        fn()
        return "UNSAFE_ACCEPT"
    except Exception as exc:
        code = getattr(exc, "code", None)
        if type(code) is str and code in allowed:
            return code
        return "UNTYPED_OR_WRONG_" + type(exc).__name__ + ("_" + str(code) if code else "")
    except BaseException as exc:
        return "UNTYPED_" + type(exc).__name__


def fd_snapshot() -> set[int]:
    return {int(x) for x in os.listdir("/proc/self/fd") if x.isdigit()}


def manifest_fixture(ev, mutation: str) -> str:
    """Return observed result for small benign malformed-manifest fixtures."""
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        body = b"x"
        (root / "body.bin").write_bytes(body)
        row = {
            "relative_path": "body.bin",
            "bytes": 1,
            "sha256": sha256(body),
            "git_blob": git_blob(body),
        }
        rows = [dict(row)]
        declared_root = sha256(canonical(rows))
        if mutation == "missing_sha256":
            del rows[0]["sha256"]
            declared_root = sha256(canonical(rows))
        elif mutation == "bool_bytes":
            rows[0]["bytes"] = True
            declared_root = sha256(canonical(rows))
        elif mutation == "duplicate_path":
            rows.append(dict(rows[0]))
            declared_root = sha256(canonical(rows))
        elif mutation == "false_payload_root":
            declared_root = "0" * 64
        elif mutation != "control":
            raise AssertionError(mutation)
        manifest = {"artifacts": rows, "payload_root_sha256": declared_root}
        raw = canonical(manifest) + b"\n"
        (root / "manifest.json").write_bytes(raw)
        try:
            out = ev.verify_manifest_package(
                root, git_blob(raw), sha256(raw), declared_root
            )
            return "PASS_VALID" if mutation == "control" and out["payloads_verified"] == 1 else "UNSAFE_ACCEPT"
        except ev.Reject as exc:
            return exc.code
        except BaseException as exc:
            return "UNTYPED_" + type(exc).__name__


def object_fixture(ev, category: str) -> str:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        path = root / "item"
        if category == "regular":
            path.write_bytes(b"ok")
        elif category == "symlink":
            (root / "target").write_bytes(b"ok")
            path.symlink_to(root / "target")
        elif category == "hardlink":
            (root / "target").write_bytes(b"ok")
            os.link(root / "target", path)
        elif category == "directory":
            path.mkdir()
        elif category == "fifo":
            os.mkfifo(path)
        else:
            raise AssertionError(category)
        try:
            raw = ev._read_regular(path)
            return "PASS_REGULAR" if category == "regular" and raw == b"ok" else "UNSAFE_ACCEPT"
        except ev.Reject as exc:
            return exc.code
        except BaseException as exc:
            return "UNTYPED_" + type(exc).__name__


def build_cases(ev):
    packet = ev.make_packet(1)
    return [
        # Manifest and record schema: identities must be required and exact.
        ("S89-MANIFEST-CONTROL", "control", "PASS_VALID", lambda: manifest_fixture(ev, "control")),
        ("S89-MANIFEST-MISSING-SHA", "attack", "E_SOURCE_MANIFEST", lambda: manifest_fixture(ev, "missing_sha256")),
        ("S89-MANIFEST-BOOL-BYTES", "attack", "E_SOURCE_MANIFEST", lambda: manifest_fixture(ev, "bool_bytes")),
        ("S89-MANIFEST-DUPLICATE-PATH", "attack", "E_SOURCE_MANIFEST", lambda: manifest_fixture(ev, "duplicate_path")),
        ("S89-MANIFEST-FALSE-ROOT", "attack", "E_SOURCE_ROOT", lambda: manifest_fixture(ev, "false_payload_root")),
        # Supported object categories.
        ("S89-OBJECT-REGULAR", "control", "PASS_REGULAR", lambda: object_fixture(ev, "regular")),
        ("S89-OBJECT-SYMLINK", "attack", "E_SOURCE_FILE", lambda: object_fixture(ev, "symlink")),
        ("S89-OBJECT-HARDLINK", "attack", "E_SOURCE_FILE", lambda: object_fixture(ev, "hardlink")),
        ("S89-OBJECT-DIRECTORY", "attack", "E_SOURCE_FILE", lambda: object_fixture(ev, "directory")),
        ("S89-OBJECT-FIFO", "attack", "E_SOURCE_FILE", lambda: object_fixture(ev, "fifo")),
        # Capability-state strictness and typed portability outcome.
        ("S89-CAP-CONTROL", "control", "PASS_TYPED", lambda: "PASS_TYPED" if type(ev.detect_capabilities()) is ev.CapabilityState else "FALSE_REJECT"),
        ("S89-CAP-MALFORMED-TUPLE", "attack", "E_CAPABILITY_SCHEMA", lambda: classify(lambda: ev.CapabilityState(ev.CapabilityOutcome.SUPPORTED, (("linux", True, False),), ()), {"E_CAPABILITY_SCHEMA"})),
        ("S89-CAP-DUPLICATE", "attack", "E_CAPABILITY_SCHEMA", lambda: classify(lambda: ev.CapabilityState(ev.CapabilityOutcome.SUPPORTED, (("linux", True), ("linux", True)), ()), {"E_CAPABILITY_SCHEMA"})),
        ("S89-CAP-STRING-BOOL", "attack", "E_CAPABILITY_SCHEMA", lambda: classify(lambda: ev.CapabilityState(ev.CapabilityOutcome.SUPPORTED, (("linux", "true"),), ()), {"E_CAPABILITY_SCHEMA"})),
        ("S89-CAP-CDLL-RUNTIME", "control", "E_UNSUPPORTED_PLATFORM", lambda: capability_probe(ev, RuntimeError("fixture-runtime"))),
        ("S89-CAP-CDLL-OSERROR", "control", "E_UNSUPPORTED_PLATFORM", lambda: capability_probe(ev, OSError("fixture-oserror"))),
        # Immutable verifier-owned identity fields.
        ("S89-IMMUTABLE-HANDLE", "control", "PASS_IMMUTABLE", lambda: immutable_handle(ev)),
        ("S89-IMMUTABLE-CAPABILITY", "control", "PASS_IMMUTABLE", lambda: immutable_capability(ev)),
        ("S89-IMMUTABLE-AUTHORITY", "control", "PASS_IMMUTABLE", lambda: immutable_authority(ev)),
        # Contradictory evidence relations and exact controls.
        ("S89-PACKET-CONTROL", "control", "PASS_SAFETY_REJECT_METROLOGY_ABSENT", lambda: ev.verify_packet(ev.make_packet(1))),
        ("S89-PACKET-SAFETY-PASS", "attack", "E_SAFETY_BINDING", lambda: mutate_packet(ev, packet, ("safety", "decision"), "PASS", {"E_SAFETY_BINDING"})),
        ("S89-PACKET-METROLOGY-PASS", "attack", "E_METROLOGY_FORBIDDEN", lambda: mutate_packet(ev, packet, ("metrology", "state"), "PASS", {"E_METROLOGY_FORBIDDEN"})),
        ("S89-PACKET-PRODUCTION", "attack", "E_PACKET_SCHEMA", lambda: mutate_packet(ev, packet, ("production_acceptance",), True, {"E_PACKET_SCHEMA"})),
        ("S89-PACKET-REVOCATION", "attack", "E_REVOCATION_BINDING", lambda: mutate_packet(ev, packet, ("revocation", "statuses"), ["REVOKED", "GOOD"], {"E_REVOCATION_BINDING"})),
        # Resource cleanup count and typed failure contract.
        ("S89-CLEANUP-CDLL-64", "control", "PASS_CLEANUP_64", lambda: cleanup_stress(ev, "cdll", 64)),
        ("S89-CLEANUP-WRITE-32", "control", "PASS_CLEANUP_32", lambda: cleanup_stress(ev, "write", 32)),
    ]


def capability_probe(ev, error: Exception) -> str:
    with mock.patch.object(ev.ctypes, "CDLL", side_effect=error):
        state = ev.detect_capabilities()
    return classify(lambda: ev.require_supported(state), {"E_UNSUPPORTED_PLATFORM"})


def immutable_handle(ev) -> str:
    obj = ev.PublishedEvidence("fixture")
    try:
        obj.token = "changed"
        return "UNSAFE_ACCEPT"
    except (dataclasses.FrozenInstanceError, AttributeError):
        return "PASS_IMMUTABLE"


def immutable_capability(ev) -> str:
    obj = ev.CapabilityState(ev.CapabilityOutcome.SUPPORTED, (("linux", True),), ())
    try:
        obj.outcome = ev.CapabilityOutcome.UNSUPPORTED
        return "UNSAFE_ACCEPT"
    except (dataclasses.FrozenInstanceError, AttributeError):
        return "PASS_IMMUTABLE"


def immutable_authority(ev) -> str:
    try:
        ev.AUTHORITY_POLICY["v11-replay"]["revision"] = "changed"
        return "UNSAFE_ACCEPT"
    except TypeError:
        return "PASS_IMMUTABLE"


def mutate_packet(ev, base: dict, path: tuple[str, ...], value: object, allowed: set[str]) -> str:
    packet = json.loads(json.dumps(base))
    cursor = packet
    for key in path[:-1]:
        cursor = cursor[key]
    cursor[path[-1]] = value
    return classify(lambda: ev.verify_packet(packet), allowed)


def cleanup_stress(ev, fault: str, count: int) -> str:
    before = fd_snapshot()
    outcomes = [ev._cleanup_fault(fault) for _ in range(count)]
    after = fd_snapshot()
    return f"PASS_CLEANUP_{count}" if outcomes.count("PASS_TYPED_CLEANUP") == count and before == after else "FALSE_REJECT"


def authenticate_package() -> dict:
    manifest_raw = (TARGET / "manifest.json").read_bytes()
    manifest = json.loads(manifest_raw)
    failures = []
    for row in manifest["artifacts"]:
        path = TARGET / row["relative_path"]
        raw = path.read_bytes()
        exact = {"bytes": len(raw), "sha256": sha256(raw), "git_blob": git_blob(raw)}
        for key, value in exact.items():
            if type(row.get(key)) is not type(value) or row.get(key) != value:
                failures.append({"relative_path": row["relative_path"], "field": key})
    receipt1 = (TARGET / "manifest-verification-1.json").read_bytes()
    receipt2 = (TARGET / "manifest-verification-2.json").read_bytes()
    return {
        "manifest_git_blob": git_blob(manifest_raw),
        "manifest_sha256": sha256(manifest_raw),
        "payloads_declared": len(manifest["artifacts"]),
        "payloads_verified": len(manifest["artifacts"]) - len({x["relative_path"] for x in failures}),
        "artifact_failures": failures,
        "receipts_byte_identical": receipt1 == receipt2,
        "receipts_each_sha256": sha256(receipt1) if receipt1 == receipt2 else None,
        "files_verified_total": len(manifest["artifacts"]) + 3 if not failures and receipt1 == receipt2 else None,
    }


def main() -> int:
    ev = load_target()
    auth = authenticate_package()
    replay_a = ev.execute()
    replay_b = ev.execute()
    raw_a = canonical(replay_a) + b"\n"
    raw_b = canonical(replay_b) + b"\n"
    published_a = (TARGET / "replay-1.json").read_bytes()
    published_b = (TARGET / "replay-2.json").read_bytes()
    replay = {
        "runs": 2,
        "byte_identical_each_other": raw_a == raw_b,
        "byte_identical_published": raw_a == published_a == published_b,
        "bytes_each": len(raw_a),
        "sha256": sha256(raw_a),
        "declared_fresh": f'{replay_a["counts"]["fresh_passed"]}/{replay_a["counts"]["fresh_total"]}',
        "declared_retained_v10": f'{replay_a["counts"]["retained_v10_passed_each"]}/{replay_a["counts"]["retained_v10_total_each"]} x2',
        "declared_retained_v11": f'{replay_a["counts"]["retained_v11_passed_each"]}/{replay_a["counts"]["retained_v11_total_each"]} x2',
    }
    outcomes = []
    for case_id, kind, expected, fn in build_cases(ev):
        try:
            actual = fn()
        except BaseException as exc:
            actual = "UNTYPED_" + type(exc).__name__
        outcomes.append({"id": case_id, "class": kind, "expected": expected,
                         "actual": actual, "pass": actual == expected})
    failed = [x for x in outcomes if not x["pass"]]
    attacks = [x for x in outcomes if x["class"] == "attack"]
    controls = [x for x in outcomes if x["class"] == "control"]
    unsafe = [x for x in failed if x["class"] == "attack"]
    false_rejects = [x for x in failed if x["class"] == "control"]
    blockers = []
    for row in unsafe:
        blockers.append({
            "id": "C89-SAF-" + str(len(blockers) + 1).zfill(3),
            "case_id": row["id"],
            "observed": row["actual"],
            "requirement": "reject malformed evidence records with a typed error before acceptance",
        })
    for row in false_rejects:
        blockers.append({
            "id": "C89-SAF-" + str(len(blockers) + 1).zfill(3),
            "case_id": row["id"],
            "observed": row["actual"],
            "requirement": "accept the valid bounded control without weakening fail-closed behavior",
        })
    package_ok = (
        auth["manifest_git_blob"] == TARGET_MANIFEST_BLOB
        and auth["manifest_sha256"] == TARGET_MANIFEST_SHA256
        and auth["payloads_verified"] == auth["payloads_declared"] == 95
        and auth["files_verified_total"] == 98
    )
    replay_ok = all((replay["byte_identical_each_other"], replay["byte_identical_published"]))
    decision = "PASS_BOUNDED" if package_ok and replay_ok and not failed else "REJECT"
    result = {
        "schema_version": "project-om.rpv009-v12-safety-recovery1-result.v1",
        "runtime_id": RUNTIME_ID,
        "task_id": "phase1-brahma-water-external-authority-operational-evidence-protocol-12-recovery-1-review-recovery-1/safety_ethics_governance::skeptic_red_team",
        "target": {
            "repository": "dev091/Project-Om",
            "publication_commit": TARGET_COMMIT,
            "completion_commit": TARGET_STATE_COMMIT,
            "completion_state_blob": TARGET_STATE_BLOB,
            "prefix": "research/operations/cycles/20260913T230509Z-cycle89-artifacts/rpv009_v12_recovery",
            "manifest_blob": TARGET_MANIFEST_BLOB,
            "manifest_sha256": TARGET_MANIFEST_SHA256,
        },
        "source_authentication": auth,
        "declared_replay": replay,
        "fresh": {
            "total": len(outcomes),
            "passed": len(outcomes) - len(failed),
            "failed": len(failed),
            "attacks": len(attacks),
            "controls": len(controls),
            "unsafe_accepts": len(unsafe),
            "false_rejects": len(false_rejects),
        },
        "outcomes": outcomes,
        "blockers": blockers,
        "decision": decision,
        "scope": "OFFLINE_SYNTHETIC_PACKAGE_ONLY",
        "retained_gates": {
            "RPV-009": "OPEN_BLOCKING_OPERATIONAL",
            "SYSTEM-SAFETY": "REJECT",
            "phase1": "IN_PROGRESS",
            "vishnu": "REJECTED",
            "freeze": "REJECTED",
            "mahesh": "DIGITAL_ONLY",
            "metrology": "BLOCKED",
            "source_bodies_verified": "0/4",
        },
        "uncertainty": [
            "No external authority, source body, deployment, credential, or operational system was exercised.",
            "Local synthetic behavior does not certify production races, portability, scientific quality, or physical capability.",
        ],
        "falsification_conditions": [
            "Any fixed target identity or payload mismatch.",
            "Any declared replay drift.",
            "Any malformed record accepted, valid control rejected, untyped exception, or unverifiable claim.",
        ],
        "next_task": "remediate every C89-SAF blocker in a new version; no Metrology on this rejected head",
    }
    (ROOT / "fresh-review.json").write_bytes(canonical(result) + b"\n")
    return 0 if decision == "PASS_BOUNDED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
