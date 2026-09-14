#!/usr/bin/env python3
"""Independent Cycle93 Safety conformance harness for the frozen v2 envelope."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import pathlib
import sys
import tempfile
from typing import Any, Callable

HERE = pathlib.Path(__file__).resolve().parent
CANDIDATE = HERE.parent / "cycle93_archive_free_remediation"
sys.path.insert(0, str(CANDIDATE))
import verifier as V  # noqa: E402

BASE_ENV = V.load_strict(CANDIDATE / "envelope.json")
BASE_AUTH = V.load_strict(CANDIDATE / "repository-records.json")


def canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def invoke(env: Any, auth: Any) -> tuple[str, str, bool]:
    try:
        result = V.verify(env, auth)
        return str(result.get("code", "PASS_WITHOUT_CODE")), "", False
    except V.VerificationError as exc:
        return exc.code, exc.detail, False
    except Exception as exc:  # acceptance requires this never occur
        return "UNTYPED_EXCEPTION", type(exc).__name__, True


def setitem(target: dict[str, Any], key: str, value: Any) -> None:
    target[key] = value


def verify_specs() -> list[tuple[str, str, str, str, Callable[[Any, Any], None]]]:
    s: list[tuple[str, str, str, str, Callable[[Any, Any], None]]] = []
    add = s.append
    # Valid controls: only fields expressly declared non-authoritative for ordering move.
    add(("C93S-CTRL-EXACT", "control", "ALL", "Exact frozen envelope and authority record.", lambda e, a: None))
    add(("C93S-CTRL-REVERSE-INVENTORIES", "control", "C92-SAF-003", "Envelope, authority, and package inventories are order invariant.", lambda e, a: (e["entries"].reverse(), a["source_inventory"]["rows"].reverse(), a["authority_provenance"]["candidate_package"]["artifacts"].reverse(), a["authority_provenance"]["safety_package"]["artifacts"].reverse())))
    add(("C93S-CTRL-ROTATE-INVENTORIES", "control", "C92-SAF-003", "Independent rotations do not affect semantic roots.", lambda e, a: (e["entries"].__setitem__(slice(None), e["entries"][13:] + e["entries"][:13]), a["source_inventory"]["rows"].__setitem__(slice(None), a["source_inventory"]["rows"][9:] + a["source_inventory"]["rows"][:9]))))
    add(("C93S-CTRL-PACKAGE-ORDER-ONLY", "control", "C92-SAF-002", "Repository package artifact ordering is explicitly normalized.", lambda e, a: a["authority_provenance"]["safety_package"]["artifacts"].__setitem__(slice(None), a["authority_provenance"]["safety_package"]["artifacts"][3:] + a["authority_provenance"]["safety_package"]["artifacts"][:3])))
    add(("C93S-CTRL-DEEP-COPY", "control", "ALL", "A byte-equivalent deep copy remains valid.", lambda e, a: None))

    # C92-SAF-001: all lifecycle, scope, gates, limitations, and failure history are bound.
    add(("C93S-001-TOP-EXTRA", "attack", "C92-SAF-001", "Unknown top-level lifecycle field.", lambda e, a: setitem(e, "certified", True)))
    add(("C93S-001-SCOPE-NULL", "attack", "C92-SAF-001", "Scope made null.", lambda e, a: setitem(e, "scope", None)))
    add(("C93S-001-DECISION-BOOLEAN", "attack", "C92-SAF-001", "Decision made boolean.", lambda e, a: setitem(e, "decision", True)))
    add(("C93S-001-GATE-EXTRA", "attack", "C92-SAF-001", "Extra gate authorization.", lambda e, a: setitem(e["retained_gates"], "deployment", "PASS")))
    add(("C93S-001-GATE-MISSING", "attack", "C92-SAF-001", "Required rejected gate removed.", lambda e, a: e["retained_gates"].pop("vishnu")))
    add(("C93S-001-LIMITATIONS-STRING", "attack", "C92-SAF-001", "Limitations container changed type.", lambda e, a: setitem(e, "limitations", "none")))
    add(("C93S-001-FAILURE-REMOVED", "attack", "C92-SAF-001", "A prior failure is erased.", lambda e, a: e["prior_failures"].pop()))
    add(("C93S-001-FINDING-ID-NONSTRING", "attack", "C92-SAF-001", "Failure finding IDs become untyped.", lambda e, a: setitem(e["prior_failures"][-1], "finding_ids", [1])))

    # C92-SAF-002: only the closed frozen repository record is authority.
    add(("C93S-002-BARE-ROWS", "attack", "C92-SAF-002", "Caller copies envelope rows as alleged observations.", lambda e, a: a.clear() or a.update({"source_inventory": {"rows": copy.deepcopy(e["entries"])}})))
    add(("C93S-002-PARTIAL-WRAPPER", "attack", "C92-SAF-002", "Caller supplies only an inventory wrapper.", lambda e, a: a.clear() or a.update({"source_inventory": copy.deepcopy(BASE_AUTH["source_inventory"])})))
    add(("C93S-002-CONTRACT-ALTERED", "attack", "C92-SAF-002", "Authority origin contract is altered.", lambda e, a: setitem(a, "authority_contract", "CALLER_OBSERVED")))
    add(("C93S-002-METHOD-ALTERED", "attack", "C92-SAF-002", "Source authentication method is altered.", lambda e, a: setitem(a["authority_provenance"]["source_authentication_record"], "method", "caller flag")))
    add(("C93S-002-CHECK-TIME-ALTERED", "attack", "C92-SAF-002", "Bound authentication record timestamp is altered.", lambda e, a: setitem(a["authority_provenance"]["source_authentication_record"], "checked_at", "2099-01-01T00:00:00Z")))
    add(("C93S-002-SOURCE-COMMIT-ALTERED", "attack", "C92-SAF-002", "Frozen authority commit is substituted.", lambda e, a: setitem(a["authority_provenance"]["source_authentication_record"], "commit", "0" * 40)))
    add(("C93S-002-CANDIDATE-HEAD-SWAP", "attack", "C92-SAF-002", "Candidate package head is swapped for Safety head.", lambda e, a: setitem(a["authority_provenance"]["candidate_package"], "head", a["authority_provenance"]["safety_package"]["head"])))
    add(("C93S-002-SAFETY-MANIFEST-SWAP", "attack", "C92-SAF-002", "Safety manifest blob is replaced by candidate manifest.", lambda e, a: setitem(a["authority_provenance"]["safety_package"], "manifest_blob", a["authority_provenance"]["candidate_package"]["manifest_blob"])))

    # C92-SAF-003: duplicate, alias, extra, and collapsed inventories must fail closed.
    add(("C93S-003-ENV-PATH-DUPLICATE", "attack", "C92-SAF-003", "Two envelope rows address the same commit/path.", lambda e, a: (setitem(e["entries"][1], "commit", e["entries"][0]["commit"]), setitem(e["entries"][1], "path", e["entries"][0]["path"]))))
    add(("C93S-003-ENV-ID-CASEFOLD", "attack", "C92-SAF-003", "Case-only evidence-ID alias.", lambda e, a: setitem(e["entries"][1], "evidence_id", e["entries"][0]["evidence_id"].swapcase())))
    add(("C93S-003-AUTH-ID-CASEFOLD", "attack", "C92-SAF-003", "Authority evidence-ID case alias.", lambda e, a: setitem(a["source_inventory"]["rows"][1], "evidence_id", a["source_inventory"]["rows"][0]["evidence_id"].swapcase())))
    add(("C93S-003-AUTH-PATH-DUPLICATE", "attack", "C92-SAF-003", "Authority commit/path collision.", lambda e, a: (setitem(a["source_inventory"]["rows"][1], "commit", a["source_inventory"]["rows"][0]["commit"]), setitem(a["source_inventory"]["rows"][1], "path", a["source_inventory"]["rows"][0]["path"]))))
    add(("C93S-003-INVENTORY-EXTRA-KEY", "attack", "C92-SAF-003", "Authority inventory contains an unbound extra key.", lambda e, a: setitem(a["source_inventory"], "ignored", [])))
    add(("C93S-003-PACKAGE-DUPLICATE-REPLACE", "attack", "C92-SAF-003", "Package duplicate silently replaces a required path.", lambda e, a: a["authority_provenance"]["candidate_package"]["artifacts"].__setitem__(1, copy.deepcopy(a["authority_provenance"]["candidate_package"]["artifacts"][0]))))
    add(("C93S-003-PACKAGE-ARTIFACT-EXTRA-KEY", "attack", "C92-SAF-003", "Package artifact has ignored semantics.", lambda e, a: setitem(a["authority_provenance"]["candidate_package"]["artifacts"][0], "authenticated", True)))
    add(("C93S-003-UNKNOWN-GROUP", "attack", "C92-SAF-003", "Evidence group is moved outside the closed partition.", lambda e, a: setitem(e["entries"][0], "group", "other")))

    # C92-SAF-004: source bodies and archive exclusions remain exact, closed, and unverified.
    add(("C93S-004-SOURCE-STATUS-BOOLEAN", "attack", "C92-SAF-004", "Source status is boolean.", lambda e, a: setitem(e["source_bodies"][0], "status", False)))
    add(("C93S-004-SOURCE-PRESENT-ZERO", "attack", "C92-SAF-004", "Integer zero attempts to impersonate false.", lambda e, a: setitem(e["source_bodies"][0], "body_evidence_present", 0)))
    add(("C93S-004-SOURCE-EXTRA", "attack", "C92-SAF-004", "Fifth source body is injected.", lambda e, a: e["source_bodies"].append(copy.deepcopy(e["source_bodies"][0]))))
    add(("C93S-004-SOURCE-ID-CASE", "attack", "C92-SAF-004", "Source identity case variant.", lambda e, a: setitem(e["source_bodies"][0], "source_id", "sb-001")))
    add(("C93S-004-ARCHIVE-NAME-CASE", "attack", "C92-SAF-004", "Excluded archive identity case variant.", lambda e, a: setitem(e["excluded_archives"][0], "relative_name", "Source-Safety.tar.gz")))
    add(("C93S-004-ARCHIVE-STATUS-BOOLEAN", "attack", "C92-SAF-004", "Archive object status is boolean.", lambda e, a: setitem(e["excluded_archives"][0], "git_object_status", False)))
    add(("C93S-004-ARCHIVE-REASON-INTEGER", "attack", "C92-SAF-004", "Nested archive reason type is malformed.", lambda e, a: setitem(e["excluded_archives"][0], "reason", 7)))
    add(("C93S-004-AUTH-ARCHIVE-ROWS-NONLIST", "attack", "C92-SAF-004", "Authority archive exclusion container is malformed.", lambda e, a: setitem(a["closed_archives"], "excluded", {})))

    # C92-SAF-005: malformed nesting and scalar confusion must always be typed failures.
    add(("C93S-005-ENV-ENTRIES-NULL", "attack", "C92-SAF-005", "Envelope entries are null.", lambda e, a: setitem(e, "entries", None)))
    add(("C93S-005-SOURCE-ROW-LIST", "attack", "C92-SAF-005", "A source-body row is a list.", lambda e, a: e["source_bodies"].__setitem__(0, [])))
    add(("C93S-005-FAILURE-ROW-NULL", "attack", "C92-SAF-005", "A prior-failure row is null.", lambda e, a: e["prior_failures"].__setitem__(0, None)))
    add(("C93S-005-ARCHIVE-ROW-LIST", "attack", "C92-SAF-005", "An archive row is a list.", lambda e, a: e["excluded_archives"].__setitem__(0, [])))
    add(("C93S-005-PACKAGE-ARTIFACTS-NULL", "attack", "C92-SAF-005", "Package artifacts are null.", lambda e, a: setitem(a["authority_provenance"]["candidate_package"], "artifacts", None)))
    add(("C93S-005-INVENTORY-ROWS-NULL", "attack", "C92-SAF-005", "Authority inventory rows are null.", lambda e, a: setitem(a["source_inventory"], "rows", None)))
    add(("C93S-005-INVENTORY-ROW-LIST", "attack", "C92-SAF-005", "Authority inventory row is a list.", lambda e, a: a["source_inventory"]["rows"].__setitem__(0, [])))
    add(("C93S-005-SOURCE-AUTH-NULL", "attack", "C92-SAF-005", "Authority provenance source record is null.", lambda e, a: setitem(a["authority_provenance"], "source_authentication_record", None)))
    add(("C93S-005-PACKAGE-BYTES-DICT", "attack", "C92-SAF-005", "Package byte count is a dict.", lambda e, a: setitem(a["authority_provenance"]["safety_package"]["artifacts"][0], "bytes", {})))
    return s


def strict_specs() -> list[tuple[str, str, bytes, str]]:
    return [
        ("C93S-005-DUPLICATE-JSON-KEY", "C92-SAF-005", b'{"a":1,"a":2}\n', "Duplicate JSON keys are rejected."),
        ("C93S-005-NONFINITE-JSON", "C92-SAF-005", b'{"a":NaN}\n', "Non-finite JSON constants are rejected."),
        ("C93S-005-INVALID-UTF8", "C92-SAF-005", b'{"a":"\xff"}\n', "Invalid UTF-8 is rejected."),
    ]


def run_once() -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    for case_id, kind, blocker, rationale, mutate in verify_specs():
        env, auth = copy.deepcopy(BASE_ENV), copy.deepcopy(BASE_AUTH)
        try:
            mutate(env, auth)
            code, detail, untyped = invoke(env, auth)
        except Exception as exc:
            code, detail, untyped = "HARNESS_MUTATION_ERROR", type(exc).__name__, True
        accepted = code == "PASS_VALID"
        expected_accept = kind == "control"
        rows.append({"id": case_id, "class": kind, "blocker": blocker, "expected": "ACCEPT" if expected_accept else "REJECT_TYPED", "actual": code, "accepted": accepted, "untyped_exception": untyped, "pass": not untyped and accepted == expected_accept, "detail": detail, "rationale": rationale})
    for case_id, blocker, payload, rationale in strict_specs():
        path = None
        try:
            with tempfile.NamedTemporaryFile(prefix="c93s-", dir=HERE, delete=False) as handle:
                handle.write(payload)
                path = pathlib.Path(handle.name)
            try:
                V.load_strict(path)
                code, untyped = "PASS_VALID", False
            except V.VerificationError as exc:
                code, untyped = exc.code, False
            except Exception as exc:
                code, untyped = "UNTYPED_EXCEPTION:" + type(exc).__name__, True
        finally:
            if path is not None:
                path.unlink(missing_ok=True)
        rows.append({"id": case_id, "class": "attack", "blocker": blocker, "expected": "REJECT_TYPED", "actual": code, "accepted": code == "PASS_VALID", "untyped_exception": untyped, "pass": not untyped and code != "PASS_VALID", "detail": "", "rationale": rationale})
    before = len(os.listdir("/proc/self/fd")) if pathlib.Path("/proc/self/fd").exists() else None
    stress_untyped = 0
    for _ in range(2048):
        _, _, crashed = invoke(copy.deepcopy(BASE_ENV), copy.deepcopy(BASE_AUTH))
        stress_untyped += int(crashed)
    after = len(os.listdir("/proc/self/fd")) if pathlib.Path("/proc/self/fd").exists() else None
    delta = None if before is None else after - before
    counts = {"total": len(rows), "passed": sum(r["pass"] for r in rows), "failed": sum(not r["pass"] for r in rows), "controls": sum(r["class"] == "control" for r in rows), "attacks": sum(r["class"] == "attack" for r in rows), "unsafe_accepts": sum(r["class"] == "attack" and r["accepted"] for r in rows), "false_rejects": sum(r["class"] == "control" and not r["accepted"] for r in rows), "untyped_exceptions": sum(r["untyped_exception"] for r in rows)}
    blockers = {bid: {"cases": sum(r["blocker"] in (bid, "ALL") for r in rows), "passed": sum(r["blocker"] in (bid, "ALL") and r["pass"] for r in rows)} for bid in [f"C92-SAF-00{i}" for i in range(1, 6)]}
    passed = counts["failed"] == counts["unsafe_accepts"] == counts["false_rejects"] == counts["untyped_exceptions"] == stress_untyped == 0 and delta in (0, None)
    return {"schema_version": "project-om.c93-independent-safety-fresh-run.v1", "target_head": "1d1c978ecece12b510c8cb4234f266edb3555d87", "cases": rows, "counts": counts, "blocker_coverage": blockers, "descriptor_stress_calls": 2048, "descriptor_delta": delta, "stress_untyped_exceptions": stress_untyped, "decision": "PASS" if passed else "FAIL"}


def case_catalog() -> dict[str, Any]:
    rows = [{"id": x[0], "class": x[1], "blocker": x[2], "expected": "ACCEPT" if x[1] == "control" else "REJECT_TYPED", "rationale": x[3]} for x in verify_specs()]
    rows.extend({"id": x[0], "class": "attack", "blocker": x[1], "expected": "REJECT_TYPED", "rationale": x[3]} for x in strict_specs())
    return {"schema_version": "project-om.c93-independent-safety-fresh-cases.v1", "case_count": len(rows), "cases": rows}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", action="store_true")
    args = parser.parse_args()
    value = case_catalog() if args.cases else run_once()
    print(json.dumps(value, sort_keys=True, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
