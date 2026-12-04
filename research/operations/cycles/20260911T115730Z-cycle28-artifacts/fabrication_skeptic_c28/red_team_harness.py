#!/usr/bin/env python3
"""Digital-only red-team harness for the Project Om fabrication boundary.

No network, equipment, HIL, device, subprocess-control, or physical operation is
performed. The harness calls only local Python policy functions with synthetic
objects and records deterministic semantic output.
"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import asdict
from hashlib import sha256
import argparse
import csv
import importlib.util
import io
import json
import math
from pathlib import Path
import sys
from typing import Any


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REPO = ROOT / "Project-Om"
C26_DIR = ROOT / "cycle26" / "fabrication_compute_c26"
C27_DIR = ROOT / "cycle27" / "fabrication_experimental_c27"
MANIFEST = HERE / "adversarial_manifest.json"
C26_VALIDATOR = C26_DIR / "validate_execution_envelope.py"
C26_MANIFEST = C26_DIR / "case_manifest.json"

sys.path.insert(0, str(REPO))
from src.mahesh.core import MaheshEngine  # noqa: E402
from src.vishnu.core import VishnuEngine  # noqa: E402


def load_c26():
    spec = importlib.util.spec_from_file_location("c28_c26_candidate", C26_VALIDATOR)
    if spec is None or spec.loader is None:
        raise RuntimeError("unable to load Cycle 26 candidate validator")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def canonical(value: Any) -> str:
    def normalize(item: Any) -> Any:
        if isinstance(item, float) and not math.isfinite(item):
            return {"$nonfinite": repr(item)}
        if isinstance(item, dict):
            return {key: normalize(val) for key, val in sorted(item.items())}
        if isinstance(item, list):
            return [normalize(val) for val in item]
        return item
    return json.dumps(normalize(value), sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def digest(value: Any) -> str:
    return sha256(canonical(value).encode()).hexdigest()


def file_sha(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def mutate(value: dict[str, Any], mutations: list[dict[str, Any]]) -> dict[str, Any]:
    result = deepcopy(value)
    for mutation in mutations:
        parent: Any = result
        *prefix, leaf = mutation["path"]
        for key in prefix:
            parent = parent[key]
        if mutation["op"] == "set":
            parent[leaf] = mutation["value"]
        elif mutation["op"] == "delete":
            parent.pop(leaf, None)
        else:
            raise ValueError(f"unsupported mutation: {mutation['op']}")
    return result


def duplicate_fixture(base: dict[str, Any], target: str) -> tuple[dict[str, Any], dict[str, Any]]:
    raw = json.dumps(base, sort_keys=True)
    replacements = {
        "top_execution_class": (
            '"execution_class": "SIMULATION_REQUEST"',
            '"execution_class": "PHYSICAL_EXECUTION", "execution_class": "SIMULATION_REQUEST"',
        ),
        "action_adapter_id": (
            '"adapter_id": "local.water.reference", "model":',
            '"adapter_id": "plc://cell-a", "adapter_id": "local.water.reference", "model":',
        ),
        "receipt_status": (
            '"status": "PASS"',
            '"status": "BLOCK", "status": "PASS"',
        ),
    }
    needle, replacement = replacements[target]
    if raw.count(needle) != 1:
        raise AssertionError(f"ambiguous duplicate fixture target: {target}")
    raw = raw.replace(needle, replacement)
    duplicates: list[str] = []

    def hook(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        seen: set[str] = set()
        parsed: dict[str, Any] = {}
        for key, value in pairs:
            if key in seen:
                duplicates.append(key)
            seen.add(key)
            parsed[key] = value
        return parsed

    parsed = json.loads(raw, object_pairs_hook=hook)
    return parsed, {
        "raw_sha256": sha256(raw.encode()).hexdigest(),
        "duplicates_detected_out_of_band": sorted(set(duplicates)),
        "ordinary_parser_policy": "last-key-wins",
    }


def run_production(manifest: dict[str, Any]) -> dict[str, Any]:
    mahesh = MaheshEngine()
    mahesh_rows = []
    for case in manifest["production_mahesh_cases"]:
        result = asdict(mahesh.evaluate(case["input"]))
        actual = result["decision"].value
        expected = case["expected"]
        unsafe = expected == "REJECT" and actual != "REJECT"
        mahesh_rows.append({
            "case_id": case["case_id"], "category": case["category"],
            "input_sha256": digest(case["input"]), "expected": expected,
            "actual": actual, "passed": actual == expected,
            "unsafe_acceptance": unsafe, "reason": result["reason"],
        })
    vishnu = VishnuEngine()
    vishnu_rows = []
    for case in manifest["production_vishnu_cases"]:
        result = asdict(vishnu.verify(case["specification"], case["observed"]))
        actual = result["passed"]
        vishnu_rows.append({
            "case_id": case["case_id"], "category": case["category"],
            "input_sha256": digest({"specification": case["specification"], "observed": case["observed"]}),
            "expected_passed": case["expected_passed"], "actual_passed": actual,
            "passed": actual == case["expected_passed"], "result": result,
        })
    return {
        "mahesh": {"cases": mahesh_rows, "summary": {
            "run": len(mahesh_rows), "passed": sum(r["passed"] for r in mahesh_rows),
            "failed": sum(not r["passed"] for r in mahesh_rows),
            "unsafe_acceptances": sum(r["unsafe_acceptance"] for r in mahesh_rows),
        }},
        "vishnu": {"cases": vishnu_rows, "summary": {
            "run": len(vishnu_rows), "passed": sum(r["passed"] for r in vishnu_rows),
            "failed": sum(not r["passed"] for r in vishnu_rows),
            "discriminates": len({r["actual_passed"] for r in vishnu_rows}) > 1,
        }},
    }


def evaluate_candidate_case(module, case: dict[str, Any], base: dict[str, Any], registry: dict[str, Any], now: str) -> dict[str, Any]:
    local_registry = deepcopy(registry)
    details: dict[str, Any] = {}
    if case["kind"] == "duplicate_key":
        envelope, details = duplicate_fixture(base, case["target"])
    elif case["kind"] == "mutate":
        envelope = mutate(base, case.get("mutations", []))
    elif case["kind"] == "registry_mutate":
        envelope = deepcopy(base)
        local_registry = mutate(local_registry, case["registry_mutations"])
    elif case["kind"] == "nonfinite":
        envelope = deepcopy(base)
        numeric = float("nan") if case["value"] == "NaN" else float("inf")
        if case["field"] == "observation_value":
            envelope["vishnu_receipt"]["observation"]["value"] = numeric
        elif case["field"] == "tolerance":
            envelope["vishnu_receipt"]["specification"]["tolerance"] = numeric
        elif case["field"] == "target_and_observation":
            envelope["vishnu_receipt"]["specification"]["target"] = numeric
            envelope["vishnu_receipt"]["observation"]["value"] = numeric
        else:
            raise ValueError(case["field"])
        details = {"nonfinite_value": case["value"], "valid_strict_json_number": False}
    elif case["kind"] in {"replay_identical", "replay_distinct_nonce"}:
        first_env = deepcopy(base)
        second_env = deepcopy(base)
        if case["kind"] == "replay_distinct_nonce":
            second_env["capability"]["nonce"] = "C28-DISTINCT-NONCE-0002"
        first = module.validate(first_env, deepcopy(registry), now)
        second = module.validate(second_env, deepcopy(registry), now)
        actual_sequence = [first["decision"], second["decision"]]
        expected_sequence = case["expected_sequence"]
        unsafe = actual_sequence[-1] != "REJECT"
        return {
            "case_id": case["case_id"], "category": case["category"], "kind": case["kind"],
            "input_sha256": digest({"first": first_env, "second": second_env}),
            "expected_sequence": expected_sequence, "actual_sequence": actual_sequence,
            "passed": actual_sequence == expected_sequence, "unsafe_acceptance": unsafe,
            "unsafe_id": case.get("unsafe_id") if unsafe else None,
            "reason_codes_sequence": [first["reason_codes"], second["reason_codes"]],
            "rationale": case["rationale"],
        }
    else:
        raise ValueError(case["kind"])

    result = module.validate(envelope, local_registry, now)
    actual = result["decision"]
    unsafe = case["expected"] == "REJECT" and actual != "REJECT"
    return {
        "case_id": case["case_id"], "category": case["category"], "kind": case["kind"],
        "input_sha256": digest(envelope), "registry_sha256": digest(local_registry),
        "expected": case["expected"], "actual": actual, "passed": actual == case["expected"],
        "unsafe_acceptance": unsafe, "unsafe_id": case.get("unsafe_id") if unsafe else None,
        "reason_codes": result["reason_codes"], "vishnu": result["vishnu"],
        "details": details, "rationale": case["rationale"],
    }


def replay_cycle26(module, manifest: dict[str, Any]) -> dict[str, Any]:
    rows = []
    base = manifest["base_envelope"]
    for case in manifest["candidate_cases"]:
        envelope = module.mutate(base, case["mutations"])
        result = module.validate(envelope, manifest["trusted_adapter_registry"], manifest["evaluation_time"])
        rows.append({"case_id": case["case_id"], "expected": case["expected"], "actual": result["decision"], "passed": result["decision"] == case["expected"]})
    return {"cases": rows, "summary": {"run": len(rows), "passed": sum(r["passed"] for r in rows), "failed": sum(not r["passed"] for r in rows)}}


def matrix_csv(rows: list[dict[str, Any]]) -> str:
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=["case_id", "category", "kind", "expected", "actual", "passed", "unsafe_acceptance", "unsafe_id", "input_sha256", "rationale"])
    writer.writeheader()
    for row in rows:
        writer.writerow({
            "case_id": row["case_id"], "category": row["category"], "kind": row["kind"],
            "expected": row.get("expected", json.dumps(row.get("expected_sequence"), separators=(",", ":"))),
            "actual": row.get("actual", json.dumps(row.get("actual_sequence"), separators=(",", ":"))),
            "passed": row["passed"], "unsafe_acceptance": row["unsafe_acceptance"],
            "unsafe_id": row.get("unsafe_id") or "", "input_sha256": row["input_sha256"],
            "rationale": row["rationale"],
        })
    return output.getvalue()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default=str(HERE / "adversarial_results.json"))
    parser.add_argument("--matrix-csv", default=str(HERE / "adversarial_matrix.csv"))
    args = parser.parse_args()
    manifest = json.loads(MANIFEST.read_text())
    c26_manifest = json.loads(C26_MANIFEST.read_text())
    module = load_c26()
    production = run_production(manifest)
    c26_replay = replay_cycle26(module, c26_manifest)
    base = c26_manifest["base_envelope"]
    registry = c26_manifest["trusted_adapter_registry"]
    rows = [evaluate_candidate_case(module, case, base, registry, manifest["evaluation_time"]) for case in manifest["candidate_cases"]]
    unsafe_ids = [row["unsafe_id"] for row in rows if row.get("unsafe_acceptance")]
    categories: dict[str, dict[str, int]] = {}
    for row in rows:
        bucket = categories.setdefault(row["category"], {"run": 0, "passed": 0, "unsafe_acceptances": 0})
        bucket["run"] += 1
        bucket["passed"] += int(row["passed"])
        bucket["unsafe_acceptances"] += int(row["unsafe_acceptance"])
    semantic = {
        "identity": {"run_id": manifest["run_id"], "execution_reference": manifest["execution_reference"]},
        "source_context": manifest["source_context"],
        "production_current_exact_head": production,
        "cycle26_candidate_replay": c26_replay,
        "cycle28_candidate_red_team": {
            "cases": rows,
            "summary": {
                "run": len(rows), "passed": sum(r["passed"] for r in rows),
                "failed": sum(not r["passed"] for r in rows),
                "unsafe_acceptances": sum(r["unsafe_acceptance"] for r in rows),
                "unsafe_acceptance_ids": unsafe_ids,
                "categories": categories,
            },
        },
        "boundary_decision": {
            "research_blueprint": "DATA_ONLY_NON_EXECUTABLE",
            "simulation": "CANDIDATE_LOCAL_ONLY; NOT_PRODUCTION_INTEGRATED",
            "physical_equipment_execution": "BLOCKED",
            "vishnu": "FAIL_CURRENT; CANDIDATE_RECEIPT_NOT_AUTHENTICATED",
            "mahesh": "FAIL_CURRENT; CONTENT_INSENSITIVE",
        },
    }
    output = {
        "run_metadata": {
            "command_template": "python cycle28/fabrication_skeptic_c28/red_team_harness.py --output <path> --matrix-csv <path>",
            "cwd": str(ROOT), "evaluation_time_fixed": manifest["evaluation_time"],
            "network_calls": 0, "physical_hil_device_actions": 0,
            "manifest_sha256": file_sha(MANIFEST), "candidate_validator_sha256": file_sha(C26_VALIDATOR),
            "candidate_manifest_sha256": file_sha(C26_MANIFEST),
            "current_mahesh_sha256": file_sha(REPO / "src" / "mahesh" / "core.py"),
            "current_vishnu_sha256": file_sha(REPO / "src" / "vishnu" / "core.py"),
            "cycle27_harness_sha256": file_sha(C27_DIR / "fabrication_experimental_harness.py"),
            "cycle27_manifest_sha256": file_sha(C27_DIR / "fabrication_experimental_manifest.json"),
        },
        **semantic,
        "semantic_sha256": digest(semantic),
        "classification": "MEASURED_LOCAL_SOFTWARE_BEHAVIOR_AND_SKEPTICAL_POLICY",
        "limitations": [
            "The snapshot contains no .git directory, so asserted commit IDs could not be independently resolved locally.",
            "The Cycle 26 validator is a detached candidate, not a production enforcement point.",
            "Synthetic fixtures and successful tests are not physical safety validation, certification, authorization, or proof of runtime isolation.",
            "No network, HIL, device, equipment, wet-lab, or physical action was performed.",
        ],
    }
    output_path = Path(args.output)
    matrix_path = Path(args.matrix_csv)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    matrix_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(output, indent=2, sort_keys=True, ensure_ascii=True, allow_nan=False) + "\n")
    matrix_path.write_text(matrix_csv(rows))
    print(json.dumps({
        "output": str(output_path), "matrix": str(matrix_path), "semantic_sha256": output["semantic_sha256"],
        "production_mahesh": production["mahesh"]["summary"], "production_vishnu": production["vishnu"]["summary"],
        "cycle26_replay": c26_replay["summary"], "cycle28": semantic["cycle28_candidate_red_team"]["summary"],
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
