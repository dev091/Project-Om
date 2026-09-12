from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable
from math import fsum, isfinite
from numbers import Real


DIMENSIONS = (
    "evidence_quality",
    "physical_consistency",
    "mathematical_correctness",
    "computational_validity",
    "experimental_testability",
    "reproducibility",
    "falsification_quality",
    "uncertainty_quantification",
    "cross_domain_completeness",
    "contradiction_handling",
    "safety_governance",
    "evidence_status_clarity",
)


@dataclass(frozen=True)
class QualityAssessment:
    normalized_score: float
    band: str
    research_99_candidate: bool
    critical_defects: tuple[str, ...]


def assess_quality(scores: Dict[str, float], critical_defects: Iterable[str] = ()) -> QualityAssessment:
    missing = [d for d in DIMENSIONS if d not in scores]
    if missing:
        raise ValueError(f"Missing quality dimensions: {', '.join(missing)}")

    for name in DIMENSIONS:
        raw = scores[name]
        if isinstance(raw, bool) or not isinstance(raw, Real):
            raise ValueError(f"{name} must be a real number, not a boolean or string")
        try:
            value = float(raw)
        except (OverflowError, ValueError) as exc:
            raise ValueError(f"{name} must be finite") from exc
        if not isfinite(value) or value < 0 or value > 5:
            raise ValueError(f"{name} must be finite and between 0 and 5")

    defects = tuple(critical_defects)
    raw_normalized = fsum(float(scores[d]) for d in DIMENSIONS) / (5 * len(DIMENSIONS)) * 100
    normalized = round(raw_normalized, 2)

    if raw_normalized < 70:
        band = "exploratory"
    elif raw_normalized < 85:
        band = "research_draft"
    elif raw_normalized < 95:
        band = "strong_council_reviewed"
    elif raw_normalized < 99:
        band = "exceptional_internal"
    else:
        band = "research_99_candidate"

    candidate = raw_normalized >= 99 and not defects and all(float(scores[d]) >= 4.5 for d in DIMENSIONS)
    if raw_normalized >= 99 and not candidate:
        band = "exceptional_internal"

    return QualityAssessment(
        normalized_score=normalized,
        band=band,
        research_99_candidate=candidate,
        critical_defects=defects,
    )
