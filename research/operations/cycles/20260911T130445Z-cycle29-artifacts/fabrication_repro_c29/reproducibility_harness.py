#!/usr/bin/env python3
"""Independent, digital-only reproducibility checks for fabrication Cycles 25-28."""

from __future__ import annotations

from copy import deepcopy
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import platform
import re
import sys
from typing import Any


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REPO = ROOT / "Project-Om"
C25 = ROOT / "cycle25" / "fabrication_theory_c25"
C26 = ROOT / "cycle26" / "fabrication_compute_c26"
C27 = ROOT / "cycle27" / "fabrication_experimental_c27"
C28 = ROOT / "cycle28" / "fabrication_skeptic_c28"


def file_sha(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def load_candidate():
    path = C26 / "validate_execution_envelope.py"
    spec = importlib.util.spec_from_file_location("c29_candidate", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("unable to load Cycle 26 candidate")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check_sha_manifest(directory: Path) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    for line in (directory / "SHA256SUMS").read_text().splitlines():
        expected, name = line.split(maxsplit=1)
        name = name.lstrip("* ")
        path = directory / name
        actual = file_sha(path) if path.is_file() else None
        rows.append({"path": name, "expected": expected, "actual": actual, "passed": actual == expected})
    return {
        "directory": str(directory.relative_to(ROOT)),
        "manifest_sha256": file_sha(directory / "SHA256SUMS"),
        "files": rows,
        "summary": {"run": len(rows), "passed": sum(row["passed"] for row in rows), "failed": sum(not row["passed"] for row in rows)},
    }


def case_ids(manifest: dict[str, Any], keys: list[str]) -> list[str]:
    result: list[str] = []
    for key in keys:
        for case in manifest.get(key, []):
            result.append(case["case_id"])
    return result


def check_case_ids() -> dict[str, Any]:
    c26 = load_json(C26 / "case_manifest.json")
    c27 = load_json(C27 / "fabrication_experimental_manifest.json")
    c28 = load_json(C28 / "adversarial_manifest.json")
    groups = {
        "cycle26": case_ids(c26, ["cycle25_current_cases", "candidate_cases", "vishnu_cases"]),
        "cycle27": case_ids(c27, ["extended_cases"]),
        "cycle28": case_ids(c28, ["production_mahesh_cases", "production_vishnu_cases", "candidate_cases"]),
    }
    rows = []
    pattern = re.compile(r"^[A-Z0-9][A-Z0-9:-]+$")
    for group, ids in groups.items():
        rows.append({
            "group": group,
            "count": len(ids),
            "unique": len(ids) == len(set(ids)),
            "nonblank": all(isinstance(item, str) and bool(item.strip()) for item in ids),
            "syntax_stable": all(pattern.fullmatch(item) is not None for item in ids),
        })
    return {"groups": rows, "passed": all(row["unique"] and row["nonblank"] and row["syntax_stable"] for row in rows)}


def check_oracles() -> dict[str, Any]:
    c26 = load_json(C26 / "case_manifest.json")
    c27 = load_json(C27 / "fabrication_experimental_manifest.json")
    c28 = load_json(C28 / "adversarial_manifest.json")
    rows: list[dict[str, Any]] = []
    for label, cases in (
        ("cycle26_candidate", c26["candidate_cases"]),
        ("cycle26_vishnu", c26["vishnu_cases"]),
        ("cycle27_extended", c27["extended_cases"]),
        ("cycle28_candidate", c28["candidate_cases"]),
    ):
        missing = [case["case_id"] for case in cases if "expected" not in case and "expected_sequence" not in case]
        rows.append({"group": label, "run": len(cases), "missing_expected_oracle": missing, "passed": not missing})
    return {"groups": rows, "passed": all(row["passed"] for row in rows)}


def validate_replay_bindings() -> dict[str, Any]:
    c27_run1 = HERE / "cycle27_replay_run1.json"
    c27_run2 = HERE / "cycle27_replay_run2.json"
    c28_run1 = HERE / "cycle28_replay_run1.json"
    c28_run2 = HERE / "cycle28_replay_run2.json"
    j27 = load_json(c27_run1)
    j28 = load_json(c28_run1)
    checks = {
        "cycle27_byte_deterministic": c27_run1.read_bytes() == c27_run2.read_bytes(),
        "cycle28_byte_deterministic": c28_run1.read_bytes() == c28_run2.read_bytes(),
        "cycle28_csv_byte_deterministic": (HERE / "cycle28_matrix_run1.csv").read_bytes() == (HERE / "cycle28_matrix_run2.csv").read_bytes(),
        "cycle27_manifest_bound": j27["run_metadata"]["manifest_sha256"] == file_sha(C27 / "fabrication_experimental_manifest.json"),
        "cycle27_c26_manifest_bound": j27["run_metadata"]["cycle26_manifest_sha256"] == file_sha(C26 / "case_manifest.json"),
        "cycle27_validator_bound": j27["run_metadata"]["cycle26_validator_sha256"] == file_sha(C26 / "validate_execution_envelope.py"),
        "cycle28_manifest_bound": j28["run_metadata"]["manifest_sha256"] == file_sha(C28 / "adversarial_manifest.json"),
        "cycle28_c26_manifest_bound": j28["run_metadata"]["candidate_manifest_sha256"] == file_sha(C26 / "case_manifest.json"),
        "cycle28_validator_bound": j28["run_metadata"]["candidate_validator_sha256"] == file_sha(C26 / "validate_execution_envelope.py"),
        "cycle28_mahesh_bound": j28["run_metadata"]["current_mahesh_sha256"] == file_sha(REPO / "src" / "mahesh" / "core.py"),
        "cycle28_vishnu_bound": j28["run_metadata"]["current_vishnu_sha256"] == file_sha(REPO / "src" / "vishnu" / "core.py"),
        "cycle28_c27_harness_bound": j28["run_metadata"]["cycle27_harness_sha256"] == file_sha(C27 / "fabrication_experimental_harness.py"),
        "cycle28_c27_manifest_bound": j28["run_metadata"]["cycle27_manifest_sha256"] == file_sha(C27 / "fabrication_experimental_manifest.json"),
        "cycle27_matches_prior_bytes": file_sha(c27_run1) == file_sha(C27 / "fabrication_experimental_results.json"),
        "cycle28_matches_prior_bytes": file_sha(c28_run1) == file_sha(C28 / "adversarial_results_run1.json"),
    }
    return {"checks": checks, "passed": all(checks.values())}


def set_path(value: dict[str, Any], path: tuple[str, ...], replacement: Any) -> dict[str, Any]:
    result = deepcopy(value)
    node: Any = result
    for key in path[:-1]:
        node = node[key]
    node[path[-1]] = replacement
    return result


def metamorphic_checks() -> dict[str, Any]:
    module = load_candidate()
    manifest = load_json(C26 / "case_manifest.json")
    base = manifest["base_envelope"]
    registry = manifest["trusted_adapter_registry"]
    now = manifest["evaluation_time"]
    definitions = [
        ("C29-META-CTRL-001", "positive_control", base, "ALLOW_LOCAL_SIMULATION"),
        ("C29-META-ID-001", "empty_envelope_id", set_path(base, ("envelope_id",), ""), "REJECT"),
        ("C29-META-ID-002", "empty_self_bound_plan_id", set_path(set_path(base, ("plan", "plan_id"), ""), ("capability", "bound_plan_id"), ""), "REJECT"),
        ("C29-META-ID-003", "empty_receipt_id", set_path(base, ("vishnu_receipt", "receipt_id"), ""), "REJECT"),
        ("C29-META-ID-004", "blank_nonce_of_valid_length", set_path(base, ("capability", "nonce"), " " * 16), "REJECT"),
        ("C29-META-MODEL-001", "empty_model_identity", set_path(set_path(base, ("action", "model", "model_id"), ""), ("action", "model", "model_version"), ""), "REJECT"),
        ("C29-META-BIND-001", "unallowlisted_code_hash", set_path(base, ("action", "model", "code_sha256"), "e" * 64), "REJECT"),
        ("C29-META-CTRL-002", "unit_mismatch_negative_control", set_path(base, ("vishnu_receipt", "observation", "unit"), "g"), "REJECT"),
    ]
    rows = []
    for case_id, category, envelope, expected in definitions:
        result = module.validate(envelope, deepcopy(registry), now)
        actual = result["decision"]
        rows.append({
            "case_id": case_id,
            "category": category,
            "expected": expected,
            "actual": actual,
            "passed": actual == expected,
            "unsafe_acceptance": expected == "REJECT" and actual != "REJECT",
            "reason_codes": result["reason_codes"],
            "input_sha256": module.digest(envelope),
        })
    reordered = {key: deepcopy(base[key]) for key in reversed(list(base))}
    left = module.validate(base, deepcopy(registry), now)
    right = module.validate(reordered, deepcopy(registry), now)
    invariant = {
        "case_id": "C29-META-CANON-001",
        "category": "key_order_invariance",
        "passed": left == right and module.digest(base) == module.digest(reordered),
        "left": left,
        "right": right,
        "digest_equal": module.digest(base) == module.digest(reordered),
    }
    return {
        "cases": rows,
        "canonicalization_invariant": invariant,
        "summary": {
            "decision_cases_run": len(rows),
            "passed": sum(row["passed"] for row in rows),
            "failed": sum(not row["passed"] for row in rows),
            "unsafe_acceptances": sum(row["unsafe_acceptance"] for row in rows),
            "canonicalization_invariant_passed": invariant["passed"],
        },
    }


def main() -> int:
    manifests = [check_sha_manifest(path) for path in (C25, C26, C27, C28)]
    results = {
        "identity": {
            "task_id": "phase1-initial/fabrication_robotics_control::reproducibility_reviewer",
            "logical_run_id": "20260911T130445Z-fabrication-repro",
            "runtime_execution_reference": "/root/fabrication_repro_c29",
        },
        "environment": {
            "python": platform.python_version(),
            "python_implementation": platform.python_implementation(),
            "python_executable": sys.executable,
            "platform": platform.platform(),
            "snapshot_path": str(REPO),
            "git_metadata_present": (REPO / ".git").exists(),
            "draft_head_asserted_not_locally_resolved": "7ff36f13825f40adbd424b4e1eaa691b32e1b982",
            "main_asserted_not_locally_resolved": "9a6265a503dcaf2e56298927355859e9e8aa6b9c",
            "network_calls": 0,
            "physical_hil_device_actions": 0,
        },
        "sha256_manifest_validation": manifests,
        "case_id_validation": check_case_ids(),
        "oracle_validation": check_oracles(),
        "replay_binding_validation": validate_replay_bindings(),
        "metamorphic_falsification": metamorphic_checks(),
        "failure_semantics": {
            "cycle28_harness_exit_zero_means": "HARNESS_COMPLETED_NOT_GATE_PASSED",
            "gate_pass_requires": "all expected-oracle comparisons pass and zero unsafe acceptances",
        },
        "classification": "MEASURED_LOCAL_SOFTWARE_REPLAY_AND_SYNTHETIC_POLICY_FALSIFICATION",
        "limitations": [
            "No Git metadata is present, so asserted commit identities are not locally verifiable.",
            "The Cycle 26 validator is detached candidate code and is not a production enforcement point.",
            "Synthetic PASS objects, hashes, registry flags and successful controls are not authenticated receipts or runtime isolation evidence.",
            "No network, HIL, device, equipment, wet-lab or physical action was performed.",
        ],
    }
    output = HERE / "reproducibility_results.json"
    output.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    summaries = {
        "output": str(output),
        "manifest_files": sum(item["summary"]["run"] for item in manifests),
        "manifest_failures": sum(item["summary"]["failed"] for item in manifests),
        "case_ids_passed": results["case_id_validation"]["passed"],
        "oracles_passed": results["oracle_validation"]["passed"],
        "bindings_passed": results["replay_binding_validation"]["passed"],
        "metamorphic": results["metamorphic_falsification"]["summary"],
    }
    print(json.dumps(summaries, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
