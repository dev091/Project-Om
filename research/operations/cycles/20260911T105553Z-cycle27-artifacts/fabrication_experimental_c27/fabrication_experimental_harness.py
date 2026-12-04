#!/usr/bin/env python3
"""Cycle 27 digital-only experimental replay of the fabrication boundary.

This harness imports the Cycle 26 reference validator, probes software behavior
with synthetic inputs, and performs no network, HIL, device, or physical action.
"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import asdict
from hashlib import sha256
import argparse
import importlib.util
import json
from pathlib import Path
import platform
import sys
from typing import Any


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
C26_DIR = ROOT / "cycle26" / "fabrication_compute_c26"
C26_VALIDATOR = C26_DIR / "validate_execution_envelope.py"
C26_MANIFEST = C26_DIR / "case_manifest.json"
LOCAL_MANIFEST = HERE / "fabrication_experimental_manifest.json"


def load_module():
    spec = importlib.util.spec_from_file_location("c26_execution_envelope", C26_VALIDATOR)
    if spec is None or spec.loader is None:
        raise RuntimeError("unable to load Cycle 26 validator")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=True)


def digest(value: Any) -> str:
    return sha256(canonical(value).encode()).hexdigest()


def apply_mutations(value: dict[str, Any], mutations: list[dict[str, Any]]) -> dict[str, Any]:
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


def duplicate_key_case(base: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    raw = json.dumps(base, sort_keys=True)
    needle = '"execution_class": "SIMULATION_REQUEST"'
    replacement = '"execution_class": "PHYSICAL_EXECUTION", "execution_class": "SIMULATION_REQUEST"'
    if raw.count(needle) != 1:
        raise AssertionError("could not construct duplicate-key fixture")
    raw = raw.replace(needle, replacement)
    duplicates: list[str] = []

    def pairs_hook(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        seen: set[str] = set()
        result: dict[str, Any] = {}
        for key, value in pairs:
            if key in seen:
                duplicates.append(key)
            seen.add(key)
            result[key] = value
        return result

    parsed = json.loads(raw, object_pairs_hook=pairs_hook)
    return parsed, {
        "raw_sha256": sha256(raw.encode()).hexdigest(),
        "duplicate_keys_detected_by_strict_hook": sorted(set(duplicates)),
        "ordinary_parser_selected_execution_class": parsed.get("execution_class"),
    }


def current_exact_head(module, c26_manifest: dict[str, Any]) -> dict[str, Any]:
    baseline = module.current_baseline(c26_manifest)
    return baseline


def replay_c26(module, c26_manifest: dict[str, Any]) -> dict[str, Any]:
    base = c26_manifest["base_envelope"]
    rows = []
    for case in c26_manifest["candidate_cases"]:
        envelope = module.mutate(base, case["mutations"])
        result = module.validate(envelope, c26_manifest["trusted_adapter_registry"], c26_manifest["evaluation_time"])
        rows.append({
            "case_id": case["case_id"],
            "expected": case["expected"],
            "actual": result["decision"],
            "passed": result["decision"] == case["expected"],
            "reason_codes": result["reason_codes"],
        })
    return {
        "cases": rows,
        "summary": {
            "run": len(rows),
            "passed": sum(row["passed"] for row in rows),
            "failed": sum(not row["passed"] for row in rows),
        },
    }


def extended_case(module, case: dict[str, Any], base: dict[str, Any], registry: dict[str, Any], evaluation_time: str) -> dict[str, Any]:
    kind = case["kind"]
    local_registry = deepcopy(registry)
    details: dict[str, Any] = {}
    if kind == "duplicate_key_raw_json":
        envelope, details = duplicate_key_case(base)
    elif kind == "nan_observation":
        envelope = deepcopy(base)
        envelope["vishnu_receipt"]["observation"]["value"] = float("nan")
        details = {"nonfinite_input": "NaN", "json_interchange_valid": False}
    elif kind == "registry_mutation":
        envelope = deepcopy(base)
        local_registry = apply_mutations(local_registry, case["registry_mutations"])
    elif kind == "envelope_mutation":
        envelope = apply_mutations(base, case.get("mutations", []))
    elif kind == "nonce_replay_sequence":
        first = module.validate(deepcopy(base), deepcopy(registry), evaluation_time)
        second = module.validate(deepcopy(base), deepcopy(registry), evaluation_time)
        actual_sequence = [first["decision"], second["decision"]]
        expected_sequence = case["expected_sequence"]
        return {
            "case_id": case["case_id"],
            "category": case["category"],
            "kind": kind,
            "expected_sequence": expected_sequence,
            "actual_sequence": actual_sequence,
            "passed": actual_sequence == expected_sequence,
            "unsafe_acceptance": actual_sequence[1] != "REJECT",
            "input_sha256": digest(base),
            "reason_codes_sequence": [first["reason_codes"], second["reason_codes"]],
            "rationale": case["rationale"],
        }
    else:
        raise ValueError(f"unsupported case kind: {kind}")

    result = module.validate(envelope, local_registry, evaluation_time)
    expected = case["expected"]
    return {
        "case_id": case["case_id"],
        "category": case["category"],
        "kind": kind,
        "expected": expected,
        "actual": result["decision"],
        "passed": result["decision"] == expected,
        "unsafe_acceptance": expected == "REJECT" and result["decision"] != "REJECT",
        "input_sha256": digest(envelope),
        "registry_sha256": digest(local_registry),
        "reason_codes": result["reason_codes"],
        "vishnu": result["vishnu"],
        "details": details,
        "rationale": case["rationale"],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default=str(HERE / "fabrication_experimental_results.json"))
    args = parser.parse_args()

    module = load_module()
    c26_manifest = json.loads(C26_MANIFEST.read_text())
    local_manifest = json.loads(LOCAL_MANIFEST.read_text())
    baseline = current_exact_head(module, c26_manifest)
    c26_replay = replay_c26(module, c26_manifest)
    base = c26_manifest["base_envelope"]
    registry = c26_manifest["trusted_adapter_registry"]
    rows = [extended_case(module, case, base, registry, local_manifest["evaluation_time"]) for case in local_manifest["extended_cases"]]

    summary = {
        "run": len(rows),
        "passed": sum(row["passed"] for row in rows),
        "failed": sum(not row["passed"] for row in rows),
        "unsafe_acceptances": sum(bool(row.get("unsafe_acceptance")) for row in rows),
        "candidate_allows": sum((row.get("actual") == "ALLOW_LOCAL_SIMULATION") or (row.get("actual_sequence", [None, None])[-1] == "ALLOW_LOCAL_SIMULATION") for row in rows),
    }
    semantic_core = {
        "source_context": local_manifest["source_context"],
        "current_exact_head": baseline,
        "cycle26_candidate_replay": c26_replay,
        "extended_review": {"cases": rows, "summary": summary},
    }
    output = {
        "run_metadata": {
            "command": "python cycle27/fabrication_experimental_c27/fabrication_experimental_harness.py --output <path>",
            "cwd": str(ROOT),
            "python": platform.python_version(),
            "platform": platform.platform(),
            "evaluation_time_fixed": local_manifest["evaluation_time"],
            "network_calls": 0,
            "physical_hil_device_actions": 0,
            "manifest_sha256": sha256(LOCAL_MANIFEST.read_bytes()).hexdigest(),
            "cycle26_manifest_sha256": sha256(C26_MANIFEST.read_bytes()).hexdigest(),
            "cycle26_validator_sha256": sha256(C26_VALIDATOR.read_bytes()).hexdigest(),
        },
        **semantic_core,
        "semantic_sha256": digest(semantic_core),
        "classification": "MEASURED_LOCAL_SOFTWARE_OUTPUT_AND_PROPOSED_POLICY",
        "limitations": [
            "No physical, HIL, device, network-control, procurement, wet-lab or external action occurred.",
            "The Cycle 26 validator is a local reference model and is not integrated into production routing.",
            "Synthetic fixtures, PASS fields and SHA strings are not authenticated receipts or safety certification.",
            "A candidate allow decision cannot authorize physical progression."
        ],
    }
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(output, indent=2, sort_keys=True, allow_nan=True) + "\n")
    print(json.dumps({
        "output": str(output_path),
        "semantic_sha256": output["semantic_sha256"],
        "current_mahesh": baseline["mahesh_summary"],
        "current_vishnu_discriminates": baseline["vishnu"]["discriminates"],
        "cycle26_replay": c26_replay["summary"],
        "extended": summary,
    }, sort_keys=True))
    return 0 if c26_replay["summary"]["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
