#!/usr/bin/env python3
"""Deterministic, standard-library checks for the Cycle 28 candidate contract.

This is an executable candidate-behaviour harness, not Project-Om integration,
an RFC 8785 conformance certificate, a durable production-store proof, or CI.
"""

from __future__ import annotations

import copy
import hashlib
import json
import os
import re
import sqlite3
import tempfile
import threading
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import Any, Callable


ROOT = Path(__file__).resolve().parent
SCHEMA_PATH = ROOT / "benchmark_receipt_v0.1.schema.json"
CONTRACT_PATH = ROOT / "execution_reproducibility_contract_v0.1.json"
DECIMAL_RE = re.compile(r"^(?:0|-?(?:(?:[1-9][0-9]*)(?:\.[0-9]*[1-9])?|0\.[0-9]*[1-9]))$")
UTC_RE = re.compile(
    r"^[0-9]{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12][0-9]|3[01])"
    r"T(?:[01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9]\.[0-9]{6}Z$"
)
SAFE_INTEGER = 9_007_199_254_740_991


class ValidationError(ValueError):
    pass


def reject_duplicate_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValidationError(f"duplicate JSON member: {key}")
        result[key] = value
    return result


def reject_float(value: str) -> Any:
    raise ValidationError(f"JSON float prohibited by v0.1 profile: {value}")


def reject_constant(value: str) -> Any:
    raise ValidationError(f"nonfinite JSON value prohibited: {value}")


def assert_unicode_scalar(value: str) -> None:
    for char in value:
        if 0xD800 <= ord(char) <= 0xDFFF:
            raise ValidationError("lone surrogate prohibited")


def strict_loads(raw: bytes) -> Any:
    if raw.startswith(b"\xef\xbb\xbf"):
        raise ValidationError("UTF-8 BOM prohibited")
    text = raw.decode("utf-8", errors="strict")
    parsed = json.loads(
        text,
        object_pairs_hook=reject_duplicate_pairs,
        parse_float=reject_float,
        parse_constant=reject_constant,
    )
    walk_profile(parsed)
    return parsed


def walk_profile(value: Any) -> None:
    if value is None or isinstance(value, bool):
        return
    if isinstance(value, int):
        if abs(value) > SAFE_INTEGER:
            raise ValidationError("integer exceeds I-JSON safe range")
        return
    if isinstance(value, float):
        raise ValidationError("JSON floats prohibited")
    if isinstance(value, str):
        assert_unicode_scalar(value)
        return
    if isinstance(value, list):
        for item in value:
            walk_profile(item)
        return
    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str):
                raise ValidationError("object member name is not a string")
            assert_unicode_scalar(key)
            walk_profile(item)
        return
    raise ValidationError(f"unsupported JSON type: {type(value).__name__}")


def utf16_key(value: str) -> bytes:
    assert_unicode_scalar(value)
    return value.encode("utf-16-be")


def jcs_profile_bytes(value: Any) -> bytes:
    """Canonicalize the deliberately restricted no-float v0.1 value domain."""
    walk_profile(value)
    if value is None:
        return b"null"
    if value is True:
        return b"true"
    if value is False:
        return b"false"
    if isinstance(value, int):
        return str(value).encode("ascii")
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    if isinstance(value, list):
        return b"[" + b",".join(jcs_profile_bytes(item) for item in value) + b"]"
    if isinstance(value, dict):
        members = []
        for key in sorted(value, key=utf16_key):
            members.append(jcs_profile_bytes(key) + b":" + jcs_profile_bytes(value[key]))
        return b"{" + b",".join(members) + b"}"
    raise ValidationError("unreachable")


def digest(value: Any) -> str:
    return hashlib.sha256(jcs_profile_bytes(value)).hexdigest()


def local_refs(schema: Any) -> tuple[set[str], set[str]]:
    refs: set[str] = set()
    defined = {f"#/$defs/{key}" for key in schema.get("$defs", {})}

    def visit(node: Any) -> None:
        if isinstance(node, dict):
            if "$ref" in node and isinstance(node["$ref"], str) and node["$ref"].startswith("#"):
                refs.add(node["$ref"])
            for item in node.values():
                visit(item)
        elif isinstance(node, list):
            for item in node:
                visit(item)

    visit(schema)
    return refs, defined


