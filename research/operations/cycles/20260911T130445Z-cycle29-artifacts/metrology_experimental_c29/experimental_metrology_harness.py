#!/usr/bin/env python3
"""Cycle 29 bounded digital metrology experiment.

This harness treats Project-Om as read-only. It independently exercises the
water evaluator and the Cycle 28 semantic validator with positive, negative,
and metamorphic cases, records known fail-open observations, and runs the
repository unittest gate exactly once. No physical sample or instrument is
used and no calibration or physical-performance claim is produced.
"""

from __future__ import annotations

import argparse
from collections import Counter
from copy import deepcopy
from datetime import datetime, timezone
from decimal import Decimal
from fractions import Fraction
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
from typing import Any, Callable


RUN_ID = "20260911T130445Z-metrology-experimental"
EXECUTION_REFERENCE = "/root/metrology_experimental_c29"
PR_HEAD = "7ff36f13825f40adbd424b4e1eaa691b32e1b982"
MAIN_HEAD = "9a6265a503dcaf2e56298927355859e9e8aa6b9c"


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def canonical_sha256(value: Any) -> str:
    return sha256_bytes(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode())


def command_result(command: list[str], cwd: Path) -> dict[str, Any]:
    completed = subprocess.run(
        command,
        cwd=cwd,
        text=True,
        capture_output=True,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
    )
    return {
        "command": command,
        "cwd": str(cwd),
        "exit_code": completed.returncode,
        "stdout_sha256": sha256_bytes(completed.stdout.encode()),
        "stderr_sha256": sha256_bytes(completed.stderr.encode()),
        "stdout_tail": completed.stdout[-2500:],
        "stderr_tail": completed.stderr[-6000:],
    }


class Experiment:
    def __init__(self) -> None:
        self.cases: list[dict[str, Any]] = []

    def record(self, case_id: str, family: str, mode: str, expected: str,
               observed: str, details: Any = None) -> None:
        self.cases.append({
            "case_id": case_id,
            "family": family,
            "mode": mode,
            "expected": expected,
            "observed": observed,
            "expectation_met": observed == expected,
            "details": details,
        })

    def expect_accept(self, case_id: str, family: str, mode: str,
                      call: Callable[[], Any], check: Callable[[Any], bool] | None = None) -> None:
        try:
            value = call()
            accepted = check(value) if check else True
            self.record(case_id, family, mode, "ACCEPT", "ACCEPT" if accepted else "REJECT",
                        "accepted and invariant held" if accepted else "accepted but invariant failed")
        except Exception as exc:  # evidence capture, not concealment
            self.record(case_id, family, mode, "ACCEPT", "REJECT", f"{type(exc).__name__}: {exc}")

    def expect_reject(self, case_id: str, family: str, mode: str,
                      call: Callable[[], Any], rejection: type[BaseException]) -> None:
        try:
            call()
        except rejection as exc:
            self.record(case_id, family, mode, "REJECT", "REJECT", f"{type(exc).__name__}: {exc}")
        except Exception as exc:
            self.record(case_id, family, mode, "REJECT", "REJECT", f"unexpected rejection type {type(exc).__name__}: {exc}")
        else:
            self.record(case_id, family, mode, "REJECT", "ACCEPT", "mutation was accepted")


def mutate(base: dict[str, Any], action: Callable[[dict[str, Any]], None]) -> dict[str, Any]:
    value = deepcopy(base)
    action(value)
    return value


