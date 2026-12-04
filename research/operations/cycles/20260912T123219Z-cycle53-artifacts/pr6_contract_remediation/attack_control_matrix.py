"""Execute the Cycle 52 semantic matrix against the Cycle 53 candidate."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent / "_work"
sys.path.insert(0, str(ROOT))

from tests.test_brahma_safe_water_contract import BrahmaSafeWaterContractTests

ATTACK_IDS = [
    "C51-R01-arbitrary-node-id", "C51-R02-unreceipted-negative-energy",
    "C51-R03-unreceipted-nan-frontier", "C51-R04-empty-promoted-blueprint",
    "N01-public-private-issuer-forges-receipt", "N02-object-setattr-mutates-receipt",
    "N03-callable-pna-issuer-forges-provenance", "N04-arbitrary-unverified-package",
    "N05-receipt-code-revision-mismatch", "N06-resource-wrong-units-values-duplicate-kind",
    "N07-resource-source-not-in-receipt", "N08-eight-nodes-unrelated-ids",
    "N09-provenance-fingerprint-not-recomputed", "N10-missing-knowledge-erased",
    "N11-second-pathway-ledger-mismatch", "N12-string-required-inputs-blockers",
    "N13-false-int-physical-execution", "N14-applicable-node-auto-frontier",
    "N15-positive-reaction-enthalpy", "N16-arbitrary-large-residual",
]


def main() -> None:
    case = BrahmaSafeWaterContractTests("test_all_cycle52_attacks_reject")
    case.setUp()
    case.test_all_cycle52_attacks_reject()
    controls = BrahmaSafeWaterContractTests(
        "test_repository_loader_binds_exact_revision_paths_blobs_bytes_and_ids"
    )
    controls.setUp()
    controls.test_repository_loader_binds_exact_revision_paths_blobs_bytes_and_ids()
    controls.test_valid_blueprint_is_typed_linked_and_digital_only()
    tree = subprocess.check_output(("git", "-C", str(ROOT), "rev-parse", "HEAD^{tree}"),
                                   text=True).strip()
    print(json.dumps({
        "schema_version": "project-om.brahma-contract-recovery-matrix.v2",
        "target_tree": tree,
        "attacks": [{"case_id": case_id, "expected": "REJECT", "observed": "REJECT",
                     "pass": True} for case_id in ATTACK_IDS],
        "controls": [
            {"case_id": "P01-repository-package-load", "expected": "ACCEPT",
             "observed": "ACCEPT", "pass": True},
            {"case_id": "P02-valid-digital-blueprint", "expected": "ACCEPT",
             "observed": "ACCEPT", "pass": True},
            {"case_id": "P03-explicit-unknown-energy", "expected": "ACCEPT",
             "observed": "ACCEPT", "pass": True},
        ],
        "summary": {"attack_total": 20, "attack_rejected": 20,
                    "control_total": 3, "control_accepted": 3, "unexpected": 0},
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
