from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CalibrationPoint:
    confidence: float
    correct: bool


def brier_score(points: list[CalibrationPoint]) -> float:
    if not points:
        raise ValueError("At least one calibration point is required")
    return sum((p.confidence - (1.0 if p.correct else 0.0)) ** 2 for p in points) / len(points)


def calibration_report(points: list[CalibrationPoint], max_brier: float = 0.15) -> dict:
    score = brier_score(points)
    high_conf_errors = [p for p in points if p.confidence >= 0.9 and not p.correct]
    return {
        "brier_score": round(score, 6),
        "high_confidence_errors": len(high_conf_errors),
        "passed": score <= max_brier and not high_conf_errors,
        "max_brier": max_brier,
    }
