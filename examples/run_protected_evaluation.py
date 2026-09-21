"""Build one closed public-fixture evaluation package using an external ledger."""
from __future__ import annotations
from dataclasses import asdict
from math import exp
from pathlib import Path
import argparse
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.council.improvement_ledger import read_ledger
from src.council.protected_evaluation import (
    append_reserved_ledger, build_checksum_index, candidate_payload, case_identity, freeze_candidate,
    load_case_allocation, load_operations_ledger, observed_runtime_identity, run_prediction_subprocess,
    score_predictions, verify_checksum_index,
)
from src.council.repository_trust import load_repository_authority
from src.council.self_improvement import ImprovementPolicy, digest


def _write(path: Path, value) -> None:
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def _predictions(result):
    if result["status"] != "succeeded":
        raise RuntimeError(f"candidate process did not succeed: {result['status']}")
    rows = json.loads(result["stdout"])
    return [row["prediction"] for row in rows]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source-revision", required=True)
    parser.add_argument("--operations-root", type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    output = args.output.resolve(); output.mkdir(parents=True, exist_ok=False)
    pre = subprocess.run(["git", "-C", str(root), "status", "--porcelain=v1", "--untracked-files=all"],
                         check=True, capture_output=True, text=True).stdout
    if pre:
        raise RuntimeError("pre-run checkout is not clean")
    authority = load_repository_authority(root, revision=args.source_revision)
    lease = load_operations_ledger(args.operations_root, authority)
    allocation = load_case_allocation(authority, ledger_rows=lease.rows)
    dependency_modules = authority.candidate_specs["euler-8"]["dependency_modules"]
    runtime = observed_runtime_identity(dependency_modules)
    configs = {"euler-8": {"steps": 8}, "euler-16": {"steps": 16}, "heun-8": {"steps": 8}}
    frozen = {name: freeze_candidate(authority, name, config, runtime)
              for name, config in configs.items()}
    _write(output / "frozen-candidates.json", {name: asdict(value) for name, value in frozen.items()})
    validation = [dict(row, expected=exp(-row["inputs"][0] * row["inputs"][1]))
                  for row in allocation["cases"] if row["split"] == "validation"]
    inputs = candidate_payload(validation)
    (output / "candidate-inputs.json").write_bytes(inputs)
    cache = output / "runtime-cache"
    results = {name: run_prediction_subprocess(value, inputs, root=root, cache_dir=cache / name)
               for name, value in frozen.items()}
    for name, result in results.items(): _write(output / f"{name}-execution.json", result)
    baseline, first, second = (_predictions(results[name]) for name in ("euler-8", "euler-16", "heun-8"))
    first_score = score_predictions(validation, baseline, first,
                                    ImprovementPolicy.from_mapping(dict(authority.policy)))
    second_score = score_predictions(validation, baseline, second,
                                     ImprovementPolicy.from_mapping(dict(authority.policy)))
    selected_name, evaluation = min((("euler-16", first_score), ("heun-8", second_score)),
                                    key=lambda item: item[1]["candidate_mean"])
    report = {
        "schema_version": "2.0", "scope": "bounded_public_development_evaluation",
        "run_id": lease.run_id, "execution_nonce": lease.execution_nonce,
        "source_revision": authority.source_revision,
        "source_revision_authenticated": True, "evidence_identity_authenticated": True,
        "authority_id": authority.authority_id,
        "repository_authority": {"authority_id": authority.authority_id,
            "source_revision": authority.source_revision, "manifest_path": authority.manifest_path,
            "manifest_git_blob_sha": authority.manifest_git_blob_sha,
            "manifest_sha256": authority.manifest_sha256, "policy_sha256": authority.policy_sha256},
        "policy": dict(authority.policy), "allocation_id": allocation["allocation_id"],
        "allocation_digest": allocation["allocation_digest"],
        "allocation_sha256": authority.files[authority.case_allocation_path].sha256,
        "operations_ledger_authority": {
            "operations_revision": lease.operations_revision, "origin_url": lease.origin_url,
            "remote_branch": lease.remote_branch, "execution_nonce": lease.execution_nonce,
            "run_id": lease.run_id,
            "readiness_path": lease.readiness_path, "pointer_path": lease.pointer_path,
            "ledger_path": lease.ledger_path, "reservation_id": lease.reservation_id,
            "identity_sha256": lease.identity_sha256,
        },
        "runtime_identity_sha256": runtime["identity_sha256"],
        "candidate_identities": {name: value.identity_sha256 for name, value in frozen.items()},
        "validation_digest": digest(sorted([row["inputs"] for row in validation])),
        "validation_content_digest": digest(validation),
        "validation_case_identities": [case_identity(row["inputs"]) for row in validation],
        "validation_consumed": True, "baseline_version": "euler-8",
        "recommended_version": selected_name, "decision": "development_candidate_only",
        "evaluation": evaluation, "public_fixture_development_only": True,
        "production_promotion_performed": False, "scientific_capability_certified": False,
    }
    report["report_sha256"] = digest(report)
    _write(output / "evaluation.json", report)
    head, ledger_rows = append_reserved_ledger(lease, authority, report, [
        "Case-level allocation and durable ledger continuity were enforced.",
        "Candidate subprocesses received inputs only; references were scored separately.",
        "Public synthetic fixtures do not certify scientific or institutional capability.",
    ])
    row = ledger_rows[-1]
    _write(output / "ledger-entry.json", row)
    _write(output / "ledger-head.json", {"schema_version": "2.0", "run_id": lease.run_id, "execution_nonce": lease.execution_nonce,
        "source_revision": authority.source_revision, "authority_id": authority.authority_id,
        "evaluation_report_sha256": report["report_sha256"],
        "previous_ledger_head": lease.expected_head,
        "ledger_head": head, "ledger_entry_sha256": row["entry_sha256"],
        "ledger_sequence": row["sequence"]})
    ledger_path = lease.operations_root / lease.ledger_path
    (output / "learning-ledger.jsonl").write_bytes(ledger_path.read_bytes())
    _write(output / "runtime-identity.json", runtime)
    _write(output / "case-allocation.json", allocation)
    _write(output / "operations-authority.json", {
        "operations_revision": lease.operations_revision, "origin_url": lease.origin_url,
        "remote_branch": lease.remote_branch, "execution_nonce": lease.execution_nonce,
        "run_id": lease.run_id,
        "readiness_path": lease.readiness_path, "pointer_path": lease.pointer_path,
        "ledger_path": lease.ledger_path, "reservation_id": lease.reservation_id,
        "previous_ledger_head": lease.expected_head,
        "previous_ledger_sequence": lease.expected_sequence,
        "identity_sha256": lease.identity_sha256,
    })
    _write(output / "commands.json", {"source_revision": authority.source_revision,
        "commands": [result["command"] for result in results.values()]})
    # Runtime caches are execution byproducts, not evidence, and live outside the checkout.
    import shutil
    shutil.rmtree(cache)
    post = subprocess.run(["git", "-C", str(root), "status", "--porcelain=v1", "--untracked-files=all"],
                          check=True, capture_output=True, text=True).stdout
    _write(output / "clean-status.json", {"pre": pre, "post": post, "clean": not pre and not post})
    if post:
        raise RuntimeError("post-run checkout is not clean")
    index = build_checksum_index(output); _write(output / "checksum-index.json", index)
    _write(output / "verification.json", {"checksum_index_verified": verify_checksum_index(output, index),
                                            "ledger_head_verified": read_ledger(ledger_path, head)[-1]["entry_sha256"] == head})
    # Rebuild once verification.json exists so every retained file is indexed.
    index = build_checksum_index(output); _write(output / "checksum-index.json", index)
    if not verify_checksum_index(output, index):
        raise RuntimeError("evidence package checksum verification failed")
    print(json.dumps({"run_id": lease.run_id, "execution_nonce": lease.execution_nonce, "ledger_head": head, "selected": selected_name,
                      "files": len(index["entries"]), "package_verified": True}, sort_keys=True))
    return 0


if __name__ == "__main__": raise SystemExit(main())
