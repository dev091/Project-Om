#!/usr/bin/env python3
"""Offline v10 provenance, retention, filesystem, and determinism verifier."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
from pathlib import Path
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def git_blob(path: Path) -> str:
    raw = path.read_bytes()
    return hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()


def load_module():
    spec = importlib.util.spec_from_file_location("rpv10", HERE / "evaluator.py")
    module = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(module)
    return module


EXPECTED = {
    ROOT / "cycle83/rpv009_v9_safety/target/current-state.json": "5397fe6515380ca1f54b91be2a37d5898fa7a72d",
    ROOT / "cycle83/rpv009_v9_safety/target/closure.json": "b6bce4204a6690ad21a5239fba76e482cf8a5167",
    ROOT / "cycle83/rpv009_v9_safety/target/evaluator.py": "2a61c62a6f888f061924b96588541f2c48bdf8a2",
    ROOT / "cycle83/rpv009_v9_safety/target/failed-probe-receipt.json": "803ef959db33aef30fa6249242ec6d21c515e960",
    ROOT / "cycle83/rpv009_v9_safety/target/failed-run-receipt.json": "1a71d79c09eacc3050a3746642f19e77231ad96e",
    ROOT / "cycle83/rpv009_v9_safety/target/manifest.json": "619d71e7933c9ab93cb9592d01ac41415ff19464",
    ROOT / "cycle83/rpv009_v9_safety/target/matrix.json": "6918202f1d6f65882d1e301a9468ee28db904a69",
    ROOT / "cycle83/rpv009_v9_safety/target/protocol.md": "b3c899211ecf5a8b373534d7ba8bd8d4f0eb9cc7",
    ROOT / "cycle83/rpv009_v9_safety/target/replay.json": "e54ea2f99908b7acfca69c7dd2ba6b3477bd11e8",
    ROOT / "cycle83/rpv009_v9_safety/target/result.md": "2552f04eb097c6cfc04afd1e5df52c7d70505af5",
    ROOT / "cycle83/rpv009_v9_safety/target/schema.json": "55fd231721e7f79efb94ddaf4917d8c7a0a85458",
    ROOT / "cycle84/rpv009_v9_safety_qa/review.md": "014458aa63124d40b6969e9bc8594c457a1a0749",
    ROOT / "cycle84/rpv009_v9_safety_qa/result.md": "3b1f8b53a14ba463bb53a98d6d9275ecd0c6029e",
    ROOT / "cycle84/rpv009_v9_safety_qa/fresh_checks.json": "6c075c72774daa3a35392078ab60951c4ed89314",
    ROOT / "cycle84/rpv009_v9_safety_qa/replay_receipt.json": "7fd094b373611e7f7e294b94089523bfeac275b4",
    ROOT / "cycle84/rpv009_v9_safety_qa/validator.py": "216062033d3de9c3644f533503030f1cc6410b64",
    ROOT / "cycle84/rpv009_v9_safety_qa/failure-findings.json": "b07dad5eec3ec10b6ba039366ac475f8b9e659e0",
    ROOT / "cycle84/rpv009_v9_safety_qa/failure-prior-runtime-filtering.json": "37653a5b9215f16e9c9c3e5ada961e18d4c94e38",
    ROOT / "cycle84/rpv009_v9_safety_qa/manifest.json": "cb076348591a3718a7785531ca5949b968e74bd2",
}


def fd_count() -> int:
    return len(os.listdir("/proc/self/fd"))


def main() -> int:
    auth = [{"path": str(path.relative_to(ROOT)), "expected_git_blob": expected,
             "actual_git_blob": git_blob(path), "pass": git_blob(path) == expected}
            for path, expected in EXPECTED.items()]
    v10 = load_module()
    old = json.loads((HERE / "source-v9-matrix.json").read_text())
    new = v10.build_matrix()
    def ids(matrix):
        return {row["id"] for group in ("controls", "attacks", "parser_negatives", "io_negatives", "io_controls") for row in matrix[group]}
    retention = {"source_v9_ids": len(ids(old)), "retained": len(ids(old) & ids(new)),
                 "missing": sorted(ids(old) - ids(new))}

    before = fd_count()
    repetitions = {"hardlink_reject": 0, "fifo_nonblock_reject": 0,
                   "descriptor_publish": 0, "foreign_cleanup_preserved": 0}
    for _ in range(128):
        repetitions["hardlink_reject"] += v10.run_io_case("HARDLINK_INPUT_REJECT") == "E_INPUT_FILE"
        repetitions["fifo_nonblock_reject"] += v10.run_io_case("FIFO_INPUT_NONBLOCK_REJECT") == "E_INPUT_FILE"
        repetitions["descriptor_publish"] += v10.run_io_case("DESCRIPTOR_BOUND_TEMP_PUBLISH") == "PASS_DESCRIPTOR_BOUND"
        repetitions["foreign_cleanup_preserved"] += v10.run_io_case("FOREIGN_TEMP_CLEANUP_PRESERVED") == "PASS_FOREIGN_PRESERVED"
    for _ in range(256):
        assert v10.run_io_control("VALID_DESCRIPTOR_WRITE") == "PASS_VALID_DESCRIPTOR_WRITE"
    after = fd_count()

    run1 = (HERE / "final-run1/replay.json").read_bytes()
    run2 = (HERE / "final-run2/replay.json").read_bytes()
    receipt = json.loads(run1)
    result = {
        "schema_version": "project-om.rpv009-v10-verification.v1",
        "source_authentication": {"passed": sum(x["pass"] for x in auth), "total": len(auth), "identities": auth},
        "exact_source_commit": "cc415f611ad7b7699d75c11074178cc404de6313",
        "exact_source_state_blob": "5397fe6515380ca1f54b91be2a37d5898fa7a72d",
        "exact_source_manifest_blob": "619d71e7933c9ab93cb9592d01ac41415ff19464",
        "exact_safety_manifest_blob": "cb076348591a3718a7785531ca5949b968e74bd2",
        "retention": retention,
        "repetitions": repetitions,
        "filesystem_repetition_total": sum(repetitions.values()) + 256,
        "fd_before": before,
        "fd_after": after,
        "fd_delta": after - before,
        "receipt_1_sha256": hashlib.sha256(run1).hexdigest(),
        "receipt_2_sha256": hashlib.sha256(run2).hexdigest(),
        "receipt_byte_identical": run1 == run2,
        "matrix_counts": receipt["counts"],
        "operational_executions": 0,
        "external_authority_calls": 0,
        "deployment_actions": 0,
        "provisioning_actions": 0,
        "pass": (all(x["pass"] for x in auth) and retention["retained"] == 108 and not retention["missing"]
                 and all(value == 128 for value in repetitions.values()) and after == before
                 and run1 == run2 and receipt["counts"]["passed"] == receipt["counts"]["total"] == 120),
    }
    (HERE / "verification.json").write_text(json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n")
    print(json.dumps({key: result[key] for key in ("pass", "source_authentication", "retention", "repetitions", "filesystem_repetition_total", "fd_delta", "receipt_byte_identical", "matrix_counts")}, sort_keys=True))
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
