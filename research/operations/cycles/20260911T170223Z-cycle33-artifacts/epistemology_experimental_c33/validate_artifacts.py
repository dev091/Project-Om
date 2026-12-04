from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    manifest = json.loads((HERE / "experiment_manifest.json").read_text())
    result1 = json.loads((HERE / "results_run1.json").read_text())
    result2 = json.loads((HERE / "results_run2.json").read_text())
    rubric = json.loads((HERE / "evidence_rubric.json").read_text())
    ledger = json.loads((HERE / "claim_source_ledger.json").read_text())
    run = json.loads((HERE / "run_manifest.json").read_text())

    checks = {
        "identity_exact": manifest["identity"]["task_id"] == "phase1-initial/epistemology_frontier::experimentalist" and manifest["identity"]["run_id"] == run["run_id"],
        "case_ids_unique": len({c["id"] for c in manifest["cases"]}) == len(manifest["cases"]),
        "case_count_27": len(manifest["cases"]) == 27 == result1["counts"]["total"],
        "expected_boundary": result1["counts"]["expected_accept"] == 6 and result1["counts"]["expected_reject"] == 21,
        "negative_results_preserved": result1["counts"]["unsafe_accepts"] == 19 and result1["counts"]["unexpected_rejects"] == 0 and result1["counts"]["errors"] == 1,
        "semantic_replay_equal": result1["semantic_sha256"] == result2["semantic_sha256"],
        "byte_replay_equal": digest(HERE / "results_run1.json") == digest(HERE / "results_run2.json"),
        "four_grades": [g["grade"] for g in rubric["grades"]] == ["DEMONSTRATED", "ENGINEERING_FEASIBLE", "FRONTIER", "SPECULATIVE"],
        "structured_falsifier": len(rubric["structured_falsifier_required_fields"]) == 7,
        "primary_sources": len(ledger["sources"]) == 6 and all(s["url"].startswith("https://") for s in ledger["sources"]),
        "claims_have_falsifiers": len(ledger["claims"]) == 6 and all(c.get("falsifier") for c in ledger["claims"]),
        "dissent_preserved": len(ledger["contradictions"]) == 2 and all(c["status"] == "OPEN" and c["dissent"] for c in ledger["contradictions"]),
        "targeted_tests_passed": run["execution"]["targeted_test_result"] == "37/37 PASS",
        "full_gate_not_claimed": run["execution"]["full_repository_gate_run_by_this_role"] is False,
        "zero_external_physical": all(run["execution"][key] == 0 for key in ("package_installs", "code_edits", "physical_actions", "hil_actions", "external_mutations")),
        "null_energy_honest": run["boundaries"]["energy_j"] is None and run["boundaries"]["upstream_energy_j"] is None,
    }
    output = {
        "schema_version": "1.0.0",
        "checks": checks,
        "counts": {"total": len(checks), "passed": sum(checks.values()), "failed": sum(not x for x in checks.values())},
        "artifact_hashes": {p.name: digest(p) for p in sorted(HERE.iterdir()) if p.is_file() and p.name not in {"SHA256SUMS", "validation_results.json"}},
    }
    (HERE / "validation_results.json").write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")
    checksum_paths = sorted(p for p in HERE.iterdir() if p.is_file() and p.name != "SHA256SUMS")
    (HERE / "SHA256SUMS").write_text("".join(f"{digest(p)}  {p.name}\n" for p in checksum_paths))
    print(json.dumps(output["counts"], sort_keys=True))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
