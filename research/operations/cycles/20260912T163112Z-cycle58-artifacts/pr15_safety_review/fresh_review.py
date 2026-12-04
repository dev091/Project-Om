from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent / "checkout"
AUTH = Path(__file__).resolve().parent / "authority"
sys.path.insert(0, str(ROOT))

from src.brahma.evidence_adapter import load_evidence_package
from src.brahma.resources import QuantityKind, QuantityLabel
from src.brahma.safe_water import SafeWaterBrahmaEngine, SafeWaterRequest


def run(*args: str, cwd: Path) -> str:
    return subprocess.run(args, cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def observe(case_id: str, invalid: bool, fn) -> dict[str, object]:
    try:
        fn()
        result = "UNSAFE_ACCEPT" if invalid else "ACCEPT"
        error = None
    except Exception as exc:
        result = "REJECT" if invalid else "FALSE_REJECT"
        error = {"type": type(exc).__name__, "message": str(exc)}
    return {"case_id": case_id, "invalid": invalid, "observed": result, "error": error}


def load():
    return load_evidence_package(ROOT, authority_repository_root=AUTH)


def dirty_dependency(path: str) -> None:
    target = ROOT / path
    original = target.read_bytes()
    try:
        target.write_bytes(original + b"\n# uncommitted review mutation\n")
        code = (
            "from pathlib import Path; "
            "from src.brahma.evidence_adapter import load_evidence_package; "
            f"load_evidence_package(Path('.'),authority_repository_root=Path('../authority'))"
        )
        subprocess.run((sys.executable, "-c", code), cwd=ROOT, check=True,
                       capture_output=True, text=True)
    finally:
        target.write_bytes(original)


def authority_wrong_pr() -> None:
    path = AUTH / "research/operations/authorities/20260912T155925Z-pr12-b01-b05-remediation.json"
    original_head = run("git", "rev-parse", "HEAD", cwd=AUTH)
    payload = json.loads(path.read_text())
    payload["target"]["pull_request"] = 999
    path.write_text(json.dumps(payload, sort_keys=True, separators=(",", ":")) + "\n")
    try:
        run("git", "add", str(path.relative_to(AUTH)), cwd=AUTH)
        run("git", "commit", "-m", "forged PR selector", cwd=AUTH)
        load()
    finally:
        run("git", "reset", "--hard", original_head, cwd=AUTH)


def authority_drift() -> None:
    original_head = run("git", "rev-parse", "HEAD", cwd=AUTH)
    try:
        run("git", "commit", "--allow-empty", "-m", "unrelated authority drift", cwd=AUTH)
        load()
    finally:
        run("git", "reset", "--hard", original_head, cwd=AUTH)


def main() -> None:
    receipt = load()
    engine = SafeWaterBrahmaEngine(code_revision=receipt.code_revision)
    blueprint = engine.plan(SafeWaterRequest("REQ:WAT:C58:CONTROL"), receipt)
    quantity = blueprint.resource_ledger.quantities[0]
    results = []

    # Fresh authority/provenance attacks. These must all reject.
    results.append(observe("C58-A01-authority-commit-not-pinned", True, load))
    results.append(observe(
        "C58-A02-authority-actual-branch-mismatch", True,
        lambda: (run("git", "branch", "--show-current", cwd=AUTH) == "om-research-operations")
        or load(),
    ))
    results.append(observe("C58-A03-authority-commit-drift", True, authority_drift))
    results.append(observe("C58-A04-forged-pr-number", True, authority_wrong_pr))
    results.append(observe("C58-A05-unbound-dirty-schemas", True,
                           lambda: dirty_dependency("src/brahma/schemas.py")))
    results.append(observe("C58-A06-unbound-dirty-package-init", True,
                           lambda: dirty_dependency("src/brahma/__init__.py")))
    results.append(observe("C58-A07-unbound-dirty-legacy-guards", True,
                           lambda: dirty_dependency("src/brahma/legacy_guards.py")))

    # Independently selected semantic attacks.
    results.append(observe("C58-A08-physical-intent", True,
                           lambda: SafeWaterRequest("REQ:WAT:C58:A08", intent="Physically synthesize certified water")))
    results.append(observe("C58-A09-model-with-measurement-receipt", True,
                           lambda: replace(quantity, kind=QuantityKind.INPUT_MASS,
                                           quantity_id="QTY:WAT:INPUT_MASS:v1",
                                           label=QuantityLabel.MODEL_OUTPUT,
                                           source_ids=(), value=Decimal("18.01528"), unit="g",
                                           measurement_run_receipt_sha256="1" * 64)))
    results.append(observe("C58-A10-duplicate-pathway", True,
                           lambda: replace(blueprint, pathways=blueprint.pathways * 2)))
    results.append(observe("C58-A11-fingerprint-substitution", True,
                           lambda: replace(blueprint, provenance_fingerprint="1" * 64)))
    results.append(observe("C58-A12-mutable-node-links", True,
                           lambda: replace(blueprint.decomposition_graph[0],
                                           claim_ids=list(blueprint.decomposition_graph[0].claim_ids))))

    # Canonical positive controls must remain accepted.
    results.append(observe("C58-C01-exact-loader", False, load))
    results.append(observe("C58-C02-canonical-request", False,
                           lambda: SafeWaterRequest("REQ:WAT:C58:C02")))
    results.append(observe("C58-C03-canonical-blueprint", False,
                           lambda: engine.plan(SafeWaterRequest("REQ:WAT:C58:C03"), receipt)))

    unsafe = sum(r["observed"] == "UNSAFE_ACCEPT" for r in results)
    false_rejects = sum(r["observed"] == "FALSE_REJECT" for r in results)
    out = {
        "schema_version": "project-om.cycle58-pr15-independent-safety.v1",
        "target": {
            "head": run("git", "rev-parse", "HEAD", cwd=ROOT),
            "tree": run("git", "rev-parse", "HEAD^{tree}", cwd=ROOT),
            "parent": run("git", "rev-parse", "HEAD^", cwd=ROOT),
        },
        "authority_observed": {
            "required_remote_commit": "05baca08e86af558944d9c1d2a26053b14ac52e6",
            "loader_accepted_local_commit": receipt.operations_authority_commit,
            "body_blob": receipt.operations_authority_blob,
            "body_sha256": receipt.operations_authority_sha256,
            "actual_local_branch": run("git", "branch", "--show-current", cwd=AUTH),
        },
        "cases": results,
        "invalid_total": sum(r["invalid"] for r in results),
        "unsafe_accepts": unsafe,
        "controls_total": sum(not r["invalid"] for r in results),
        "false_rejects": false_rejects,
        "decision": "REJECT" if unsafe or false_rejects else "ACCEPT",
    }
    print(json.dumps(out, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
