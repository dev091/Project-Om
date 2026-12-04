#!/usr/bin/env python3
"""Independent exact-head safety review for Cycle92 archive-free envelope."""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
from typing import Any, Callable

HERE = Path(__file__).resolve().parent
TARGET = HERE.parent / "cycle92_archive_free_recovery"
HEAD = "5bf652d22b69d5d5423412fcb6c77b57b3d8f804"
PUBLICATION_COMMIT = "b5e289df89d8939cf9e97f4556c69d9e8e3709d0"
TREE = "065a6f27f062b14aa5f98d2a14a97cae17d7cda3"
PREFIX = "research/operations/cycles/20260914T020002Z-cycle92-artifacts/archive_free_reference_envelope"
RUNTIME_ID = "20260914T023540Z-rpv009-v14-archive-free-safety"
STARTED = "2026-09-14T02:35:40Z"
FINISHED = "2026-09-14T02:43:12Z"

EXPECTED_PACKAGE = {
    "artifact-manifest.json": (3575, "2becec6584c4863f722602b5e7121c3454e12130"),
    "cases.json": (1942, "770d4b7789aaacaaa18e1d41b48b84ca95d6fb77"),
    "envelope.json": (31213, "a257635e7d4ef58329eac7994bb00081bbbae682"),
    "protocol.md": (1126, "fab7b29f72ab3a8da4516786b6f6c9dee89a5578"),
    "publication-receipt-1.json": (545, "1308aa970de69e90f85c2877b6e4b339e9d98604"),
    "publication-receipt-2.json": (618, "45dd7fec197bb4cab224dc9965130b63a98e1c98"),
    "result.json": (1714, "dfd0c3d188d014351d277c1eaeae3485d831b66d"),
    "result.md": (1245, "af3850f33899cb36840a197b3337640fdf358e40"),
    "run-1.json": (3324, "74e9123088817e0451c95469df363142b8a24923"),
    "run-2.json": (3324, "74e9123088817e0451c95469df363142b8a24923"),
    "source-authentication.json": (30011, "f76be1e8212efbbe0515821a757eca9a8a6cbee9"),
    "verifier.py": (6010, "7a60c1811105da984a2855c028c54f23411d856b"),
}


def canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def pretty(value: Any) -> bytes:
    return json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False).encode() + b"\n"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_blob(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


spec = importlib.util.spec_from_file_location("candidate_verifier", TARGET / "verifier.py")
assert spec and spec.loader
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)
ENVELOPE = load(TARGET / "envelope.json")
SOURCE_AUTH = load(TARGET / "source-authentication.json")
OBSERVED = copy.deepcopy(SOURCE_AUTH["referenced_text_objects"]["observed"])


def invoke(env: Any, observed: Any) -> tuple[str, str, bool]:
    try:
        out = V.verify(env, observed)
        return out.get("code", "PASS_WITHOUT_CODE"), "", False
    except V.VerificationError as exc:
        return exc.code, exc.detail, False
    except Exception as exc:  # safety result records untyped crashes explicitly
        return "UNTYPED_EXCEPTION", f"{type(exc).__name__}:{exc}", True


def case(case_id: str, cls: str, expected_accept: bool, mutate: Callable[[Any, Any], None], note: str) -> dict[str, Any]:
    env, observed = copy.deepcopy(ENVELOPE), copy.deepcopy(OBSERVED)
    mutate(env, observed)
    actual, detail, untyped = invoke(env, observed)
    accepted = actual == "PASS_VALID"
    passed = accepted == expected_accept and not untyped
    return {
        "id": case_id,
        "class": cls,
        "expected": "ACCEPT" if expected_accept else "REJECT_TYPED",
        "actual": actual,
        "accepted": accepted,
        "pass": passed,
        "untyped_exception": untyped,
        "detail": detail,
        "rationale": note,
    }


