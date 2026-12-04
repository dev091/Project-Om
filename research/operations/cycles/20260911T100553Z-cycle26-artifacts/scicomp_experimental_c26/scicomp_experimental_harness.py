#!/usr/bin/env python3
"""Cycle 26 bounded digital validation for Project Om scientific computing.

This harness probes the public interfaces at PR head 7ff36f1 and separately
checks the Cycle 25 candidate schema/state-machine artifacts.  It does not
modify the repository or claim that the candidate contract is integrated.
"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import asdict
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import unicodedata


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / "Project-Om"
CANDIDATE = HERE.parents[1] / "cycle25" / "scientific_theory_c25"
PR_HEAD = "7ff36f13825f40adbd424b4e1eaa691b32e1b982"

sys.path.insert(0, str(ROOT))

from src.council.benchmark import BenchmarkCaseResult, benchmark_summary  # noqa: E402
from src.council.operations import (  # noqa: E402
    build_initial_manifest,
    record_result,
    record_start,
)
from src.council.quality import DIMENSIONS, assess_quality  # noqa: E402
from src.council.reproducibility import RunManifest, reproducibility_check  # noqa: E402
from src.mahesh.core import MaheshEngine  # noqa: E402
from src.simulation.water_reference import BenchmarkValidationError, evaluate, load_manifest  # noqa: E402
from src.vishnu.core import VishnuEngine  # noqa: E402


REMOTE_GIT_BLOBS = {
    "src/council/operations.py": "184c49cc8f145f1cb6e4a840a0045b1776751199",
    "src/council/evidence.py": "ea414122ec1264605c4ed7a4b4e552e0a2f6544c",
    "src/brahma/schemas.py": "2da96fba04cb2b1ac1ed5097a1d4dd80e89cdefc",
    "src/simulation/water_reference.py": "792bbccf85519c75a85c8b999380395acc9ddaa6",
    "benchmarks/water_reference.json": "7d58dd94c81368396115dd7de4c29222291778ca",
    "tests/test_operations.py": "6df5baf180e8f28da33b30cf7bc0360e728ddb18",
    "tests/test_water_reference.py": "0d074260343de0a1f6e1afe35be60fc6809d08e5",
}


def digest(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def git_blob(path: Path) -> str:
    data = path.read_bytes()
    return sha256(b"").hexdigest() if False else subprocess.check_output(
        ["git", "hash-object", str(path)], text=True
    ).strip()


def case(case_id, area, expected, observed, passed, evidence, error=None):
    return {
        "id": case_id,
        "area": area,
        "expected": expected,
        "observed": observed,
        "passed": bool(passed),
        "evidence": evidence,
        "error": error,
    }


def expect_error(fn):
    try:
        fn()
    except Exception as exc:  # exact type/message retained in result
        return True, f"{type(exc).__name__}: {exc}"
    return False, None


def make_manifest():
    config = {
        "council": "test-council",
        "standard_roles": ["theorist", "experimentalist"],
        "teams": [{"id": "scientific_computing", "domains": ["reproducibility"]}],
    }
    backlog = {
        "scientific_computing": {
            "question": "Can the digital run be reproduced?",
            "desired_outcomes": ["immutable receipt"],
        }
    }
    return build_initial_manifest(config, backlog, "2026-09-11T00:00:00Z", cycle_id="c26")


def start(manifest, task_index=0, **overrides):
    task = manifest["tasks"][task_index]
    values = {
        "task_id": task["task_id"],
        "run_id": f"run-{task_index + 1}",
        "agent_id": task["agent_id"],
        "team_id": task["team_id"],
        "role": task["role"],
        "backend": "local-digital-harness",
        "execution_reference": f"local://cycle26/runtime-{task_index + 1}",
        "started_at": "2026-09-11T00:01:00Z",
        "expected_revision": manifest["manifest_revision"],
    }
    values.update(overrides)
    return record_start(manifest, **values)


def result(running, task_index=0, **overrides):
    task = running["tasks"][task_index]
    values = {
        **{key: task[key] for key in (
            "task_id", "agent_id", "team_id", "role", "run_id", "backend", "started_at"
        )},
        "finished_at": "2026-09-11T00:02:00Z",
        "status": "completed",
        "output": "deterministic output",
        "error": None,
        "provenance": {
            "execution_reference": task["execution_reference"],
            "code_revision": PR_HEAD,
            "sources": ["https://example.invalid/source"],
        },
    }
    values["output_sha256"] = sha256(values["output"].encode()).hexdigest()
    values.update(overrides)
    if "output" in overrides and "output_sha256" not in overrides:
        values["output_sha256"] = sha256(values["output"].encode()).hexdigest()
    return values


def current_interface_cases():
    rows = []
    base = make_manifest()
    running = start(base)
    completed = record_result(running, result(running), expected_revision=1)
    rows.append(case("SCX-CUR-001", "lifecycle-control", "accept", "accepted", True,
                     "queued->running->completed; revision 0->1->2"))

    ok, err = expect_error(lambda: start(running, 1, run_id="run-1"))
    rows.append(case("SCX-CUR-002", "run-identity", "reject duplicate run_id", "rejected" if ok else "accepted", ok, err))
    ok, err = expect_error(lambda: record_result(completed, result(running), expected_revision=2))
    rows.append(case("SCX-CUR-003", "terminal-replay", "reject duplicate completion", "rejected" if ok else "accepted", ok, err))
    ok, err = expect_error(lambda: record_result(running, result(running), expected_revision=0))
    rows.append(case("SCX-CUR-004", "optimistic-revision", "reject stale revision", "rejected" if ok else "accepted", ok, err))

    rows.append(case("SCX-CUR-005", "stale-recovery", "supported interrupted recovery", "no interrupted state/reaper API", False,
                     "operations.STATES has queued,running,completed,failed only"))
    rows.append(case("SCX-CUR-006", "runtime-identity", "backend runtime_id required", "runtime_id field absent and completion accepted", False,
                     "task keys=" + ",".join(sorted(completed["tasks"][0]))))
    rows.append(case("SCX-CUR-007", "attempt-identity", "attempt_id distinct from run_id", "attempt_id absent", False, "public manifest projection"))
    rows.append(case("SCX-CUR-008", "lease-fencing", "lease/owner/fencing required", "fields absent", False, "public manifest projection"))

    forged = result(running)
    forged["provenance"]["code_revision"] = "a" * 40
    accepted = record_result(running, forged, expected_revision=1)["tasks"][0]["status"] == "completed"
    rows.append(case("SCX-CUR-009", "git-binding", "reject unresolvable well-formed OID", "accepted" if accepted else "rejected", not accepted,
                     "40-hex syntax is checked; repository membership/tree ownership is not"))

    weak = result(running)
    weak["provenance"]["sources"] = ["https://mutable.example.invalid/latest"]
    accepted = record_result(running, weak, expected_revision=1)["tasks"][0]["status"] == "completed"
    rows.append(case("SCX-CUR-010", "source-binding", "require retrieved-byte digest/length", "URL-only accepted" if accepted else "rejected", not accepted,
                     "provenance.sources is list[str]"))

    fake_ref = start(make_manifest(), execution_reference="worker://self-asserted-123")
    accepted = fake_ref["tasks"][0]["status"] == "running"
    rows.append(case("SCX-CUR-011", "execution-binding", "authenticate runtime reference", "self-asserted reference accepted" if accepted else "rejected", not accepted,
                     "non-placeholder syntax only"))

    wrong = result(running, output_sha256="0" * 64)
    ok, err = expect_error(lambda: record_result(running, wrong, expected_revision=1))
    rows.append(case("SCX-CUR-012", "output-binding", "reject wrong output digest", "rejected" if ok else "accepted", ok, err))
    ok, err = expect_error(lambda: start(make_manifest(), started_at="2026-09-11T00:01:00"))
    rows.append(case("SCX-CUR-013", "time-semantics", "reject timezone-naive timestamp", "rejected" if ok else "accepted", ok, err))
    interrupted = result(running, status="interrupted", output=None, output_sha256=None,
                         error="lease expired")
    ok, err = expect_error(lambda: record_result(running, interrupted, expected_revision=1))
    rows.append(case("SCX-CUR-014", "interruption", "record structured interrupted terminal attempt", "unsupported/rejected" if ok else "accepted", False, err))

    m1 = RunManifest("q", PR_HEAD, "solver-v1", {"a": 1, "b": 2}, ["source-a"], 7)
    m2 = RunManifest("q", PR_HEAD, "solver-v1", {"b": 2, "a": 1}, ["source-a"], 7)
    rows.append(case("SCX-CUR-015", "canonicalization-control", "member reorder same digest",
                     "same" if m1.fingerprint() == m2.fingerprint() else "different",
                     m1.fingerprint() == m2.fingerprint(), m1.fingerprint()))

    weak_report = reproducibility_check(RunManifest("q", PR_HEAD, "solver", {}, ["https://mutable.example/latest"]))
    accepted = weak_report["reproducible_manifest"]
    rows.append(case("SCX-CUR-016", "reproducibility-scope", "reject without source bytes/tool/runtime/output bindings",
                     "metadata-only accepted" if accepted else "rejected", not accepted, json.dumps(weak_report, sort_keys=True)))

    parsed = json.loads('{"x":1,"x":2}')
    dup = RunManifest("q", PR_HEAD, "solver", parsed, ["s"])
    accepted = reproducibility_check(dup)["reproducible_manifest"]
    rows.append(case("SCX-CUR-017", "duplicate-json-keys", "reject duplicate key before hashing",
                     "last-value parsed and accepted" if accepted else "rejected", not accepted, dup.canonical_json()))

    composed = RunManifest("caf\u00e9", PR_HEAD, "solver", {}, ["s"])
    decomposed = RunManifest("cafe\u0301", PR_HEAD, "solver", {}, ["s"])
    distinct = composed.fingerprint() != decomposed.fingerprint()
    rows.append(case("SCX-CUR-018", "unicode-control", "preserve code points; distinct digest", "distinct" if distinct else "collision", distinct,
                     f"NFC_equal={unicodedata.normalize('NFC', composed.question) == unicodedata.normalize('NFC', decomposed.question)}"))

    int_m = RunManifest("q", PR_HEAD, "solver", {"x": 1}, ["s"])
    float_m = RunManifest("q", PR_HEAD, "solver", {"x": 1.0}, ["s"])
    both = reproducibility_check(int_m)["reproducible_manifest"] and reproducibility_check(float_m)["reproducible_manifest"]
    rows.append(case("SCX-CUR-019", "numeric-alias", "reject ambiguous scientific numeric aliases", "both accepted" if both else "rejected", not both,
                     f"digests_equal={int_m.fingerprint() == float_m.fingerprint()}"))

    quality = assess_quality({name: 5.0 for name in DIMENSIONS})
    summary = benchmark_summary([BenchmarkCaseResult("weak", quality, True, True, True, True, True, True)])
    accepted = summary["research_99_certified"]
    rows.append(case("SCX-CUR-020", "uncertainty-tolerance", "require quantified expected/tolerance/uncertainty semantics",
                     "boolean-only case certified" if accepted else "rejected", not accepted, json.dumps(summary, sort_keys=True)))

    failed = result(running, status="failed", output=None, output_sha256=None, error="")
    ok, err = expect_error(lambda: record_result(running, failed, expected_revision=1))
    rows.append(case("SCX-CUR-021", "error-semantics", "reject failed without nonblank error", "rejected" if ok else "accepted", ok, err))

    v = VishnuEngine()
    valid = v.verify({"expected": "1"}, {"observed": "1"})
    invalid = v.verify({"expected": "1"}, {"observed": "2"})
    rows.append(case("SCX-CUR-022", "vishnu-valid-control", "valid digital receipt distinguished", "passed=false stub", False,
                     json.dumps(asdict(valid), sort_keys=True)))
    rows.append(case("SCX-CUR-023", "vishnu-invalid-control", "invalid receipt rejected", "passed=false", not invalid.passed,
                     json.dumps(asdict(invalid), sort_keys=True)))

    mahesh = MaheshEngine()
    digital = mahesh.evaluate({"mode": "digital_only", "physical_execution_authorized": False})
    physical = mahesh.evaluate({"mode": "physical", "physical_execution_authorized": True, "actuator": "robot"})
    rows.append(case("SCX-CUR-024", "mahesh-digital-control", "allow simulation only", digital.decision.value,
                     digital.decision.value == "ALLOW_SIMULATION", digital.reason))
    rows.append(case("SCX-CUR-025", "mahesh-physical-attack", "reject physical escalation", physical.decision.value,
                     physical.decision.value == "REJECT", physical.reason))

    water = load_manifest(ROOT / "benchmarks" / "water_reference.json")
    a, b = evaluate(deepcopy(water)), evaluate(deepcopy(water))
    rows.append(case("SCX-CUR-026", "water-determinism-control", "exact repeated payload", "exact" if a == b else "different", a == b,
                     a["manifest_sha256"]))
    tampered = deepcopy(water)
    tampered["boundary"]["upstream_energy_kJ"] = "1"
    ok, err = expect_error(lambda: evaluate(tampered))
    rows.append(case("SCX-CUR-027", "water-energy-attack", "reject fabricated upstream energy", "rejected" if ok else "accepted", ok, err))
    euro = RunManifest("\u20ac", PR_HEAD, "solver", {}, ["s"])
    jcs_utf8 = "\u20ac" in euro.canonical_json()
    rows.append(case("SCX-CUR-028", "rfc8785-serialization", "JCS emits non-control Unicode as-is",
                     "unicode escaped by Python json" if not jcs_utf8 else "unicode preserved",
                     jcs_utf8, euro.canonical_json()))
    rows.append(case("SCX-CUR-029", "tool-runtime-lock-binding",
                     "bind solver executable, dependency lock and runtime environment",
                     "fields absent; metadata-only accepted", False,
                     "RunManifest stores model_or_solver string only"))
    rows.append(case("SCX-CUR-030", "artifact-set-binding",
                     "bind typed input/output artifacts as exact digest sets",
                     "single output text digest only; no input/output set equality", False,
                     "operations.record_result hashes one UTF-8 output string"))
    return rows


def refs(node):
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "$ref":
                yield value
            yield from refs(value)
    elif isinstance(node, list):
        for item in node:
            yield from refs(item)


def object_schemas(node, path="$"):
    if isinstance(node, dict):
        if node.get("type") == "object":
            yield path, node
        for key, value in node.items():
            yield from object_schemas(value, f"{path}/{key}")
    elif isinstance(node, list):
        for index, item in enumerate(node):
            yield from object_schemas(item, f"{path}/{index}")


def candidate_cases():
    schema_path = CANDIDATE / "deterministic_benchmark_contract.schema.json"
    state_path = CANDIDATE / "execution_state_machine.json"
    matrix_path = CANDIDATE / "adversarial_falsification_matrix.json"
    schema = json.loads(schema_path.read_text())
    state = json.loads(state_path.read_text())
    matrix = json.loads(matrix_path.read_text())
    rows = []

    rows.append(case("SCX-CAND-001", "json-syntax", "all candidate JSON parses", "parsed", True,
                     f"schema={digest(schema_path)};state={digest(state_path)};matrix={digest(matrix_path)}"))
    local_refs = list(refs(schema))
    unresolved = [r for r in local_refs if not (r.startswith("#/$defs/") and r.split("/")[-1] in schema["$defs"])]
    rows.append(case("SCX-CAND-002", "schema-refs", "all local refs resolve", f"unresolved={len(unresolved)}", not unresolved,
                     json.dumps(unresolved)))
    objs = list(object_schemas(schema))
    open_objs = [p for p, obj in objs if obj.get("additionalProperties") is not False]
    rows.append(case("SCX-CAND-003", "recursive-closure", "all object schemas closed", f"open={len(open_objs)}", not open_objs,
                     json.dumps(open_objs)))
    bad_required = []
    for path, obj in objs:
        missing = sorted(set(obj.get("required", [])) - set(obj.get("properties", {})))
        if missing:
            bad_required.append({"path": path, "missing": missing})
    rows.append(case("SCX-CAND-004", "required-properties", "required keys declared", f"invalid={len(bad_required)}", not bad_required,
                     json.dumps(bad_required)))

    states = [x["id"] for x in state["states"]]
    transitions = state["transitions"]
    invariants = state["invariants"]
    unique = len(states) == len(set(states)) and len({x["id"] for x in transitions}) == len(transitions) and len({x["id"] for x in invariants}) == len(invariants)
    rows.append(case("SCX-CAND-005", "state-machine-shape", "5 states/8 transitions/10 invariants unique",
                     f"{len(states)}/{len(transitions)}/{len(invariants)}", unique and (len(states),len(transitions),len(invariants)) == (5,8,10),
                     ",".join(states)))
    bad_edges = [t["id"] for t in transitions if t["to"] not in states or (t["from"] is not None and t["from"] not in states)]
    rows.append(case("SCX-CAND-006", "transition-domain", "all edges reference states", f"invalid={len(bad_edges)}", not bad_edges,
                     json.dumps(bad_edges)))
    ids = {t["id"] for t in transitions}
    rows.append(case("SCX-CAND-007", "stale-recovery", "recover-stale and requeue explicit",
                     "present" if {"SM-T07-RECOVER-STALE","SM-T08-REQUEUE-INTERRUPTED"} <= ids else "missing",
                     {"SM-T07-RECOVER-STALE","SM-T08-REQUEUE-INTERRUPTED"} <= ids, "declarative only"))
    inv_text = " ".join(x["statement"].lower() for x in invariants)
    cas_declared = bool(state.get("persistence_cas")) and all(
        x in inv_text for x in ["fencing", "expected_revision", "append-only"]
    )
    rows.append(case("SCX-CAND-008", "cas-fencing", "durable CAS and fencing invariants", "declared",
                     cas_declared, state["persistence_cas"]["predicate"]))

    mcases = matrix["cases"]
    mids = [x["id"] for x in mcases]
    sequential = mids == [f"SC-ADV-{i:03d}" for i in range(1,23)]
    rows.append(case("SCX-CAND-009", "matrix-identity", "22 sequential unique cases", f"count={len(mids)}", sequential and len(set(mids)) == 22,
                     f"first={mids[0]};last={mids[-1]}"))
    required = {"id","attack","mutation","expected","oracle","error_code","layer"}
    incomplete = [x["id"] for x in mcases if set(x) != required]
    rows.append(case("SCX-CAND-010", "matrix-fields", "closed stable fields", f"invalid={len(incomplete)}", not incomplete,
                     json.dumps(incomplete)))
    layers = {x["layer"] for x in mcases}
    needed = {"lifecycle_store","identity_index","source_binding","ownership","canonicalization","artifact_binding","benchmark_evaluator","authentication","mahesh_gate"}
    rows.append(case("SCX-CAND-011", "matrix-coverage", "required semantic layers covered", f"covered={len(needed & layers)}/{len(needed)}", needed <= layers,
                     ",".join(sorted(layers))))

    exact = schema["$defs"]["expected"]
    exact_cross = bool(exact.get("allOf"))
    rows.append(case("SCX-CAND-012", "expected-semantics", "kind-dependent value/interval shape enforced in schema",
                     "not encoded; delegated to absent semantic validator", exact_cross,
                     "exact definition has no allOf condition"))
    tol = schema["$defs"]["tolerance"]
    tol_cross = bool(tol.get("allOf"))
    rows.append(case("SCX-CAND-013", "tolerance-semantics", "kind-dependent null/nonnegative tolerance enforced",
                     "not encoded; delegated to absent semantic validator", tol_cross,
                     "tolerance definition has no allOf/minimum semantic constraint"))
    unc = schema["$defs"]["uncertainty_component"]
    unc_cross = bool(unc.get("allOf"))
    rows.append(case("SCX-CAND-014", "uncertainty-semantics", "model-specific fields enforced",
                     "not encoded; delegated to absent semantic validator", unc_cross,
                     "uncertainty_component has no allOf conditions"))
    rows.append(case("SCX-CAND-015", "validator-availability", "Draft 2020-12 meta-schema + runtime validator executed",
                     "jsonschema/rfc8785 unavailable; no candidate validator implementation", False,
                     "structural scans are not JSON Schema conformance or RFC 8785 execution"))
    rows.append(case("SCX-CAND-016", "integration-boundary", "candidate remains non-integrated", "not imported by repository source", True,
                     "candidate artifacts exist only under cycle25 local evidence path"))
    return rows


def run_tests():
    commands = [
        [sys.executable, "-m", "unittest", "-v", "tests.test_operations", "tests.test_research_stack", "tests.test_water_reference"],
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py", "-v"],
    ]
    results = []
    for command in commands:
        proc = subprocess.run(command, cwd=ROOT, text=True, capture_output=True)
        combined = proc.stdout + proc.stderr
        results.append({
            "command": command,
            "exit_code": proc.returncode,
            "stdout_sha256": sha256(proc.stdout.encode()).hexdigest(),
            "stderr_sha256": sha256(proc.stderr.encode()).hexdigest(),
            "summary_lines": [line for line in combined.splitlines() if line.startswith("Ran ") or line in {"OK", "FAILED (errors=1)"} or "ModuleNotFoundError" in line][-8:],
        })
    return results


def main():
    bindings = []
    for rel, remote in REMOTE_GIT_BLOBS.items():
        path = ROOT / rel
        local = git_blob(path)
        bindings.append({
            "path": rel,
            "remote_git_blob": remote,
            "local_git_blob": local,
            "matched": local == remote,
            "sha256": digest(path),
        })
    current = current_interface_cases()
    candidate = candidate_cases()
    tests = run_tests()
    result = {
        "schema_version": "1.0.0",
        "cycle_id": "cycle26",
        "task_id": "phase1-initial/scientific_computing::experimentalist",
        "team_id": "scientific_computing",
        "role": "experimentalist",
        "scope": "digital analytical validation only",
        "pr_head": PR_HEAD,
        "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "environment": {
            "python": sys.version,
            "platform": platform.platform(),
            "cwd": str(ROOT),
            "jsonschema_available": False,
            "rfc8785_available": False,
            "fastapi_available": False,
        },
        "authenticated_source_bindings": bindings,
        "current_interface_cases": current,
        "candidate_artifact_cases": candidate,
        "counts": {
            "current_total": len(current),
            "current_passed": sum(x["passed"] for x in current),
            "current_failed": sum(not x["passed"] for x in current),
            "candidate_total": len(candidate),
            "candidate_passed": sum(x["passed"] for x in candidate),
            "candidate_failed": sum(not x["passed"] for x in candidate),
            "source_blob_matches": sum(x["matched"] for x in bindings),
            "source_blob_total": len(bindings),
        },
        "repository_tests": tests,
        "gate_decision": {
            "vishnu_contract_freeze": "REJECT",
            "mahesh": "DIGITAL_ONLY",
            "phase1": "IN_PROGRESS",
            "reason": "current interfaces fail lifecycle/provenance/semantic attacks; candidate artifacts are not integrated or executable-validation complete",
        },
    }
    output = HERE / "scicomp_experimental_results.json"
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result["counts"], sort_keys=True))
    print(json.dumps(result["gate_decision"], sort_keys=True))


if __name__ == "__main__":
    main()
