#!/usr/bin/env python3
"""Run the bounded PR #7 source-package conformance matrix."""

from __future__ import annotations

import json
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent / "_work"
sys.path.insert(0, str(ROOT))

from tests.test_water_source_package import WaterSourcePackageTests  # noqa: E402


GROUPS = {
    "prior_attacks": [
        "test_attack_source_id_alias_rejected",
        "test_attack_same_source_corroboration_rejected",
        "test_attack_future_date_rejected",
        "test_attack_changed_body_rejected",
        "test_attack_unavailable_body_cannot_authenticate",
        "test_attack_broken_bidirectional_support_rejected",
        "test_attack_primary_exact_modern_overclaim_rejected",
        "test_attack_capability_claim_rejected",
        "test_cycle52_attack_fake_basis_rejected",
        "test_cycle52_attack_fake_body_revision_rejected",
        "test_cycle52_attack_hostile_locator_rejected",
        "test_cycle52_attack_semantic_alias_corroboration_rejected",
        "test_cycle52_attack_unsupported_numeric_transcription_rejected",
        "test_cycle52_attack_primary_scope_paraphrase_rejected",
        "test_cycle52_attack_nonfinite_uncertainty_rejected",
        "test_cycle52_attack_critical_edge_erasure_rejected",
        "test_cycle52_attack_media_type_rebind_rejected",
        "test_cycle52_attack_historical_misbinding_and_invalid_date_rejected",
        "test_cycle52_attack_nonclaim_erasure_rejected",
        "test_cycle52_attack_grade_and_scope_escalation_rejected",
    ],
    "provenance_attacks": [
        "test_cycle53_attack_same_tree_different_head_rejected",
        "test_cycle53_attack_missing_source_revision_object_rejected",
        "test_cycle53_attack_missing_basis_commit_rejected",
        "test_cycle53_attack_noncanonical_origin_rejected",
        "test_cycle53_attack_path_git_in_non_repository_rejected",
    ],
    "malformed_attacks": [
        "test_cycle53_malformed_sources_mapping_rejected",
        "test_cycle53_duplicate_claim_id_rejected",
        "test_cycle53_negative_uncertainty_rejected",
        "test_cycle53_unavailable_byte_authority_rejected",
    ],
    "controls": [
        "test_control_exact_package",
        "test_control_four_retrieved_bodies",
        "test_control_historical_bodies_are_explicitly_unavailable",
        "test_control_graph_counts_and_distinct_source_per_claim",
        "test_control_primary_calorimetry_is_bounded",
    ],
}


def main() -> int:
    rows = []
    failed = 0
    for group, methods in GROUPS.items():
        for method in methods:
            result = unittest.TestResult()
            WaterSourcePackageTests(method).run(result)
            passed = result.wasSuccessful()
            failed += int(not passed)
            rows.append(
                {
                    "group": group,
                    "case": method,
                    "expected": "ACCEPT" if group == "controls" else "REJECT",
                    "result": "PASS" if passed else "FAIL",
                    "errors": [str(item[1]) for item in result.errors + result.failures],
                }
            )
    output = {
        "schema": "project-om-water-source-conformance-matrix-v1",
        "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "counts": {
            "prior_attacks": len(GROUPS["prior_attacks"]),
            "provenance_attacks": len(GROUPS["provenance_attacks"]),
            "malformed_attacks": len(GROUPS["malformed_attacks"]),
            "controls": len(GROUPS["controls"]),
            "total": len(rows),
            "passed": len(rows) - failed,
            "failed": failed,
        },
        "rows": rows,
    }
    print(json.dumps(output, indent=2, sort_keys=True))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
