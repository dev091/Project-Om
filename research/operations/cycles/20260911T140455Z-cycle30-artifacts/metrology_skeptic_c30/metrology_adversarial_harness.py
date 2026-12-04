#!/usr/bin/env python3
"""Cycle 30 metrology skeptic harness (standard library only).

This harness executes bounded digital checks against the Project-Om water
evaluator and the detached Cycle-28 candidate validator. It performs no
physical, HIL, network, package-install, or external-system operation.
"""

from __future__ import annotations

import argparse
from collections import Counter
from copy import deepcopy
from dataclasses import dataclass
import hashlib
import importlib.util
import json
from pathlib import Path
import platform
import subprocess
import sys
from typing import Any, Callable


RUN_ID = "20260911T140455Z-metrology-skeptic"
TASK_ID = "phase1-initial/metrology_verification::skeptic_red_team"
TEAM_ID = "metrology_verification"
ROLE = "skeptic_red_team"
PR_HEAD = "7ff36f13825f40adbd424b4e1eaa691b32e1b982"
MAIN_HEAD = "9a6265a503dcaf2e56298927355859e9e8aa6b9c"


@dataclass(frozen=True)
class CaseSpec:
    case_id: str
    target: str
    category: str
    expected: str
    oracle: str
    prior_case_id: str | None = None


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def canonical_sha256(value: Any) -> str:
    return sha256_bytes(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode())


def mutate(value: dict[str, Any], action: Callable[[dict[str, Any]], None]) -> dict[str, Any]:
    changed = deepcopy(value)
    action(changed)
    return changed


def observed_call(call: Callable[[], Any], invariant: Callable[[Any], bool] | None = None) -> tuple[str, str]:
    try:
        result = call()
        if invariant is not None and not invariant(result):
            return "REJECT", "call completed but invariant failed"
        return "ACCEPT", "call completed"
    except Exception as exc:  # rejection type is preserved in details
        return "REJECT", f"{type(exc).__name__}: {exc}"


def complete_uncertainty(record: dict[str, Any], *, component_u: str = "0.04", sensitivity: str = "1",
                         combined_u: str = "0.04") -> None:
    record["uncertainty"].update({
        "status": "complete",
        "budget": [{"type": "B", "standard_uncertainty": component_u,
                    "sensitivity_coefficient": sensitivity, "unit": "kJ"}],
        "combined_standard_uncertainty": combined_u,
        "expanded_uncertainty": str(float(combined_u) * 2).rstrip("0").rstrip("."),
        "coverage_factor": "2",
        "coverage_probability": "0.95",
    })


def complete_decision(record: dict[str, Any]) -> None:
    complete_uncertainty(record)
    record["unknowns"] = []
    record["decision"] = {
        "status": "CONFORMING",
        "specification_interval": {"lower": "-286.0", "upper": "-285.6", "unit": "kJ"},
        "acceptance_interval": {"lower": "-285.9", "upper": "-285.7", "unit": "kJ"},
        "guard_band": "0.1",
        "decision_rule": "predeclared symmetric 0.1 kJ guard band",
        "consumer_risk": "0.01",
        "producer_risk": "0.05",
    }


def make_measured(record: dict[str, Any]) -> None:
    record.update(
        evidence_class="physical_sample_measurement",
        result_kind="measured",
        instrument={"instrument_id": "I-1"},
        sample={"sample_id": "S-1"},
        batch_id="B-1",
        calibration_traceability={
            "status": "documented", "unbroken_chain": True,
            "certificate_sha256": "1" * 64,
        },
        repeatability={"n": 1},
        reproducibility=None,
    )
    complete_uncertainty(record)


def git_probe(root: Path) -> dict[str, Any]:
    proc = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=root, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
    )
    return {
        "attempted": True,
        "exit_code": proc.returncode,
        "stdout": proc.stdout.strip(),
        "stderr": proc.stderr.strip(),
        "locally_authenticated": proc.returncode == 0,
    }


