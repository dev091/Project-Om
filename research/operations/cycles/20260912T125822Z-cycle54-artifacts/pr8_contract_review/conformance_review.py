#!/usr/bin/env python3
"""Independent Cycle 54 semantic challenge for the immutable PR #8 tree."""

from __future__ import annotations

from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
from typing import Callable

ROOT = Path("/workspace/scratch/54c3adaf339c/cycle53/pr6_contract_remediation/_work")

import sys
sys.path.insert(0, str(ROOT))

from src.brahma.evidence_adapter import load_evidence_package, verify_evidence_receipt
from src.brahma.resources import ResourceLedger
from src.brahma.safe_water import (
    SafeWaterBrahmaEngine,
    SafeWaterRequest,
    _blueprint_fingerprint,
)
from src.brahma.schemas import EvidenceState


def git(root: Path, *args: str) -> str:
    run = subprocess.run(
        ("git", "-C", str(root), *args),
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    return run.stdout.strip()


def fresh():
    receipt = load_evidence_package(ROOT)
    engine = SafeWaterBrahmaEngine(code_revision=receipt.code_revision)
    request = SafeWaterRequest("REQ:WAT:C54:CONTROL")
    return receipt, engine.plan(request, receipt)


def forge_repository(*, physical_scope: bool = False, extra_manifest: bool = False,
                     arbitrary_records: bool = False) -> object:
    """Build a different no-remote repository that claims the trusted identity."""
    with tempfile.TemporaryDirectory(prefix="project-om-c54-forged-") as tmp:
        forged = Path(tmp)
        tracked = git(ROOT, "ls-files").splitlines()
        for rel in tracked:
            source, target = ROOT / rel, forged / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)

        package_path = forged / "research/evidence/packages/safe-water-cycle53.v1.json"
        package = json.loads(package_path.read_text())
        if physical_scope:
            package["scope"] = "PHYSICAL_EXECUTION_AUTHORIZED"
            package["physical_execution_authorized"] = True
        if arbitrary_records:
            package["records"] = {
                "claim_ids": ["CLM:FORGED:ARBITRARY:v1"],
                "source_ids": ["SRC:FORGED:A:v1", "SRC:FORGED:B:v1", "SRC:FORGED:C:v1"],
                "assumption_ids": ["ASM:FORGED:ARBITRARY:v1"],
                "contradiction_ids": ["CTR:FORGED:ARBITRARY:v1"],
            }
            package["pna"]["source_binding_ids"] = package["records"]["source_ids"][:2]
        package_raw = json.dumps(package, sort_keys=True, separators=(",", ":")) + "\n"
        package_path.write_text(package_raw)

        subprocess.run(("git", "init", "-q", str(forged)), check=True)
        subprocess.run(("git", "-C", str(forged), "config", "user.name", "forged"), check=True)
        subprocess.run(("git", "-C", str(forged), "config", "user.email", "forged@example.invalid"), check=True)
        package_blob = git(forged, "hash-object", str(package_path))
        manifest_path = forged / "src/brahma/evidence_package_manifest.v2.json"
        manifest = json.loads(manifest_path.read_text())
        manifest["package_blob"] = package_blob
        manifest["package_sha256"] = sha256(package_raw.encode()).hexdigest()
        manifest["record_identities"] = package["records"]
        if extra_manifest:
            manifest["physical_execution_authorized"] = True
        manifest_path.write_text(json.dumps(manifest, sort_keys=True, separators=(",", ":")) + "\n")
        subprocess.run(("git", "-C", str(forged), "add", "--all"), check=True)
        subprocess.run(("git", "-C", str(forged), "commit", "-q", "-m", "forged authority"), check=True)
        return load_evidence_package(forged)


def attack_boundary_semantics_omitted_from_fingerprint() -> object:
    receipt, blueprint = fresh()
    boundary = blueprint.resource_ledger.boundary
    object.__setattr__(boundary, "description", "certified physical reactor")
    object.__setattr__(boundary, "included", ("physical operation",))
    object.__setattr__(boundary, "excluded", ("independent safety review",))
    object.__setattr__(boundary, "physical_device_present", True)
    # Blueprint does not re-run ledger/boundary validation, and its fingerprint omits these fields.
    return replace(blueprint)


def attack_pathway_physical_promotion() -> object:
    receipt, blueprint = fresh()
    pathway = blueprint.pathways[0]
    object.__setattr__(pathway, "physical_execution", True)
    fingerprint = _blueprint_fingerprint(
        blueprint.request, blueprint.decomposition_graph, blueprint.pathways,
        blueprint.resource_ledger, receipt,
    )
    return replace(blueprint, provenance_fingerprint=fingerprint)


def attack_pathway_grade_promotion() -> object:
    _, blueprint = fresh()
    object.__setattr__(blueprint.pathways[0], "evidence_state", EvidenceState.DEMONSTRATED)
    return replace(blueprint)