def schema_shape_errors(schema: Any) -> list[str]:
    errors: list[str] = []

    def visit(node: Any, path: str) -> None:
        if isinstance(node, dict):
            if node.get("type") == "object":
                if node.get("additionalProperties") is not False:
                    errors.append(f"open object at {path}")
                properties = node.get("properties", {})
                for required in node.get("required", []):
                    if required not in properties:
                        errors.append(f"required property {required} undeclared at {path}")
            for key, item in node.items():
                visit(item, f"{path}/{key}")
        elif isinstance(node, list):
            for index, item in enumerate(node):
                visit(item, f"{path}/{index}")

    visit(schema, "#")
    return errors


def validate_timestamp(value: str) -> None:
    if not UTC_RE.fullmatch(value):
        raise ValidationError("timestamp violates UTC-Z microsecond profile")
    try:
        datetime.strptime(value, "%Y-%m-%dT%H:%M:%S.%fZ")
    except ValueError as exc:
        raise ValidationError("invalid calendar timestamp") from exc


def decimal_value(value: str) -> Decimal:
    if not isinstance(value, str) or not DECIMAL_RE.fullmatch(value):
        raise ValidationError(f"noncanonical decimal: {value!r}")
    return Decimal(value)


def require_unique(items: list[dict[str, Any]], key: str) -> set[str]:
    values = [item[key] for item in items]
    if len(values) != len(set(values)):
        raise ValidationError(f"duplicate {key}")
    return set(values)


