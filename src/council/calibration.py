"""Brier score, and the interval that stops zero errors reading as zero rate.

`passed` required `not high_conf_errors` -- zero observed high-confidence
errors. Zero observed failures is not a zero failure rate: after ten clean
points the true rate may still be 27.75%. The check is kept, because it is a
real one, and the bound is now reported beside it so the reader can see what
the sample actually licenses.
"""

from __future__ import annotations

from dataclasses import dataclass

from .panel import wilson_bounds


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
    _, upper = wilson_bounds(len(high_conf_errors), len(points))
    return {
        "brier_score": round(score, 6),
        "high_confidence_errors": len(high_conf_errors),
        "passed": score <= max_brier and not high_conf_errors,
        "max_brier": max_brier,
        "points": len(points),
        # What the sample licenses, as opposed to what it happened to show.
        # Zero errors in n is compatible with a true rate near 3/n.
        "high_confidence_error_rate": len(high_conf_errors) / len(points),
        "high_confidence_error_upper_bound": upper,
    }
