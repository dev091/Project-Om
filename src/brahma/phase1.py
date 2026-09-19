"""Runnable bounded analytical preview: request -> blueprint -> verification.

This does not issue EvidencePackageReceipt or replace SafeWaterBrahmaEngine's
stricter repository-authority contract. No network, simulation solver, physical
execution, scientific approval or automatic promotion is performed.

From a clean inspected checkout: python -m src.brahma.phase1
--require-acceptance returns exit 3 while scientific/review gates remain open.
"""
from __future__ import annotations
import argparse
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
from src.council.source_mapping import strict_json, validate_mapping
from src.simulation.water_reference import evaluate
from src.vishnu.water_reference import verify_reference

ROOT = Path(__file__).resolve().parents[2]
REQUEST = "benchmarks/phase1_water_request.json"
WATER = "benchmarks/water_reference.json"
CYCLES = "research/operations/cycles/"
MAPPING = CYCLES + "20260915T090428Z-cycle121-artifacts/source_mapping_v9/shared-key-mapping.v9.json"
ENVELOPE = CYCLES + "20260914T024049Z-cycle93-artifacts/archive_free_remediation/envelope.json"
RIGHTS = CYCLES + "20260914T215606Z-cycle111-artifacts/source_mapping/source-rights-ledger.snapshot.json"
FILES = (REQUEST, WATER, MAPPING, ENVELOPE, RIGHTS)
EXPECTED_REQUEST = (
    ("schema", "om-phase1-analytical-request/v1"),
    ("request_id", "REQ:PHASE1:WATER:v1"), ("target", "H2O"),
    ("phase", "liquid"), ("amount_mol", "1"), ("temperature_K", "298.15"),
    ("pressure_bar", "1"), ("hydrogen_mol", "1"), ("oxygen_mol", "0.5"),
    ("physical_execution", False),
)
LEVELS = (
    ("product", "one mole liquid water analytical target", "APPLICABLE"),
    ("system", "no physical system", "NOT_APPLICABLE"),
    ("component", "no fabricated component", "NOT_APPLICABLE"),
    ("material", "liquid water reference", "APPLICABLE"),
    ("molecular", "H2O formula identity", "APPLICABLE"),
    ("elemental", "existing hydrogen and oxygen inventory", "APPLICABLE"),
    ("atomic", "element counts only; isotope composition unresolved", "BOUNDED"),
    ("quantum_physical_model", "no quantum or dynamic solver", "UNKNOWN"),
)


def canonical(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"),
                       ensure_ascii=True, allow_nan=False) + "\n").encode("utf-8")


