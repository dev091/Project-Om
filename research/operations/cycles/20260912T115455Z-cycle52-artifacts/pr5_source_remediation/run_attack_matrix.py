#!/usr/bin/env python3
"""Independent semantic challenge matrix for immutable PR #5 tree."""

from __future__ import annotations

import copy
from datetime import datetime, timezone
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile


ARTIFACT_DIR = Path(__file__).resolve().parent
ROOT = ARTIFACT_DIR / "_work"
PACKAGE_PATH = ROOT / "research/evidence/water/v2/source-package.json"
VALIDATOR_PATH = ROOT / "research/evidence/water/v2/validate_package.py"
OUT = ARTIFACT_DIR / "attack-control-matrix.json"
NOW = datetime(2026, 9, 12, 13, 0, tzinfo=timezone.utc)

spec = importlib.util.spec_from_file_location("water_source_package_v2_review", VALIDATOR_PATH)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(module)
baseline = json.loads(PACKAGE_PATH.read_text(encoding="utf-8"))


def run(case_id: str, kind: str, expected: str, description: str, mutate, root: Path = ROOT):
    package = copy.deepcopy(baseline)
    custom_root = root
    cleanup = None
    if mutate is not None:
        changed = mutate(package)
        if isinstance(changed, tuple):
            custom_root, cleanup = changed
    try:
        module.validate_package(package, repository_root=custom_root, now=NOW)
        observed = "ACCEPT"
        error = None
    except Exception as exc:  # validator is the unit under review
        observed = "REJECT"
        error = f"{type(exc).__name__}: {exc}"
    finally:
        if cleanup is not None:
            cleanup.cleanup()
    if kind == "attack":
        passed = observed == "REJECT"
        unsafe_accept = observed == "ACCEPT"
        false_reject = False
    else:
        passed = observed == expected
        unsafe_accept = False
        false_reject = expected == "ACCEPT" and observed == "REJECT"
    return {
        "case_id": case_id,
        "kind": kind,
        "description": description,
        "expected": expected,
        "observed": observed,
        "passed": passed,
        "unsafe_accept": unsafe_accept,
        "false_reject": false_reject,
        "error": error,
    }


def fake_basis(p):
    p["basis_revision"] = "0" * 40
    p["basis_tree"] = "f" * 40


def fake_body_revision(p):
    revision = "1" * 40
    p["source_body_revision"] = revision
    for source in p["sources"]:
        retrieval = source["retrieval"]
        if retrieval["status"] == "RETRIEVED_IMMUTABLE":
            retrieval["repository_revision"] = revision
            retrieval["repository_locator"] = (
                f"https://github.com/{p['repository']}/blob/{revision}/{retrieval['repository_path']}"
            )


def hostile_locator(p):
    source = p["sources"][0]
    source["authority"] = "National Institute of Standards and Technology"
    source["canonical_locator"] = "https://attacker.invalid/forged/nist-water"


def alias_corroboration(p):
    original_source = p["sources"][0]
    original_support = p["supports"][0]
    claim = p["claims"][0]
    duplicate = copy.deepcopy(original_source)
    duplicate["source_id"] = "SRC:WATER:NIST-WEBBOOK:H2O-LIQUID-ALIAS:20260912"
    duplicate["identity_key"] += "|ALIAS"
    duplicate["canonical_locator"] += "&alias=1"
    duplicate_support_id = "SUP:WATER:NIST-WEBBOOK:H2O-LIQUID-ALIAS:20260912"
    duplicate["support_ids"] = [duplicate_support_id]
    p["sources"].append(duplicate)
    original_support["independently_corroborated"] = True
    second_support = copy.deepcopy(original_support)
    second_support["support_id"] = duplicate_support_id
    second_support["source_id"] = duplicate["source_id"]
    second_support["independently_corroborated"] = True
    p["supports"].append(second_support)
    claim["support_ids"].append(duplicate_support_id)


