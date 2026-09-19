"""Bounded numerical candidate evaluation, not an autonomous model/agent runtime.

Only run inspected, trusted Python callables here. This is NOT a security sandbox.
Candidate generation, scientific judgement and production promotion remain separate.
No network, background loop, credentials, weight update or Git write is performed.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from hashlib import sha256
from math import comb, fsum, isfinite
from numbers import Real
from typing import Any, Callable, Mapping, Sequence
import json


def canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value: Any) -> str:
    return sha256(canonical(value).encode("utf-8")).hexdigest()


def _number(value: Any, field: str) -> float:
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError(f"{field} must be a real number, not a boolean or string")
    try:
        number = float(value)
    except (OverflowError, ValueError) as exc:
        raise ValueError(f"{field} must be finite") from exc
    if not isfinite(number):
        raise ValueError(f"{field} must be finite")
    return number


def _text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a nonempty string")
    return value


@dataclass(frozen=True)
class ImprovementPolicy:
    target_relative_error_reduction: float = 0.01
    minimum_validation_cases: int = 30
    repetitions: int = 2
    maximum_candidates: int = 4
    maximum_evaluations: int = 1000
    significance_level: float = 0.05
    replay_tolerance: float = 1e-12

    def __post_init__(self) -> None:
        for key in ("minimum_validation_cases", "repetitions", "maximum_candidates", "maximum_evaluations"):
            value = getattr(self, key)
            if type(value) is not int or value < 1:
                raise ValueError(f"{key} must be a positive integer")
        if self.minimum_validation_cases < 2 or self.repetitions < 2:
            raise ValueError("at least two validation cases and two repetitions are required")
        for key in ("target_relative_error_reduction", "significance_level"):
            if not 0 < _number(getattr(self, key), key) < 1:
                raise ValueError(f"{key} must be strictly between zero and one")
        replay = _number(self.replay_tolerance, "replay_tolerance")
        if not 0 <= replay <= 1e-12:
            raise ValueError("replay_tolerance must be within the trusted [0, 1e-12] bound")

    @classmethod
    def from_mapping(cls, value: dict[str, Any]) -> ImprovementPolicy:
        return cls(**value)  # unknown/misspelled policy keys fail rather than being ignored


@dataclass(frozen=True)
class NumericalCase:
    case_id: str
    inputs: tuple[float, ...]
    expected: float

    def __post_init__(self) -> None:
        _text(self.case_id, "case_id")
        if not isinstance(self.inputs, tuple) or not self.inputs:
            raise ValueError("inputs must be a nonempty immutable tuple")
        object.__setattr__(self, "inputs", tuple(_number(x, "input") for x in self.inputs))
        object.__setattr__(self, "expected", _number(self.expected, "expected"))


@dataclass(frozen=True)
class Candidate:
    version: str
    source_sha256: str
    predict: Callable[..., float]
    authority_id: str | None = None
    repository_revision: str | None = None
    identity_sha256: str | None = None
    source_path: str | None = None
    callable_qualname: str | None = None
    config_sha256: str | None = None
    dependencies_sha256: str | None = None
    _repository_proof: object | None = field(default=None, repr=False, compare=False)

    def __post_init__(self) -> None:
        _text(self.version, "version")
        if (not isinstance(self.source_sha256, str) or len(self.source_sha256) != 64
                or any(c not in "0123456789abcdef" for c in self.source_sha256)):
            raise ValueError("source_sha256 must be a lowercase SHA-256 digest")
        if not callable(self.predict):
            raise ValueError("predict must be callable")
        optional_hashes = (self.identity_sha256, self.config_sha256, self.dependencies_sha256)
        if any(x is not None and (not isinstance(x, str) or len(x) != 64
                                  or any(c not in "0123456789abcdef" for c in x))
               for x in optional_hashes):
            raise ValueError("bound candidate digests must be lowercase SHA-256 values")

    @property
    def repository_authenticated(self) -> bool:
        if not all((self.authority_id, self.repository_revision, self.identity_sha256,
                    self.source_path, self.callable_qualname, self.config_sha256,
                    self.dependencies_sha256)):
            return False
        # Import lazily to avoid a module cycle. Public metadata alone is never an
        # authentication proof; the loader mints a process-local opaque proof.
        from .repository_trust import RepositoryAuthority
        proof = self._repository_proof
        authority = getattr(proof, "authority", None)
        return isinstance(authority, RepositoryAuthority) and authority.verify_candidate(self)


def _validate_cases(cases: Sequence[NumericalCase], label: str) -> None:
    if not cases or any(not isinstance(c, NumericalCase) for c in cases):
        raise ValueError(f"{label} must contain NumericalCase entries")
    if len({c.case_id for c in cases}) != len(cases):
        raise ValueError(f"duplicate {label} case IDs")
    if len({c.inputs for c in cases}) != len(cases):
        raise ValueError(f"duplicate {label} inputs")


def _evaluate(candidate: Candidate, cases: Sequence[NumericalCase], policy: ImprovementPolicy) -> dict[str, Any]:
    # Only the private loader-minted proof enters the protected path. Public
    # identity-shaped strings remain unauthenticated development metadata.
    protected = candidate._repository_proof is not None
    if protected and not candidate.repository_authenticated:
        raise ValueError("authenticated candidate callable/configuration changed before evaluation")
    rows, errors = [], []
    for case in cases:
        predictions = []
        for repetition in range(policy.repetitions):
            if protected and not candidate.repository_authenticated:
                raise ValueError("authenticated candidate callable/configuration changed during evaluation")
            try:
                predictions.append(_number(candidate.predict(*case.inputs), "prediction"))
            except Exception as exc:
                errors.append({"case_id": case.case_id, "repetition": repetition,
                               "error_type": type(exc).__name__})
        losses = []
        for prediction in predictions:
            # Scale terms before subtracting to reduce overflow for large references.
            scale = max(1.0, abs(case.expected))
            loss = abs(prediction / scale - case.expected / scale)
            if not isfinite(loss):
                errors.append({"case_id": case.case_id, "error_type": "NonFiniteLoss"})
            else:
                losses.append(loss)
        replay = len(predictions) == policy.repetitions and all(
            abs(p - predictions[0]) <= policy.replay_tolerance * max(1.0, abs(predictions[0]))
            for p in predictions
        )
        rows.append({"case_id": case.case_id, "predictions": predictions,
                     "loss": fsum(x / len(losses) for x in losses) if losses else None,
                     "replay_passed": replay})
    valid = not errors and all(r["replay_passed"] and r["loss"] is not None for r in rows)
    mean = fsum(r["loss"] / len(rows) for r in rows) if valid else None
    return {"version": candidate.version, "source_sha256": candidate.source_sha256,
            "authority_id": candidate.authority_id,
            "repository_authenticated": candidate.repository_authenticated,
            "repository_revision": candidate.repository_revision,
            "identity_sha256": candidate.identity_sha256,
            "source_path": candidate.source_path,
            "callable_qualname": candidate.callable_qualname,
            "config_sha256": candidate.config_sha256,
            "dependencies_sha256": candidate.dependencies_sha256,
            "valid": valid, "mean_normalized_absolute_error": mean,
            "cases": rows, "errors": errors,
            "prediction_calls": len(cases) * policy.repetitions}


def run_cycle(
    baseline: Candidate,
    candidates: Sequence[Candidate],
    development: Sequence[NumericalCase],
    validation: Sequence[NumericalCase],
    *,
    source_revision: str,
    previously_used_validation_digests: Sequence[str],
    policy: ImprovementPolicy | None = None,
    run_id: str | None = None,
    repository_authority: Mapping[str, str] | None = None,
) -> dict[str, Any]:
    """Evaluate one bounded DEVELOPMENT cycle; never nominate or promote.

    The trusted caller owns the evaluator/reference answers and must isolate them
    from candidate generation. Public examples here are NOT blinded benchmarks.
    Reuse of a validation set listed by the persistent ledger fails before execution.
    This low-level API deliberately cannot return ``candidate_for_review`` because
    caller-provided source/revision/history declarations are not authentication.
    A protected evaluation must be orchestrated through repository authority and a
    mandatory externally authenticated ledger head.
    Call-count limits are enforced; OS-level CPU/time limits must be imposed by the
    execution host before running untrusted/expensive code. This function does not
    guarantee callback isolation or statistical independence of benchmark cases.
    """
    policy = policy or ImprovementPolicy()
    _text(source_revision, "source_revision")
    _validate_cases(development, "development")
    _validate_cases(validation, "validation")
    if len(validation) < policy.minimum_validation_cases:
        raise ValueError("insufficient validation cases")
    if not 1 <= len(candidates) <= policy.maximum_candidates:
        raise ValueError("candidate budget exceeded or no candidates supplied")
    if any(not isinstance(c, Candidate) for c in (baseline, *candidates)):
        raise ValueError("invalid candidate")
    if (run_id is None) != (repository_authority is None):
        raise ValueError("run_id and repository_authority must be supplied together")
    authority_identity = None
    evidence_identity_authenticated = False
    if run_id is not None:
        _text(run_id, "run_id")
        required_authority = {
            "authority_id", "source_revision", "manifest_path", "manifest_git_blob_sha",
            "manifest_sha256", "policy_sha256",
        }
        if not isinstance(repository_authority, Mapping) or set(repository_authority) != required_authority:
            raise ValueError("repository_authority identity is incomplete")
        authority_identity = dict(repository_authority)
        if any(not isinstance(value, str) or not value for value in authority_identity.values()):
            raise ValueError("repository_authority values must be nonempty strings")
    if len({c.version for c in (baseline, *candidates)}) != len(candidates) + 1:
        raise ValueError("candidate versions must be unique and different from baseline")
    if {c.case_id for c in development} & {c.case_id for c in validation}:
        raise ValueError("development/validation case ID leakage")
    if {c.inputs for c in development} & {c.inputs for c in validation}:
        raise ValueError("development/validation input leakage")
    # Identity is based on inputs, not renameable case IDs or mutable labels.
    validation_digest = digest(sorted([list(c.inputs) for c in validation]))
    validation_content_digest = digest([asdict(c) for c in sorted(validation, key=lambda c: c.case_id)])
    if validation_digest in previously_used_validation_digests:
        raise ValueError("validation set already used; allocate a fresh held-out set")
    required_calls = policy.repetitions * (len(development) * (len(candidates) + 1) + 2 * len(validation))
    if required_calls > policy.maximum_evaluations:
        raise ValueError("evaluation budget exceeded before execution")
    baseline_dev = _evaluate(baseline, development, policy)
    development_runs = [_evaluate(c, development, policy) for c in candidates]
    valid = [(c, r) for c, r in zip(candidates, development_runs) if r["valid"]]
    all_candidates = (baseline, *candidates)
    source_authenticated = all(
        c.repository_authenticated and c.repository_revision == source_revision
        for c in all_candidates
    )
    if authority_identity is not None:
        proof_authority = getattr(getattr(baseline, "_repository_proof", None), "authority", None)
        expected_authority = {
            "authority_id": getattr(proof_authority, "authority_id", None),
            "source_revision": getattr(proof_authority, "source_revision", None),
            "manifest_path": getattr(proof_authority, "manifest_path", None),
            "manifest_git_blob_sha": getattr(proof_authority, "manifest_git_blob_sha", None),
            "manifest_sha256": getattr(proof_authority, "manifest_sha256", None),
            "policy_sha256": getattr(proof_authority, "policy_sha256", None),
        }
        same_authority = all(
            getattr(getattr(c, "_repository_proof", None), "authority", None) is proof_authority
            for c in all_candidates
        )
        if not source_authenticated or not same_authority or authority_identity != expected_authority:
            raise ValueError("repository_authority does not match authenticated candidates")
        evidence_identity_authenticated = True
    report: dict[str, Any] = {
        "schema_version": "1.2", "source_revision": source_revision,
        "source_revision_authenticated": source_authenticated,
        "run_id": run_id, "repository_authority": authority_identity,
        "evidence_identity_authenticated": evidence_identity_authenticated,
        "scope": "bounded_public_development_evaluation",
        "policy": asdict(policy), "metric": "mean_normalized_absolute_error_lower_is_better",
        "policy_sha256": digest(asdict(policy)),
        "development_digest": digest([asdict(c) for c in development]),
        "validation_digest": validation_digest, "validation_content_digest": validation_content_digest,
        "validation_consumed": False,
        "baseline_development": baseline_dev, "candidate_development": development_runs,
        "baseline_validation": None, "candidate_validation": None,
        "decision": "hold_baseline", "reasons": [],
        "baseline_version": baseline.version, "recommended_version": baseline.version,
        "relative_error_reduction": None, "sign_test_p_value": None,
        "scientific_capability_certified": False, "independent_model_runs": 0,
        "production_promotion_performed": False,
        "public_fixture_development_only": True,
    }
    if not baseline_dev["valid"] or not valid:
        report["reasons"].append("invalid baseline or no reproducible candidate")
    else:
        chosen, _ = min(valid, key=lambda pair: (pair[1]["mean_normalized_absolute_error"], pair[0].version))
        base_val, cand_val = _evaluate(baseline, validation, policy), _evaluate(chosen, validation, policy)
        report.update(baseline_validation=base_val, candidate_validation=cand_val, validation_consumed=True)
        if not base_val["valid"] or not cand_val["valid"]:
            report["reasons"].append("validation error or non-reproducible predictions")
        else:
            b, c = base_val["mean_normalized_absolute_error"], cand_val["mean_normalized_absolute_error"]
            delta = (b - c) / b if b > 0 else None
            deltas = [x["loss"] - y["loss"] for x, y in zip(base_val["cases"], cand_val["cases"])]
            wins, losses = sum(d > 0 for d in deltas), sum(d < 0 for d in deltas)
            n = wins + losses
            p = sum(comb(n, k) for k in range(wins, n + 1)) / 2**n if n else 1.0
            report.update(relative_error_reduction=delta, sign_test_p_value=p,
                          validation_wins=wins, validation_regressions=losses)
            if delta is None or delta < policy.target_relative_error_reduction:
                report["reasons"].append("measured improvement below the configured target or baseline already exact")
            if losses:
                report["reasons"].append("per-case regression; preserve baseline")
            if p > policy.significance_level:
                report["reasons"].append("insufficient paired evidence; sign-test assumptions require independent cases")
            if not report["reasons"]:
                report.update(decision="development_candidate_only", recommended_version=chosen.version)
                report["reasons"].append(
                    "public/development evaluation cannot nominate scientific promotion"
                )
    report["prediction_calls"] = sum(
        r["prediction_calls"] for r in [baseline_dev, *development_runs,
            report["baseline_validation"], report["candidate_validation"]] if r is not None
    )
    report["report_sha256"] = digest(report)
    return report


def verify_report(report: dict[str, Any]) -> bool:
    """Detect accidental report changes; this is not a signature or proof of truth."""
    payload = dict(report)
    expected = payload.pop("report_sha256", None)
    try:
        return isinstance(expected, str) and expected == digest(payload)
    except (TypeError, ValueError):
        return False