def validate_manifest(manifest: dict[str, Any]) -> None:
    if manifest.get("document_type") != "benchmark_manifest":
        raise ValidationError("not a manifest")
    task = manifest["task"]
    if task["physical_scope"] != "digital_only" or task["physical_execution_authorized"] is not False:
        raise ValidationError("physical scope prohibited")
    repo = manifest["repository"]
    oid_len = 40 if repo["native_object_format"] == "sha1" else 64
    if len(repo["commit_oid"]) != oid_len or len(repo["tree_oid"]) != oid_len:
        raise ValidationError("Git OID length does not match object format")
    validate_timestamp(repo["clean_worktree_witness"]["verified_at_utc"])

    artifacts = manifest["artifacts"]
    artifact_ids = require_unique(artifacts, "artifact_id")
    for artifact in artifacts:
        if not re.fullmatch(r"[0-9a-f]{64}", artifact["sha256"]):
            raise ValidationError("invalid artifact SHA-256")
        if artifact["retrieved_at_utc"] is not None:
            validate_timestamp(artifact["retrieved_at_utc"])

    require_unique(manifest["tools"], "tool_id")
    role_by_id = {item["artifact_id"]: item["role"] for item in artifacts}
    for tool in manifest["tools"]:
        for field, role in (("executable_artifact_id", "executable"), ("dependency_lock_artifact_id", "dependency_lock")):
            ref = tool[field]
            if ref not in artifact_ids or role_by_id[ref] != role:
                raise ValidationError(f"tool {field} role/reference mismatch")
        config = tool["configuration_artifact_id"]
        if config is not None and (config not in artifact_ids or role_by_id[config] != "configuration"):
            raise ValidationError("tool configuration role/reference mismatch")

    runtime = manifest["runtime"]
    deterministic = manifest["determinism"]
    for field in ("thread_count", "numeric_mode", "rounding_mode", "locale", "timezone", "network_policy"):
        if runtime[field] != deterministic[field]:
            raise ValidationError(f"runtime/determinism mismatch: {field}")
    if deterministic["seed_policy"] == "fixed" and deterministic["seed_value"] is None:
        raise ValidationError("fixed seed missing")
    if deterministic["seed_policy"] == "not_applicable" and deterministic["seed_value"] is not None:
        raise ValidationError("inapplicable seed must be null")

    uncertainty_models = manifest["uncertainty_models"]
    uncertainty_ids = require_unique(uncertainty_models, "model_id")
    uncertainty_units: dict[str, str] = {}
    for model in uncertainty_models:
        uncertainty_units[model["model_id"]] = model["unit"]
        component_ids = require_unique(model["components"], "component_id")
        for component in model["components"]:
            if decimal_value(component["standard_uncertainty"]) < 0:
                raise ValidationError("negative standard uncertainty")
        for term in model["covariance_terms"]:
            if term["left_component_id"] not in component_ids or term["right_component_id"] not in component_ids:
                raise ValidationError("covariance references missing component")
            decimal_value(term["covariance"])
        if not model["measurement_model"].strip() or not model["propagation_method"].strip():
            raise ValidationError("uncertainty propagation missing")
        if decimal_value(model["combined_standard_uncertainty"]) < 0:
            raise ValidationError("negative combined uncertainty")
        coverage = model["coverage_factor"]
        expanded = model["expanded_uncertainty"]
        if (coverage is None) != (expanded is None):
            raise ValidationError("coverage and expanded uncertainty must be paired")
        if coverage is not None and (decimal_value(coverage) <= 0 or decimal_value(expanded) < 0):
            raise ValidationError("invalid expanded uncertainty")

    require_unique(manifest["expected_results"], "result_id")
    for expected in manifest["expected_results"]:
        shape = expected["expected"]
        tolerance = expected["tolerance"]
        kind = shape["kind"]
        if kind == "exact":
            target = decimal_value(shape["value"])
            if set(shape) != {"kind", "value"}:
                raise ValidationError("invalid exact expected shape")
            if tolerance["kind"] == "interval_absolute":
                raise ValidationError("interval tolerance used with exact expected")
            if tolerance["kind"] == "relative" and target == 0:
                raise ValidationError("relative tolerance at zero prohibited")
        elif kind == "interval":
            if set(shape) != {"kind", "lower", "upper"}:
                raise ValidationError("invalid interval expected shape")
            lower, upper = decimal_value(shape["lower"]), decimal_value(shape["upper"])
            if lower > upper:
                raise ValidationError("interval lower exceeds upper")
            if tolerance["kind"] != "interval_absolute":
                raise ValidationError("interval requires interval_absolute tolerance")
        else:
            raise ValidationError("unknown expected kind")
        if tolerance["kind"] in {"absolute", "relative", "interval_absolute"}:
            if set(tolerance) != {"kind", "value"} or decimal_value(tolerance["value"]) < 0:
                raise ValidationError("invalid tolerance")
        elif tolerance["kind"] == "exact":
            if set(tolerance) != {"kind"}:
                raise ValidationError("exact tolerance has extra fields")
        elif tolerance["kind"] == "ulp":
            required = {"kind", "max_ulps", "binary_format", "rounding_mode", "algorithm_profile"}
            if set(tolerance) != required or tolerance["max_ulps"] < 0:
                raise ValidationError("incomplete ULP profile")
        else:
            raise ValidationError("unknown tolerance kind")
        uncertainty_id = expected["uncertainty_model_id"]
        if expected["quantity_kind"] == "deterministic" and uncertainty_id is not None:
            raise ValidationError("deterministic result linked to measurement uncertainty")
        if expected["quantity_kind"] != "deterministic":
            if uncertainty_id not in uncertainty_ids:
                raise ValidationError("linked uncertainty model missing")
            if uncertainty_units[uncertainty_id] != expected["unit"]:
                raise ValidationError("uncertainty unit mismatch")


def evaluate(expected: dict[str, Any], observed_text: str) -> bool:
    observed = decimal_value(observed_text)
    shape, tolerance = expected["expected"], expected["tolerance"]
    if shape["kind"] == "exact":
        target = decimal_value(shape["value"])
        if tolerance["kind"] == "exact":
            return observed == target
        if tolerance["kind"] == "absolute":
            return abs(observed - target) <= decimal_value(tolerance["value"])
        if tolerance["kind"] == "relative":
            return target != 0 and abs(observed - target) <= decimal_value(tolerance["value"]) * abs(target)
        raise ValidationError("ULP execution is profile-specific and not implemented in this bounded harness")
    lower, upper = decimal_value(shape["lower"]), decimal_value(shape["upper"])
    tau = decimal_value(tolerance["value"])
    return lower - tau <= observed <= upper + tau


