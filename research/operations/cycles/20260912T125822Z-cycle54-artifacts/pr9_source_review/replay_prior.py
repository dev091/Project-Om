#!/usr/bin/env python3
"""Independent inventory replay of the 34 recorded PR #9 conformance cases."""

from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parent / "_work" / "exact"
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
    for group, methods in GROUPS.items():
        for method in methods:
            result = unittest.TestResult()
            WaterSourcePackageTests(method).run(result)
            rows.append(
                {
                    "group": group,
                    "case": method,
                    "expected": "ACCEPT" if group == "controls" else "REJECT",
                    "result": "PASS" if result.wasSuccessful() else "FAIL",
                    "errors": [message for _, message in result.errors + result.failures],
                }
            )
    failed = sum(row["result"] == "FAIL" for row in rows)
    output = {
        "schema": "project-om-independent-pr9-prior-replay-v1",
        "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "target_head": "7793188bc49f7382dd6df85460940969430733b0",
        "target_tree": "10426611482b8d05121f0d444a863e75536f3f9e",
        "counts": {
            "prior_attacks": 20,
            "provenance_attacks": 5,
            "malformed_attacks": 4,
            "controls": 5,
            "total": len(rows),
            "passed": len(rows) - failed,
            "failed": failed,
        },
        "rows": rows,
    }
    (Path(__file__).resolve().parent / "prior-replay.json").write_text(
        json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(output, indent=2, sort_keys=True))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