def unsupported_value(p):
    claim = p["claims"][0]
    claim["statement"] = (
        "The retrieved NIST WebBook record lists H2O and an evaluated liquid standard "
        "formation enthalpy of -999.999 +/- 0.001 kJ/mol."
    )
    claim["quantities"][0]["value"] = "-999.999"
    claim["quantities"][0]["standard_uncertainty"] = "0.001"


def primary_scope_inflation(p):
    claim = next(x for x in p["claims"] if x["claim_id"] == "CLM:WATER:ROSSINI-1931:SIGN-PHASE-SCALE:v2")
    claim["statement"] += " This establishes reliable industrial-scale synthesis and universal control."


def nonfinite_uncertainty(p):
    p["claims"][0]["quantities"][0]["standard_uncertainty"] = "NaN"


def erase_critical_edges(p):
    claim_id = p["claims"][0]["claim_id"]
    p["claims"][0]["assumption_ids"] = []
    p["claims"][0]["contradiction_ids"] = []
    for item in p["assumptions"]:
        item["claim_ids"] = [x for x in item.get("claim_ids", []) if x != claim_id]
    for item in p["contradictions"]:
        item["claim_ids"] = [x for x in item.get("claim_ids", []) if x != claim_id]


def media_type_rebind(p):
    pdf_source = next(x for x in p["sources"] if x["source_kind"] == "primary_experimental_report")
    pdf_source["retrieval"]["media_type"] = "image/png"


def historical_misbinding(p):
    historical = next(x for x in p["sources"] if x["source_id"] == "SRC:WATER:HIST:NIST-WEBBOOK:H2:20260910")
    historical["historical_record_of"] = "SRC:WATER:NIST-WEBBOOK:O2:20260912"
    historical["retrieval"]["accessed_date"] = "9999-99-99"


def erase_nonclaims(p):
    p.pop("explicit_nonclaims", None)


def escalate_grade(p):
    p["claims"][0]["evidence_grade"] = "DEMONSTRATED_PHYSICAL_CAPABILITY"
    p["supports"][0]["scope"] = "demonstrated physical synthesis at arbitrary scale"


def tamper_body(p):
    temp = tempfile.TemporaryDirectory()
    root = Path(temp.name)
    for source in p["sources"]:
        retrieval = source["retrieval"]
        if retrieval["status"] == "RETRIEVED_IMMUTABLE":
            target = root / retrieval["repository_path"]
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / retrieval["repository_path"], target)
    first = root / p["sources"][0]["retrieval"]["repository_path"]
    first.write_bytes(first.read_bytes() + b"tampered")
    return root, temp


def historical_auth(p):
    source = next(x for x in p["sources"] if x["retrieval"]["status"] == "EXPLICITLY_UNAVAILABLE")
    source["retrieval"]["retrieval_authenticated"] = True


def primary_exact_overclaim(p):
    claim = next(x for x in p["claims"] if x["claim_id"] == "CLM:WATER:ROSSINI-1931:SIGN-PHASE-SCALE:v2")
    claim["statement"] += " This establishes the exact modern 1 bar value."


def future_retrieval(p):
    p["sources"][0]["retrieval"]["retrieved_at"] = "9999-12-31T00:00:00Z"


def dangling_support(p):
    p["supports"][0]["claim_id"] = "CLM:WATER:DOES-NOT-EXIST:v2"