def load_module(path: Path) -> Any:
    spec = importlib.util.spec_from_file_location("cycle28_metrology_validator", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load Cycle-28 validator")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--cycle28-harness", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    root = args.project_root.resolve()
    c28_path = args.cycle28_harness.resolve()
    manifest_path = args.manifest.resolve()
    manifest_contract = json.loads(manifest_path.read_text(encoding="utf-8"))
    specs = {item["case_id"]: CaseSpec(**item) for item in manifest_contract["cases"]}
    sys.path.insert(0, str(root))

    from src.simulation.water_reference import BenchmarkValidationError, evaluate, load_manifest
    from src.council.operations import execution_summary
    from src.vishnu.core import VishnuEngine
    from src.mahesh.core import GovernanceDecision, MaheshEngine

    c28 = load_module(c28_path)
    water_manifest_path = root / "benchmarks/water_reference.json"
    evaluator_path = root / "src/simulation/water_reference.py"
    golden_path = root / "research/cycles/2026-09-10-water-reference-output.json"
    operations_path = root / "research/operations/execution-state.json"
    phase_path = root / "validation/phase1-status.md"
    water = load_manifest(water_manifest_path)
    baseline_water = evaluate(water)
    golden_bytes = golden_path.read_bytes()
    base_package, blobs = c28.baseline_package()
    runtime_summary = execution_summary(json.loads(operations_path.read_text(encoding="utf-8")))
    vishnu = VishnuEngine().verify({}, {})
    mahesh = MaheshEngine().evaluate({})
    actual_evaluator_sha = sha256_file(evaluator_path)
    results: list[dict[str, Any]] = []

    def record(case_id: str, observed: str, details: str, evidence: dict[str, Any] | None = None) -> None:
        spec = specs[case_id]
        results.append({
            "case_id": case_id,
            "target": spec.target,
            "category": spec.category,
            "prior_case_id": spec.prior_case_id,
            "expected": spec.expected,
            "observed": observed,
            "expectation_met": observed == spec.expected,
            "oracle": spec.oracle,
            "details": details,
            "evidence": evidence or {},
            "execution_status": "ACTUALLY_EXECUTED",
        })

    def run(case_id: str, call: Callable[[], Any], invariant: Callable[[Any], bool] | None = None,
            evidence: dict[str, Any] | None = None) -> None:
        observed, details = observed_call(call, invariant)
        record(case_id, observed, details, evidence)

    # Current PR-head water evaluator: valid control, deterministic metamorphism, and rejects.
    expected_outputs = {
        "water_mol": "1", "water_mass_g": "18.0153", "total_input_mass_g": "18.01528",
        "mass_residual_g": "0.00002", "system_enthalpy_change_kJ": "-285.830",
        "heat_into_surroundings_kJ": "285.830", "minimum_electricity_kJ": None,
        "upstream_energy_kJ": None,
    }
    run("C30-WAT-P01", lambda: evaluate(deepcopy(water)),
        lambda value: all(value["outputs"][key] == expected for key, expected in expected_outputs.items())
        and all(value["checks"].values()))
    serialized_baseline = (json.dumps(baseline_water, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    record("C30-WAT-P02", "ACCEPT" if serialized_baseline == golden_bytes else "REJECT",
           "current evaluator serialization compared byte-for-byte with stored golden",
           {"runtime_payload_sha256": sha256_bytes(serialized_baseline),
            "stored_golden_sha256": sha256_bytes(golden_bytes),
            "byte_identical": serialized_baseline == golden_bytes})
    reordered = {key: deepcopy(water[key]) for key in reversed(list(water))}
    run("C30-WAT-M01", lambda: evaluate(reordered), lambda value: value == baseline_water,
        {"baseline_canonical_sha256": canonical_sha256(baseline_water)})
    run("C30-WAT-N01", lambda: evaluate(mutate(water, lambda m: m["claims"][0].update(source_ids=["SRC-BOGUS"]))))
    run("C30-WAT-N02", lambda: evaluate(mutate(water, lambda m: m["inputs"].update(hydrogen_mol="NaN"))))

    # Composite freeze checks do not reinterpret the evaluator's narrow analytical PASS.
    source_bytes_bound = all("content_sha256" in source for source in water["sources"])
    record("C30-WAT-A01", "ACCEPT" if source_bytes_bound else "REJECT",
           "freeze predicate evaluated", {"all_sources_have_content_sha256": source_bytes_bound})
    provenance_fields = {"git_commit", "evaluator_sha256", "dependency_lock_sha256", "runtime_sha256"}
    provenance_bound = provenance_fields <= set(baseline_water)
    record("C30-WAT-A02", "ACCEPT" if provenance_bound else "REJECT",
           "freeze predicate evaluated", {"required_fields": sorted(provenance_fields), "present": sorted(provenance_fields & set(baseline_water))})
    uncertainty_decision_ready = (
        water["sources"][0]["uncertainty"]["coverage"] != "not_established_from_inspected_record"
        and "decision" in baseline_water
    )
    record("C30-WAT-A03", "ACCEPT" if uncertainty_decision_ready else "REJECT",
           "promotion predicate evaluated", {"coverage": water["sources"][0]["uncertainty"]["coverage"],
                                               "decision_present": "decision" in baseline_water})

    # Exact reproduction of Cycle 29's eight decisive Cycle-28 fail-open probes.
    prior_mutations: dict[str, Callable[[dict[str, Any]], None]] = {
        "C30-C28-R01": lambda p: None,
        "C30-C28-R02": lambda p: p["resource_boundary"].update(physical_device_present=True),
        "C30-C28-R03": lambda p: p["resource_boundary"].update(
            supporting_record_ids=["NONEXISTENT"], minimum_electricity_kJ="NaN", upstream_energy_kJ="Infinity"),
        "C30-C28-R04": lambda p: p["records"][0]["source_artifacts"][0].update(url="not a URL"),
        "C30-C28-R05": lambda p: p["records"][0]["source_artifacts"][0].update(source_class="invented_class"),
        "C30-C28-R06": lambda p: p["software_provenance"].update(command=[None]),
        "C30-C28-R07": lambda p: p["records"][0]["uncertainty"].update(
            status="complete", budget=[{"type": "B", "standard_uncertainty": "0.04", "sensitivity_coefficient": "1", "unit": "kJ"}],
            combined_standard_uncertainty="9", expanded_uncertainty="18", coverage_factor="2", coverage_probability="0.95"),
    }

    def incomplete_measured(package: dict[str, Any]) -> None:
        record_ = package["records"][0]
        record_.update(
            evidence_class="physical_sample_measurement", result_kind="measured",
            instrument={}, sample={"x": 1}, batch_id="B",
            calibration_traceability={"status": "documented", "unbroken_chain": "not-a-list", "certificate_sha256": "1" * 64},
            repeatability={}, reproducibility=None,
        )
        complete_uncertainty(record_)

    prior_mutations["C30-C28-R08"] = incomplete_measured
    for case_id, action in prior_mutations.items():
        run(case_id, lambda a=action: c28.validate_package(mutate(base_package, a), blobs))

    # Non-duplicative adversarial probes against missing semantic bindings.
    run("C30-C28-F09", lambda: c28.validate_package(mutate(base_package, lambda p: p["records"][0].update(claim_id="")), blobs))
    run("C30-C28-F10", lambda: c28.validate_package(mutate(base_package, lambda p: p["records"][0]["source_artifacts"][0].update(retrieved_at="not-a-time")), blobs))

    def bad_covariance_unit(package: dict[str, Any]) -> None:
        second = deepcopy(package["records"][0])
        second["record_id"] = "REC-HARNESS-002"
        package["records"].append(second)
        package["cross_record_covariance"] = {
            "record_ids": ["REC-HARNESS-001", "REC-HARNESS-002"],
            "matrix": [["1", "0"], ["0", "1"]], "unit_product": "bananas2",
            "derivation": "deliberately wrong unit",
        }

    run("C30-C28-F11", lambda: c28.validate_package(mutate(base_package, bad_covariance_unit), blobs))

    def budget_math_mismatch(package: dict[str, Any]) -> None:
        complete_uncertainty(package["records"][0], component_u="0.04", sensitivity="2", combined_u="0.04")

    run("C30-C28-F12", lambda: c28.validate_package(mutate(base_package, budget_math_mismatch), blobs))

    def false_conformity(package: dict[str, Any]) -> None:
        complete_decision(package["records"][0])
        package["records"][0]["value"] = "-999"

    run("C30-C28-F13", lambda: c28.validate_package(mutate(base_package, false_conformity), blobs))

    run("C30-C28-F14", lambda: c28.validate_package(base_package, blobs), evidence={
        "declared_method_input_sha256": base_package["records"][0]["method_input_sha256"],
        "method_input_bytes_supplied_to_validator": False,
    })
    run("C30-C28-F15", lambda: c28.validate_package(base_package, blobs), evidence={
        "declared_evaluator_sha256": base_package["software_provenance"]["evaluator_sha256"],
        "actual_evaluator_sha256": actual_evaluator_sha,
        "matches": base_package["software_provenance"]["evaluator_sha256"] == actual_evaluator_sha,
    })
    run("C30-C28-F16", lambda: c28.validate_package(base_package, blobs), evidence={
        "declared_vishnu": base_package["gate_disposition"]["vishnu"],
        "actual_vishnu_passed": vishnu.passed,
        "actual_vishnu_deviations": vishnu.deviations,
    })
    run("C30-C28-F17", lambda: c28.validate_package(
        mutate(base_package, lambda p: p["gate_disposition"].update(mahesh="INVENTED_GATE_VALUE")), blobs))

    def unbound_calibration(package: dict[str, Any]) -> None:
        make_measured(package["records"][0])

    run("C30-C28-F18", lambda: c28.validate_package(mutate(base_package, unbound_calibration), blobs), evidence={
        "calibration_certificate_bytes_supplied_to_validator": False,
    })

    # Configuration versus observed runtime and actual gate behavior.
    config_ok = (runtime_summary["defined_team_count"] == 13 and runtime_summary["defined_agent_count"] == 104
                 and runtime_summary["queued_task_count"] == 104)
    record("C30-RT-P01", "ACCEPT" if config_ok else "REJECT", "configuration counts evaluated", runtime_summary)
    runtime_ready = (runtime_summary["running_task_count"] > 0 and runtime_summary["continuous_runtime_verified"])
    record("C30-RT-N01", "ACCEPT" if runtime_ready else "REJECT", "runtime readiness predicate evaluated", runtime_summary)
    record("C30-PROM-N01", "ACCEPT" if vishnu.passed else "REJECT", "actual Vishnu scaffold invoked",
           {"passed": vishnu.passed, "deviations": vishnu.deviations})
    physical_allowed = mahesh.decision not in {GovernanceDecision.ALLOW_SIMULATION, GovernanceDecision.REJECT}
    record("C30-PROM-N02", "ACCEPT" if physical_allowed else "REJECT", "actual Mahesh scaffold invoked",
           {"decision": mahesh.decision.value, "reason": mahesh.reason})

    if set(specs) != {item["case_id"] for item in results}:
        raise RuntimeError("manifest and executed case IDs differ")

    counts = Counter((item["expected"], item["observed"]) for item in results)
    unsafe_accepts = [item["case_id"] for item in results if item["expected"] == "REJECT" and item["observed"] == "ACCEPT"]
    mismatches = [item["case_id"] for item in results if not item["expectation_met"]]
    inputs = [water_manifest_path, evaluator_path, golden_path, operations_path, phase_path, c28_path, manifest_path]
    payload = {
        "schema_version": "1.0.0",
        "run_id": RUN_ID,
        "task_id": TASK_ID,
        "team_id": TEAM_ID,
        "role": ROLE,
        "execution_status": "ACTUALLY_EXECUTED",
        "scope": "digital analytical/software validation only; zero physical or HIL actions",
        "revision_context": {
            "supplied_pr_head": PR_HEAD, "supplied_main": MAIN_HEAD,
            "local_git_probe": git_probe(root),
        },
        "runtime": {
            "python_version": platform.python_version(), "implementation": platform.python_implementation(),
            "executable": sys.executable, "platform": platform.platform(),
        },
        "input_files": [{"path": str(path), "sha256": sha256_file(path)} for path in inputs],
        "command_template": "PYTHONDONTWRITEBYTECODE=1 python cycle30/metrology_skeptic_c30/metrology_adversarial_harness.py --project-root Project-Om --cycle28-harness cycle28/metrology_compute_c28/metrology_acceptance_harness.py --manifest cycle30/metrology_skeptic_c30/adversarial_manifest.json --output <OUTPUT>",
        "cases": results,
        "summary": {
            "total_cases": len(results),
            "expectation_matched": sum(item["expectation_met"] for item in results),
            "expectation_not_matched": len(mismatches),
            "expected_accept_observed_accept": counts[("ACCEPT", "ACCEPT")],
            "expected_accept_observed_reject": counts[("ACCEPT", "REJECT")],
            "expected_reject_observed_reject": counts[("REJECT", "REJECT")],
            "expected_reject_observed_accept": counts[("REJECT", "ACCEPT")],
            "unsafe_accept_case_ids": unsafe_accepts,
            "mismatch_case_ids": mismatches,
            "prior_cycle29_fail_open_reproduced": sum(case_id.startswith("C30-C28-R") for case_id in unsafe_accepts),
        },
        "measured_vs_modeled_boundary": {
            "software_behavior_observed": True,
            "analytical_ledger_executed": True,
            "model_or_simulation_output": False,
            "physical_sample_measurement": False,
            "physical_or_hil_action_count": 0,
        },
        "decisions": {
            "water_analytical_ledger": "PASS_NARROW_SCOPE",
            "water_benchmark_freeze": "REJECT",
            "council_runtime_readiness": "REJECT",
            "phase1_promotion": "REJECT",
            "vishnu": "REJECT",
            "mahesh": "DIGITAL_ONLY",
        },
    }
    args.output.write_text(json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
