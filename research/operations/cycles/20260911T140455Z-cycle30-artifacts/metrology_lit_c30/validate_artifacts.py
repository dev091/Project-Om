#!/usr/bin/env python3
"""Deterministic standard-library validator for Cycle 30 metrology artifacts."""

from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parent
EXPECTED_ARTIFACTS = {
    "acceptance_matrix.csv",
    "claim_source_ledger.json",
    "metrology_literature_report.md",
    "validate_artifacts.py",
    "validation_results.json",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    checks: list[dict[str, object]] = []

    def add(name: str, passed: bool, detail: str) -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    required = EXPECTED_ARTIFACTS | {"SHA256SUMS"}
    missing = sorted(name for name in required if not (ROOT / name).is_file())
    add("required_files_exist", not missing, "missing=" + repr(missing))

    ledger = json.loads((ROOT / "claim_source_ledger.json").read_text(encoding="utf-8"))
    add("claim_ledger_json_parse", isinstance(ledger, dict), "parsed object")

    results = json.loads((ROOT / "validation_results.json").read_text(encoding="utf-8"))
    add("validation_results_json_parse", isinstance(results, dict), "parsed object")

    with (ROOT / "acceptance_matrix.csv").open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        header = reader.fieldnames
    expected_header = [
        "criterion_id", "domain", "criterion", "required_for_freeze",
        "status", "evidence", "closure_or_falsifier",
    ]
    add("acceptance_csv_header", header == expected_header, repr(header))
    add("acceptance_row_count", len(rows) == 32, f"rows={len(rows)}")

    status_counts = Counter(row["status"] for row in rows)
    expected_counts = {"PASS": 15, "PARTIAL": 6, "FAIL": 11}
    add("acceptance_status_counts", dict(status_counts) == expected_counts, repr(dict(status_counts)))

    required_not_pass = sum(
        row["required_for_freeze"] == "true" and row["status"] != "PASS" for row in rows
    )
    add("required_not_pass_count", required_not_pass == 17, f"required_not_pass={required_not_pass}")

    external = ledger.get("external_sources", [])
    add("external_source_count", len(external) == 16, f"external_sources={len(external)}")

    hashed = sum(item.get("decoded_response_sha256") is not None for item in external)
    failed = sum(item.get("decoded_response_sha256") is None for item in external)
    add("source_retrieval_counts", (hashed, failed) == (15, 1), f"hashed={hashed},failed={failed}")

    claims = ledger.get("claims", [])
    add("claim_count", len(claims) == 22, f"claims={len(claims)}")

    source_ids = {item["source_id"] for item in external}
    source_ids.update(item["source_id"] for item in ledger.get("local_sources", []))
    unresolved = sorted(
        {source_id for claim in claims for source_id in claim.get("source_ids", []) if source_id not in source_ids}
    )
    add("claim_source_references_resolve", not unresolved, "unresolved=" + repr(unresolved))

    expected_inventory = {
        "evaluated_reference_data": "present",
        "historical_primary_measurement": "present_as_literature_only",
        "local_analytical_output": "present_and_replayed",
        "simulation": "absent",
        "physical_measurement": "absent",
    }
    add(
        "result_class_inventory",
        ledger.get("result_class_inventory") == expected_inventory,
        repr(ledger.get("result_class_inventory")),
    )

    report = (ROOT / "metrology_literature_report.md").read_text(encoding="utf-8")
    report_tokens = [
        "phase1-initial/metrology_verification::literature_reviewer",
        "20260911T140455Z-metrology-literature",
        "/root/metrology_lit_c30",
        "REJECT_CONTRACT_FREEZE_AND_PHASE_PROGRESSION",
        "9faaf28f901643c86fab5f4c372768c3c03f9339",
        "b332556fbb982f1532a84ff46bc70ffb903ed43a",
        "zero physical actions",
    ]
    absent_tokens = [token for token in report_tokens if token not in report]
    add("report_identity_decision_boundary", not absent_tokens, "absent=" + repr(absent_tokens))

    runtime = results.get("council_runtime", {})
    boundary_ok = (
        results.get("physical_actions") == 0
        and results.get("external_mutations") == 0
        and results.get("package_installs") == 0
        and results.get("commands", {}).get("full_repository_unittest", {}).get("run_by_this_role") is False
        and runtime.get("static_main_phase1_initial_tasks") == {"queued": 104, "running": 0, "completed": 0, "failed": 0}
        and runtime.get("authoritative_operations_pre_cycle", {}).get("tasks") == {"queued": 17, "running": 0, "completed": 84, "failed": 3}
        and runtime.get("authoritative_operations_cycle30_start", {}).get("tasks") == {"queued": 14, "running": 3, "completed": 84, "failed": 3}
    )
    add("execution_boundary", boundary_ok, "static and authoritative states separated; physical/external/install=0; full gate not run")

    checksum_lines = [
        line for line in (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines() if line.strip()
    ]
    parsed: dict[str, str] = {}
    checksum_syntax_ok = True
    for line in checksum_lines:
        parts = line.split("  ", 1)
        if len(parts) != 2 or len(parts[0]) != 64:
            checksum_syntax_ok = False
            continue
        parsed[parts[1]] = parts[0]
    digest_mismatches = sorted(
        name for name, expected in parsed.items()
        if not (ROOT / name).is_file() or sha256(ROOT / name) != expected
    )
    checksum_ok = (
        checksum_syntax_ok
        and set(parsed) == EXPECTED_ARTIFACTS
        and len(parsed) == 5
        and not digest_mismatches
    )
    add(
        "sha256sums",
        checksum_ok,
        f"entries={len(parsed)},mismatches={digest_mismatches},syntax={checksum_syntax_ok}",
    )

    passed = sum(bool(item["passed"]) for item in checks)
    output = {
        "overall": "PASS" if passed == len(checks) else "FAIL",
        "checks_run": len(checks),
        "checks_passed": passed,
        "checks_failed": len(checks) - passed,
        "json_files_parsed": 2,
        "csv_rows": len(rows),
        "sha256_entries": len(parsed),
        "details": checks,
    }
    print(json.dumps(output, sort_keys=True, separators=(",", ":")))
    return 0 if output["overall"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