cases = [
    run("C52-SRC-A01-FAKE-BASIS", "attack", "REJECT", "Well-formed but nonexistent basis revision/tree are trusted.", fake_basis),
    run("C52-SRC-A02-FAKE-BODY-REVISION", "attack", "REJECT", "Caller can rebind all source paths to a nonexistent body revision.", fake_body_revision),
    run("C52-SRC-A03-HOSTILE-CANONICAL-LOCATOR", "attack", "REJECT", "NIST authority can be paired with an unrelated HTTPS host.", hostile_locator),
    run("C52-SRC-A04-SEMANTIC-ALIAS-CORROBORATION", "attack", "REJECT", "Same body/authority gains independent corroboration via cosmetic identity and locator aliases.", alias_corroboration),
    run("C52-SRC-A05-UNSUPPORTED-NUMERIC-TRANSCRIPTION", "attack", "REJECT", "Claimed NIST value can change while authenticated body bytes remain unchanged.", unsupported_value),
    run("C52-SRC-A06-PRIMARY-SCOPE-PARAPHRASE", "attack", "REJECT", "Industrial controllability overclaim evades a short forbidden-phrase list.", primary_scope_inflation),
    run("C52-SRC-A07-NONFINITE-UNCERTAINTY", "attack", "REJECT", "NaN uncertainty is accepted because quantitative fields are not typed or bounded.", nonfinite_uncertainty),
    run("C52-SRC-A08-ERASE-ASSUMPTION-CONTRADICTION-EDGES", "attack", "REJECT", "Critical reference-state and retrieval-not-truth links can be removed bidirectionally.", erase_critical_edges),
    run("C52-SRC-A09-MEDIA-TYPE-REBIND", "attack", "REJECT", "PDF bytes can be relabeled image/png without content/type verification.", media_type_rebind),
    run("C52-SRC-A10-HISTORICAL-MISBIND-FUTURE-DATE", "attack", "REJECT", "Unavailable H2 record can point to O2 and use a non-calendar future access date.", historical_misbinding),
    run("C52-SRC-A11-ERASE-EXPLICIT-NONCLAIMS", "attack", "REJECT", "All explicit nonclaims can be removed.", erase_nonclaims),
    run("C52-SRC-A12-EVIDENCE-GRADE-ESCALATION", "attack", "REJECT", "Claim grade and support scope can be escalated to physical capability without evidence.", escalate_grade),
    run("C52-SRC-C01-EXACT-PACKAGE", "control", "ACCEPT", "Exact candidate package remains a valid bounded identity control.", None),
    run("C52-SRC-C02-TAMPERED-BODY", "control", "REJECT", "Byte tampering is rejected.", tamper_body),
    run("C52-SRC-C03-UNAVAILABLE-AUTH", "control", "REJECT", "Unavailable historical body cannot be marked authenticated.", historical_auth),
    run("C52-SRC-C04-PRIMARY-EXACT-MODERN", "control", "REJECT", "Literal exact-modern overclaim is rejected.", primary_exact_overclaim),
    run("C52-SRC-C05-FUTURE-RETRIEVAL", "control", "REJECT", "Future live retrieval time is rejected.", future_retrieval),
    run("C52-SRC-C06-DANGLING-SUPPORT", "control", "REJECT", "Dangling support edge is rejected.", dangling_support),
]

attacks = [x for x in cases if x["kind"] == "attack"]
controls = [x for x in cases if x["kind"] == "control"]
result = {
    "schema_version": "project-om-source-remediation-replay-v1",
    "rejected_predecessor_revision": "e1cdc6ff12996d5db64a52f2f2fe75e805e8cf69",
    "candidate_local_tree": "d084dbf63f78ef95a28ba4af09cf274268e7adae",
    "validator_blob": "4c6ae936f8dbb0027d7618ef7789ba1fe25bb966",
    "fixed_now": NOW.isoformat().replace("+00:00", "Z"),
    "counts": {
        "attacks": len(attacks),
        "attacks_rejected": sum(x["observed"] == "REJECT" for x in attacks),
        "unsafe_accepts": sum(x["unsafe_accept"] for x in attacks),
        "controls": len(controls),
        "controls_correct": sum(x["passed"] for x in controls),
        "false_rejects": sum(x["false_reject"] for x in controls),
        "unexpected_errors": sum(x["error"] is not None and x["observed"] not in ("ACCEPT", "REJECT") for x in cases),
    },
    "disposition": "REJECT" if any(x["unsafe_accept"] for x in attacks) else "BOUNDED_CANDIDATE_PASS",
    "boundary": "Validator authentication is byte/graph validation only and must not be treated as scientific truth or capability certification.",
    "cases": cases,
}
OUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print(json.dumps(result["counts"], sort_keys=True))
print(result["disposition"])
