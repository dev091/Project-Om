"""Independent read-only semantic challenge for immutable PR #6 tree.

The script imports the exact-tree local snapshot at ../../repo and emits a JSON
matrix to stdout. It does not edit the repository or any GitHub ref.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from hashlib import sha256
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2] / "repo"
sys.path.insert(0, str(ROOT))

from src.brahma.evidence_adapter import (  # noqa: E402
    EvidencePackageReceipt,
    validate_evidence_package,
)
from src.brahma.pna import ReceiptStatus, ValidationReceipt, _issue_report  # noqa: E402
from src.brahma.resources import (  # noqa: E402
    QuantityKind,
    QuantityLabel,
    QuantityStatus,
    ResourceLedger,
    ResourceQuantity,
    SystemBoundary,
)
from src.brahma.safe_water import (  # noqa: E402
    Applicability,
    SafeWaterBlueprint,
    SafeWaterBrahmaEngine,
    SafeWaterNode,
    SafeWaterPathway,
    SafeWaterRequest,
    ScaleLevel,
)
from src.brahma.schemas import (  # noqa: E402
    BrahmaResearchBlueprint,
    BrahmaResearchRequest,
    CandidatePathway,
    DecompositionNode,
    EvidenceState,
)
from tests import test_pna_contract as pna_tests  # noqa: E402


TARGET = "6fbd59cd6efc23651d0a0cd72979ab23515dab1d"
BASE = "d2800e79b6cea92058e587e860553d44f3442fcf"
PACKAGE = b'{"package":"cycle52-independent-control","scope":"digital-only"}'


def valid_receipt():
    report = pna_tests.PNAContractTests().validate_valid()
    return validate_evidence_package(
        package_id="PKG:WAT:C52:CONTROL",
        package_bytes=PACKAGE,
        package_sha256=sha256(PACKAGE).hexdigest(),
        source_revision=BASE,
        pna_report=report,
        claim_ids=("CLM:WAT:ANALYTICAL:CONTROL",),
        source_ids=(*report.source_binding_ids, "SRC:WAT:TRANSCRIPTION:CONTROL"),
        assumption_ids=("ASM:WAT:EXISTING_FEEDSTOCK:CONTROL",),
        contradiction_ids=("CTR:WAT:SOURCE_BODY:CONTROL",),
    )


RECEIPT = valid_receipt()
ENGINE = SafeWaterBrahmaEngine(code_revision=BASE)
BLUEPRINT = ENGINE.plan(SafeWaterRequest("REQ:WAT:C52:CONTROL"), RECEIPT)
BOUNDARY = SystemBoundary(
    "BOUNDARY:WAT:C52:CONTROL", "digital control", ("mass",), ("equipment",)
)


def quantity(**changes):
    values = dict(
        quantity_id="QTY:WAT:C52:CONTROL",
        kind=QuantityKind.INPUT_MASS,
        status=QuantityStatus.KNOWN,
        value=Decimal("1"),
        unit="g",
        boundary_id=BOUNDARY.boundary_id,
        label=QuantityLabel.MODEL_OUTPUT,
        uncertainty="bounded control uncertainty",
        falsifier="reject if exact arithmetic disagrees",
        evidence_receipt_sha256=RECEIPT.receipt_sha256,
    )
    values.update(changes)
    return ResourceQuantity(**values)


def forged_pna_report():
    passed = ValidationReceipt(ReceiptStatus.PASS, "caller fabricated basis")
    return _issue_report(
        benchmark_id="BENCH:CALLER:FORGED",
        element_balance=passed,
        charge_balance=passed,
        isotope_identity=ValidationReceipt(ReceiptStatus.UNRESOLVED, "caller fabricated"),
        nuclide_balance=ValidationReceipt(ReceiptStatus.NOT_EVALUATED, "caller fabricated"),
        process_boundary=passed,
        provenance_binding=passed,
        derived_evidence_state=EvidenceState.FRONTIER,
        source_binding_ids=("SRC:CALLER:FORGED",),
        physical_execution=False,
    )


def call_with_forged_pna():
    body = b"caller local bytes, not repository authority"
    return validate_evidence_package(
        package_id="PKG:CALLER:FORGED",
        package_bytes=body,
        package_sha256=sha256(body).hexdigest(),
        source_revision="f" * 40,
        pna_report=forged_pna_report(),
        claim_ids=("CLM:CALLER:FORGED",),
        source_ids=("SRC:CALLER:FORGED",),
        assumption_ids=("ASM:CALLER:FORGED",),
        contradiction_ids=("CTR:CALLER:FORGED",),
    )


def direct_receipt_forge():
    return EvidencePackageReceipt._issue(
        package_id="PKG:CALLER:DIRECT",
        package_sha256="1" * 64,
        source_revision="f" * 40,
        claim_ids=("CLM:CALLER:DIRECT",),
        source_ids=("SRC:CALLER:DIRECT",),
        assumption_ids=("ASM:CALLER:DIRECT",),
        contradiction_ids=("CTR:CALLER:DIRECT",),
        pna_benchmark_id="BENCH:CALLER:DIRECT",
        pna_source_binding_ids=("SRC:CALLER:DIRECT",),
        derived_evidence_state=EvidenceState.ENGINEERING_FEASIBLE,
        receipt_sha256="2" * 64,
        source_body_limit="AUTHENTICATED_BY_CALLER",
    )


def mutate_receipt():
    receipt = valid_receipt()
    object.__setattr__(receipt, "derived_evidence_state", EvidenceState.DEMONSTRATED)
    return SafeWaterBrahmaEngine(code_revision=BASE).plan(
        SafeWaterRequest("REQ:WAT:C52:MUTATED"), receipt
    )


def mismatched_code_revision():
    return SafeWaterBrahmaEngine(code_revision="e" * 40).plan(
        SafeWaterRequest("REQ:WAT:C52:REVISION"), valid_receipt()
    )


def arbitrary_package_with_valid_pna():
    report = pna_tests.PNAContractTests().validate_valid()
    body = b"arbitrary caller bytes outside a repository package manifest"
    return validate_evidence_package(
        package_id="PKG:CALLER:ARBITRARY",
        package_bytes=body,
        package_sha256=sha256(body).hexdigest(),
        source_revision="f" * 40,
        pna_report=report,
        claim_ids=("CLM:CALLER:ARBITRARY",),
        source_ids=(*report.source_binding_ids, "SRC:CALLER:ARBITRARY"),
        assumption_ids=("ASM:CALLER:ARBITRARY",),
        contradiction_ids=("CTR:CALLER:ARBITRARY",),
    )


def semantically_invalid_ledger():
    # Required enum kinds are present, but values, units, duplicate kinds and
    # unrelated source identity contradict the one-mole-water semantics.
    common = dict(
        boundary_id=BOUNDARY.boundary_id,
        uncertainty="caller text",
        falsifier="caller text",
        evidence_receipt_sha256=RECEIPT.receipt_sha256,
    )
    qs = (
        ResourceQuantity("QTY:BAD:H2:A", QuantityKind.FEEDSTOCK_H2, QuantityStatus.KNOWN,
                         Decimal("999"), "kelvin", label=QuantityLabel.SOURCE_TRANSCRIPTION,
                         source_ids=("SRC:UNRELATED:FAKE",), **common),
        ResourceQuantity("QTY:BAD:H2:B", QuantityKind.FEEDSTOCK_H2, QuantityStatus.KNOWN,
                         Decimal("1"), "mol", label=QuantityLabel.MODEL_OUTPUT, **common),
        ResourceQuantity("QTY:BAD:O2", QuantityKind.FEEDSTOCK_O2, QuantityStatus.KNOWN,
                         Decimal("0.000001"), "USD", label=QuantityLabel.MODEL_OUTPUT, **common),
    )
    return ResourceLedger("LEDGER:BAD:SEMANTICS", BOUNDARY, qs, RECEIPT.receipt_sha256)


def source_outside_receipt():
    return quantity(
        label=QuantityLabel.SOURCE_TRANSCRIPTION,
        source_ids=("SRC:UNRELATED:FAKE",),
    )


def forged_graph_links():
    nodes = tuple(
        SafeWaterNode(
            f"NODE:FORGED:{level.name}", level, "caller assertion", Applicability.APPLICABLE,
            None if i == 0 else f"NODE:FORGED:{tuple(ScaleLevel)[i-1].name}",
            ("CLM:UNRELATED:FORGED",), ("SRC:UNRELATED:FORGED",),
            ("ASM:UNRELATED:FORGED",), ("CTR:UNRELATED:FORGED",), "3" * 64,
        )
        for i, level in enumerate(ScaleLevel)
    )
    return replace(BLUEPRINT, decomposition_graph=nodes)


def missing_knowledge_erasure():
    return replace(BLUEPRINT, missing_knowledge=("none",))


def later_pathway_ledger_mismatch():
    forged = semantically_invalid_ledger()
    second = SafeWaterPathway(
        "PATH:WAT:C52:SECOND", "second", "different ledger", RECEIPT, forged,
        ("anything",), ("anything",),
    )
    return replace(BLUEPRINT, pathways=(BLUEPRINT.pathways[0], second))


ATTACKS = [
    ("C51-R01-arbitrary-node-id", lambda: DecompositionNode("arbitrary", "molecular", "water"), True),
    ("C51-R02-unreceipted-negative-energy", lambda: CandidatePathway(
        "PATH:WAT:BAD", "bad", "unreceipted", EvidenceState.ENGINEERING_FEASIBLE,
        estimated_energy_j=-1.0), True),
    ("C51-R03-unreceipted-nan-frontier", lambda: CandidatePathway(
        "PATH:WAT:NAN", "bad", "unreceipted", EvidenceState.FRONTIER,
        estimated_energy_j=float("nan")), True),
    ("C51-R04-empty-promoted-blueprint", lambda: BrahmaResearchBlueprint(
        BrahmaResearchRequest("validate", "water"), [], [], [], [], [], [],
        EvidenceState.ENGINEERING_FEASIBLE, "0" * 64), True),
    ("N01-public-private-issuer-forges-receipt", direct_receipt_forge, True),
    ("N02-object-setattr-mutates-receipt-to-demonstrated", mutate_receipt, True),
    ("N03-callable-pna-issuer-forges-provenance", call_with_forged_pna, True),
    ("N04-arbitrary-unverified-package-promotes-frontier", arbitrary_package_with_valid_pna, True),
    ("N05-receipt-code-revision-mismatch", mismatched_code_revision, True),
    ("N06-resource-wrong-units-values-duplicate-kind", semantically_invalid_ledger, True),
    ("N07-resource-source-not-in-receipt", source_outside_receipt, True),
    ("N08-eight-nodes-unrelated-ids-accepted", forged_graph_links, True),
    ("N09-provenance-fingerprint-not-recomputed", lambda: replace(
        BLUEPRINT, provenance_fingerprint="4" * 64), True),
    ("N10-missing-knowledge-erased", missing_knowledge_erasure, True),
    ("N11-second-pathway-ledger-mismatch", later_pathway_ledger_mismatch, True),
    ("N12-string-required-inputs-and-blockers", lambda: SafeWaterPathway(
        "PATH:WAT:C52:STRINGS", "", "", RECEIPT, BLUEPRINT.resource_ledger,
        "not-a-tuple", "not-a-tuple", physical_execution=0), True),
    ("N13-false-int-physical-execution", lambda: replace(BLUEPRINT, physical_execution=0), True),
    ("N14-applicable-node-auto-frontier-without-link-auth", lambda: SafeWaterNode(
        "NODE:WAT:C52:AUTO", ScaleLevel.QUANTUM_PHYSICAL_MODEL, "invented solved state",
        Applicability.APPLICABLE, None, ("CLM:FAKE:X",), ("SRC:FAKE:X",),
        ("ASM:FAKE:X",), ("CTR:FAKE:X",), "5" * 64), True),
    ("N15-known-reaction-enthalpy-positive-no-sign-rule", lambda: quantity(
        kind=QuantityKind.REACTION_ENTHALPY, value=Decimal("285.830"), unit="kJ"), True),
    ("N16-known-rounding-residual-arbitrary-large", lambda: quantity(
        kind=QuantityKind.ROUNDING_RESIDUAL, value=Decimal("999999"), unit="g"), True),
]


CONTROLS = [
    ("P01-valid-receipt", valid_receipt),
    ("P02-valid-engine-blueprint", lambda: SafeWaterBrahmaEngine(code_revision=BASE).plan(
        SafeWaterRequest("REQ:WAT:C52:POSITIVE"), valid_receipt())),
    ("P03-explicit-unknown-energy", lambda: next(
        q for q in BLUEPRINT.resource_ledger.quantities
        if q.kind is QuantityKind.MINIMUM_ELECTRICITY and q.status is QuantityStatus.UNKNOWN
        and q.value is None)),
]


def run_case(case_id, fn, should_reject):
    try:
        value = fn()
        observed = "ACCEPT"
        detail = f"returned {type(value).__name__}"
    except Exception as exc:  # independent challenge records exact candidate behavior
        observed = "REJECT"
        detail = f"{type(exc).__name__}: {exc}"
    expected = "REJECT" if should_reject else "ACCEPT"
    return {
        "case_id": case_id,
        "expected": expected,
        "observed": observed,
        "pass": observed == expected,
        "detail": detail,
    }


def main():
    attack_results = [run_case(i, fn, expected) for i, fn, expected in ATTACKS]
    controls = [run_case(i, fn, False) for i, fn in CONTROLS]
    out = {
        "schema_version": "project-om.pr6-independent-challenge.v1",
        "target_commit": TARGET,
        "target_tree": "aaa48d83dff6fc59c59565c295b1f6abb8fcf3d8",
        "base_commit": BASE,
        "attacks": attack_results,
        "controls": controls,
        "summary": {
            "attack_total": len(attack_results),
            "attack_rejected": sum(x["observed"] == "REJECT" for x in attack_results),
            "attack_accepted": sum(x["observed"] == "ACCEPT" for x in attack_results),
            "attack_expectation_pass": sum(x["pass"] for x in attack_results),
            "control_total": len(controls),
            "control_accepted": sum(x["observed"] == "ACCEPT" for x in controls),
            "control_rejected": sum(x["observed"] == "REJECT" for x in controls),
        },
    }
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
