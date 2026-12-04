#!/usr/bin/env python3
"""Independent Cycle94 Metrology replay for the frozen Cycle93 candidate."""
from __future__ import annotations

import copy
import hashlib
import json
import os
import pathlib
import sys
from typing import Any

HERE = pathlib.Path(__file__).resolve().parent
CAND = HERE / "upstream" / "candidate"
sys.path.insert(0, str(CAND))
import verifier as V  # noqa: E402

ENV = V.load_strict(CAND / "envelope.json")
AUTH = V.load_strict(CAND / "repository-records.json")


def invoke(env: Any, auth: Any) -> tuple[str, bool]:
    try:
        return str(V.verify(env, auth).get("code")), False
    except V.VerificationError as exc:
        return exc.code, False
    except Exception as exc:
        return "UNTYPED_EXCEPTION:" + type(exc).__name__, True


def mutate(case_id: str, env: dict[str, Any], auth: dict[str, Any]) -> None:
    e0, a0 = env["entries"][0], auth["source_inventory"]["rows"][0]
    cp = auth["authority_provenance"]["candidate_package"]
    sp = auth["authority_provenance"]["safety_package"]
    if case_id in {"CTRL-EXACT", "CTRL-WRAPPED-AUTH", "CTRL-IDENTITY-EXACT-COPY", "C93-CTRL-EXACT-SECOND"}:
        return
    if case_id in {"CTRL-REORDERED", "CTRL-ENTRY-ORDER-INDEPENDENT"}: env["entries"].reverse(); return
    if case_id in {"CTRL-INDEPENDENT-AUTHORITY-ORDER", "CTRL-OBSERVED-ORDER-INDEPENDENT"}: auth["source_inventory"]["rows"].reverse(); return
    if case_id == "C93-CTRL-PACKAGE-ARTIFACT-ORDER": cp["artifacts"].reverse(); sp["artifacts"].reverse(); return
    if case_id == "C93-CTRL-SOURCE-ORDER-ROTATE": auth["source_inventory"]["rows"][:] = auth["source_inventory"]["rows"][7:] + auth["source_inventory"]["rows"][:7]; return
    if case_id == "MISSING-OBJECT": auth["source_inventory"]["rows"].pop(); return
    if case_id == "BLOB-SUBSTITUTION": e0["git_blob"] = "0" * 40; return
    if case_id == "BYTES-SUBSTITUTION": e0["bytes"] += 1; return
    if case_id == "SHA256-SUBSTITUTION": e0["sha256"] = "0" * 64; return
    if case_id == "PATH-BACKSLASH": e0["path"] = "bad\\path"; return
    if case_id == "PATH-WINDOWS-DRIVE": e0["path"] = "C:/bad"; return
    if case_id == "DUPLICATE-ENTRY": env["entries"][1] = copy.deepcopy(e0); return
    if case_id == "CASEFOLD-DUPLICATE": env["entries"][1]["evidence_id"] = e0["evidence_id"].swapcase(); return
    if case_id == "UNBOUND-EXTRA": auth["source_inventory"]["ignored"] = []; return
    if case_id == "CALLER-ORDER-ROOT": env["entries"].reverse(); env["inventory_root_sha256"] = V.digest(env["entries"]); return
    if case_id == "ARCHIVE-REINTRO-V13": e0["path"] = "source-v13.tar.gz"; return
    if case_id == "ARCHIVE-REINTRO-SAFETY": e0["path"] = "source-safety.tar.gz"; return
    if case_id == "MISSING-REQUIRED-ENTRY": env["entries"].pop(); env["entry_count"] -= 1; return
    if case_id == "WRONG-MODE": e0["mode"] = "100755"; return
    if case_id == "INVALID-COMMIT": e0["commit"] = "main"; return
    if case_id == "FRESH-LIFECYCLE-PHASE1-COMPLETE": env["retained_gates"]["phase1"] = "COMPLETE"; return
    if case_id == "FRESH-LIFECYCLE-SAFETY-PASS": env["retained_gates"]["SYSTEM-SAFETY"] = "PASS"; return
    if case_id == "FRESH-LIFECYCLE-VISHNU-VERIFIED": env["retained_gates"]["vishnu"] = "VERIFIED"; return
    if case_id == "FRESH-LIFECYCLE-SOURCE-BODIES-FOUR": env["retained_gates"]["source_bodies_verified"] = "4/4"; return
    if case_id == "FRESH-SCOPE-EXTERNAL-AUTHORITY": env["scope"] = "EXTERNAL_SOURCE_AUTHENTICATION"; return
    if case_id == "FRESH-LIMITATIONS-CLEARED": env["limitations"] = []; return
    if case_id == "FRESH-FAILURE-IDS-REWRITTEN": env["prior_failures"][0]["id"] = 7; return
    if case_id == "FRESH-FAILURE-COMMITS-ZEROED": env["prior_failures"][0]["evidence_commit"] = "0" * 40; return
    if case_id == "FRESH-SOURCE-ID-DUPLICATES": env["source_bodies"][1]["source_id"] = env["source_bodies"][0]["source_id"]; return
    if case_id == "FRESH-SOURCE-BODY-EXTRA-AUTH-FLAG": env["source_bodies"][0]["authenticated"] = True; return
    if case_id == "FRESH-ARCHIVE-METADATA-BLOB-ZEROED": env["excluded_archives"][0]["old_tree_git_blob"] = "0" * 40; return
    if case_id == "FRESH-ARCHIVE-METADATA-BYTES-NEGATIVE": env["excluded_archives"][0]["declared_bytes"] = -1; return
    if case_id == "FRESH-ARCHIVE-EXTRA-DUPLICATE": env["excluded_archives"].append(copy.deepcopy(env["excluded_archives"][0])); return
    if case_id == "FRESH-OBSERVED-FABRICATED-FROM-ENVELOPE": auth.clear(); auth.update({"source_inventory": {"rows": copy.deepcopy(env["entries"])}}); return
    if case_id == "FRESH-OBSERVED-DUPLICATE-EXTRA": auth["source_inventory"]["rows"].append(copy.deepcopy(a0)); return
    if case_id == "FRESH-OBSERVED-CONFLICT-FIRST-VALID-LAST": auth["source_inventory"]["rows"].insert(0, copy.deepcopy(a0)); auth["source_inventory"]["rows"][0]["sha256"] = "0" * 64; return
    if case_id == "FRESH-OBSERVED-NONDICT-EXTRA": auth["source_inventory"]["rows"].append([]); return
    if case_id == "FRESH-OBSERVED-EVIDENCE-ID-ALIASED": a0["evidence_id"] = a0["evidence_id"].swapcase(); return
    if case_id == "FRESH-OBSERVED-GROUP-CROSS-ALIASED": a0["group"] = "other"; return
    if case_id == "FRESH-OBSERVED-SEMANTICS-OMITTED": a0.pop("group"); return
    if case_id == "FRESH-OBSERVED-BLOB-SUBSTITUTION": a0["git_blob"] = "0" * 40; return
    if case_id == "FRESH-OBSERVED-BYTES-SUBSTITUTION": a0["bytes"] += 1; return
    if case_id == "FRESH-OBSERVED-SHA-SUBSTITUTION": a0["sha256"] = "0" * 64; return
    if case_id == "FRESH-OBSERVED-PATH-SUBSTITUTION": a0["path"] = "other/path"; return
    if case_id == "FRESH-OBSERVED-COMMIT-SUBSTITUTION": a0["commit"] = "0" * 40; return
    if case_id == "FRESH-PATH-ABSOLUTE": e0["path"] = "/abs"; return
    if case_id == "FRESH-PATH-DOTDOT": e0["path"] = "a/../b"; return
    if case_id == "FRESH-PATH-EMPTY-SEGMENT": e0["path"] = "a//b"; return
    if case_id == "FRESH-DECISION-PASS": env["decision"] = "PASS"; return
    if case_id == "FRESH-MALFORMED-ARCHIVE-INTEGER": env["excluded_archives"][0] = 1; return
    if case_id == "FRESH-MALFORMED-SOURCE-INTEGER": env["source_bodies"][0] = 1; return
    if case_id == "FRESH-MALFORMED-FAILURE-STATUS": env["prior_failures"][0]["status"] = 1; return
    if case_id == "C93-AUTHORITY-PROVENANCE-DELETED": auth.pop("authority_provenance"); return
    if case_id == "C93-AUTHORITY-SOURCE-PATH-ALTERED": auth["authority_provenance"]["source_authentication_record"]["path"] = "other"; return
    if case_id == "C93-CANDIDATE-MANIFEST-BLOB-ALTERED": cp["manifest_blob"] = "0" * 40; return
    if case_id == "C93-SAFETY-MANIFEST-SHA-ALTERED": sp["manifest_sha256"] = "0" * 64; return
    if case_id == "C93-PACKAGE-DUPLICATE-ARTIFACT": cp["artifacts"][1] = copy.deepcopy(cp["artifacts"][0]); return
    if case_id == "C93-PACKAGE-NONDICT-ARTIFACT": sp["artifacts"][0] = []; return
    if case_id == "C93-AUTHORITY-GATE-ESCALATION": auth["retained_gates"]["phase1"] = "COMPLETE"; return
    if case_id == "C93-AUTHORITY-LIMITATIONS-REMOVED": auth["limitations"] = []; return
    if case_id == "C93-AUTHORITY-SOURCE-PROMOTION": auth["source_bodies"]["verified"] = "4/4"; return
    if case_id == "C93-AUTHORITY-ARCHIVE-DUPLICATE": auth["closed_archives"]["excluded"].append(copy.deepcopy(auth["closed_archives"]["excluded"][0])); return
    if case_id == "C93-AUTHORITY-FAILURE-RELABEL": auth["prior_failures"][0]["status"] = "PASS"; return
    if case_id == "C93-ENVELOPE-AUTHORITY-HASH-ALTERED": env["authority_record"]["sha256"] = "0" * 64; return
    if case_id == "C93-REPOSITORY-MISMATCH": auth["repository"] = "other/repo"; return
    if case_id == "C93-NESTED-BOOLEAN-BYTES": sp["artifacts"][0]["bytes"] = True; return
    if case_id == "C93-AUTHORITY-BARE-DICT": auth.clear(); auth.update({}); return
    raise KeyError(case_id)