def validate_receipt(manifest: dict[str, Any], receipt: dict[str, Any], authenticated_externally: bool = False) -> tuple[str, str]:
    validate_manifest(manifest)
    if receipt["manifest_sha256"] != digest(manifest):
        raise ValidationError("manifest digest mismatch")
    witness = receipt["lifecycle_witness"]
    if witness["committed_revision"] != witness["expected_revision"] + 1:
        raise ValidationError("revision did not advance exactly once")
    validate_timestamp(witness["started_at_utc"])
    validate_timestamp(witness["finished_at_utc"])
    if witness["finished_at_utc"] < witness["started_at_utc"]:
        raise ValidationError("negative duration")
    status = receipt["status"]
    if status == "completed":
        if receipt["error"] is not None or not receipt["observed_artifacts"] or not receipt["observed_results"]:
            raise ValidationError("invalid completed receipt shape")
    else:
        if receipt["error"] is None or not receipt["error"]["message"].strip():
            raise ValidationError("terminal error required")

    expected_outputs = {
        (item["artifact_id"], item["media_type"], item["byte_length"], item["sha256"])
        for item in manifest["artifacts"] if item["role"] == "output"
    }
    observed_outputs = {
        (item["artifact_id"], item["media_type"], item["byte_length"], item["sha256"])
        for item in receipt["observed_artifacts"] if item["role"] == "output"
    }
    if status == "completed" and observed_outputs != expected_outputs:
        raise ValidationError("output binding set mismatch")

    by_id = {item["result_id"]: item for item in manifest["expected_results"]}
    observed_ids = require_unique(receipt["observed_results"], "result_id")
    if status == "completed" and observed_ids != set(by_id):
        raise ValidationError("result binding set mismatch")
    for result in receipt["observed_results"]:
        expected = by_id[result["result_id"]]
        if result["unit"] != expected["unit"]:
            raise ValidationError("result unit mismatch")
        actual = evaluate(expected, result["observed"])
        if actual != result["passed"] or result["rule_applied"] != expected["tolerance"]["kind"]:
            raise ValidationError("result assessment mismatch")
        if not actual:
            raise ValidationError("predeclared tolerance failed")

    authenticated = receipt["authenticated_provenance"]
    if authenticated is None:
        vishnu = "VISHNU-VALID-SELF-ASSERTED"
    elif authenticated_externally:
        vishnu = "VISHNU-VALID-AUTHENTICATED"
    else:
        raise ValidationError("claimed authentication lacks external trust verification")
    if receipt["vishnu_outcome"] != vishnu:
        raise ValidationError("Vishnu outcome mismatch")
    if receipt["mahesh_outcome"] != "MAHESH-DIGITAL-ONLY":
        raise ValidationError("Mahesh must remain digital-only for valid Phase 1 receipt")
    return vishnu, "MAHESH-DIGITAL-ONLY"


def fixture_manifest() -> dict[str, Any]:
    zeros = "0" * 64
    return {
        "document_type": "benchmark_manifest",
        "contract_version": "0.1.0-candidate",
        "predicate_type": "urn:project-om:predicate:benchmark-manifest:0.1",
        "manifest_id": "manifest-SC28",
        "task": {
            "task_id": "phase1-initial/scientific_computing::synthesizer",
            "team_id": "scientific_computing",
            "role": "synthesizer",
            "question": "deterministic digital reference",
            "physical_scope": "digital_only",
            "physical_execution_authorized": False,
        },
        "repository": {
            "repository_uri": "https://github.com/dev091/Project-Om",
            "native_object_format": "sha1",
            "commit_oid": "7ff36f13825f40adbd424b4e1eaa691b32e1b982",
            "tree_oid": "1" * 40,
            "tree_snapshot_sha256": "2" * 64,
            "clean_worktree_witness": {"asserted_clean": True, "verifier": "candidate-fixture", "verified_at_utc": "2026-09-11T11:57:30.000000Z"},
        },
        "artifacts": [
            {"artifact_id": "input-1", "role": "input", "media_type": "application/json", "byte_length": 2, "sha256": zeros, "locator": "urn:fixture:input", "retrieved_at_utc": None},
            {"artifact_id": "output-1", "role": "output", "media_type": "application/json", "byte_length": 2, "sha256": "1" * 64, "locator": "urn:fixture:output", "retrieved_at_utc": None},
            {"artifact_id": "exe-1", "role": "executable", "media_type": "application/octet-stream", "byte_length": 1, "sha256": "2" * 64, "locator": "urn:fixture:exe", "retrieved_at_utc": None},
            {"artifact_id": "lock-1", "role": "dependency_lock", "media_type": "text/plain", "byte_length": 1, "sha256": "3" * 64, "locator": "urn:fixture:lock", "retrieved_at_utc": None},
        ],
        "tools": [{"tool_id": "tool-1", "name": "fixture", "version": "1", "executable_artifact_id": "exe-1", "dependency_lock_artifact_id": "lock-1", "configuration_artifact_id": None}],
        "runtime": {"runtime_id": "runtime-1", "os": "linux", "architecture": "x86_64", "language_runtime": "python-3.12", "container_image_digest": None, "hardware_class": "cpu", "cpu_count": 1, "thread_count": 1, "numeric_mode": "decimal", "rounding_mode": "ROUND_HALF_EVEN", "locale": "C", "timezone": "UTC", "selected_environment": [], "network_policy": "disabled"},
        "determinism": {"seed_policy": "not_applicable", "seed_value": None, "thread_count": 1, "numeric_mode": "decimal", "rounding_mode": "ROUND_HALF_EVEN", "locale": "C", "timezone": "UTC", "network_policy": "disabled"},
        "expected_results": [{"result_id": "result-1", "quantity_kind": "deterministic", "unit": "1", "expected": {"kind": "exact", "value": "1"}, "tolerance": {"kind": "absolute", "value": "0.01"}, "uncertainty_model_id": None}],
        "uncertainty_models": [],
    }


