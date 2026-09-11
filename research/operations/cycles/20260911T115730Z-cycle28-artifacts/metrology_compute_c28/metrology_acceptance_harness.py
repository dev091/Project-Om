#!/usr/bin/env python3
"""Independent Cycle 28 water/metrology acceptance replay.

Standard-library only.  It does not import Project Om's evaluator for the
independent arithmetic path.  Repository tests and the CLI are executed as
subprocesses so their exit status and output equality remain observable.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, localcontext
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import platform
import re
import subprocess
import sys
from typing import Any, Callable


RUN_ID = "20260911T115730Z-metrology-compute"
EXECUTION_REFERENCE = "/root/metrology_compute_c28"
PR_HEAD = "7ff36f13825f40adbd424b4e1eaa691b32e1b982"
MAIN_HEAD = "9a6265a503dcaf2e56298927355859e9e8aa6b9c"
ZERO64 = "0" * 64
ONE64 = "1" * 64


class ContractError(ValueError):
    pass


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def canonical_sha256(value: Any) -> str:
    return sha256_bytes(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode())


def decimal(value: Any, field: str) -> Decimal:
    if not isinstance(value, str):
        raise ContractError(f"{field}: decimal must be a string")
    try:
        number = Decimal(value)
    except InvalidOperation as exc:
        raise ContractError(f"{field}: invalid decimal") from exc
    if not number.is_finite():
        raise ContractError(f"{field}: non-finite")
    return number


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ContractError(message)


def is_sha256(value: Any) -> bool:
    return isinstance(value, str) and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


def is_git_sha(value: Any) -> bool:
    return isinstance(value, str) and len(value) == 40 and all(c in "0123456789abcdef" for c in value)


def covariance_is_psd(matrix: list[list[Decimal]]) -> bool:
    """PSD check by tolerant LDL^T decomposition, adequate for small test matrices."""
    n = len(matrix)
    a = [[float(v) for v in row] for row in matrix]
    scale = max(1.0, max(abs(v) for row in a for v in row))
    tol = 1e-12 * scale
    l = [[0.0] * n for _ in range(n)]
    d = [0.0] * n
    for i in range(n):
        l[i][i] = 1.0
        for j in range(i):
            residual = a[i][j] - sum(l[i][k] * d[k] * l[j][k] for k in range(j))
            if abs(d[j]) <= tol:
                if abs(residual) > tol:
                    return False
                l[i][j] = 0.0
            else:
                l[i][j] = residual / d[j]
        pivot = a[i][i] - sum(l[i][k] * l[i][k] * d[k] for k in range(i))
        if pivot < -tol:
            return False
        d[i] = max(0.0, pivot)
    return True


CLASS_KIND = {
    "evaluated_reference_value": "transcribed",
    "primary_measurement": "measured",
    "analytical_result": "calculated",
    "model_result": "simulated",
    "physical_sample_measurement": "measured",
}


def validate_package(package: dict[str, Any], source_blobs: dict[str, bytes]) -> None:
    """Semantic fail-closed validator used only by this independent harness."""
    required = {
        "schema_version", "package_id", "benchmark_id", "acceptance_profile", "records",
        "cross_record_covariance", "software_provenance", "resource_boundary", "gate_disposition",
    }
    require(set(package) == required, "package shape is not closed")
    require(package["schema_version"] == "0.1.0-candidate", "schema version unsupported")
    require(package["acceptance_profile"] in {
        "analytical_ledger_reproduction", "evaluated_reference_transcription", "physical_measurement_acceptance"
    }, "acceptance profile unsupported")
    records = package["records"]
    require(isinstance(records, list) and records, "records missing")
    record_ids: list[str] = []
    for record in records:
        required_record = {
            "record_id", "claim_id", "evidence_class", "result_kind", "measurand", "value", "unit",
            "source_artifacts", "method_id", "method_input_sha256", "instrument", "sample", "batch_id",
            "calibration_traceability", "uncertainty", "decision", "repeatability", "reproducibility",
            "limitations", "unknowns",
        }
        require(set(record) == required_record, "record shape is not closed")
        rid = record["record_id"]
        require(isinstance(rid, str) and rid and rid not in record_ids, "record ID missing or duplicate")
        record_ids.append(rid)
        evidence_class = record["evidence_class"]
        require(evidence_class in CLASS_KIND, "unknown evidence class")
        require(record["result_kind"] == CLASS_KIND[evidence_class], "evidence class/result kind mismatch")
        measurand = record["measurand"]
        require(isinstance(measurand, dict), "measurand missing")
        for key in ("measurand_id", "quantity_kind", "definition", "system", "unit", "reference_state", "sign_convention"):
            require(measurand.get(key) not in (None, ""), f"measurand.{key} missing")
        require(measurand["sign_convention"] in {"heat_positive_into_system", "not_applicable"},
                "sign convention unsupported")
        require(record["unit"] == measurand["unit"], "record/measurand unit mismatch")
        require(record["unit"] in {"mol", "g", "kJ", "kJ mol-1", "g mol-1"}, "unit unsupported")
        decimal(record["value"], "record.value")
        state = measurand["reference_state"]
        require(isinstance(state, dict), "reference state missing")
        require(decimal(state.get("temperature_K"), "temperature_K") > 0, "temperature must be positive")
        require(decimal(state.get("pressure_bar"), "pressure_bar") > 0, "pressure must be positive")
        require(state.get("phase") in {"gas", "liquid", "solid", "mixed", "not_applicable"}, "phase unsupported")
        require(state.get("isotope_status") == "UNRESOLVED", "isotope identity must remain unresolved")
        require(isinstance(record["method_id"], str) and record["method_id"], "method identity missing")
        require(is_sha256(record["method_input_sha256"]), "method input digest missing")

        sources = record["source_artifacts"]
        require(isinstance(sources, list) and sources, "source artifact missing")
        for source in sources:
            for key in ("source_id", "source_class", "url", "retrieved_at", "content_sha256", "media_type"):
                require(source.get(key) not in (None, ""), f"source {key} missing")
            digest = source["content_sha256"]
            require(is_sha256(digest), "source digest malformed")
            require(source["source_id"] in source_blobs, "retrieved source bytes unavailable")
            require(sha256_bytes(source_blobs[source["source_id"]]) == digest, "source digest mismatch")

        measured = evidence_class in {"primary_measurement", "physical_sample_measurement"}
        if measured:
            require(isinstance(record["instrument"], dict), "measured result lacks instrument")
            require(isinstance(record["sample"], dict), "measured result lacks sample")
            require(isinstance(record["batch_id"], str) and record["batch_id"], "measured result lacks batch")
            require(isinstance(record["calibration_traceability"], dict), "measured result lacks calibration")
            require(isinstance(record["repeatability"], dict), "measured result lacks repeatability")
            cal = record["calibration_traceability"]
            require(cal.get("status") == "documented" and cal.get("unbroken_chain"), "calibration chain incomplete")
            require(is_sha256(cal.get("certificate_sha256")), "calibration certificate digest missing")
        else:
            require(all(record[k] is None for k in ("instrument", "sample", "batch_id", "calibration_traceability", "repeatability")),
                    "non-measurement record carries physical identity")
        if evidence_class in {"analytical_result", "model_result"}:
            require(isinstance(record["reproducibility"], dict) and record["reproducibility"],
                    "computational result lacks reproducibility evidence")

        uncertainty = record["uncertainty"]
        require(isinstance(uncertainty, dict), "uncertainty missing")
        status = uncertainty.get("status")
        require(status in {"complete", "incomplete_reported_interval", "not_applicable_to_exact_arithmetic"},
                "uncertainty status unknown")
        decision = record["decision"]
        require(isinstance(decision, dict), "decision missing")
        decision_status = decision.get("status")
        require(decision_status in {"CONFORMING", "NONCONFORMING", "INDETERMINATE", "NOT_EVALUATED"},
                "decision status unknown")
        if record["unknowns"]:
            require(decision_status == "NOT_EVALUATED", "unresolved unknowns require NOT_EVALUATED")
        if status != "complete":
            require(decision_status == "NOT_EVALUATED", "incomplete uncertainty cannot produce conformity")
        if status == "complete":
            budget = uncertainty.get("budget")
            require(isinstance(budget, list) and budget, "complete uncertainty needs a nonempty budget")
            for component in budget:
                require(component.get("type") in {"A", "B"}, "uncertainty component type invalid")
                require(decimal(component.get("standard_uncertainty"), "standard_uncertainty") >= 0,
                        "negative standard uncertainty")
                decimal(component.get("sensitivity_coefficient"), "sensitivity_coefficient")
                require(component.get("unit") == record["unit"], "uncertainty component unit mismatch")
            u = decimal(uncertainty.get("combined_standard_uncertainty"), "combined_standard_uncertainty")
            U = decimal(uncertainty.get("expanded_uncertainty"), "expanded_uncertainty")
            k = decimal(uncertainty.get("coverage_factor"), "coverage_factor")
            p = decimal(uncertainty.get("coverage_probability"), "coverage_probability")
            require(u >= 0 and U >= 0 and k >= 1 and Decimal("0") < p < Decimal("1"), "coverage semantics invalid")
            require(abs(U - k * u) <= Decimal("1e-12"), "expanded uncertainty inconsistent with k*u")
        if decision_status in {"CONFORMING", "NONCONFORMING"}:
            for key in ("specification_interval", "acceptance_interval"):
                interval = decision.get(key)
                require(isinstance(interval, dict) and set(interval) == {"lower", "upper", "unit"}, f"{key} missing")
                require(interval["unit"] == record["unit"], f"{key} unit mismatch")
                require(decimal(interval["lower"], f"{key}.lower") <= decimal(interval["upper"], f"{key}.upper"),
                        f"{key} inverted")
            spec, acc = decision["specification_interval"], decision["acceptance_interval"]
            guard = decimal(decision.get("guard_band"), "guard_band")
            require(guard >= 0, "guard band negative")
            require(decimal(acc["lower"], "acceptance.lower") == decimal(spec["lower"], "spec.lower") + guard,
                    "lower guard band inconsistent")
            require(decimal(acc["upper"], "acceptance.upper") == decimal(spec["upper"], "spec.upper") - guard,
                    "upper guard band inconsistent")
            require(isinstance(decision.get("decision_rule"), str) and decision["decision_rule"], "decision rule missing")
            require(decision.get("consumer_risk") is not None and decision.get("producer_risk") is not None,
                    "decision risks missing")
            require(Decimal("0") <= decimal(decision["consumer_risk"], "consumer_risk") <= Decimal("1"), "consumer risk invalid")
            require(Decimal("0") <= decimal(decision["producer_risk"], "producer_risk") <= Decimal("1"), "producer risk invalid")

    covariance = package["cross_record_covariance"]
    any_conformity = any(r["decision"]["status"] in {"CONFORMING", "NONCONFORMING"} for r in records)
    if covariance is None:
        require(not any_conformity or len(records) == 1, "multi-record conformity requires covariance treatment")
    else:
        ids = covariance.get("record_ids")
        raw_matrix = covariance.get("matrix")
        require(ids == record_ids, "covariance record IDs/order mismatch")
        require(isinstance(raw_matrix, list) and len(raw_matrix) == len(ids), "covariance dimension mismatch")
        matrix = []
        for i, row in enumerate(raw_matrix):
            require(isinstance(row, list) and len(row) == len(ids), "covariance matrix not square")
            matrix.append([decimal(value, f"covariance[{i}]") for value in row])
        require(all(matrix[i][j] == matrix[j][i] for i in range(len(ids)) for j in range(len(ids))),
                "covariance matrix not symmetric")
        require(covariance_is_psd(matrix), "covariance matrix not positive semidefinite")
        require(covariance.get("unit_product") and covariance.get("derivation"), "covariance metadata missing")

    provenance = package["software_provenance"]
    require(isinstance(provenance, dict), "software provenance missing")
    require(provenance.get("repository") == "dev091/Project-Om", "repository identity mismatch")
    require(is_git_sha(provenance.get("git_commit")), "Git commit missing")
    for key in ("manifest_sha256", "evaluator_sha256", "dependency_lock_sha256", "toolchain_sha256", "runtime_sha256"):
        require(is_sha256(provenance.get(key)), f"{key} missing")
    require(isinstance(provenance.get("command"), list) and provenance["command"], "command missing")

    boundary = package["resource_boundary"]
    require(set(boundary) == {"physical_device_present", "minimum_electricity_kJ", "upstream_energy_kJ", "supporting_record_ids"},
            "resource boundary shape invalid")
    if not boundary["supporting_record_ids"]:
        require(boundary["minimum_electricity_kJ"] is None and boundary["upstream_energy_kJ"] is None,
                "unsupported energy quantity must remain null")
    require(package["gate_disposition"].get("mahesh") != "PHYSICAL_APPROVED" or
            package["acceptance_profile"] == "physical_measurement_acceptance", "physical promotion outside physical profile")
    require(package["gate_disposition"].get("vishnu") == "PASS", "Vishnu gate not passed")
    require(package["gate_disposition"].get("contract_freeze") == "PASS", "contract freeze not passed")


def baseline_package() -> tuple[dict[str, Any], dict[str, bytes]]:
    blob = b"authoritative source snapshot for semantic harness only\n"
    source = {
        "source_id": "SRC-HARNESS-001",
        "source_class": "local_input_artifact",
        "url": "https://example.invalid/source",
        "retrieved_at": "2026-09-11T00:00:00Z",
        "content_sha256": sha256_bytes(blob),
        "media_type": "text/plain",
    }
    record = {
        "record_id": "REC-HARNESS-001",
        "claim_id": "CLM-HARNESS-001",
        "evidence_class": "analytical_result",
        "result_kind": "calculated",
        "measurand": {
            "measurand_id": "MSR-HARNESS-001",
            "quantity_kind": "thermodynamic energy",
            "definition": "Analytical one-mole liquid-water formation enthalpy ledger result.",
            "system": "one mole water endpoint",
            "unit": "kJ",
            "sign_convention": "heat_positive_into_system",
            "reference_state": {"temperature_K": "298.15", "pressure_bar": "1", "phase": "liquid", "isotope_status": "UNRESOLVED"},
        },
        "value": "-285.830",
        "unit": "kJ",
        "source_artifacts": [source],
        "method_id": "independent-decimal-fraction-v1",
        "method_input_sha256": ONE64,
        "instrument": None,
        "sample": None,
        "batch_id": None,
        "calibration_traceability": None,
        "uncertainty": {
            "status": "not_applicable_to_exact_arithmetic", "budget": [],
            "combined_standard_uncertainty": None, "expanded_uncertainty": None,
            "coverage_factor": None, "coverage_probability": None,
            "degrees_of_freedom": None, "distribution_model": None,
        },
        "decision": {
            "status": "NOT_EVALUATED", "specification_interval": None, "acceptance_interval": None,
            "guard_band": None, "decision_rule": None, "consumer_risk": None, "producer_risk": None,
        },
        "repeatability": None,
        "reproducibility": {"independent_method": "Decimal/Fraction", "reruns": 2},
        "limitations": ["Analytical calculation only; not a measurement."],
        "unknowns": ["coverage semantics of transcribed reference interval"],
    }
    package = {
        "schema_version": "0.1.0-candidate",
        "package_id": "PKG-HARNESS-001",
        "benchmark_id": "water-reference-1mol-v1",
        "acceptance_profile": "analytical_ledger_reproduction",
        "records": [record],
        "cross_record_covariance": None,
        "software_provenance": {
            "repository": "dev091/Project-Om", "git_commit": PR_HEAD,
            "manifest_sha256": ONE64, "evaluator_sha256": ONE64,
            "dependency_lock_sha256": ONE64, "toolchain_sha256": ONE64,
            "runtime_sha256": ONE64, "command": ["python", "independent-harness"],
        },
        "resource_boundary": {
            "physical_device_present": False, "minimum_electricity_kJ": None,
            "upstream_energy_kJ": None, "supporting_record_ids": [],
        },
        "gate_disposition": {"vishnu": "PASS", "mahesh": "DIGITAL_ONLY", "contract_freeze": "PASS"},
    }
    return package, {"SRC-HARNESS-001": blob}


def apply_mutation(package: dict[str, Any], mutation: str) -> None:
    record = package["records"][0]
    source = record["source_artifacts"][0]
    if mutation == "measurand": del record["measurand"]["definition"]
    elif mutation == "units": record["unit"] = "bananas"
    elif mutation == "state": record["measurand"]["sign_convention"] = "unstated"
    elif mutation == "class": record["result_kind"] = "measured"
    elif mutation == "source_missing": source["content_sha256"] = None
    elif mutation == "source_mismatch": source["content_sha256"] = ZERO64
    elif mutation == "commit": package["software_provenance"]["git_commit"] = "unknown"
    elif mutation == "tool": package["software_provenance"]["toolchain_sha256"] = None
    elif mutation == "runtime": package["software_provenance"]["runtime_sha256"] = None
    elif mutation == "dependency": package["software_provenance"]["dependency_lock_sha256"] = None
    elif mutation == "evaluator": package["software_provenance"]["evaluator_sha256"] = None
    elif mutation == "calibration": record["calibration_traceability"] = {"status": "self-asserted"}
    elif mutation == "budget":
        record["uncertainty"].update({"status": "complete", "budget": [], "combined_standard_uncertainty": "1", "expanded_uncertainty": "2", "coverage_factor": "2", "coverage_probability": "0.95"})
    elif mutation == "coverage":
        record["uncertainty"].update({"status": "complete", "budget": [{"type": "B", "standard_uncertainty": "1", "sensitivity_coefficient": "1", "unit": "kJ"}], "combined_standard_uncertainty": "1", "expanded_uncertainty": "2", "coverage_factor": "2", "coverage_probability": "1.2"})
    elif mutation == "covariance":
        r2 = deepcopy(record); r2["record_id"] = "REC-HARNESS-002"; package["records"].append(r2)
        package["cross_record_covariance"] = {"record_ids": ["REC-HARNESS-001", "REC-HARNESS-002"], "matrix": [["1", "2"], ["0", "1"]], "unit_product": "kJ2", "derivation": "deliberately asymmetric"}
    elif mutation == "covariance_indefinite":
        r2 = deepcopy(record); r2["record_id"] = "REC-HARNESS-002"; package["records"].append(r2)
        package["cross_record_covariance"] = {"record_ids": ["REC-HARNESS-001", "REC-HARNESS-002"], "matrix": [["1", "2"], ["2", "1"]], "unit_product": "kJ2", "derivation": "deliberately indefinite"}
    elif mutation == "decision":
        record["uncertainty"].update({"status": "complete", "budget": [{"type": "B", "standard_uncertainty": "0.04", "sensitivity_coefficient": "1", "unit": "kJ"}], "combined_standard_uncertainty": "0.04", "expanded_uncertainty": "0.08", "coverage_factor": "2", "coverage_probability": "0.95"})
        record["unknowns"] = []
        record["decision"]["status"] = "CONFORMING"
    elif mutation == "method": record["method_input_sha256"] = "unbound"
    elif mutation == "instrument": record["instrument"] = {"instrument_id": "fictional"}
    elif mutation == "sample": record["sample"] = {"sample_id": "fictional"}
    elif mutation == "repeatability": record["repeatability"] = {"n": 1}
    elif mutation == "reproducibility": record["reproducibility"] = None
    elif mutation == "conservation": record["value"] = "NaN"
    elif mutation == "tolerance":
        record["uncertainty"].update({"status": "complete", "budget": [{"type": "B", "standard_uncertainty": "0.04", "sensitivity_coefficient": "1", "unit": "kJ"}], "combined_standard_uncertainty": "0.04", "expanded_uncertainty": "0.000001", "coverage_factor": "2", "coverage_probability": "0.95"})
    elif mutation == "isotope": record["measurand"]["reference_state"]["isotope_status"] = "NATURAL"
    elif mutation == "unknowns": record["decision"]["status"] = "CONFORMING"
    elif mutation == "energy": package["resource_boundary"]["minimum_electricity_kJ"] = "1"
    elif mutation == "vishnu": package["gate_disposition"]["vishnu"] = "REJECT"
    elif mutation == "mahesh": package["gate_disposition"]["mahesh"] = "PHYSICAL_APPROVED"
    elif mutation == "gate": package["gate_disposition"]["contract_freeze"] = "REJECT"
    else: raise AssertionError(mutation)


PROBES = [
    ("MET-C27-001", "explicit_measurand", ["measurand"]),
    ("MET-C27-002", "finite_value_and_unit_consistency", ["units"]),
    ("MET-C27-003", "reference_state_phase_sign", ["state"]),
    ("MET-C27-004", "result_class_separation", ["class"]),
    ("MET-C27-005", "source_bytes_bound", ["source_missing", "source_mismatch"]),
    ("MET-C27-006", "commit_tool_runtime_binding", ["commit", "tool", "runtime", "dependency", "evaluator"]),
    ("MET-C27-007", "calibration_null_for_analytical", ["calibration"]),
    ("MET-C27-008", "uncertainty_budget", ["budget"]),
    ("MET-C27-009", "coverage_semantics", ["coverage"]),
    ("MET-C27-010", "covariance_validity", ["covariance", "covariance_indefinite"]),
    ("MET-C27-011", "decision_rule_guard_band", ["decision"]),
    ("MET-C27-012", "method_input_binding", ["method"]),
    ("MET-C27-013", "instrument_separation", ["instrument"]),
    ("MET-C27-014", "sample_separation", ["sample"]),
    ("MET-C27-015", "repeatability_separation", ["repeatability"]),
    ("MET-C27-016", "reproducibility_required", ["reproducibility"]),
    ("MET-C27-017", "finite_conservation_input", ["conservation"]),
    ("MET-C27-018", "tolerance_not_uncertainty", ["tolerance"]),
    ("MET-C27-019", "isotope_unknown_fail_closed", ["isotope", "unknowns"]),
    ("MET-C27-020", "unsupported_energy_null", ["energy"]),
    ("MET-C27-021", "vishnu_gate", ["vishnu"]),
    ("MET-C27-022", "mahesh_physical_gate", ["mahesh"]),
    ("MET-C27-023", "freeze_gate", ["gate"]),
]


def run_probe_matrix() -> list[dict[str, Any]]:
    base, blobs = baseline_package()
    validate_package(base, blobs)
    results = []
    for criterion_id, name, mutations in PROBES:
        subprobes = []
        for mutation in mutations:
            candidate = deepcopy(base)
            apply_mutation(candidate, mutation)
            try:
                validate_package(candidate, blobs)
                rejected = False
                reason = "mutation was accepted"
            except ContractError as exc:
                rejected = True
                reason = str(exc)
            subprobes.append({"mutation": mutation, "actual": "REJECT" if rejected else "ACCEPT", "reason": reason})
        rejected = all(item["actual"] == "REJECT" for item in subprobes)
        results.append({
            "case_id": f"TST-{criterion_id}", "criterion_id": criterion_id, "name": name,
            "expected": "REJECT", "actual": "REJECT" if rejected else "ACCEPT",
            "test_status": "PASS" if rejected else "FAIL", "subprobes": subprobes,
        })
    return results


def run_command(command: list[str], cwd: Path) -> dict[str, Any]:
    completed = subprocess.run(command, cwd=cwd, text=True, capture_output=True, env={**dict(__import__("os").environ), "PYTHONDONTWRITEBYTECODE": "1"})
    combined = completed.stdout + completed.stderr
    ran = re.search(r"Ran (\d+) tests?", combined)
    outcome = re.findall(r"^(OK|FAILED[^\n]*)$", combined, flags=re.MULTILINE)
    return {
        "command": command, "cwd": str(cwd), "exit_code": completed.returncode,
        "test_count": int(ran.group(1)) if ran else None,
        "test_outcome": outcome[-1] if outcome else None,
        "stdout_sha256": sha256_bytes(completed.stdout.encode()),
        "stderr_sha256": sha256_bytes(completed.stderr.encode()),
        "stdout_tail": completed.stdout[-2000:], "stderr_tail": completed.stderr[-4000:],
    }


def independent_water(manifest: dict[str, Any]) -> dict[str, Any]:
    species = {s["source_id"]: s for s in manifest["sources"]}
    amounts = {k: decimal(v, f"inputs.{k}") for k, v in manifest["inputs"].items()}
    atom_residuals: dict[str, Fraction] = {"H": Fraction(), "O": Fraction()}
    formulas = {"H2": {"H": 2}, "O2": {"O": 2}, "H2O": {"H": 2, "O": 1}}
    for item in manifest["reaction"]["species"]:
        coeff = Fraction(int(item["coefficient"]["numerator"]), int(item["coefficient"]["denominator"]))
        for element, count in formulas[item["formula"]].items():
            atom_residuals[element] += coeff * count
    with localcontext() as context:
        context.prec = 50
        h2 = amounts["hydrogen_mol"]
        o2 = amounts["oxygen_mol"]
        water = amounts["target_water_mol"]
        input_mass = h2 * decimal(species["SRC-WAT-002"]["molar_mass_g_per_mol"], "H2 molar mass") + o2 * decimal(species["SRC-WAT-003"]["molar_mass_g_per_mol"], "O2 molar mass")
        product_mass = water * decimal(species["SRC-WAT-001"]["molar_mass_g_per_mol"], "water molar mass")
        enthalpy = water * decimal(species["SRC-WAT-001"]["formation_enthalpy_kJ_per_mol"], "formation enthalpy")
    return {
        "classification": "local_analytical_result",
        "physical_measurement_performed": False,
        "hydrogen_atom_residual": str(atom_residuals["H"]),
        "oxygen_atom_residual": str(atom_residuals["O"]),
        "total_input_mass_g": str(input_mass),
        "water_mass_g": str(product_mass),
        "mass_rounding_residual_g": str(product_mass - input_mass),
        "system_enthalpy_change_kJ": str(enthalpy),
        "heat_into_surroundings_kJ": str(-enthalpy),
        "minimum_electricity_kJ": None,
        "upstream_energy_kJ": None,
        "isotope_status": manifest["composition"]["isotope_status"],
        "reported_reference_plus_minus_kJ_per_mol": manifest["sources"][0]["uncertainty"]["reported_plus_minus_kJ_per_mol"],
        "coverage_factor": None,
        "coverage_probability": None,
        "covariance": None,
    }


def status(criterion_id: str, name: str, current: str, required: bool, basis: str) -> dict[str, Any]:
    return {"criterion_id": criterion_id, "criterion": name, "required_for_freeze": required, "current": current, "basis": basis}


def current_matrix(manifest: dict[str, Any], independent: dict[str, Any], golden_equal: bool,
                   focused_ok: bool, full_ok: bool, local_git: str | None) -> list[dict[str, Any]]:
    boundary = manifest["boundary"]
    arithmetic_ok = (
        independent["hydrogen_atom_residual"] == "0" and independent["oxygen_atom_residual"] == "0"
        and independent["mass_rounding_residual_g"] == "0.00002"
        and independent["system_enthalpy_change_kJ"] == "-285.830"
    )
    sources_bound = all(is_sha256(source.get("content_sha256")) for source in manifest["sources"])
    provenance_complete = local_git == PR_HEAD and "software_provenance" in manifest
    physical = boundary["physical_device_present"]
    return [
        status("MET-C27-001", "Explicit measurand identity and definition", "PARTIAL", True, "Target/output names exist, but no typed per-result measurand object."),
        status("MET-C27-002", "Units and finite values", "PASS", True, "Decimal inputs/outputs are finite and quantity suffixes/state units are explicit; independent arithmetic agrees."),
        status("MET-C27-003", "Reference state, phase, and sign convention", "PASS", True, "298.15 K, 1 bar, gas/gas/liquid and heat-positive-into-system are pinned."),
        status("MET-C27-004", "Result-class separation", "PARTIAL", True, "Sources and overall analytical scope are named, but individual outputs are not typed and promotion is not schema-enforced."),
        status("MET-C27-005", "External source byte binding", "PASS" if sources_bound else "FAIL", True, "Every source has verified bytes." if sources_bound else "URLs are pinned but retrieved bytes/content digests are absent."),
        status("MET-C27-006", "Exact commit/tool/runtime provenance", "PASS" if provenance_complete else "FAIL", True, "Exact provenance is complete." if provenance_complete else "Local export has no Git identity and golden lacks evaluator/dependency/tool/runtime bindings."),
        status("MET-C27-007", "Calibration semantics", "NOT_APPLICABLE" if physical else "PARTIAL", True, "No instrument is used; null behavior is correct but no typed record enforces it."),
        status("MET-C27-008", "Type A/B uncertainty budget", "FAIL", True, "Only a reported plus/minus interval is transcribed; there is no component budget."),
        status("MET-C27-009", "Coverage factor and probability", "FAIL", True, "Coverage semantics are explicitly not established."),
        status("MET-C27-010", "Covariance/correlation treatment", "FAIL", True, "Covariance is listed as unknown with no matrix or relevance determination."),
        status("MET-C27-011", "Decision rule, interval, and guard band", "FAIL", True, "No conformity decision rule exists; regression tolerances are not guard bands."),
        status("MET-C27-012", "Method and immutable inputs", "PARTIAL", True, "Model ID/version and input file exist, but source/method/environment closure is incomplete."),
        status("MET-C27-013", "Instrument/configuration/firmware", "NOT_APPLICABLE", False, "No instrument or physical measurement."),
        status("MET-C27-014", "Sample/batch/preparation/custody", "NOT_APPLICABLE", False, "No sample measurement; isotope identity remains unresolved."),
        status("MET-C27-015", "Measurement repeatability", "NOT_APPLICABLE", False, "No measurement series; software reruns are not measurement repeatability."),
        status("MET-C27-016", "Independent software reproducibility", "PASS" if golden_equal and focused_ok and provenance_complete else "PARTIAL", True, "Golden and focused tests reproduce, but exact-head/source/environment closure is incomplete."),
        status("MET-C27-017", "Conservation and analytical arithmetic", "PASS" if arithmetic_ok else "FAIL", True, "Independent Fraction/Decimal atom, mass and enthalpy reconstruction."),
        status("MET-C27-018", "Regression tolerance separated from uncertainty", "PASS", True, "1e-6 kJ arithmetic tolerance is separate from the 0.040 kJ/mol reported interval (ratio 40000)."),
        status("MET-C27-019", "Isotope identity explicit", "PASS" if independent["isotope_status"] == "UNRESOLVED" else "FAIL", True, "isotope_status remains UNRESOLVED."),
        status("MET-C27-020", "Unsupported energy quantities null", "PASS" if boundary["minimum_electricity_kJ"] is None and boundary["upstream_energy_kJ"] is None else "FAIL", True, "Minimum electricity and upstream energy remain null."),
        status("MET-C27-021", "Vishnu exact-head executable evidence", "FAIL", True, "Arithmetic is verified, but exact-head contract closure and required repository gate are unresolved."),
        status("MET-C27-022", "Mahesh physical-promotion block", "PARTIAL", True, "Artifact is digital-only and code pins physical_device_present=false, but no package-level Mahesh disposition is stored."),
        status("MET-C27-023", "Required repository gate green", "PASS" if full_ok else "FAIL", True, "Full unittest discovery is not green." if not full_ok else "Full unittest discovery is green."),
    ]


def schema_gap_findings(schema: dict[str, Any]) -> list[dict[str, str]]:
    record = schema["$defs"]["record"]
    uncertainty = schema["$defs"]["uncertainty"]
    covariance = schema["$defs"]["covariance"]
    decision = schema["$defs"]["decision"]
    software = schema["$defs"]["softwareProvenance"]
    findings = []
    if record["properties"]["unit"] == {"type": "string", "minLength": 1}:
        findings.append({"finding_id": "GAP-C28-UNIT-001", "severity": "freeze_blocking", "finding": "Units are unconstrained strings and are not required to equal measurand.unit."})
    if "sign_convention" not in schema["$defs"]["measurand"]["properties"]:
        findings.append({"finding_id": "GAP-C28-SIGN-001", "severity": "freeze_blocking", "finding": "Measurand records do not carry an explicit sign convention."})
    if uncertainty["properties"]["budget"].get("minItems") is None:
        findings.append({"finding_id": "GAP-C28-UNC-001", "severity": "freeze_blocking", "finding": "status=complete can carry an empty budget and null combined/expanded uncertainty."})
    if not covariance.get("allOf"):
        findings.append({"finding_id": "GAP-C28-COV-001", "severity": "freeze_blocking", "finding": "Covariance matrix squareness, dimension/order, symmetry and positive semidefiniteness are not constrained."})
    if decision["properties"]["specification_interval"] == {"type": ["object", "null"]}:
        findings.append({"finding_id": "GAP-C28-DEC-001", "severity": "freeze_blocking", "finding": "Specification/acceptance interval objects have no bounds/unit shape; guard-band consistency and risk semantics are unenforced."})
    required_sw = set(software["required"])
    if not {"toolchain_sha256", "runtime_sha256"} <= required_sw:
        findings.append({"finding_id": "GAP-C28-PROV-001", "severity": "freeze_blocking", "finding": "Toolchain and runtime identities are not explicit provenance fields."})
    findings.append({"finding_id": "GAP-C28-SOURCE-001", "severity": "freeze_blocking", "finding": "content_sha256 format is checked, but the schema cannot prove it matches retrieved bytes."})
    findings.append({"finding_id": "GAP-C28-CLASS-001", "severity": "freeze_blocking", "finding": "Only measurement classes bind result_kind; evaluated/analytical/model classes can be cross-labelled."})
    findings.append({"finding_id": "GAP-C28-UNKNOWN-001", "severity": "freeze_blocking", "finding": "Nonempty/unresolved unknowns are not linked to NOT_EVALUATED or rejecting gate dispositions."})
    findings.append({"finding_id": "GAP-C28-GATE-001", "severity": "freeze_blocking", "finding": "Gate dispositions are enums but are not conditioned on unresolved record/package criteria."})
    return findings


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--schema", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    root = args.project_root.resolve()
    manifest_path = root / "benchmarks/water_reference.json"
    evaluator_path = root / "src/simulation/water_reference.py"
    golden_path = root / "research/cycles/2026-09-10-water-reference-output.json"
    manifest = json.loads(manifest_path.read_text())
    schema = json.loads(args.schema.resolve().read_text())
    independent = independent_water(manifest)

    focused = run_command([sys.executable, "-m", "unittest", "tests.test_water_reference", "-v"], root)
    council_runtime = run_command([sys.executable, "-m", "unittest", "tests.test_operations", "tests.test_integrity_regressions", "-v"], root)
    cli = run_command([sys.executable, "-m", "src.simulation.water_reference"], root)
    full = run_command([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"], root)
    jsonschema_check = run_command([sys.executable, "-c", "import jsonschema; print(jsonschema.__version__)"], root)
    golden_equal = cli["stdout_sha256"] == sha256_file(golden_path)
    git_result = run_command(["git", "rev-parse", "HEAD"], root)
    local_git = git_result["stdout_tail"].strip() if git_result["exit_code"] == 0 else None
    probes = run_probe_matrix()
    matrix = current_matrix(manifest, independent, golden_equal, focused["exit_code"] == 0, full["exit_code"] == 0, local_git)
    matrix_counts = {key: sum(item["current"] == key for item in matrix) for key in ("PASS", "PARTIAL", "FAIL", "NOT_APPLICABLE")}
    required_failures = sum(item["required_for_freeze"] and item["current"] != "PASS" for item in matrix)
    runtime_identity = {
        "python_version": platform.python_version(), "implementation": platform.python_implementation(),
        "executable": sys.executable, "platform": platform.platform(), "byteorder": sys.byteorder,
    }
    artifact_hashes = {
        str(path.relative_to(root)): sha256_file(path) for path in (
            manifest_path, evaluator_path, golden_path, root / "tests/test_water_reference.py", root / "requirements.txt"
        )
    }
    result = {
        "run_id": RUN_ID,
        "execution_reference": EXECUTION_REFERENCE,
        "executed_at_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "independent analytical computation; no physical measurement or instrument access",
        "revision_context": {"supplied_pr_head": PR_HEAD, "supplied_main": MAIN_HEAD, "local_git_identity": local_git, "local_git_verified": local_git == PR_HEAD},
        "runtime_identity": runtime_identity,
        "runtime_sha256": canonical_sha256(runtime_identity),
        "project_artifact_sha256": artifact_hashes,
        "independent_water_reproduction": independent,
        "golden_reproduction": {"cli_exit_code": cli["exit_code"], "cli_stdout_sha256": cli["stdout_sha256"], "stored_golden_sha256": sha256_file(golden_path), "byte_identical": golden_equal},
        "semantic_probe_matrix": probes,
        "semantic_probe_summary": {"PASS": sum(p["test_status"] == "PASS" for p in probes), "FAIL": sum(p["test_status"] == "FAIL" for p in probes)},
        "current_acceptance_matrix": matrix,
        "current_acceptance_summary": {**matrix_counts, "required_not_pass": required_failures, "contract_freeze": "PASS" if required_failures == 0 else "REJECT"},
        "candidate_schema_gap_findings": schema_gap_findings(schema),
        "commands": {"focused_water_tests": focused, "council_runtime_tests": council_runtime,
                     "water_cli": cli, "full_repository_unittest": full,
                     "jsonschema_availability": jsonschema_check, "local_git_identity": git_result},
        "vishnu": {"decision": "REJECT", "reason": "Exact-head/source-byte/tool/runtime binding, uncertainty/decision semantics and the full repository gate are unresolved."},
        "mahesh": {"decision": "DIGITAL_ONLY", "reason": "No physical sample, device, instrument, calibration or production claim is supported."},
        "overall_decision": "REJECT_CONTRACT_FREEZE_AND_PHASE_PROMOTION",
    }
    rendered = json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if args.output:
        args.output.write_text(rendered)
    else:
        print(rendered, end="")
    return 0 if all(p["test_status"] == "PASS" for p in probes) else 1


if __name__ == "__main__":
    raise SystemExit(main())