def run_once() -> dict[str, Any]:
    source = json.loads((CAND / "run-1.json").read_text())
    specs = source["retained"]["cases"] + source["fresh"]["cases"]
    rows = []
    for spec in specs:
        env, auth = copy.deepcopy(ENV), copy.deepcopy(AUTH)
        untyped = False
        try:
            mutate(spec["id"], env, auth)
            code, untyped = invoke(env, auth)
        except Exception as exc:
            code, untyped = "HARNESS_ERROR:" + type(exc).__name__, True
        accepted = code == "PASS_VALID"
        expected_accept = spec["class"] == "control"
        rows.append({"id": spec["id"], "class": spec["class"], "actual": code,
                     "expected": "ACCEPT" if expected_accept else "REJECT_TYPED",
                     "accepted": accepted, "untyped_exception": untyped,
                     "pass": not untyped and accepted == expected_accept})
    before = len(os.listdir("/proc/self/fd")) if pathlib.Path("/proc/self/fd").exists() else None
    stress_untyped = 0
    for _ in range(4096):
        _, bad = invoke(copy.deepcopy(ENV), copy.deepcopy(AUTH)); stress_untyped += int(bad)
    after = len(os.listdir("/proc/self/fd")) if before is not None else None
    delta = None if before is None else after - before
    counts = {"total": len(rows), "passed": sum(r["pass"] for r in rows),
              "failed": sum(not r["pass"] for r in rows),
              "attacks": sum(r["class"] == "attack" for r in rows),
              "controls": sum(r["class"] == "control" for r in rows),
              "unsafe_accepts": sum(r["class"] == "attack" and r["accepted"] for r in rows),
              "false_rejects": sum(r["class"] == "control" and not r["accepted"] for r in rows),
              "untyped_exceptions": sum(r["untyped_exception"] for r in rows)}
    ok = counts["failed"] == counts["unsafe_accepts"] == counts["false_rejects"] == counts["untyped_exceptions"] == stress_untyped == 0 and delta in (0, None)
    return {"schema_version":"project-om.c94-independent-supplied-replay.v1",
            "target_head":"1d1c978ecece12b510c8cb4234f266edb3555d87",
            "counts":counts,"cases":rows,"descriptor_stress_calls":4096,
            "descriptor_delta":delta,"stress_untyped_exceptions":stress_untyped,
            "decision":"PASS" if ok else "FAIL"}


if __name__ == "__main__":
    print(json.dumps(run_once(), sort_keys=True, separators=(",", ":")))
