#!/usr/bin/env python3
"""Deterministic Cycle 31 metrology proposal validator (standard library only).

This validator performs digital/file checks only. It does not run a full
repository test gate, access a network, install packages, or control hardware.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
from decimal import Decimal, InvalidOperation
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
from typing import Any


SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
DECIMAL_RE = re.compile(r"^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?$")
CLASSES = {
    "evaluated_reference_data",
    "historical_measurement",
    "local_arithmetic_software",
    "model_simulation",
    "physical_measurement",
}
PRESENT_REQUIRED = {
    "evaluated_reference_data": {
        "record_id", "source_ids", "quantity_id", "value", "unit",
        "reference_state", "uncertainty_status", "source_byte_binding",
    },
    "historical_measurement": {
        "record_id", "source_ids", "historical_context", "quantity_id",
        "value", "unit", "source_byte_binding",
    },
    "local_arithmetic_software": {
        "record_id", "quantity_id", "value", "unit", "method_input_sha256",
        "evaluator_sha256", "runtime_identity",
    },
    "model_simulation": {
        "record_id", "model_id", "model_version", "solver", "inputs_sha256",
        "convergence", "sensitivity", "value", "unit",
    },
    "physical_measurement": {
        "record_id", "measurand", "sample_id", "batch_id", "custody",
        "instrument_id", "instrument_configuration", "firmware",
        "calibration_chain", "repeatability", "uncertainty_budget", "value", "unit",
    },
}


class ValidationError(ValueError):
    pass


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"), parse_constant=lambda x: (_ for _ in ()).throw(ValidationError(f"non-finite JSON token: {x}")))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ValidationError(f"invalid JSON {path}: {exc}") from exc


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def decimal_string(value: Any, field: str) -> Decimal:
    if not isinstance(value, str) or DECIMAL_RE.fullmatch(value) is None:
        raise ValidationError(f"{field} must be a finite base-10 string")
    try:
        parsed = Decimal(value)
    except InvalidOperation as exc:
        raise ValidationError(f"{field} is invalid") from exc
    if not parsed.is_finite():
        raise ValidationError(f"{field} must be finite")
    return parsed


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValidationError(message)


def check_sha(value: Any, field: str) -> None:
    require(isinstance(value, str) and SHA256_RE.fullmatch(value) is not None, f"{field} must be lowercase SHA-256")


def apply_mutations(base: dict[str, Any], mutations: list[dict[str, Any]]) -> dict[str, Any]:
    value = deepcopy(base)
    for mutation in mutations:
        path = mutation["path"].split(".")
        target: Any = value
        for key in path[:-1]:
            target = target[key]
        target[path[-1]] = mutation["value"]
    return value


def matrix_psd(matrix: list[list[Decimal]]) -> bool:
    """Exact LDL^T positive-semidefinite test for symmetric Decimal matrices."""
    n = len(matrix)
    if any(len(row) != n for row in matrix):
        return False
    if any(matrix[i][j] != matrix[j][i] for i in range(n) for j in range(n)):
        return False
    work = [row[:] for row in matrix]
    for k in range(n):
        pivot = work[k][k]
        if pivot < 0:
            return False
        if pivot == 0:
            if any(work[i][k] != 0 for i in range(k + 1, n)):
                return False
            continue
        for i in range(k + 1, n):
            factor = work[i][k] / pivot
            for j in range(i, n):
                work[j][i] -= factor * work[j][k]
                work[i][j] = work[j][i]
    return True


def recompute_uncertainty(uncertainty: dict[str, Any]) -> Decimal:
    components = uncertainty.get("components")
    covariance = uncertainty.get("covariance")
    require(isinstance(components, list) and components, "complete uncertainty requires components")
    require(isinstance(covariance, dict) and covariance.get("status") == "EVALUATED", "complete uncertainty requires evaluated covariance")
    n = len(components)
    sensitivities = [decimal_string(item.get("sensitivity"), f"components[{i}].sensitivity") for i, item in enumerate(components)]
    standards = [decimal_string(item.get("standard_uncertainty"), f"components[{i}].standard_uncertainty") for i, item in enumerate(components)]
    units = [item.get("unit") for item in components]
    require(all(isinstance(unit, str) and unit.strip() for unit in units), "uncertainty components require units")
    require(len(set(units)) == 1, "this linear validator requires components expressed in one common output unit")
    raw = covariance.get("matrix")
    require(isinstance(raw, list) and len(raw) == n, "covariance dimension mismatch")
    matrix = [[decimal_string(cell, f"covariance[{i}][{j}]") for j, cell in enumerate(row)] for i, row in enumerate(raw)]
    unit_products = covariance.get("unit_products")
    require(isinstance(unit_products, list) and len(unit_products) == n and all(isinstance(row, list) and len(row) == n for row in unit_products), "covariance unit-product dimension mismatch")
    for i in range(n):
        for j in range(n):
            require(unit_products[i][j] == f"{units[i]}*{units[j]}", "covariance unit product mismatch")
    require(matrix_psd(matrix), "covariance must be finite, symmetric and positive semidefinite")
    for i in range(n):
        require(matrix[i][i] == standards[i] * standards[i], "covariance diagonal must equal squared standard uncertainties")
    variance = sum(sensitivities[i] * matrix[i][j] * sensitivities[j] for i in range(n) for j in range(n))
    require(variance >= 0, "combined variance must be nonnegative")
    combined = variance.sqrt()
    declared = decimal_string(uncertainty.get("combined_standard_uncertainty"), "combined_standard_uncertainty")
    require(combined == declared, "combined standard uncertainty does not recompute from c^T U c")
    require(uncertainty.get("combined_unit") == units[0], "combined uncertainty unit mismatch")
    expanded = decimal_string(uncertainty.get("expanded_uncertainty"), "expanded_uncertainty")
    coverage_factor = decimal_string(uncertainty.get("coverage_factor"), "coverage_factor")
    require(expanded == coverage_factor * declared, "expanded uncertainty does not equal k*u_c")
    require(uncertainty.get("expanded_unit") == units[0], "expanded uncertainty unit mismatch")
    require(uncertainty.get("coverage_probability") not in (None, "", "NOT_ESTABLISHED"), "coverage probability must be established")
    return combined


def validate_package(package: dict[str, Any], contract: dict[str, Any], project_root: Path, actual_gates: dict[str, Any]) -> None:
    require(package.get("schema_version") == "1.0.0", "unsupported package schema")
    require(package.get("package_status") == "PROPOSAL_NOT_INTEGRATED", "package must remain a proposal")
    require(package.get("benchmark_id") == contract["benchmark"]["benchmark_id"], "benchmark ID mismatch")
    require(package.get("physical_action_count") == 0, "physical_action_count must be zero")

    records = package.get("records")
    require(isinstance(records, list) and records, "records must be nonempty")
    classes = [record.get("evidence_class") for record in records]
    require(set(classes) == CLASSES and len(classes) == len(CLASSES), "exactly one record per normative evidence class is required")
    ids = [record.get("record_id") for record in records]
    require(all(isinstance(x, str) and x.strip() for x in ids) and len(ids) == len(set(ids)), "record IDs must be unique nonempty strings")
    for record in records:
        status = record.get("status")
        require(status in {"PRESENT", "ABSENT"}, "record status must be PRESENT or ABSENT")
        if status == "ABSENT":
            require(record["evidence_class"] in {"model_simulation", "physical_measurement"}, "reference/arithmetic records cannot be absent")
            require(isinstance(record.get("reason"), str) and record["reason"].strip(), "absent record requires reason")
            continue
        missing = PRESENT_REQUIRED[record["evidence_class"]] - set(record)
        require(not missing, f"{record['record_id']} missing fields: {sorted(missing)}")
        decimal_string(record["value"], f"{record['record_id']}.value")
        require(record["unit"] in contract["numeric_rules"]["units_closed_set"], "record unit not in closed set")
        if record["evidence_class"] in {"evaluated_reference_data", "historical_measurement"}:
            require(record["source_byte_binding"] in {"BOUND", "UNAVAILABLE"}, "invalid source-byte binding state")
        if record["evidence_class"] == "local_arithmetic_software":
            check_sha(record["method_input_sha256"], "method_input_sha256")
            check_sha(record["evaluator_sha256"], "evaluator_sha256")

    quantities = package.get("quantities")
    require(isinstance(quantities, dict), "quantities must be an object")
    expected = {item["quantity_id"]: item for item in contract["benchmark"]["pinned_quantities"]}
    require(set(quantities) == set(expected), "quantity IDs must exactly match contract")
    for quantity_id, spec in expected.items():
        actual = quantities[quantity_id]
        value = decimal_string(actual.get("value"), f"quantities.{quantity_id}.value")
        require(value == Decimal(spec["value"]), f"{quantity_id} value mismatch")
        require(actual.get("unit") == spec["unit"], f"{quantity_id} unit mismatch")
    require(Decimal(quantities["Q-MASS-OUT"]["value"]) == Decimal(quantities["Q-MASS-IN"]["value"]) + Decimal(quantities["Q-MASS-ROUNDING-RESIDUAL"]["value"]), "mass residual arithmetic mismatch")
    require(Decimal(quantities["Q-MASS-ROUNDING-RESIDUAL"]["value"]).copy_abs() <= Decimal("0.0001"), "mass residual exceeds regression tolerance")
    require(Decimal(quantities["Q-HEAT-SURROUNDINGS"]["value"]) == -Decimal(quantities["Q-DELTA-H-SYSTEM"]["value"]), "heat sign arithmetic mismatch")

    require(package.get("unknowns") == contract["benchmark"]["mandatory_unknowns"], "isotope/energy/process unknowns must remain exact and unresolved")
    source_binding = package.get("source_binding", {})
    require(source_binding.get("status") in {"BOUND", "UNAVAILABLE"}, "invalid source binding status")
    if source_binding["status"] == "BOUND":
        artifacts = source_binding.get("artifacts")
        require(isinstance(artifacts, list) and artifacts, "bound source status requires artifacts")
        for item in artifacts:
            path = project_root.parent / item["path"]
            check_sha(item.get("sha256"), "source artifact sha256")
            require(path.is_file() and sha256_file(path) == item["sha256"], "source bytes do not match declared digest")

    software = package.get("software_binding", {})
    revision = software.get("revision", {})
    require(revision.get("local_git_authenticated") is False, "local Git authentication is falsely claimed")
    for item in software.get("files", []):
        path = project_root.parent / item["path"]
        check_sha(item.get("sha256"), f"{item.get('path')}.sha256")
        require(path.is_file(), f"missing bound file: {path}")
        require(sha256_file(path) == item["sha256"], f"bound file digest mismatch: {path}")

    uncertainty = package.get("uncertainty", {})
    require(uncertainty.get("status") in {"INCOMPLETE", "COMPLETE"}, "invalid uncertainty status")
    if uncertainty["status"] == "COMPLETE":
        recompute_uncertainty(uncertainty)
    else:
        require(uncertainty.get("combined_standard_uncertainty") is None and uncertainty.get("expanded_uncertainty") is None, "incomplete uncertainty cannot state combined/expanded uncertainty")
        require(uncertainty.get("covariance", {}).get("status") == "NOT_EVALUATED", "current incomplete covariance must be NOT_EVALUATED")

    conformity = package.get("conformity", {})
    if conformity.get("status") != "NOT_EVALUATED":
        require(uncertainty.get("status") == "COMPLETE", "conformity requires complete uncertainty")
        for field in ("specification_interval", "acceptance_interval", "guard_band", "decision_rule", "consumer_risk", "producer_risk"):
            require(conformity.get(field) not in (None, ""), f"conformity requires {field}")

    gates = package.get("actual_gates", {})
    require(gates.get("vishnu") == actual_gates["vishnu"], "declared Vishnu result differs from actual invocation")
    require(gates.get("mahesh") == actual_gates["mahesh"], "declared Mahesh result differs from actual invocation")
    require(gates.get("repository_gate", {}).get("rerun_here") is False, "synthesizer must not claim a full-gate rerun")

    runtime = package.get("council_runtime", {})
    require(runtime.get("configured_teams") == 13 and runtime.get("configured_roles_per_team") == 8 and runtime.get("configured_logical_roles") == 104, "Council configuration counts mismatch")
    require(runtime.get("authoritative_precycle_counts") == {"completed":87,"queued":14,"failed":3,"running":0}, "authoritative pre-cycle counts mismatch")
    require(runtime.get("continuous_runtime_verified") is False and runtime.get("durable_runtime_receipt_available") is False, "runtime readiness is overstated")

    decisions = package.get("decisions", {})
    require(decisions == contract["decision_tiers"], "decision tiers differ from conservative contract")
    if decisions["benchmark_contract_freeze"] == "PASS":
        require(source_binding["status"] == "BOUND", "freeze requires source bytes")
        require(revision.get("local_git_authenticated") is True, "freeze requires authenticated revision")
        require(software.get("dependency_lock_sha256") is not None and software.get("runtime_image_sha256") is not None, "freeze requires lock/runtime binding")
        require(uncertainty["status"] == "COMPLETE" and conformity.get("status") in {"CONFORMING", "NONCONFORMING"}, "freeze requires complete uncertainty and conformity")
        require(gates["vishnu"]["passed"] is True, "freeze requires actual Vishnu PASS")


def verify_sha256s(directory: Path) -> tuple[int, list[str]]:
    lines = (directory / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    failures = []
    checked = 0
    for line in lines:
        if not line.strip():
            continue
        match = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
        if match is None:
            failures.append(f"malformed:{line}")
            continue
        expected, name = match.groups()
        path = directory / name
        checked += 1
        if not path.is_file() or sha256_file(path) != expected:
            failures.append(name)
    return checked, failures


def load_actual_gates(project_root: Path) -> dict[str, Any]:
    def module(path: Path, name: str) -> Any:
        spec = importlib.util.spec_from_file_location(name, path)
        require(spec is not None and spec.loader is not None, f"cannot load {path}")
        loaded = importlib.util.module_from_spec(spec)
        sys.modules[name] = loaded
        spec.loader.exec_module(loaded)
        return loaded
    vishnu_mod = module(project_root / "src/vishnu/core.py", "c31_vishnu")
    mahesh_mod = module(project_root / "src/mahesh/core.py", "c31_mahesh")
    vishnu = vishnu_mod.VishnuEngine().verify({}, {})
    mahesh = mahesh_mod.MaheshEngine().evaluate({})
    return {
        "vishnu": {"passed": vishnu.passed, "deviations": vishnu.deviations},
        "mahesh": {"decision": mahesh.decision.value, "physical_execution": False},
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workspace", type=Path, required=True)
    args = parser.parse_args()
    workspace = args.workspace.resolve()
    out = workspace / "cycle31/metrology_synth_c31"
    project = workspace / "Project-Om"
    checks: list[dict[str, Any]] = []

    def check(check_id: str, action: Any) -> Any:
        try:
            evidence = action()
            checks.append({"check_id": check_id, "status": "PASS", "evidence": evidence})
            return evidence
        except Exception as exc:
            checks.append({"check_id": check_id, "status": "FAIL", "evidence": f"{type(exc).__name__}: {exc}"})
            return None

    contract = load_json(out / "acceptance_contract.json")
    matrix = load_json(out / "acceptance_matrix.json")
    package = load_json(out / "examples/valid_current_candidate.json")
    manifest = load_json(out / "run_manifest.json")
    checks.extend([
        {"check_id":"JSON-CONTRACT", "status":"PASS", "evidence":"acceptance_contract.json parsed"},
        {"check_id":"JSON-MATRIX", "status":"PASS", "evidence":"acceptance_matrix.json parsed"},
        {"check_id":"JSON-VALID-EXAMPLE", "status":"PASS", "evidence":"valid_current_candidate.json parsed"},
        {"check_id":"JSON-MANIFEST", "status":"PASS", "evidence":"run_manifest.json parsed"},
    ])

    def manifest_check() -> dict[str, int]:
        require(manifest.get("artifact_status") == "PROPOSAL_NOT_INTEGRATED", "manifest proposal status missing")
        artifacts = manifest.get("artifacts")
        require(isinstance(artifacts, list) and artifacts, "manifest artifacts missing")
        for item in artifacts:
            check_sha(item.get("sha256"), f"manifest {item.get('path')} sha256")
            path = out / item["path"]
            require(path.is_file() and sha256_file(path) == item["sha256"], f"manifest digest mismatch: {item['path']}")
        return {"artifacts_verified": len(artifacts)}
    check("MANIFEST-BINDING", manifest_check)

    def matrix_check() -> dict[str, int]:
        criteria = matrix["criteria"]
        counts = {status: sum(item["status"] == status for item in criteria) for status in ("PASS", "PARTIAL", "FAIL")}
        counts.update(total=len(criteria), freeze_required_not_PASS=sum(item["freeze_required"] and item["status"] != "PASS" for item in criteria))
        require(counts == matrix["synthesis_counts"], f"matrix counts mismatch: {counts}")
        require(len({item["id"] for item in criteria}) == len(criteria), "duplicate matrix IDs")
        return counts
    check("MATRIX-SEMANTICS", matrix_check)

    actual_gates = check("ACTUAL-VISHNU-MAHESH", lambda: load_actual_gates(project))
    require(actual_gates is not None, "actual gate invocation failed")
    check("VALID-CURRENT-CANDIDATE", lambda: (validate_package(package, contract, project, actual_gates), "accepted as conservative proposal")[1])

    invalid_paths = sorted((out / "examples").glob("invalid_*.json"))
    invalid_results = []
    for path in invalid_paths:
        spec = load_json(path)
        mutated = apply_mutations(package, spec["mutations"])
        try:
            validate_package(mutated, contract, project, actual_gates)
            observed = "ACCEPT"
            detail = "unexpected acceptance"
        except ValidationError as exc:
            observed = "REJECT"
            detail = str(exc)
        invalid_results.append({"example": path.name, "expected": spec["expected"], "observed": observed, "expectation_met": observed == spec["expected"], "detail": detail})
    check("INVALID-EXAMPLES", lambda: (require(all(item["expectation_met"] for item in invalid_results), "one or more invalid examples were accepted"), invalid_results)[1])

    def covariance_selftest() -> dict[str, Any]:
        valid = {
            "components":[{"sensitivity":"1","standard_uncertainty":"0.04","unit":"kJ/mol"},{"sensitivity":"2","standard_uncertainty":"0.03","unit":"kJ/mol"}],
            "covariance":{"status":"EVALUATED","matrix":[["0.0016","0.0003"],["0.0003","0.0009"]],"unit_products":[["kJ/mol*kJ/mol","kJ/mol*kJ/mol"],["kJ/mol*kJ/mol","kJ/mol*kJ/mol"]]},
            "combined_standard_uncertainty":"0.08","combined_unit":"kJ/mol","expanded_uncertainty":"0.16","expanded_unit":"kJ/mol","coverage_factor":"2","coverage_probability":"0.95"
        }
        result = recompute_uncertainty(valid)
        broken = deepcopy(valid)
        broken["combined_standard_uncertainty"] = "0.07"
        rejected = False
        try:
            recompute_uncertainty(broken)
        except ValidationError:
            rejected = True
        require(rejected, "inconsistent uncertainty was accepted")
        return {"valid_combined_standard_uncertainty": str(result), "inconsistent_case_rejected": rejected}
    check("UNCERTAINTY-COVARIANCE-RECOMPUTE", covariance_selftest)

    prior_dirs = [
        workspace / "cycle27/metrology_theory_c27",
        workspace / "cycle28/metrology_compute_c28",
        workspace / "cycle29/metrology_experimental_c29",
        workspace / "cycle30/metrology_lit_c30",
        workspace / "cycle30/metrology_skeptic_c30",
    ]
    prior = []
    for directory in prior_dirs:
        count, failures = verify_sha256s(directory)
        prior.append({"directory": str(directory.relative_to(workspace)), "entries": count, "failures": failures})
    check("PRIOR-SHA256SUMS", lambda: (require(sum(item["entries"] for item in prior) == 25, "unexpected prior hash entry count"), require(not any(item["failures"] for item in prior), "prior hash mismatch"), prior)[2])

    def roster_check() -> dict[str, int]:
        text = (project / "agents/council.yaml").read_text(encoding="utf-8")
        roles_block = text.split("standard_roles:", 1)[1].split("teams:", 1)[0]
        roles = re.findall(r"^  - ([a-z_]+)$", roles_block, re.MULTILINE)
        teams = re.findall(r"^  - id: ([a-z_]+)$", text, re.MULTILINE)
        require(len(roles) == 8 and len(teams) == 13, "Council configuration count mismatch")
        return {"teams": len(teams), "roles_per_team": len(roles), "logical_roles": len(teams) * len(roles)}
    check("COUNCIL-CONFIGURATION", roster_check)

    failed = [item["check_id"] for item in checks if item["status"] != "PASS"]
    payload = {
        "schema_version":"1.0.0",
        "artifact_status":"PROPOSAL_NOT_INTEGRATED",
        "task_id":"phase1-initial/metrology_verification::synthesizer",
        "run_id":"20260911T150349Z-metrology-synthesis",
        "scope":"focused digital checks only; no full repository gate, network, package install, HIL or physical action",
        "checks":checks,
        "summary":{
            "checks_total":len(checks),
            "checks_passed":len(checks)-len(failed),
            "checks_failed":len(failed),
            "invalid_examples_total":len(invalid_results),
            "invalid_examples_rejected":sum(item["observed"] == "REJECT" for item in invalid_results),
            "prior_sha256_entries_checked":sum(item["entries"] for item in prior),
            "prior_sha256_failures":sum(len(item["failures"]) for item in prior),
            "physical_actions":0
        },
        "decision":"PASS" if not failed else "FAIL"
    }
    print(json.dumps(payload, indent=2, sort_keys=True, allow_nan=False))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