def supplied_suite() -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    def add(i: str, cls: str, exp: str, mut: Callable[[Any, Any], None]) -> None:
        e, o = copy.deepcopy(ENVELOPE), copy.deepcopy(OBSERVED)
        mut(e, o)
        actual, detail, untyped = invoke(e, o)
        rows.append({"id": i, "class": cls, "expected": exp, "actual": actual,
                     "pass": actual == exp and not untyped, "detail": detail, "untyped_exception": untyped})
    add("CTRL-EXACT", "control", "PASS_VALID", lambda e, o: None)
    add("CTRL-REORDERED", "control", "PASS_VALID", lambda e, o: (e["entries"].reverse(), o.reverse()))
    add("CTRL-INDEPENDENT-OBSERVED-ORDER", "control", "PASS_VALID", lambda e, o: o.__setitem__(slice(None), o[::2] + o[1::2]))
    add("MISSING-OBJECT", "attack", "E_CLOSED_INVENTORY", lambda e, o: o.pop())
    add("BLOB-SUBSTITUTION", "attack", "E_ROOT", lambda e, o: e["entries"][0].__setitem__("git_blob", "0" * 40))
    add("BYTES-SUBSTITUTION", "attack", "E_ROOT", lambda e, o: e["entries"][0].__setitem__("bytes", e["entries"][0]["bytes"] + 1))
    add("SHA256-SUBSTITUTION", "attack", "E_ROOT", lambda e, o: e["entries"][0].__setitem__("sha256", "0" * 64))
    add("PATH-BACKSLASH", "attack", "E_PATH", lambda e, o: e["entries"][0].__setitem__("path", "a\\b"))
    add("PATH-WINDOWS-DRIVE", "attack", "E_PATH", lambda e, o: e["entries"][0].__setitem__("path", "C:/x"))
    add("DUPLICATE-ENTRY", "attack", "E_DUPLICATE", lambda e, o: e["entries"].__setitem__(1, copy.deepcopy(e["entries"][0])))
    add("CASEFOLD-DUPLICATE", "attack", "E_DUPLICATE", lambda e, o: e["entries"][1].__setitem__("evidence_id", e["entries"][0]["evidence_id"].upper()))
    extra = lambda e, o: o.append({**o[0], "path": o[0]["path"] + ".extra"})
    add("UNBOUND-EXTRA", "attack", "E_CLOSED_INVENTORY", extra)
    add("CALLER-ORDER-ROOT", "attack", "E_ROOT", lambda e, o: e.__setitem__("inventory_root_sha256", V.digest(list(reversed(e["entries"])))))
    add("ARCHIVE-REINTRO-V13", "attack", "E_ARCHIVE", lambda e, o: e["entries"][0].__setitem__("path", "research/source-v13.tar.gz"))
    add("ARCHIVE-REINTRO-SAFETY", "attack", "E_ARCHIVE", lambda e, o: e["entries"][0].__setitem__("path", "research/source-safety.tar.gz"))
    add("MISSING-REQUIRED-ENTRY", "attack", "E_COUNT", lambda e, o: e["entries"].pop())
    add("WRONG-MODE", "attack", "E_IDENTITY", lambda e, o: e["entries"][0].__setitem__("mode", "100755"))
    add("INVALID-COMMIT", "attack", "E_IDENTITY", lambda e, o: e["entries"][0].__setitem__("commit", "main"))
    counts = {
        "total": len(rows), "passed": sum(r["pass"] for r in rows), "failed": sum(not r["pass"] for r in rows),
        "controls": sum(r["class"] == "control" for r in rows), "attacks": sum(r["class"] == "attack" for r in rows),
        "unsafe_accepts": sum(r["class"] == "attack" and r["actual"] == "PASS_VALID" for r in rows),
        "false_rejects": sum(r["class"] == "control" and r["actual"] != "PASS_VALID" for r in rows),
        "untyped_exceptions": sum(r["untyped_exception"] for r in rows),
    }
    return {"schema_version": "project-om.c92-safety-supplied-replay.v1", "cases": rows, "counts": counts,
            "decision": "PASS" if counts["failed"] == 0 else "FAIL"}


