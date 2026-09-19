"""Run one Git-rooted, process-separated DEVELOPMENT candidate evaluation.

The holdout JSON is supplied to the evaluator process and is never forwarded to
the candidate worker. This remains trusted-code evaluation, not a security sandbox
or scientific capability certification.
"""
from __future__ import annotations

from dataclasses import asdict
from hashlib import sha256
from math import comb
from pathlib import Path
import argparse
import json

from src.council.institutional_ledger import (
    append_from_authority, consume_authority, load_ledger_authority,
)
from src.council.execution_authority import load_execution_authority
from src.council.isolated_validation import evaluate_candidate_process
from src.council.self_improvement import ImprovementPolicy, NumericalCase, digest


def _cases(value: object) -> list[NumericalCase]:
    if not isinstance(value, list):
        raise ValueError("holdout must be a JSON array")
    cases = []
    for item in value:
        if not isinstance(item, dict) or set(item) != {"case_id", "inputs", "expected"}:
            raise ValueError("holdout case shape invalid")
        cases.append(NumericalCase(item["case_id"], tuple(item["inputs"]), item["expected"]))
    return cases


def _score(root: Path, candidate_id: str, cases: list[NumericalCase],
           policy: ImprovementPolicy, execution_authority) -> dict:
    return evaluate_candidate_process(
        root=root, worker_path="examples/isolated_candidate_worker.py", candidate_id=candidate_id,
        cases=cases, repetitions=policy.repetitions,
        execution_authority=execution_authority,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source-revision", required=True)
    parser.add_argument("--ledger-authority-revision", required=True)
    parser.add_argument("--ledger-authority-manifest",
                        default="research/operations/workbench-ledger-authority.json")
    parser.add_argument("--holdout", type=Path, required=True)
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    execution_authority = load_execution_authority(root, revision=args.source_revision)
    resolved = execution_authority.revision
    authority = load_ledger_authority(
        root, revision=args.ledger_authority_revision,
        manifest_path=args.ledger_authority_manifest,
    )
    policy_bytes = (root / "research/operations/self-improvement-policy.json").read_bytes()
    policy_value = json.loads(policy_bytes)
    policy = ImprovementPolicy.from_mapping(policy_value)
    if sha256(policy_bytes).hexdigest() != authority.validation_policy_sha256:
        raise ValueError("ledger authority validation policy mismatch")
    holdout_bytes = args.holdout.read_bytes()
    validation = _cases(json.loads(holdout_bytes))
    if len(validation) < policy.minimum_validation_cases:
        raise ValueError("insufficient held-out cases")
    validation_digest = digest(sorted([list(case.inputs) for case in validation]))
    from src.council.improvement_ledger import used_validation_digests
    if validation_digest in used_validation_digests(
            authority.root / authority.ledger_path, expected_head=authority.ledger_head):
        raise ValueError("validation set already consumed by institutional history")

    # Candidate selection uses only public development cases and never holdout answers.
    from examples.self_improvement_cycle import cases as public_cases
    development = public_cases("dev", 0, 8)
    # Consume the immutable ledger authority immediately before the first callback.
    # Any later failure stays consumed and requires an explicitly published recovery authority.
    consumption_receipt = consume_authority(
        authority, run_id=args.run_id, source_revision=resolved,
        validation_digest=validation_digest,
    )
    development_scores = {
        candidate: _score(root, candidate, development, policy, execution_authority)
        for candidate in ("euler-8", "euler-16", "heun-8")
    }
    chosen = min(("euler-16", "heun-8"),
                 key=lambda name: (development_scores[name]["mean_normalized_absolute_error"], name))
    baseline = _score(root, "euler-8", validation, policy, execution_authority)
    candidate = _score(root, chosen, validation, policy, execution_authority)
    b = baseline["mean_normalized_absolute_error"]
    c = candidate["mean_normalized_absolute_error"]
    relative = (b - c) / b if b > 0 else None
    deltas = [left["loss"] - right["loss"]
              for left, right in zip(baseline["cases"], candidate["cases"])]
    wins, regressions = sum(x > 0 for x in deltas), sum(x < 0 for x in deltas)
    n = wins + regressions
    p_value = sum(comb(n, k) for k in range(wins, n + 1)) / 2 ** n if n else 1.0
    reasons = []
    if relative is None or relative < policy.target_relative_error_reduction:
        reasons.append("measured improvement below configured relative-error target")
    if regressions:
        reasons.append("per-case regression; preserve champion")
    if p_value > policy.significance_level:
        reasons.append("insufficient paired evidence")
    report = {
        "schema_version": "2.0", "run_id": args.run_id,
        "source_revision": resolved, "source_revision_authenticated": True,
        "execution_source_manifest_git_blob_sha": execution_authority.manifest_git_blob_sha,
        "execution_source_manifest_sha256": execution_authority.manifest_sha256,
        "execution_source_identities": execution_authority.identities,
        "authority_consumption_receipt": consumption_receipt,
        "scope": "bounded_process_separated_development_candidate_evaluation",
        "policy": asdict(policy), "policy_sha256": digest(asdict(policy)),
        "development_digest": digest([asdict(case) for case in development]),
        "validation_digest": validation_digest,
        "holdout_content_sha256": sha256(holdout_bytes).hexdigest(),
        "validation_consumed": True, "baseline_version": "euler-8",
        "recommended_version": chosen if not reasons else "euler-8",
        "decision": "development_candidate_only" if not reasons else "hold_baseline",
        "reasons": reasons or ["independent review required; no production promotion"],
        "development_scores": development_scores,
        "baseline_validation": baseline, "candidate_validation": candidate,
        "relative_error_reduction": relative, "validation_wins": wins,
        "validation_regressions": regressions, "sign_test_p_value": p_value,
        "callback_process_received_reference_answers": False,
        "public_fixture_development_only": True,
        "production_promotion_performed": False,
        "scientific_capability_certified": False,
        "model_weight_training_performed": False,
        "security_sandbox_provided": False,
    }
    report["report_sha256"] = digest(report)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "evaluation.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    ledger = args.output / "learning-ledger.jsonl"
    head, checkpoint = append_from_authority(authority, ledger, report, [
        "Measured result is limited to this finite held-out workload.",
        "Holdout answers stayed in the evaluator process; candidate workers received inputs only.",
        "Preserve the champion and require independent review before any promotion.",
    ], consumption_receipt=consumption_receipt)
    last = ledger.read_text().splitlines()[-1]
    (args.output / "ledger-entry.json").write_text(last + "\n")
    (args.output / "ledger-continuation-checkpoint.json").write_text(
        json.dumps(checkpoint, indent=2, sort_keys=True) + "\n"
    )
    (args.output / "authority-consumption-receipt.json").write_text(
        json.dumps(consumption_receipt, indent=2, sort_keys=True) + "\n"
    )
    print(json.dumps({"decision": report["decision"], "ledger_head": head,
                      "ledger_sequence": checkpoint["ledger_sequence"],
                      "scientific_capability_certified": False}, sort_keys=True))


if __name__ == "__main__":
    main()