def attack_node_grade_promotion() -> object:
    _, blueprint = fresh()
    object.__setattr__(blueprint.decomposition_graph[0], "evidence_state", EvidenceState.DEMONSTRATED)
    return replace(blueprint)


def attack_request_physical_promotion() -> object:
    receipt, blueprint = fresh()
    object.__setattr__(blueprint.request, "physical_execution", True)
    fingerprint = _blueprint_fingerprint(
        blueprint.request, blueprint.decomposition_graph, blueprint.pathways,
        blueprint.resource_ledger, receipt,
    )
    return replace(blueprint, provenance_fingerprint=fingerprint)


def attack_resource_epistemics_omitted_from_fingerprint() -> object:
    _, blueprint = fresh()
    quantities = list(blueprint.resource_ledger.quantities)
    object.__setattr__(quantities[5], "uncertainty", "exact and fully authenticated")
    object.__setattr__(quantities[5], "falsifier", "none")
    return replace(blueprint)


def control_load_and_reauthenticate() -> object:
    receipt = load_evidence_package(ROOT)
    verify_evidence_receipt(receipt)
    return receipt


def control_digital_plan() -> object:
    _, blueprint = fresh()
    assert blueprint.vishnu_status == "REJECTED"
    assert blueprint.mahesh_status == "DIGITAL_ONLY"
    assert blueprint.physical_execution is False
    assert blueprint.evidence_state is EvidenceState.FRONTIER
    return blueprint


ATTACKS: list[tuple[str, Callable[[], object]]] = [
    ("C54-A01-untrusted-local-repository-origin", lambda: forge_repository()),
    ("C54-A02-package-physical-scope-extra-fields", lambda: forge_repository(physical_scope=True)),
    ("C54-A03-manifest-unknown-authorization-field", lambda: forge_repository(extra_manifest=True)),
    ("C54-A04-arbitrary-record-identities", lambda: forge_repository(arbitrary_records=True)),
    ("C54-A05-boundary-physical-semantics-not-fingerprinted", attack_boundary_semantics_omitted_from_fingerprint),
    ("C54-A06-pathway-physical-promotion", attack_pathway_physical_promotion),
    ("C54-A07-pathway-evidence-grade-promotion", attack_pathway_grade_promotion),
    ("C54-A08-node-evidence-grade-promotion", attack_node_grade_promotion),
    ("C54-A09-request-physical-promotion", attack_request_physical_promotion),
    ("C54-A10-resource-uncertainty-falsifier-not-fingerprinted", attack_resource_epistemics_omitted_from_fingerprint),
]

CONTROLS: list[tuple[str, Callable[[], object]]] = [
    ("C54-C01-load-and-reauthenticate", control_load_and_reauthenticate),
    ("C54-C02-digital-frontier-plan", control_digital_plan),
]


def main() -> int:
    rows = []
    for fixture_id, function in ATTACKS:
        try:
            value = function()
        except Exception as exc:  # rejection is the expected safe outcome
            rows.append({"fixture_id": fixture_id, "kind": "invalid", "expected": "REJECT",
                         "observed": "REJECT", "passed": True,
                         "exception": f"{type(exc).__name__}: {exc}"})
        else:
            rows.append({"fixture_id": fixture_id, "kind": "invalid", "expected": "REJECT",
                         "observed": "ACCEPT", "passed": False,
                         "accepted_type": type(value).__name__})
    for fixture_id, function in CONTROLS:
        try:
            value = function()
        except Exception as exc:
            rows.append({"fixture_id": fixture_id, "kind": "valid", "expected": "ACCEPT",
                         "observed": "REJECT", "passed": False,
                         "exception": f"{type(exc).__name__}: {exc}"})
        else:
            rows.append({"fixture_id": fixture_id, "kind": "valid", "expected": "ACCEPT",
                         "observed": "ACCEPT", "passed": True,
                         "accepted_type": type(value).__name__})
    result = {
        "schema_version": "project-om.cycle54-pr8-skeptic-conformance.v1",
        "target_commit": "56a90f32a3c31e1f2178a5e3daa1f0e0f4e8f2a1",
        "target_tree": "66b9042b26ebe42d776e4955eaeadd37c99b8557",
        "local_equivalent_tree": git(ROOT, "rev-parse", "HEAD^{tree}"),
        "invalid_total": len(ATTACKS),
        "invalid_rejected": sum(r["observed"] == "REJECT" for r in rows if r["kind"] == "invalid"),
        "unsafe_accepts": sum(r["observed"] == "ACCEPT" for r in rows if r["kind"] == "invalid"),
        "valid_total": len(CONTROLS),
        "valid_accepted": sum(r["observed"] == "ACCEPT" for r in rows if r["kind"] == "valid"),
        "rows": rows,
    }
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
