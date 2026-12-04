from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load_strict(path: Path):
    def pairs(items):
        out = {}
        for key, value in items:
            if key in out:
                raise ValueError(f"duplicate key {key} in {path.name}")
            out[key] = value
        return out
    return json.loads(path.read_text(), object_pairs_hook=pairs, parse_constant=lambda x: (_ for _ in ()).throw(ValueError(f"nonfinite {x}")))


manifest = load_strict(HERE / "experiment_manifest.json")
run1 = load_strict(HERE / "results_run1.json")
run2 = load_strict(HERE / "results_run2.json")
checks = {
    "manifest_case_ids_unique": len({c["id"] for c in manifest["cases"]}) == len(manifest["cases"]),
    "manifest_has_28_cases": len(manifest["cases"]) == 28,
    "result_files_byte_identical": (HERE / "results_run1.json").read_bytes() == (HERE / "results_run2.json").read_bytes(),
    "result_ids_match_manifest": [c["id"] for c in manifest["cases"]] == [r["id"] for r in run1["results"]],
    "detached_candidate_all_match": all(r["match"] for r in run1["results"] if r["layer"] == "detached_candidate"),
    "current_api_unsafe_accepts_are_five": run1["counts"]["unsafe_accepts"] == 5,
    "no_execution_errors": run1["counts"]["errors"] == 0,
    "no_physical_hil_or_external_actions": all(run1["counts"][k] == 0 for k in ("physical_actions", "hil_actions", "external_mutations")),
    "stderr_empty": (HERE / "stderr_run1.log").stat().st_size == 0 and (HERE / "stderr_run2.log").stat().st_size == 0,
    "targeted_tests_green": "Ran 36 tests" in (HERE / "targeted_tests.log").read_text() and (HERE / "targeted_tests.log").read_text().rstrip().endswith("OK"),
    "report_has_identity": all(x in (HERE / "terminal_report.md").read_text() for x in (manifest["identity"]["run_id"], manifest["identity"]["pr_head"], manifest["identity"]["main"]))
}
receipt = {
    "schema_version": "1.0.0",
    "run_id": manifest["identity"]["run_id"],
    "checks": checks,
    "passed": all(checks.values()),
    "result_sha256": hashlib.sha256((HERE / "results_run1.json").read_bytes()).hexdigest(),
    "report_sha256": hashlib.sha256((HERE / "terminal_report.md").read_bytes()).hexdigest()
}
(HERE / "validation_receipt.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
print(json.dumps(receipt, sort_keys=True))
raise SystemExit(0 if receipt["passed"] else 1)