def fixture_receipt(manifest: dict[str, Any]) -> dict[str, Any]:
    output = copy.deepcopy(next(item for item in manifest["artifacts"] if item["role"] == "output"))
    return {
        "document_type": "benchmark_receipt",
        "contract_version": "0.1.0-candidate",
        "predicate_type": "urn:project-om:predicate:execution-receipt:0.1",
        "receipt_id": "receipt-SC28",
        "manifest_sha256": digest(manifest),
        "status": "completed",
        "lifecycle_witness": {"attempt_id": "attempt-1", "run_id": "20260911T115730Z-scicomp-synth", "runtime_id": "runtime-1", "lease_id": "lease-1", "owner_id": "owner-1", "expected_revision": 4, "committed_revision": 5, "fencing_token": 3, "transaction_id": "tx-5", "event_log_sha256": "4" * 64, "started_at_utc": "2026-09-11T11:57:30.000000Z", "finished_at_utc": "2026-09-11T11:57:31.000000Z"},
        "observed_artifacts": [output],
        "observed_results": [{"result_id": "result-1", "observed": "1.01", "unit": "1", "passed": True, "rule_applied": "absolute"}],
        "error": None,
        "self_asserted_provenance": {"claimant": "candidate-harness", "execution_reference": "/root/scicomp_synth_c28", "claimed_at_utc": "2026-09-11T11:57:31.000000Z"},
        "authenticated_provenance": None,
        "vishnu_outcome": "VISHNU-VALID-SELF-ASSERTED",
        "mahesh_outcome": "MAHESH-DIGITAL-ONLY",
    }


def expect_reject(fn: Callable[[], Any]) -> None:
    try:
        fn()
    except (ValidationError, UnicodeDecodeError, json.JSONDecodeError):
        return
    raise AssertionError("expected rejection")