def build_preview(request_raw: bytes, water_raw: bytes, mapping_raw: bytes,
                  envelope_raw: bytes, rights_raw: bytes) -> dict:
    """Pure bounded build from pinned identity-checked repository inputs.

    Returned dictionaries are reports, not trusted authority objects. Re-run
    verification on use. Source-body authenticity is explicitly NOT inferred.
    """
    request = strict_json(request_raw, max_bytes=8192)
    expected = dict(EXPECTED_REQUEST)
    if set(request) != set(expected) or any(
            type(request[k]) is not type(v) or request[k] != v for k, v in expected.items()):
        raise ValueError("UNSUPPORTED_PHASE1_REQUEST")
    mapping = validate_mapping(mapping_raw, water_reference_raw=water_raw,
                               envelope_raw=envelope_raw, rights_raw=rights_raw)
    manifest, rights = strict_json(water_raw), strict_json(rights_raw)
    if manifest["inputs"] != {"hydrogen_mol": request["hydrogen_mol"],
            "oxygen_mol": request["oxygen_mol"], "target_water_mol": request["amount_mol"]}:
        raise ValueError("REQUEST_MANIFEST_MISMATCH")
    calculation = evaluate(manifest)
    verification = verify_reference(manifest, calculation)
    if verification["result"] != "PASS_NUMERICAL_CONSISTENCY":
        raise ValueError("REFERENCE_CROSSCHECK_FAILED")
    claims = [{**c, "evidence_status": "REFERENCE_METADATA_ONLY_NOT_BODY_AUTHENTICATED"}
              for c in manifest["claims"]]
    claim_ids = [c["claim_id"] for c in claims]
    source_ids = [s["source_id"] for s in manifest["sources"]]
    assumptions = [{"assumption_id": "ASM:PHASE1:" + k.upper() + ":v1",
        "name": k, "statement": v, "source_ids": source_ids,
        "status": "DECLARED_MODEL_ASSUMPTION"}
        for k, v in sorted(manifest["assumptions"].items())]
    contradictions = [{"contradiction_id": "CTR:PHASE1:SOURCE_BODY:v1",
        "statement": "Repository identity and citation links do not authenticate publisher bodies",
        "source_ids": source_ids, "status": "UNRESOLVED"}]
    nodes, parent = [], None
    for level, name, applicability in LEVELS:
        node_id = "NODE:PHASE1:" + level.upper() + ":v1"
        nodes.append({"node_id": node_id, "parent_id": parent, "level": level,
            "name": name, "applicability": applicability,
            "claim_ids": claim_ids, "source_ids": source_ids,
            "assumption_ids": [a["assumption_id"] for a in assumptions],
            "contradiction_ids": [contradictions[0]["contradiction_id"]]})
        parent = node_id
    resources = [{"quantity_id": "QTY:PHASE1:" + key.upper() + ":v1",
        "name": key, "value": value,
        "unit": "kJ" if key.endswith("_kJ") else "mol" if key.endswith("_mol") else "g",
        "status": "UNKNOWN" if value is None else "ANALYTICAL_MODEL_OUTPUT"}
        for key, value in sorted(calculation["outputs"].items())]
    source_gaps = [{"source_id": s["source_id"], "url": s["canonical_url"],
        "retention_disposition": s["private_repository_full_body_retention"],
        "authentication_status": s["disposition"]} for s in rights["sources"]]
    return {"schema": "om-phase1-analytical-preview/v1", "request": request,
        "request_sha256": sha256(request_raw).hexdigest(),
        "scope": "SOFTWARE_PREVIEW_NOT_AUTHORITY_BACKED_SAFE_WATER_BLUEPRINT",
        "blueprint": {"decomposition_graph": nodes, "claims": claims,
            "sources": manifest["sources"], "assumptions": assumptions,
            "contradictions": contradictions, "resources": resources,
            "pathways": [{"pathway_id": "PATH:PHASE1:ANALYTICAL:v1",
                "description": "Existing-feedstock endpoint accounting, not an apparatus or fabrication recipe",
                "source_ids": source_ids, "physical_execution": False}],
            "unknowns": manifest["unknowns"], "source_uncertainty": calculation["source_uncertainty"]},
        "reference_result": calculation, "numerical_verification": verification,
        "source_mapping": asdict(mapping),
        "readiness": {"status": "BLOCKED_SCIENTIFIC_ACCEPTANCE",
            "software_preview_completed": True, "source_bodies_authenticated": mapping.source_bodies_authenticated,
            "phase1_complete": False, "physical_execution": False,
            "required_gates": ["FINAL_EXACT_HEAD_INDEPENDENT_REVIEW", "SOURCE_RIGHTS_AND_AUTHENTICATION",
                "AUTHORITY_BACKED_CURRENT_BLUEPRINT", "WORKBENCH_CONTINUITY_DISPOSITION", "MAINTAINER_ACCEPTANCE"],
            "source_gaps": source_gaps,
            "legacy_vishnu_status": "REJECTED", "mahesh_scope": "DIGITAL_ONLY"}}


def git(repo: Path, *args: str) -> bytes:
    return subprocess.check_output(["git", "-C", str(repo), *args],
                                   stderr=subprocess.PIPE, timeout=30)


def run_checkout(repo: Path = ROOT) -> dict:
    """Read only a clean trusted checkout; this is not a malicious-code sandbox."""
    repo = repo.resolve()
    if repo != ROOT.resolve():
        raise ValueError("IMPORTED_CODE_CHECKOUT_MISMATCH")
    head = git(repo, "rev-parse", "HEAD").decode().strip()
    if re.fullmatch(r"[0-9a-f]{40}", head) is None:
        raise ValueError("EXACT_HEAD_REQUIRED")
    git(repo, "diff", "--exit-code", head)
    git(repo, "diff", "--cached", "--exit-code", head)
    inputs, identities = [], []
    for path in FILES:
        if (repo / path).is_symlink():
            raise ValueError("REGULAR_INPUT_FILE_REQUIRED")
        raw = git(repo, "show", head + ":" + path)
        if len(raw) > 1_000_000 or (repo/path).read_bytes() != raw:
            raise ValueError("INPUT_BYTES_MISMATCH")
        inputs.append(raw)
        identities.append({"path": path, "bytes": len(raw), "sha256": sha256(raw).hexdigest()})
    report = build_preview(*inputs)
    git(repo, "diff", "--exit-code", head)
    git(repo, "diff", "--cached", "--exit-code", head)
    if git(repo, "rev-parse", "HEAD").decode().strip() != head:
        raise ValueError("CHECKOUT_MOVED")
    report["provenance"] = {"code_commit": head,
        "code_tree": git(repo, "rev-parse", head+"^{tree}").decode().strip(),
        "inputs": identities, "binding_scope": "LOCAL_GIT_CHECKOUT_NOT_PUBLISHER_AUTHENTICATION"}
    report["report_sha256"] = sha256(canonical(report)).hexdigest()
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-acceptance", action="store_true")
    args = parser.parse_args()
    try:
        report = run_checkout()
    except (ValueError, TypeError, OSError, subprocess.SubprocessError) as exc:
        print(json.dumps({"status": "REJECT", "reason": str(exc)}), file=sys.stderr)
        return 2
    sys.stdout.buffer.write(canonical(report))
    return 3 if args.require_acceptance and not report["readiness"]["phase1_complete"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