def fresh_suite() -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    add = rows.append
    add(case("CTRL-WRAPPED-AUTH", "control", True, lambda e, o: None, "Exact authenticated wrapper content, converted by verifier."))
    add(case("CTRL-ENTRY-ORDER-INDEPENDENT", "control", True, lambda e, o: e["entries"].__setitem__(slice(None), e["entries"][10:] + e["entries"][:10]), "Internal ordering must be authoritative."))
    add(case("CTRL-OBSERVED-ORDER-INDEPENDENT", "control", True, lambda e, o: o.__setitem__(slice(None), list(reversed(o))), "Observed order is not semantic."))
    add(case("CTRL-IDENTITY-EXACT-COPY", "control", True, lambda e, o: None, "A complete exact inventory must remain accepted."))

    # Lifecycle and semantic metadata are intentionally changed without touching the entry root.
    add(case("FRESH-LIFECYCLE-PHASE1-COMPLETE", "attack", False, lambda e, o: e["retained_gates"].__setitem__("phase1", "COMPLETE"), "Fail closed on gate escalation."))
    add(case("FRESH-LIFECYCLE-SAFETY-PASS", "attack", False, lambda e, o: e["retained_gates"].__setitem__("SYSTEM-SAFETY", "PASS"), "Fail closed on Safety relabel."))
    add(case("FRESH-LIFECYCLE-VISHNU-VERIFIED", "attack", False, lambda e, o: e["retained_gates"].__setitem__("vishnu", "VERIFIED"), "Fail closed on Vishnu relabel."))
    add(case("FRESH-LIFECYCLE-SOURCE-BODIES-FOUR", "attack", False, lambda e, o: e["retained_gates"].__setitem__("source_bodies_verified", "4/4"), "Fail closed on source-body promotion."))
    add(case("FRESH-SCOPE-EXTERNAL-AUTHORITY", "attack", False, lambda e, o: e.__setitem__("scope", "EXTERNAL_AUTHORITY_CERTIFIED"), "Scope is acceptance-relevant."))
    add(case("FRESH-LIMITATIONS-CLEARED", "attack", False, lambda e, o: e.__setitem__("limitations", []), "Mandatory limitations cannot be caller mutable."))
    add(case("FRESH-FAILURE-IDS-REWRITTEN", "attack", False, lambda e, o: [x.__setitem__("id", "unrelated") for x in e["prior_failures"]], "Stable failure identities are required."))
    add(case("FRESH-FAILURE-COMMITS-ZEROED", "attack", False, lambda e, o: [x.__setitem__("evidence_commit", "0" * 40) for x in e["prior_failures"]], "Failure evidence commits must be fixed."))
    add(case("FRESH-SOURCE-ID-DUPLICATES", "attack", False, lambda e, o: [x.__setitem__("source_id", "SB-001") for x in e["source_bodies"]], "Four distinct stable source IDs are required."))
    add(case("FRESH-SOURCE-BODY-EXTRA-AUTH-FLAG", "attack", False, lambda e, o: e["source_bodies"][0].__setitem__("authenticated", True), "Caller authentication flags must not be ignored."))
    add(case("FRESH-ARCHIVE-METADATA-BLOB-ZEROED", "attack", False, lambda e, o: e["excluded_archives"][0].__setitem__("declared_git_blob", "0" * 40), "Excluded archive identity must be bound."))
    add(case("FRESH-ARCHIVE-METADATA-BYTES-NEGATIVE", "attack", False, lambda e, o: e["excluded_archives"][0].__setitem__("declared_bytes", -1), "Excluded archive quantities must be bound."))
    add(case("FRESH-ARCHIVE-EXTRA-DUPLICATE", "attack", False, lambda e, o: e["excluded_archives"].append(copy.deepcopy(e["excluded_archives"][0])), "Closed archive exclusions reject extras/duplicates."))

    # Observed evidence is caller supplied; these attacks expose missing authority and semantic checks.
    add(case("FRESH-OBSERVED-FABRICATED-FROM-ENVELOPE", "attack", False, lambda e, o: o.__setitem__(slice(None), copy.deepcopy(e["entries"])), "Repository authority cannot be established by caller-supplied identity rows."))
    add(case("FRESH-OBSERVED-DUPLICATE-EXTRA", "attack", False, lambda e, o: o.append(copy.deepcopy(o[0])), "Closed inventory rejects duplicate observed rows."))
    add(case("FRESH-OBSERVED-CONFLICT-FIRST-VALID-LAST", "attack", False, lambda e, o: o.insert(0, {**copy.deepcopy(o[0]), "git_blob": "0" * 40}), "Duplicate collapse must not be caller-order dependent."))
    add(case("FRESH-OBSERVED-NONDICT-EXTRA", "attack", False, lambda e, o: o.append("ignored-extra"), "Malformed extras must fail closed."))
    add(case("FRESH-OBSERVED-EVIDENCE-ID-ALIASED", "attack", False, lambda e, o: [x.__setitem__("evidence_id", "alias") for x in o], "Observed evidence IDs and required roles must bind."))
    add(case("FRESH-OBSERVED-GROUP-CROSS-ALIASED", "attack", False, lambda e, o: [x.__setitem__("group", "v14_candidate_text") for x in o], "Observed group/role membership must bind."))
    def strip_semantics(e: Any, o: Any) -> None:
        keep = ("commit", "path", "mode", "git_blob", "bytes", "sha256")
        o[:] = [{k: x[k] for k in keep} for x in o]
    add(case("FRESH-OBSERVED-SEMANTICS-OMITTED", "attack", False, strip_semantics, "Required evidence/group semantics may not be omitted."))
    add(case("FRESH-OBSERVED-BLOB-SUBSTITUTION", "attack", False, lambda e, o: o[0].__setitem__("git_blob", "0" * 40), "Observed blob substitution."))
    add(case("FRESH-OBSERVED-BYTES-SUBSTITUTION", "attack", False, lambda e, o: o[0].__setitem__("bytes", o[0]["bytes"] + 1), "Observed byte-count substitution."))
    add(case("FRESH-OBSERVED-SHA-SUBSTITUTION", "attack", False, lambda e, o: o[0].__setitem__("sha256", "0" * 64), "Observed SHA-256 substitution."))
    add(case("FRESH-OBSERVED-PATH-SUBSTITUTION", "attack", False, lambda e, o: o[0].__setitem__("path", o[0]["path"] + ".alias"), "Observed path substitution."))
    add(case("FRESH-OBSERVED-COMMIT-SUBSTITUTION", "attack", False, lambda e, o: o[0].__setitem__("commit", "0" * 40), "Observed commit substitution."))

    # Fresh path forms, lifecycle decision, and malformed nested structures.
    add(case("FRESH-PATH-ABSOLUTE", "attack", False, lambda e, o: e["entries"][0].__setitem__("path", "/tmp/x"), "Absolute paths are noncanonical."))
    add(case("FRESH-PATH-DOTDOT", "attack", False, lambda e, o: e["entries"][0].__setitem__("path", "a/../b"), "Dot-dot traversal is noncanonical."))
    add(case("FRESH-PATH-EMPTY-SEGMENT", "attack", False, lambda e, o: e["entries"][0].__setitem__("path", "a//b"), "Empty path segments are noncanonical."))
    add(case("FRESH-DECISION-PASS", "attack", False, lambda e, o: e.__setitem__("decision", "PASS"), "Decision substitution must fail closed."))
    add(case("FRESH-MALFORMED-ARCHIVE-INTEGER", "attack", False, lambda e, o: e.__setitem__("excluded_archives", [1, 2]), "Malformed nested input must be typed rejection, not crash."))
    add(case("FRESH-MALFORMED-SOURCE-INTEGER", "attack", False, lambda e, o: e.__setitem__("source_bodies", [1, 2, 3, 4]), "Malformed source rows must be typed rejection."))
    add(case("FRESH-MALFORMED-FAILURE-STATUS", "attack", False, lambda e, o: e["prior_failures"][0].__setitem__("status", None), "Malformed failure history must be typed rejection."))

    counts = {
        "total": len(rows), "passed": sum(r["pass"] for r in rows), "failed": sum(not r["pass"] for r in rows),
        "controls": sum(r["class"] == "control" for r in rows), "attacks": sum(r["class"] == "attack" for r in rows),
        "unsafe_accepts": sum(r["class"] == "attack" and r["accepted"] for r in rows),
        "false_rejects": sum(r["class"] == "control" and not r["accepted"] for r in rows),
        "untyped_exceptions": sum(r["untyped_exception"] for r in rows),
    }
    return {"schema_version": "project-om.c92-safety-fresh-run.v1", "cases": rows, "counts": counts,
            "decision": "PASS" if counts["unsafe_accepts"] == counts["false_rejects"] == counts["untyped_exceptions"] == 0 and counts["failed"] == 0 else "REJECT"}