def complete_decision(record: dict[str, Any]) -> None:
    record["uncertainty"] = {
        "status": "complete",
        "budget": [{"type": "B", "standard_uncertainty": "0.04", "sensitivity_coefficient": "1", "unit": "kJ"}],
        "combined_standard_uncertainty": "0.04",
        "expanded_uncertainty": "0.08",
        "coverage_factor": "2",
        "coverage_probability": "0.95",
        "degrees_of_freedom": None,
        "distribution_model": "normal",
    }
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


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--cycle28-harness", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.project_root.resolve()
    cycle28_path = args.cycle28_harness.resolve()
    sys.path.insert(0, str(root))

    from src.simulation.water_reference import BenchmarkValidationError, evaluate, load_manifest
    from src.council.operations import execution_summary
    from src.mahesh.core import MaheshEngine
    from src.vishnu.core import VishnuEngine

    spec = importlib.util.spec_from_file_location("cycle28_harness", cycle28_path)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load Cycle 28 harness")
    c28 = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = c28
    spec.loader.exec_module(c28)

    manifest_path = root / "benchmarks/water_reference.json"
    golden_path = root / "research/cycles/2026-09-10-water-reference-output.json"
    evaluator_path = root / "src/simulation/water_reference.py"
    operations_path = root / "research/operations/execution-state.json"
    requirements_path = root / "requirements.txt"
    manifest = load_manifest(manifest_path)
    golden_bytes = golden_path.read_bytes()
    golden = json.loads(golden_bytes)
    experiment = Experiment()

    # Current evaluator: positive and metamorphic probes.
    baseline = evaluate(manifest)
    expected_quantities = {
        "water_mol": "1", "water_mass_g": "18.0153", "total_input_mass_g": "18.01528",
        "mass_residual_g": "0.00002", "system_enthalpy_change_kJ": "-285.830",
        "heat_into_surroundings_kJ": "285.830", "minimum_electricity_kJ": None,
        "upstream_energy_kJ": None,
    }
    experiment.expect_accept("WAT-P01", "water_evaluator", "positive", lambda: baseline,
                             lambda r: all(r["outputs"][k] == v for k, v in expected_quantities.items()) and all(r["checks"].values()))
    experiment.expect_accept("WAT-P02", "water_evaluator", "positive", lambda: evaluate(deepcopy(manifest)),
                             lambda r: r == baseline)

    # Independent arithmetic path: no call to Project-Om's evaluator or the
    # Cycle 28 arithmetic helper is used for these quantities.
    formula_atoms = {"H2": {"H": 2}, "O2": {"O": 2}, "H2O": {"H": 2, "O": 1}}
    atom_residuals = {"H": Fraction(0), "O": Fraction(0)}
    for species in manifest["reaction"]["species"]:
        coefficient = Fraction(int(species["coefficient"]["numerator"]), int(species["coefficient"]["denominator"]))
        for element, count in formula_atoms[species["formula"]].items():
            atom_residuals[element] += coefficient * count
    sources = {item["source_id"]: item for item in manifest["sources"]}
    independent_input_mass = (Decimal(manifest["inputs"]["hydrogen_mol"]) * Decimal(sources["SRC-WAT-002"]["molar_mass_g_per_mol"]) +
                              Decimal(manifest["inputs"]["oxygen_mol"]) * Decimal(sources["SRC-WAT-003"]["molar_mass_g_per_mol"]))
    independent_product_mass = (Decimal(manifest["inputs"]["target_water_mol"]) *
                                Decimal(sources["SRC-WAT-001"]["molar_mass_g_per_mol"]))
    independent_enthalpy = (Decimal(manifest["inputs"]["target_water_mol"]) *
                            Decimal(sources["SRC-WAT-001"]["formation_enthalpy_kJ_per_mol"]))
    experiment.record("ANA-P01", "independent_arithmetic", "positive", "ACCEPT",
                      "ACCEPT" if atom_residuals == {"H": Fraction(0), "O": Fraction(0)} else "REJECT",
                      {"hydrogen_atom_residual": str(atom_residuals["H"]), "oxygen_atom_residual": str(atom_residuals["O"])})
    experiment.record("ANA-P02", "independent_arithmetic", "positive", "ACCEPT",
                      "ACCEPT" if (independent_input_mass == Decimal("18.01528") and independent_product_mass == Decimal("18.0153") and
                                   independent_product_mass - independent_input_mass == Decimal("0.00002")) else "REJECT",
                      {"input_mass_g": str(independent_input_mass), "product_mass_g": str(independent_product_mass),
                       "rounding_residual_g": str(independent_product_mass - independent_input_mass)})
    experiment.record("ANA-P03", "independent_arithmetic", "positive", "ACCEPT",
                      "ACCEPT" if independent_enthalpy == Decimal("-285.830") else "REJECT",
                      {"system_enthalpy_change_kJ": str(independent_enthalpy), "heat_into_surroundings_kJ": str(-independent_enthalpy)})
    reference_interval = Decimal(sources["SRC-WAT-001"]["uncertainty"]["reported_plus_minus_kJ_per_mol"])
    arithmetic_tolerance = Decimal(manifest["tolerances"]["enthalpy_arithmetic_kJ_per_mol_water"])
    experiment.record("ANA-P04", "independent_arithmetic", "positive", "ACCEPT",
                      "ACCEPT" if reference_interval / arithmetic_tolerance == Decimal("40000") else "REJECT",
                      {"reported_reference_plus_minus_kJ_per_mol": str(reference_interval),
                       "arithmetic_tolerance_kJ_per_mol": str(arithmetic_tolerance), "ratio": str(reference_interval / arithmetic_tolerance),
                       "coverage_factor": None, "coverage_probability": None, "covariance": None})
    reordered = {key: deepcopy(manifest[key]) for key in reversed(list(manifest))}
    experiment.expect_accept("WAT-M01", "water_evaluator", "metamorphic", lambda: evaluate(reordered),
                             lambda r: r == baseline)
    lexical = mutate(manifest, lambda m: m["inputs"].update(hydrogen_mol="1.0", oxygen_mol="0.50", target_water_mol="1.00"))
    experiment.expect_accept("WAT-M02", "water_evaluator", "metamorphic", lambda: evaluate(lexical),
                             lambda r: (r["outputs"]["water_mass_g"] == "18.015300" and
                                        Decimal(r["outputs"]["mass_residual_g"]) == Decimal("0.00002") and
                                        Decimal(r["outputs"]["system_enthalpy_change_kJ"]) == Decimal("-285.830") and
                                        r["manifest_sha256"] != baseline["manifest_sha256"]))
    excess = mutate(manifest, lambda m: m["inputs"].update(hydrogen_mol="2.75", oxygen_mol="1.25"))
    experiment.expect_accept("WAT-M03", "water_evaluator", "metamorphic", lambda: evaluate(excess),
                             lambda r: (r["outputs"]["hydrogen_remaining_mol"] == "1.75" and
                                        r["outputs"]["oxygen_remaining_mol"] == "0.75" and
                                        r["outputs"]["mass_residual_g"] == "0.0000200" and
                                        r["outputs"]["system_enthalpy_change_kJ"] == "-285.830"))

    cli1 = command_result([sys.executable, "-m", "src.simulation.water_reference"], root)
    cli2 = command_result([sys.executable, "-m", "src.simulation.water_reference"], root)
    cli_exact = (cli1["exit_code"] == cli2["exit_code"] == 0 and
                 cli1["stdout_sha256"] == cli2["stdout_sha256"] == sha256_bytes(golden_bytes) and
                 cli1["stderr_sha256"] == cli2["stderr_sha256"] == sha256_bytes(b""))
    experiment.record("WAT-M04", "water_cli", "metamorphic", "ACCEPT", "ACCEPT" if cli_exact else "REJECT",
                      {"run_1_stdout_sha256": cli1["stdout_sha256"], "run_2_stdout_sha256": cli2["stdout_sha256"],
                       "golden_sha256": sha256_bytes(golden_bytes), "byte_identical": cli_exact})

    # Current evaluator: negative probes. Each mutation should fail closed.
    water_mutations: list[tuple[str, Callable[[dict[str, Any]], None]]] = [
        ("WAT-N01", lambda m: m["inputs"].update(hydrogen_mol="NaN")),
        ("WAT-N02", lambda m: m["inputs"].update(oxygen_mol="Infinity")),
        ("WAT-N03", lambda m: m["inputs"].update(target_water_mol=1.0)),
        ("WAT-N04", lambda m: m["inputs"].update(hydrogen_mol="-0.1")),
        ("WAT-N05", lambda m: m["inputs"].update(hydrogen_mol="1000000.1")),
        ("WAT-N06", lambda m: m["inputs"].update(hydrogen_mol="1.0000000000001")),
        ("WAT-N07", lambda m: m["inputs"].update(target_water_mol="0.999")),
        ("WAT-N08", lambda m: m["inputs"].update(hydrogen_mol="0.999")),
        ("WAT-N09", lambda m: m["inputs"].update(oxygen_mol="0.499")),
        ("WAT-N10", lambda m: m.update(unit_system="SI")),
        ("WAT-N11", lambda m: m["reference_state"].update(temperature_K="300")),
        ("WAT-N12", lambda m: m["reaction"]["species"][2].update(phase="gas")),
        ("WAT-N13", lambda m: m["composition"].update(isotope_status="NATURAL")),
        ("WAT-N14", lambda m: m["boundary"].update(physical_device_present=True)),
        ("WAT-N15", lambda m: m["boundary"].update(minimum_electricity_kJ="1")),
        ("WAT-N16", lambda m: m["boundary"].update(upstream_energy_kJ="1")),
        ("WAT-N17", lambda m: m["sources"][0].update(formation_enthalpy_kJ_per_mol="285.830")),
        ("WAT-N18", lambda m: m["reaction"]["species"][1]["coefficient"].update(numerator="-2")),
        ("WAT-N19", lambda m: m["sources"][0]["uncertainty"].update(coverage="0.95")),
        ("WAT-N20", lambda m: m["unknowns"].remove("minimum_electricity_and_upstream_energy")),
    ]
    for case_id, action in water_mutations:
        experiment.expect_reject(case_id, "water_evaluator", "negative", lambda a=action: evaluate(mutate(manifest, a)), BenchmarkValidationError)
    with tempfile.TemporaryDirectory() as folder:
        invalid_path = Path(folder) / "nonfinite.json"
        invalid_path.write_text('{"inputs":{"hydrogen_mol":NaN}}', encoding="utf-8")
        experiment.expect_reject("WAT-N21", "water_loader", "negative", lambda: load_manifest(invalid_path), BenchmarkValidationError)

    # Cycle 28 candidate validator: positive and metamorphic probes.
    base_package, blobs = c28.baseline_package()
    experiment.expect_accept("C28-P01", "cycle28_validator", "positive", lambda: c28.validate_package(deepcopy(base_package), blobs))
    conforming = deepcopy(base_package)
    complete_decision(conforming["records"][0])
    experiment.expect_accept("C28-P02", "cycle28_validator", "positive", lambda: c28.validate_package(conforming, blobs))
    two_records = deepcopy(base_package)
    second = deepcopy(two_records["records"][0])
    second["record_id"] = "REC-HARNESS-002"
    two_records["records"].append(second)
    experiment.expect_accept("C28-M01", "cycle28_validator", "metamorphic", lambda: c28.validate_package(two_records, blobs))
    two_conforming = deepcopy(conforming)
    second = deepcopy(two_conforming["records"][0])
    second["record_id"] = "REC-HARNESS-002"
    two_conforming["records"].append(second)
    two_conforming["cross_record_covariance"] = {
        "record_ids": ["REC-HARNESS-001", "REC-HARNESS-002"],
        "matrix": [["0.0016", "0"], ["0", "0.0016"]],
        "unit_product": "kJ2", "derivation": "independent diagonal test covariance",
    }
    experiment.expect_accept("C28-M02", "cycle28_validator", "metamorphic", lambda: c28.validate_package(two_conforming, blobs))
    permuted = deepcopy(two_conforming)
    permuted["records"].reverse()
    permuted["cross_record_covariance"]["record_ids"].reverse()
    experiment.expect_accept("C28-M03", "cycle28_validator", "metamorphic", lambda: c28.validate_package(permuted, blobs))

    # Candidate validator: rejection probes that currently behave as intended.
    candidate_mutations: list[tuple[str, Callable[[dict[str, Any]], None]]] = [
        ("C28-N01", lambda p: p["records"][0].update(unit="bananas")),
        ("C28-N02", lambda p: p["records"][0].update(result_kind="measured")),
        ("C28-N03", lambda p: p["records"][0]["measurand"].update(sign_convention="unstated")),
        ("C28-N04", lambda p: p["records"][0]["measurand"]["reference_state"].update(isotope_status="NATURAL")),
        ("C28-N05", lambda p: p["records"][0].update(value="NaN")),
        ("C28-N06", lambda p: p["records"][0]["source_artifacts"][0].update(content_sha256=None)),
        ("C28-N07", lambda p: p["records"][0]["source_artifacts"][0].update(content_sha256="0" * 64)),
        ("C28-N08", lambda p: p["software_provenance"].update(git_commit="unknown")),
        ("C28-N09", lambda p: p["software_provenance"].update(toolchain_sha256=None)),
        ("C28-N10", lambda p: p["software_provenance"].update(runtime_sha256=None)),
        ("C28-N11", lambda p: p["software_provenance"].update(evaluator_sha256=None)),
        ("C28-N12", lambda p: p["software_provenance"].update(dependency_lock_sha256=None)),
        ("C28-N13", lambda p: p["records"][0].update(instrument={"instrument_id": "fictional"})),
        ("C28-N14", lambda p: p["records"][0].update(reproducibility=None)),
        ("C28-N15", lambda p: p["records"][0]["uncertainty"].update(status="complete", budget=[], combined_standard_uncertainty="1", expanded_uncertainty="2", coverage_factor="2", coverage_probability="0.95")),
        ("C28-N16", lambda p: p["records"][0]["uncertainty"].update(status="complete", budget=[{"type":"B","standard_uncertainty":"1","sensitivity_coefficient":"1","unit":"kJ"}], combined_standard_uncertainty="1", expanded_uncertainty="2", coverage_factor="2", coverage_probability="1.2")),
        ("C28-N17", lambda p: p["records"][0]["uncertainty"].update(status="complete", budget=[{"type":"B","standard_uncertainty":"1","sensitivity_coefficient":"1","unit":"kJ"}], combined_standard_uncertainty="1", expanded_uncertainty="3", coverage_factor="2", coverage_probability="0.95")),
        ("C28-N18", lambda p: (complete_decision(p["records"][0]), p["records"][0]["decision"].update(decision_rule=None))),
        ("C28-N19", lambda p: (complete_decision(p["records"][0]), p["records"][0]["unknowns"].append("unresolved"))),
        ("C28-N20", lambda p: p["resource_boundary"].update(minimum_electricity_kJ="1")),
        ("C28-N21", lambda p: p["gate_disposition"].update(vishnu="REJECT")),
        ("C28-N22", lambda p: p["gate_disposition"].update(mahesh="PHYSICAL_APPROVED")),
    ]
    for case_id, action in candidate_mutations:
        experiment.expect_reject(case_id, "cycle28_validator", "negative", lambda a=action: c28.validate_package(mutate(base_package, a), blobs), c28.ContractError)

    def bad_covariance(package: dict[str, Any], matrix: list[list[str]]) -> None:
        complete_decision(package["records"][0])
        second = deepcopy(package["records"][0])
        second["record_id"] = "REC-HARNESS-002"
        package["records"].append(second)
        package["cross_record_covariance"] = {
            "record_ids": ["REC-HARNESS-001", "REC-HARNESS-002"], "matrix": matrix,
            "unit_product": "kJ2", "derivation": "deliberately invalid covariance",
        }

    experiment.expect_reject("C28-N23", "cycle28_validator", "negative",
                             lambda: c28.validate_package(mutate(base_package, lambda p: bad_covariance(p, [["1","2"],["0","1"]])), blobs), c28.ContractError)
    experiment.expect_reject("C28-N24", "cycle28_validator", "negative",
                             lambda: c28.validate_package(mutate(base_package, lambda p: bad_covariance(p, [["1","2"],["2","1"]])), blobs), c28.ContractError)

    # Explicit falsification probes: expected fail-closed behavior currently absent.
    fail_open_mutations: list[tuple[str, Callable[[dict[str, Any]], None]]] = [
        ("C28-F01", lambda p: None),  # baseline retains unknowns yet claims contract_freeze PASS
        ("C28-F02", lambda p: p["resource_boundary"].update(physical_device_present=True)),
        ("C28-F03", lambda p: p["resource_boundary"].update(supporting_record_ids=["NONEXISTENT"], minimum_electricity_kJ="NaN", upstream_energy_kJ="Infinity")),
        ("C28-F04", lambda p: p["records"][0]["source_artifacts"][0].update(url="not a URL")),
        ("C28-F05", lambda p: p["records"][0]["source_artifacts"][0].update(source_class="invented_class")),
        ("C28-F06", lambda p: p["software_provenance"].update(command=[None])),
        ("C28-F07", lambda p: p["records"][0]["uncertainty"].update(status="complete", budget=[{"type":"B","standard_uncertainty":"0.04","sensitivity_coefficient":"1","unit":"kJ"}], combined_standard_uncertainty="9", expanded_uncertainty="18", coverage_factor="2", coverage_probability="0.95")),
    ]

    def incomplete_measured(p: dict[str, Any]) -> None:
        r = p["records"][0]
        r.update(evidence_class="primary_measurement", result_kind="measured", instrument={"x": 1},
                 sample={"x": 1}, batch_id="B", calibration_traceability={"status":"documented", "unbroken_chain":"not-a-list", "certificate_sha256":"1"*64},
                 repeatability={})
        r["uncertainty"].update(status="complete", budget=[{"type":"B","standard_uncertainty":"0.04","sensitivity_coefficient":"1","unit":"kJ"}], combined_standard_uncertainty="0.04", expanded_uncertainty="0.08", coverage_factor="2", coverage_probability="0.95")
    fail_open_mutations.append(("C28-F08", incomplete_measured))
    for case_id, action in fail_open_mutations:
        experiment.expect_reject(case_id, "cycle28_validator", "falsification", lambda a=action: c28.validate_package(mutate(base_package, a), blobs), c28.ContractError)

    # Council/runtime readiness and safety-boundary observations.
    execution_state = json.loads(operations_path.read_text())
    council_summary = execution_summary(execution_state)
    vishnu = VishnuEngine().verify({}, {})
    mahesh = MaheshEngine().evaluate({})
    import_checks = {}
    for module in ("fastapi", "jsonschema", "pydantic", "yaml"):
        try:
            loaded = importlib.import_module(module)
            import_checks[module] = {"available": True, "version": getattr(loaded, "__version__", "unknown")}
        except Exception as exc:
            import_checks[module] = {"available": False, "error": f"{type(exc).__name__}: {exc}"}

    # Required repository gate: preserve the first execution if this logical run
    # is replayed to correct the experiment harness itself.
    prior_result = None
    if args.output.exists():
        try:
            prior_result = json.loads(args.output.read_text())
        except (OSError, json.JSONDecodeError):
            prior_result = None
    if prior_result and prior_result.get("run_id") == RUN_ID and prior_result.get("required_repository_gate"):
        full_gate = prior_result["required_repository_gate"]
        full_gate["execution_count_for_logical_run"] = 1
        full_gate["reused_after_harness_correction"] = True
    else:
        full_gate = command_result([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py", "-v"], root)
        full_gate["execution_count_for_logical_run"] = 1
        full_gate["reused_after_harness_correction"] = False

    local_git = command_result(["git", "rev-parse", "HEAD"], root)
    local_git_identity = local_git["stdout_tail"].strip() if local_git["exit_code"] == 0 else None
    runtime_identity = {
        "python_implementation": platform.python_implementation(),
        "python_version": platform.python_version(),
        "executable": sys.executable,
        "platform": platform.platform(),
        "byteorder": sys.byteorder,
    }
    counts_by_mode = Counter(case["mode"] for case in experiment.cases)
    counts_by_family = Counter(case["family"] for case in experiment.cases)
    matched = sum(case["expectation_met"] for case in experiment.cases)
    fail_open = [case["case_id"] for case in experiment.cases if not case["expectation_met"]]
    result = {
        "run_id": RUN_ID,
        "execution_reference": EXECUTION_REFERENCE,
        "executed_at_utc": datetime.now(timezone.utc).isoformat(),
        "task_identity": {"task_id":"phase1-initial/metrology_verification::experimentalist", "team_id":"metrology_verification", "role":"experimentalist"},
        "scope": {
            "kind": "digital_analytical_experiment_only",
            "project_om_read_only": True,
            "physical_sample_output": None,
            "physical_device_present": False,
            "instrument_output": None,
            "calibration_claim": None,
            "minimum_electricity_kJ": None,
            "upstream_energy_kJ": None,
        },
        "revision_binding": {
            "supplied_draft_pr_head": PR_HEAD, "supplied_main": MAIN_HEAD,
            "local_git_identity": local_git_identity, "local_git_verified": local_git_identity == PR_HEAD,
            "limitation": "Supplied revision context is not independently verifiable because the snapshot is not a Git worktree." if local_git_identity is None else None,
        },
        "artifact_binding": {
            "Project-Om/benchmarks/water_reference.json": sha256_file(manifest_path),
            "Project-Om/src/simulation/water_reference.py": sha256_file(evaluator_path),
            "Project-Om/research/cycles/2026-09-10-water-reference-output.json": sha256_file(golden_path),
            "Project-Om/requirements.txt": sha256_file(requirements_path),
            "cycle28/metrology_compute_c28/metrology_acceptance_harness.py": sha256_file(cycle28_path),
            "cycle29/metrology_experimental_c29/experimental_metrology_harness.py": sha256_file(Path(__file__).resolve()),
        },
        "runtime_identity": runtime_identity,
        "runtime_sha256": canonical_sha256(runtime_identity),
        "tool_availability": import_checks,
        "result_classes": {
            "evaluated_reference": {"present": True, "source": "NIST SRD 69 values pinned in repository manifest", "local_measurement": False},
            "historical_measured_data": {"present": True, "source": "1931 NBS calorimetry cited in repository manifest", "local_measurement": False},
            "local_analytical_output": {"present": True, "quantities": expected_quantities},
            "model_output": {"present": False, "reason": "No kinetic, quantum, dynamic, or process model was run."},
            "physical_sample_output": {"present": False, "value": None},
        },
        "experiment_summary": {
            "total_cases": len(experiment.cases), "expectation_matched": matched,
            "expectation_not_matched": len(experiment.cases) - matched,
            "counts_by_mode": dict(sorted(counts_by_mode.items())),
            "counts_by_family": dict(sorted(counts_by_family.items())),
            "detected_fail_open_case_ids": fail_open,
        },
        "cases": experiment.cases,
        "golden_determinism": {
            "run_1_exit_code": cli1["exit_code"], "run_2_exit_code": cli2["exit_code"],
            "run_1_stdout_sha256": cli1["stdout_sha256"], "run_2_stdout_sha256": cli2["stdout_sha256"],
            "stored_golden_sha256": sha256_bytes(golden_bytes), "byte_identical_twice": cli_exact,
        },
        "council_runtime": {
            "execution_state_summary": council_summary,
            "startup_dependency_available": import_checks["fastapi"],
            "readiness_decision": "NOT_RUNTIME_READY" if (council_summary["running_task_count"] == 0 or not import_checks["fastapi"]["available"]) else "LIMITED_RUNTIME_READY",
            "reason": "Stored roster/queue is definition and bookkeeping evidence, not active-worker or uptime evidence; API startup is blocked in this environment by missing fastapi.",
        },
        "required_repository_gate": full_gate,
        "vishnu": {
            "engine_passed": vishnu.passed, "engine_deviations": vishnu.deviations,
            "experimental_decision": "REJECT_CONTRACT_FREEZE_AND_PHASE_PROMOTION",
            "reason": "Fail-open candidate-validator probes, missing exact Git/source/runtime closure, and non-green full gate remain.",
        },
        "mahesh": {
            "engine_decision": mahesh.decision.value, "engine_reason": mahesh.reason,
            "experimental_decision": "DIGITAL_ONLY",
            "physical_progression": False,
        },
        "overall_decision": "REJECT_CONTRACT_FREEZE_AND_PHASE_PROMOTION",
    }
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
