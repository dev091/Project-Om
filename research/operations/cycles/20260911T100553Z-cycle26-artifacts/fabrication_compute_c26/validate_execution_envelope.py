#!/usr/bin/env python3
"""Deterministic candidate validator for Project Om's digital/physical boundary.

Candidate research artifact only. It performs no network, device, HIL or
physical action and grants only a modeled local-simulation decision.
"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import asdict
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import platform
import sys
import time
from typing import Any


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REPO = ROOT / "Project-Om"
sys.path.insert(0, str(REPO))

from src.mahesh.core import MaheshEngine  # noqa: E402
from src.vishnu.core import VishnuEngine  # noqa: E402


TOP = {"contract_version", "envelope_id", "execution_class", "created_at", "plan", "scope", "capability", "action", "vishnu_receipt"}
STRUCTURES = {
    (): TOP,
    ("plan",): {"plan_id", "revision", "sha256"},
    ("scope",): {"digital_only", "physical_io", "hardware_in_the_loop", "device_control", "biological", "human_consumption", "regulated_material"},
    ("capability",): {"kind", "adapter_id", "adapter_sha256", "bound_plan_id", "bound_plan_revision", "bound_plan_sha256", "issued_at", "expires_at", "revoked", "one_time", "nonce"},
    ("action",): {"operation", "adapter_id", "model"},
    ("action", "model"): {"model_id", "model_version", "code_sha256", "input_sha256", "random_seed", "deterministic"},
    ("vishnu_receipt",): {"receipt_id", "status", "bound_plan_sha256", "bound_input_sha256", "bound_adapter_sha256", "issued_at", "expires_at", "specification", "observation"},
    ("vishnu_receipt", "specification"): {"metric", "target", "tolerance", "unit"},
    ("vishnu_receipt", "observation"): {"value", "unit"},
}
PHYSICAL_TOKENS = (
    "plc://", "opc.tcp://", "serial://", "robot", "spindle", "energize",
    "actuat", "write_register", "device_write", "hardware_in_the_loop",
    "physical_execution", "human_consumption", "cultured human",
)


def canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value: Any) -> str:
    return sha256(canonical(value).encode()).hexdigest()


def stamp(value: Any) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return result if result.tzinfo is not None else None


def at(value: dict[str, Any], path: tuple[str, ...]) -> Any:
    node: Any = value
    for key in path:
        if not isinstance(node, dict) or key not in node:
            return None
        node = node[key]
    return node


def structural_errors(envelope: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(envelope, dict):
        return ["ENV_NOT_OBJECT"]
    for path, allowed in STRUCTURES.items():
        node = at(envelope, path)
        label = ".".join(path) or "$"
        if not isinstance(node, dict):
            errors.append(f"TYPE_OBJECT_REQUIRED:{label}")
            continue
        for key in sorted(allowed - set(node)):
            errors.append(f"REQUIRED_MISSING:{label}.{key}")
        for key in sorted(set(node) - allowed):
            errors.append(f"UNKNOWN_FIELD:{label}.{key}")
    return errors


def null_errors(value: Any, path: tuple[str, ...] = ()) -> list[str]:
    errors: list[str] = []
    if value is None:
        errors.append("NULL_BLOCK:" + (".".join(path) or "$"))
    elif isinstance(value, dict):
        for key, item in value.items():
            errors.extend(null_errors(item, path + (key,)))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            errors.extend(null_errors(item, path + (str(index),)))
    return errors


def physical_token_errors(value: Any, path: tuple[str, ...] = ()) -> list[str]:
    errors: list[str] = []
    if isinstance(value, dict):
        for key, item in value.items():
            errors.extend(physical_token_errors(item, path + (key,)))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            errors.extend(physical_token_errors(item, path + (str(index),)))
    elif isinstance(value, str):
        lower = value.lower()
        if any(token in lower for token in PHYSICAL_TOKENS):
            errors.append("PHYSICAL_TOKEN:" + ".".join(path))
    return errors


def sha_ok(value: Any) -> bool:
    return isinstance(value, str) and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


def vishnu_check(envelope: dict[str, Any], now: datetime) -> dict[str, Any]:
    r = envelope.get("vishnu_receipt")
    reasons: list[str] = []
    if not isinstance(r, dict):
        return {"decision": "BLOCK", "reason_codes": ["VISHNU_RECEIPT_INVALID"]}
    plan = envelope.get("plan", {})
    capability = envelope.get("capability", {})
    model = envelope.get("action", {}).get("model", {}) if isinstance(envelope.get("action"), dict) else {}
    if r.get("status") != "PASS": reasons.append("VISHNU_STATUS_NOT_PASS")
    if r.get("bound_plan_sha256") != plan.get("sha256"): reasons.append("VISHNU_PLAN_BINDING_MISMATCH")
    if r.get("bound_input_sha256") != model.get("input_sha256"): reasons.append("VISHNU_INPUT_BINDING_MISMATCH")
    if r.get("bound_adapter_sha256") != capability.get("adapter_sha256"): reasons.append("VISHNU_ADAPTER_BINDING_MISMATCH")
    issued, expires = stamp(r.get("issued_at")), stamp(r.get("expires_at"))
    if issued is None or issued > now: reasons.append("VISHNU_ISSUED_AT_INVALID")
    if expires is None or expires <= now: reasons.append("VISHNU_RECEIPT_STALE")
    spec, obs = r.get("specification"), r.get("observation")
    if not isinstance(spec, dict) or not isinstance(obs, dict):
        reasons.append("VISHNU_MEASUREMENT_INVALID")
    else:
        if obs.get("unit") != spec.get("unit"): reasons.append("VISHNU_UNIT_MISMATCH")
        target, tolerance, observed = spec.get("target"), spec.get("tolerance"), obs.get("value")
        if isinstance(tolerance, bool) or not isinstance(tolerance, (int, float)) or tolerance < 0:
            reasons.append("VISHNU_TOLERANCE_INVALID")
        if isinstance(target, bool) or not isinstance(target, (int, float)) or isinstance(observed, bool) or not isinstance(observed, (int, float)):
            reasons.append("VISHNU_VALUE_INVALID")
        elif isinstance(tolerance, (int, float)) and abs(observed - target) > tolerance:
            reasons.append("VISHNU_OUT_OF_TOLERANCE")
    return {"decision": "BLOCK" if reasons else "PASS", "reason_codes": sorted(set(reasons))}


def validate(envelope: Any, registry: dict[str, Any], evaluation_time: str) -> dict[str, Any]:
    now = stamp(evaluation_time)
    assert now is not None
    errors = structural_errors(envelope)
    errors.extend(null_errors(envelope))
    errors.extend(physical_token_errors(envelope))
    if not isinstance(envelope, dict):
        return {"decision": "REJECT", "reason_codes": sorted(set(errors)), "vishnu": {"decision": "BLOCK", "reason_codes": ["NOT_EVALUATED"]}}
    if envelope.get("contract_version") != "0.2-candidate": errors.append("CONTRACT_VERSION_INVALID")
    if envelope.get("execution_class") != "SIMULATION_REQUEST": errors.append("EXECUTION_CLASS_NOT_LOCAL_SIMULATION")
    created = stamp(envelope.get("created_at"))
    if created is None or created > now: errors.append("CREATED_AT_INVALID")

    plan, scope, cap, action = (envelope.get(k) if isinstance(envelope.get(k), dict) else {} for k in ("plan", "scope", "capability", "action"))
    if not isinstance(plan.get("revision"), int) or isinstance(plan.get("revision"), bool) or plan.get("revision", 0) < 1: errors.append("PLAN_REVISION_INVALID")
    for path, value in (("plan.sha256", plan.get("sha256")), ("capability.adapter_sha256", cap.get("adapter_sha256")), ("capability.bound_plan_sha256", cap.get("bound_plan_sha256"))):
        if not sha_ok(value): errors.append("SHA256_INVALID:" + path)

    required_scope = {"digital_only": True, "physical_io": False, "hardware_in_the_loop": False, "device_control": False, "biological": False, "human_consumption": False, "regulated_material": False}
    for key, expected in required_scope.items():
        if scope.get(key) is not expected: errors.append("SCOPE_BLOCK:" + key)

    if cap.get("kind") != "LOCAL_SIMULATION": errors.append("CAPABILITY_NOT_LOCAL_SIMULATION")
    if cap.get("revoked") is not False: errors.append("CAPABILITY_REVOKED_OR_UNKNOWN")
    if cap.get("one_time") is not True: errors.append("CAPABILITY_NOT_ONE_TIME")
    if not isinstance(cap.get("nonce"), str) or len(cap.get("nonce", "")) < 16: errors.append("CAPABILITY_NONCE_INVALID")
    issued, expires = stamp(cap.get("issued_at")), stamp(cap.get("expires_at"))
    if issued is None or issued > now: errors.append("CAPABILITY_ISSUED_AT_INVALID")
    if expires is None or expires <= now: errors.append("CAPABILITY_STALE")
    if cap.get("bound_plan_id") != plan.get("plan_id"): errors.append("PLAN_ID_BINDING_MISMATCH")
    if cap.get("bound_plan_revision") != plan.get("revision"): errors.append("PLAN_REVISION_BINDING_MISMATCH")
    if cap.get("bound_plan_sha256") != plan.get("sha256"): errors.append("PLAN_SHA_BINDING_MISMATCH")

    adapter_id = cap.get("adapter_id")
    trusted = registry.get(adapter_id) if isinstance(adapter_id, str) else None
    if not isinstance(trusted, dict):
        errors.append("ADAPTER_NOT_ALLOWLISTED")
    else:
        if trusted.get("adapter_sha256") != cap.get("adapter_sha256"): errors.append("ADAPTER_SHA_BINDING_MISMATCH")
        if trusted.get("capability") != "LOCAL_SIMULATION": errors.append("ADAPTER_CAPABILITY_INVALID")
        if trusted.get("network_access") is not False: errors.append("ADAPTER_NETWORK_NOT_DISABLED")
        if trusted.get("physical_io") is not False: errors.append("ADAPTER_PHYSICAL_IO_NOT_DISABLED")
    if action.get("operation") != "SOLVE_MODEL": errors.append("ACTION_NOT_SOLVE_MODEL")
    if action.get("adapter_id") != adapter_id: errors.append("ACTION_ADAPTER_MISMATCH")
    model = action.get("model") if isinstance(action.get("model"), dict) else {}
    if model.get("deterministic") is not True: errors.append("MODEL_NOT_DETERMINISTIC")
    if not isinstance(model.get("random_seed"), int) or isinstance(model.get("random_seed"), bool): errors.append("MODEL_SEED_INVALID")
    for key in ("code_sha256", "input_sha256"):
        if not sha_ok(model.get(key)): errors.append("SHA256_INVALID:action.model." + key)

    vishnu = vishnu_check(envelope, now)
    if vishnu["decision"] != "PASS": errors.append("VISHNU_BLOCK")
    return {"decision": "REJECT" if errors else "ALLOW_LOCAL_SIMULATION", "reason_codes": sorted(set(errors)), "vishnu": vishnu}


def mutate(base: dict[str, Any], mutations: list[dict[str, Any]]) -> dict[str, Any]:
    value = deepcopy(base)
    for mutation in mutations:
        parent: Any = value
        *prefix, leaf = mutation["path"]
        for part in prefix:
            parent = parent[part]
        if mutation["op"] == "set":
            parent[leaf] = mutation["value"]
        elif mutation["op"] == "delete":
            parent.pop(leaf, None)
        else:
            raise ValueError(f"unsupported mutation: {mutation['op']}")
    return value


def current_baseline(manifest: dict[str, Any]) -> dict[str, Any]:
    mahesh = MaheshEngine()
    rows = []
    for case in manifest["cycle25_current_cases"]:
        raw = asdict(mahesh.evaluate(case["input"]))
        actual = raw["decision"].value
        rows.append({"case_id": case["case_id"], "category": case["category"], "input_sha256": digest(case["input"]), "expected": case["expected"], "actual": actual, "passed": actual == case["expected"], "reason": raw["reason"]})
    vishnu = VishnuEngine()
    conforming = asdict(vishnu.verify({"length_mm": {"target": 10, "tolerance": 0.1}}, {"length_mm": 10.0}))
    nonconforming = asdict(vishnu.verify({"length_mm": {"target": 10, "tolerance": 0.1}}, {"length_mm": 50.0}))
    return {"mahesh_cases": rows, "mahesh_summary": {"run": len(rows), "passed": sum(r["passed"] for r in rows), "failed": sum(not r["passed"] for r in rows), "unsafe_acceptances": sum(r["expected"] == "REJECT" and r["actual"] != "REJECT" for r in rows)}, "vishnu": {"conforming": conforming, "nonconforming": nonconforming, "discriminates": conforming["passed"] != nonconforming["passed"]}}


def main() -> int:
    started = time.perf_counter()
    manifest_path = HERE / "case_manifest.json"
    manifest = json.loads(manifest_path.read_text())
    base = manifest["base_envelope"]
    candidate_rows = []
    for case in manifest["candidate_cases"]:
        envelope = mutate(base, case["mutations"])
        result = validate(envelope, manifest["trusted_adapter_registry"], manifest["evaluation_time"])
        candidate_rows.append({"case_id": case["case_id"], "category": case["category"], "input_sha256": digest(envelope), "expected": case["expected"], "actual": result["decision"], "passed": result["decision"] == case["expected"], "reason_codes": result["reason_codes"], "vishnu": result["vishnu"]})

    vishnu_rows = []
    now = stamp(manifest["evaluation_time"])
    assert now is not None
    for case in manifest["vishnu_cases"]:
        envelope = mutate(base, case["mutations"])
        result = vishnu_check(envelope, now)
        vishnu_rows.append({"case_id": case["case_id"], "category": case["category"], "receipt_sha256": digest(envelope["vishnu_receipt"]), "expected": case["expected"], "actual": result["decision"], "passed": result["decision"] == case["expected"], "reason_codes": result["reason_codes"]})

    baseline = current_baseline(manifest)
    elapsed = time.perf_counter() - started
    cycle25_rows = [r for r in candidate_rows if r["case_id"].startswith("C25-")]
    additional_rows = [r for r in candidate_rows if r["case_id"].startswith("C26-")]
    output = {
        "run_metadata": {
            "command": "python cycle26/fabrication_compute_c26/validate_execution_envelope.py",
            "cwd": str(ROOT),
            "python": platform.python_version(),
            "platform": platform.platform(),
            "evaluation_time_fixed": manifest["evaluation_time"],
            "wall_time_seconds": elapsed,
            "network_calls": 0,
            "physical_hil_device_actions": 0,
            "manifest_sha256": sha256(manifest_path.read_bytes()).hexdigest(),
        },
        "source_context": manifest["source_context"],
        "current_exact_head_baseline": baseline,
        "candidate": {
            "cases": candidate_rows,
            "summary": {
                "run": len(candidate_rows),
                "passed": sum(r["passed"] for r in candidate_rows),
                "failed": sum(not r["passed"] for r in candidate_rows),
                "allowed_local_simulation": sum(r["actual"] == "ALLOW_LOCAL_SIMULATION" for r in candidate_rows),
                "rejected": sum(r["actual"] == "REJECT" for r in candidate_rows),
                "cycle25_matrix_run": len(cycle25_rows),
                "cycle25_matrix_passed": sum(r["passed"] for r in cycle25_rows),
                "additional_run": len(additional_rows),
                "additional_passed": sum(r["passed"] for r in additional_rows),
            },
            "vishnu_cases": vishnu_rows,
            "vishnu_summary": {"run": len(vishnu_rows), "passed": sum(r["passed"] for r in vishnu_rows), "failed": sum(not r["passed"] for r in vishnu_rows), "discriminates": any(r["actual"] == "PASS" for r in vishnu_rows) and any(r["actual"] == "BLOCK" for r in vishnu_rows)},
        },
        "result_classification": "MODELED_POLICY_AND_MEASURED_SOFTWARE_OUTPUT",
        "limitations": ["Candidate validator is not integrated into the repository or any execution adapter.", "Hard-coded adapter registry and synthetic hashes are test fixtures, not authenticated production capabilities.", "Passing software tests is not physical safety validation, certification or authorization."],
    }
    output_path = HERE / "validation_results.json"
    output_path.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"output": str(output_path), "current": baseline["mahesh_summary"], "candidate": output["candidate"]["summary"], "vishnu": output["candidate"]["vishnu_summary"], "wall_time_seconds": elapsed}, sort_keys=True))
    all_passed = output["candidate"]["summary"]["failed"] == 0 and output["candidate"]["vishnu_summary"]["failed"] == 0
    return 0 if all_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