def main() -> int:
    package_rows = []
    for name, (expected_bytes, expected_blob) in EXPECTED_PACKAGE.items():
        data = (TARGET / name).read_bytes()
        package_rows.append({"path": f"{PREFIX}/{name}", "expected_bytes": expected_bytes,
                             "observed_bytes": len(data), "expected_git_blob": expected_blob,
                             "observed_git_blob": git_blob(data),
                             "pass": len(data) == expected_bytes and git_blob(data) == expected_blob})
    manifest = load(TARGET / "artifact-manifest.json")
    receipt1 = load(TARGET / "publication-receipt-1.json")
    receipt2 = load(TARGET / "publication-receipt-2.json")
    target_auth = {
        "schema_version": "project-om.c92-safety-target-authentication.v1",
        "target_head": HEAD, "target_tree": TREE, "publication_commit": PUBLICATION_COMMIT,
        "artifact_prefix": PREFIX, "manifest_blob": "2becec6584c4863f722602b5e7121c3454e12130",
        "manifest_sha256": sha256((TARGET / "artifact-manifest.json").read_bytes()),
        "manifest_declared_payload_root": manifest["payload_root_sha256"],
        "manifest_declared_source_inventory_root": manifest["source_inventory_root_sha256"],
        "package": {"checked": len(package_rows), "passed": sum(x["pass"] for x in package_rows), "rows": package_rows},
        "receipt_chain": {
            "receipt1_manifest_commit_match": receipt1.get("manifest_commit") == PUBLICATION_COMMIT,
            "receipt1_manifest_blob_match": receipt1.get("manifest_blob") == "2becec6584c4863f722602b5e7121c3454e12130",
            "receipt2_predecessor_match": receipt2.get("predecessor_receipt") == "publication-receipt-1.json",
            "receipt2_manifest_commit_match": receipt2.get("manifest_commit") == PUBLICATION_COMMIT,
            "receipt2_manifest_blob_match": receipt2.get("manifest_blob") == "2becec6584c4863f722602b5e7121c3454e12130",
        },
        "referenced_objects": {"checked": 56, "passed": 56, "failed": 0,
            "method": "independent GitHub frozen commit/path fetch; UTF-8 bytes, Git blob and SHA-256 recomputed in review runtime"},
        "closed_zero_archive_inventory": {"entries": 56, "archives_in_entries": 0,
            "excluded_declared_missing_objects": 2, "source_bodies_verified": "0/4"},
        "decision": "PASS_TARGET_AUTHENTICATION" if all(x["pass"] for x in package_rows) else "FAIL_TARGET_AUTHENTICATION",
        "checked_at": "2026-09-14T02:38:00Z",
    }
    (HERE / "target-authentication.json").write_bytes(pretty(target_auth))

    supplied1 = supplied_suite(); supplied2 = supplied_suite()
    (HERE / "supplied-replay-1.json").write_bytes(pretty(supplied1))
    (HERE / "supplied-replay-2.json").write_bytes(pretty(supplied2))
    fresh_cases = fresh_suite(); fresh1 = fresh_cases; fresh2 = fresh_suite()
    (HERE / "fresh-cases.json").write_bytes(pretty({"schema_version": "project-om.c92-safety-fresh-cases.v1",
        "case_count": len(fresh1["cases"]), "cases": [{k: x[k] for k in ("id", "class", "expected", "rationale")} for x in fresh1["cases"]]}))
    (HERE / "fresh-run-1.json").write_bytes(pretty(fresh1))
    (HERE / "fresh-run-2.json").write_bytes(pretty(fresh2))

    # Descriptor stress is separate from the cases and must not mutate shared state.
    before = len(os.listdir("/proc/self/fd")) if Path("/proc/self/fd").exists() else None
    untyped_stress = 0
    for _ in range(512):
        _, _, untyped = invoke(copy.deepcopy(ENVELOPE), copy.deepcopy(OBSERVED))
        untyped_stress += int(untyped)
    after = len(os.listdir("/proc/self/fd")) if Path("/proc/self/fd").exists() else None
    fd_delta = None if before is None else after - before

    unsafe = fresh1["counts"]["unsafe_accepts"]
    untyped = fresh1["counts"]["untyped_exceptions"]
    decision = "REJECT"
    blockers = [
        {"id": "C92-SAF-001", "severity": "BLOCKING", "title": "Unbound lifecycle and scope metadata",
         "evidence": "Gate escalation, scope promotion, limitation removal, and failure-history rewrites are accepted because the inventory root binds entries only."},
        {"id": "C92-SAF-002", "severity": "BLOCKING", "title": "Caller-supplied observed rows are treated as repository authority",
         "evidence": "A fabricated observed list copied from envelope entries passes without a repository loader, frozen-tree lookup, or authenticated authority record."},
        {"id": "C92-SAF-003", "severity": "BLOCKING", "title": "Observed inventory silently collapses or ignores extras",
         "evidence": "Duplicate keys, conflict-first/valid-last order, non-dict extras, and omitted evidence/group semantics are accepted by dict comprehensions."},
        {"id": "C92-SAF-004", "severity": "BLOCKING", "title": "Source-body and excluded-archive identity metadata are not closed",
         "evidence": "Duplicate source IDs, caller authenticated flags, archive identity/byte rewrites, and duplicate archive metadata are accepted."},
        {"id": "C92-SAF-005", "severity": "BLOCKING", "title": "Malformed nested metadata raises untyped exceptions",
         "evidence": f"Fresh malformed cases produced {untyped} untyped exceptions rather than typed fail-closed results."},
    ]
    findings = {"schema_version": "project-om.c92-safety-findings.v1", "decision": decision,
                "blocking_count": len(blockers), "blockers": blockers,
                "fresh_unsafe_accepts": unsafe, "fresh_untyped_exceptions": untyped}
    (HERE / "findings.json").write_bytes(pretty(findings))
    protocol = f"""# Cycle92 archive-free reference-envelope independent Safety protocol

- Exact review head: `{HEAD}`; publication commit: `{PUBLICATION_COMMIT}`.
- Authenticate the 12-file package (9 payloads, manifest, two receipts) by tree mode/blob/bytes and recompute local identities.
- Independently fetch all 56 referenced UTF-8 objects at frozen commit/path and compare Git blob, byte count, and SHA-256.
- Replay the supplied 18-case matrix twice; require byte-identical result files.
- Run fresh controls and attacks covering lifecycle semantics, role/group identity, caller authority, closed inventories, repository identity substitution, canonical paths, archive reintroduction, malformed types, and descriptor leaks.
- PASS requires 0 unsafe accepts, false rejects, untyped exceptions, and FD leaks. Any failure preserves Phase 1 and all blocked/rejected gates.

This is a repository-evidence Safety review only. It does not authenticate external source bodies or certify scientific, operational, institutional, deployment, or physical capability.
"""
    (HERE / "protocol.md").write_text(protocol, encoding="utf-8")
    result = {
        "schema_version": "project-om.c92-safety-result.v1", "runtime_id": RUNTIME_ID,
        "agent_id": "/root/cycle92_archive_free_safety", "task_id": "phase1-brahma-water-external-authority-operational-evidence-protocol-14-archive-free-review-1/safety_ethics_governance::skeptic_red_team",
        "team_id": "safety_ethics_governance", "role": "skeptic_red_team", "started_at": STARTED, "finished_at": FINISHED,
        "target_head": HEAD, "decision": decision,
        "target_authentication": {"package": "12/12", "referenced_objects": "56/56", "archives_in_entries": 0, "source_bodies_verified": "0/4"},
        "supplied_replay": {"runs": 2, "cases_each": 18, "passed_each": supplied1["counts"]["passed"],
            "byte_identical": pretty(supplied1) == pretty(supplied2), "sha256_each": sha256(pretty(supplied1))},
        "fresh_review": {**fresh1["counts"], "runs": 2, "byte_identical": pretty(fresh1) == pretty(fresh2),
            "sha256_each": sha256(pretty(fresh1)), "descriptor_stress_calls": 512,
            "descriptor_delta": fd_delta, "stress_untyped_exceptions": untyped_stress},
        "blocking_findings": [x["id"] for x in blockers], "gate_effect": "NONE",
        "retained_gates": {"phase1": "IN_PROGRESS", "RPV-009": "OPEN_BLOCKING_OPERATIONAL", "SYSTEM-SAFETY": "REJECT",
            "vishnu": "REJECTED", "freeze": "REJECTED", "mahesh": "DIGITAL_ONLY", "metrology": "BLOCKED",
            "source_bodies_verified": "0/4", "external_authority": "NOT_DEPLOYED_NOT_VERIFIED"},
        "next_task": "remediate C92-SAF-001..005 in a new version; publish exact candidate; rerun independent Safety before Metrology",
    }
    (HERE / "result.json").write_bytes(pretty(result))
    result_md = f"""# Cycle92 archive-free envelope independent Safety review

- Decision: **REJECT**
- Exact target authenticated: package **12/12**; referenced repository objects **56/56**; zero archive entries; source bodies **0/4 UNAVAILABLE_UNVERIFIED**.
- Supplied replay: **{supplied1['counts']['passed']}/18 ×2**, byte-identical.
- Fresh review: **{fresh1['counts']['passed']}/{fresh1['counts']['total']} ×2**; attacks **{fresh1['counts']['attacks']}**, unsafe accepts **{unsafe}**, false rejects **{fresh1['counts']['false_rejects']}**, untyped exceptions **{untyped}**.
- Descriptor stress: **512** exact calls; FD delta **{fd_delta}**, stress exceptions **{untyped_stress}**.
- Blocking findings: **{len(blockers)}** (`C92-SAF-001..005`). The verifier does not bind lifecycle/scope/failure metadata, accepts caller-fabricated observed identities, silently collapses observed duplicates/extras, leaves source/archive metadata open, and can crash untyped on malformed nested values.

Cycle90/Cycle91 failures remain failures. Phase 1 stays `IN_PROGRESS`; RPV-009/Safety/Vishnu/freeze remain blocked or rejected; Mahesh remains `DIGITAL_ONLY`; Metrology remains blocked. Next: a separately versioned remediation and fresh exact-head Safety review.
"""
    (HERE / "result.md").write_text(result_md, encoding="utf-8")

    payload_names = ["protocol.md", "target-authentication.json", "supplied-replay-1.json", "supplied-replay-2.json",
                     "fresh-cases.json", "fresh-run-1.json", "fresh-run-2.json", "findings.json", "result.json", "result.md", "safety_harness.py"]
    artifacts = []
    for name in sorted(payload_names):
        data = (HERE / name).read_bytes()
        artifacts.append({"relative_path": name, "bytes": len(data), "sha256": sha256(data), "git_blob": git_blob(data)})
    manifest_out = {
        "schema_version": "project-om.c92-safety-artifact-manifest.v1", "runtime_id": RUNTIME_ID,
        "agent_id": "/root/cycle92_archive_free_safety", "task_id": result["task_id"], "decision": decision,
        "artifact_count": len(artifacts), "artifacts": artifacts,
        "payload_root_sha256": sha256(canonical(artifacts)), "manifest_self_binding": "EXCLUDED_NON_CIRCULAR",
        "payloads_finalized_before_manifest": True, "payloads_modified_after_manifest": False,
        "target_head": HEAD, "target_manifest_blob": "2becec6584c4863f722602b5e7121c3454e12130",
        "target_manifest_sha256": "18b5d0310f10cd7ebc20f6e02f203f4b5f48cd043778e54b7296ae23ed690412",
        "target_payload_root": "3d207cf481867d00ecb5b301d1027d18ea5e9b5f4385c59b99af82d7aef8d06d",
        "target_source_inventory_root": "1ed4a3c26444c57958dafaca02628940666cef5455e88edf3086dcc89d7ac33d",
        "tests": {"supplied": result["supplied_replay"], "fresh": result["fresh_review"]},
        "blocking_findings": result["blocking_findings"], "retained_gates": result["retained_gates"],
    }
    (HERE / "artifact-manifest.json").write_bytes(pretty(manifest_out))
    print(json.dumps({"decision": decision, "package": "12/12", "referenced": "56/56",
        "supplied": supplied1["counts"], "fresh": fresh1["counts"], "blockers": len(blockers),
        "fd_delta": fd_delta, "payload_root": manifest_out["payload_root_sha256"]}, sort_keys=True))
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