def sqlite_lifecycle_probe() -> dict[str, Any]:
    with tempfile.TemporaryDirectory() as directory:
        db = os.path.join(directory, "cas.sqlite3")
        conn = sqlite3.connect(db)
        conn.executescript(
            """
            PRAGMA journal_mode=WAL;
            CREATE TABLE tasks(task_id TEXT PRIMARY KEY, state TEXT NOT NULL, revision INTEGER NOT NULL, fencing INTEGER NOT NULL, attempt_id TEXT);
            CREATE TABLE events(event_id TEXT PRIMARY KEY, task_id TEXT NOT NULL, revision INTEGER NOT NULL, kind TEXT NOT NULL, UNIQUE(task_id, revision));
            INSERT INTO tasks VALUES ('task-1','queued',0,0,NULL);
            """
        )
        conn.close()
        barrier = threading.Barrier(8)
        outcomes: list[bool] = []
        lock = threading.Lock()

        def claim(index: int) -> None:
            local = sqlite3.connect(db, timeout=10, isolation_level=None)
            barrier.wait()
            local.execute("BEGIN IMMEDIATE")
            cur = local.execute(
                "UPDATE tasks SET state='running',revision=1,fencing=1,attempt_id=? WHERE task_id='task-1' AND state='queued' AND revision=0 AND fencing=0",
                (f"attempt-{index}",),
            )
            success = cur.rowcount == 1
            if success:
                local.execute("INSERT INTO events VALUES (?,?,?,?)", (f"claim-{index}", "task-1", 1, "CLAIMED"))
            local.commit()
            local.close()
            with lock:
                outcomes.append(success)

        threads = [threading.Thread(target=claim, args=(index,)) for index in range(8)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        if outcomes.count(True) != 1 or outcomes.count(False) != 7:
            raise AssertionError(f"unexpected CAS outcomes: {outcomes}")

        conn = sqlite3.connect(db, isolation_level=None)
        conn.execute("BEGIN IMMEDIATE")
        assert conn.execute("UPDATE tasks SET state='interrupted',revision=2,fencing=2 WHERE task_id='task-1' AND state='running' AND revision=1 AND fencing=1").rowcount == 1
        conn.execute("INSERT INTO events VALUES ('reap-1','task-1',2,'LEASE_EXPIRED')")
        conn.commit()
        conn.execute("BEGIN IMMEDIATE")
        assert conn.execute("UPDATE tasks SET state='queued',revision=3 WHERE task_id='task-1' AND state='interrupted' AND revision=2 AND fencing=2").rowcount == 1
        conn.execute("INSERT INTO events VALUES ('requeue-1','task-1',3,'REQUEUED')")
        conn.commit()
        conn.execute("BEGIN IMMEDIATE")
        assert conn.execute("UPDATE tasks SET state='running',revision=4,fencing=3,attempt_id='attempt-new' WHERE task_id='task-1' AND state='queued' AND revision=3 AND fencing=2").rowcount == 1
        conn.execute("INSERT INTO events VALUES ('claim-new','task-1',4,'CLAIMED')")
        conn.commit()
        conn.execute("BEGIN IMMEDIATE")
        stale_rows = conn.execute("UPDATE tasks SET state='completed',revision=2 WHERE task_id='task-1' AND state='running' AND revision=1 AND fencing=1").rowcount
        conn.rollback()
        conn.execute("BEGIN IMMEDIATE")
        current_rows = conn.execute("UPDATE tasks SET state='completed',revision=5 WHERE task_id='task-1' AND state='running' AND revision=4 AND fencing=3").rowcount
        if current_rows == 1:
            conn.execute("INSERT INTO events VALUES ('complete-new','task-1',5,'COMPLETED')")
        conn.commit()
        final = conn.execute("SELECT state,revision,fencing FROM tasks WHERE task_id='task-1'").fetchone()
        event_count = conn.execute("SELECT COUNT(*) FROM events").fetchone()[0]
        conn.close()
        if stale_rows != 0 or current_rows != 1 or final != ("completed", 5, 3) or event_count != 5:
            raise AssertionError("fencing/recovery probe failed")
        return {"claim_successes": 1, "claim_conflicts": 7, "stale_completion_rows": 0, "current_completion_rows": 1, "final_state": "completed", "final_revision": 5, "event_count": 5}


def integration_probe() -> dict[str, Any]:
    project_root = ROOT.parents[1] / "Project-Om"
    needles = {CONTRACT_PATH.name, SCHEMA_PATH.name, "OM-SC-EXECUTION-REPRODUCIBILITY-v0.1"}
    references: list[str] = []
    for path in project_root.rglob("*.py"):
        text = path.read_text(encoding="utf-8", errors="replace")
        if any(needle in text for needle in needles):
            references.append(str(path.relative_to(project_root)))
    if references:
        raise AssertionError(f"candidate unexpectedly referenced by repository source: {references}")
    return {"project_source_exists": (project_root / "src").is_dir(), "candidate_reference_count": 0}


def run() -> dict[str, Any]:
    contract = strict_loads(CONTRACT_PATH.read_bytes())
    schema = strict_loads(SCHEMA_PATH.read_bytes())
    manifest = fixture_manifest()
    receipt = fixture_receipt(manifest)
    cases: list[dict[str, Any]] = []

    def case(case_id: str, area: str, fn: Callable[[], Any], expected: str = "pass") -> None:
        try:
            detail = fn()
            cases.append({"id": case_id, "area": area, "expected": expected, "observed": "pass", "passed": True, "detail": detail})
        except Exception as exc:  # evidence capture; never hides failures
            cases.append({"id": case_id, "area": area, "expected": expected, "observed": "fail", "passed": False, "detail": f"{type(exc).__name__}: {exc}"})

    case("SC28-CAND-001", "json-syntax", lambda: {"contract": contract["contract_id"], "schema": schema["$id"]})
    case("SC28-CAND-002", "local-schema-refs", lambda: (lambda x: x if not x else (_ for _ in ()).throw(AssertionError(x)))(sorted(local_refs(schema)[0] - local_refs(schema)[1])))
    case("SC28-CAND-003", "recursive-predicate-closure", lambda: (lambda x: len(schema["$defs"]) if not x else (_ for _ in ()).throw(AssertionError(x)))(schema_shape_errors(schema)))
    case("SC28-CAND-004", "lifecycle-shape", lambda: {"states": len(contract["lifecycle"]["states"]), "transitions": len(contract["lifecycle"]["transitions"]), "unique": len({t["id"] for t in contract["lifecycle"]["transitions"]}) == 8})
    case("SC28-CAND-005", "duplicate-json-members", lambda: expect_reject(lambda: strict_loads(b'{"a":1,"a":2}')))
    case("SC28-CAND-006", "numeric-ingestion", lambda: [expect_reject(lambda raw=raw: strict_loads(raw)) for raw in (b'{"x":1.0}', b'{"x":NaN}', b'{"x":9007199254740992}')])
    case("SC28-CAND-007", "encoding-ingestion", lambda: [expect_reject(lambda raw=raw: strict_loads(raw)) for raw in (b'\xef\xbb\xbf{}', b'{"x":"\\ud800"}')])
    case("SC28-CAND-008", "member-reorder", lambda: digest({"b": 2, "a": 1}) == digest({"a": 1, "b": 2}))
    case("SC28-CAND-009", "unicode-no-normalization", lambda: digest({"x": "é"}) != digest({"x": "e\u0301"}))
    case("SC28-CAND-010", "utf16-member-order", lambda: jcs_profile_bytes({"\ue000": 1, "\U00010000": 2}).decode("utf-8") == '{"𐀀":2,"":1}')
    case("SC28-CAND-011", "decimal-alias-rejection", lambda: [expect_reject(lambda value=value: decimal_value(value)) for value in ("1.0", "01", "+1", "-0", "1e0")])
    case("SC28-CAND-012", "timestamp-calendar", lambda: expect_reject(lambda: validate_timestamp("2026-02-30T00:00:00.000000Z")))
    case("SC28-CAND-013", "valid-manifest", lambda: validate_manifest(copy.deepcopy(manifest)))
    case("SC28-CAND-014", "interval-order", lambda: (lambda bad: expect_reject(lambda: validate_manifest(bad)))(mutate_interval(manifest)))
    case("SC28-CAND-015", "relative-zero", lambda: (lambda bad: expect_reject(lambda: validate_manifest(bad)))(mutate_relative_zero(manifest)))
    case("SC28-CAND-016", "uncertainty-link", lambda: (lambda bad: expect_reject(lambda: validate_manifest(bad)))(mutate_missing_uncertainty(manifest)))
    case("SC28-CAND-017", "valid-self-asserted-receipt", lambda: validate_receipt(copy.deepcopy(manifest), copy.deepcopy(receipt)))
    case("SC28-CAND-018", "output-substitution", lambda: (lambda bad: expect_reject(lambda: validate_receipt(manifest, bad)))(mutate_output(receipt)))
    case("SC28-CAND-019", "assessment-tamper", lambda: (lambda bad: expect_reject(lambda: validate_receipt(manifest, bad)))(mutate_assessment(receipt)))
    case("SC28-CAND-020", "authentication-promotion", lambda: (lambda bad: expect_reject(lambda: validate_receipt(manifest, bad, authenticated_externally=False)))(mutate_auth(receipt)))
    case("SC28-CAND-021", "physical-escalation", lambda: (lambda bad: expect_reject(lambda: validate_manifest(bad)))(mutate_physical(manifest)))
    case("SC28-CAND-022", "sqlite-cas-fencing-model", sqlite_lifecycle_probe)
    case("SC28-CAND-023", "integration-boundary", integration_probe)

    blocked = [
        {"id": "SC28-BLOCK-001", "area": "draft-2020-12-validator", "reason": "jsonschema/Ajv unavailable; meta-schema and Format-Assertion not executed"},
        {"id": "SC28-BLOCK-002", "area": "full-rfc8785-conformance", "reason": "no independent RFC 8785 package or second runtime; harness covers the restricted no-float profile only"},
        {"id": "SC28-BLOCK-003", "area": "durable-production-backend", "reason": "SQLite probe models CAS/fencing locally; Project-Om has no integrated durable adapter or backend race suite"},
        {"id": "SC28-BLOCK-004", "area": "authenticated-provenance", "reason": "no trust root, signer-builder policy, DSSE/in-toto bundle, or external verifier"},
    ]
    passed = sum(item["passed"] and item["detail"] is not False for item in cases)
    failed = len(cases) - passed
    for item in cases:
        if item["detail"] is False and item["passed"]:
            item["passed"] = False
            item["observed"] = "fail"
    passed = sum(item["passed"] for item in cases)
    failed = len(cases) - passed
    return {
        "schema_version": "1.0.0",
        "run_id": "20260911T115730Z-scicomp-synth",
        "execution_reference": "/root/scicomp_synth_c28",
        "scope": "candidate behavior only; no Project-Om integration or scientific execution",
        "counts": {"total": len(cases), "passed": passed, "failed": failed, "blocked": len(blocked)},
        "cases": cases,
        "blocked_checks": blocked,
        "gate": {"vishnu_contract_freeze": "REJECT", "mahesh": "DIGITAL_ONLY", "phase1": "IN_PROGRESS"},
    }


def mutate_interval(manifest: dict[str, Any]) -> dict[str, Any]:
    bad = copy.deepcopy(manifest)
    bad["expected_results"][0]["expected"] = {"kind": "interval", "lower": "2", "upper": "1"}
    bad["expected_results"][0]["tolerance"] = {"kind": "interval_absolute", "value": "0"}
    return bad


def mutate_relative_zero(manifest: dict[str, Any]) -> dict[str, Any]:
    bad = copy.deepcopy(manifest)
    bad["expected_results"][0]["expected"] = {"kind": "exact", "value": "0"}
    bad["expected_results"][0]["tolerance"] = {"kind": "relative", "value": "0.01"}
    return bad


def mutate_missing_uncertainty(manifest: dict[str, Any]) -> dict[str, Any]:
    bad = copy.deepcopy(manifest)
    bad["expected_results"][0]["quantity_kind"] = "measured"
    bad["expected_results"][0]["uncertainty_model_id"] = "missing-model"
    return bad


def mutate_output(receipt: dict[str, Any]) -> dict[str, Any]:
    bad = copy.deepcopy(receipt)
    bad["observed_artifacts"][0]["sha256"] = "f" * 64
    return bad


def mutate_assessment(receipt: dict[str, Any]) -> dict[str, Any]:
    bad = copy.deepcopy(receipt)
    bad["observed_results"][0]["passed"] = False
    return bad


def mutate_auth(receipt: dict[str, Any]) -> dict[str, Any]:
    bad = copy.deepcopy(receipt)
    bad["authenticated_provenance"] = {
        "predicate_type": "urn:project-om:predicate:execution-receipt:0.1",
        "bundle_artifact_id": "fake-bundle",
        "verifier": "self",
        "trust_policy_id": "none",
        "verified_at_utc": "2026-09-11T11:57:31.000000Z",
        "verified": True,
    }
    bad["vishnu_outcome"] = "VISHNU-VALID-AUTHENTICATED"
    return bad


def mutate_physical(manifest: dict[str, Any]) -> dict[str, Any]:
    bad = copy.deepcopy(manifest)
    bad["task"]["physical_scope"] = "physical"
    bad["task"]["physical_execution_authorized"] = True
    return bad


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, ensure_ascii=False, sort_keys=True))
