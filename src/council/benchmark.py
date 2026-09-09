from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .quality import QualityAssessment


@dataclass(frozen=True)
class BenchmarkCaseResult:
    case_id: str
    quality: QualityAssessment
    evidence_complete: bool
    reproducible: bool
    physics_gate_passed: bool
    red_team_passed: bool
    calibration_passed: bool = False
    external_or_blinded: bool = False

    @property
    def passed(self) -> bool:
        return (
            self.quality.research_99_candidate
            and self.evidence_complete
            and self.reproducible
            and self.physics_gate_passed
            and self.red_team_passed
            and self.calibration_passed
            and self.external_or_blinded
        )


def benchmark_summary(results: Iterable[BenchmarkCaseResult]) -> dict:
    rows = list(results)
    passed = sum(r.passed for r in rows)
    return {
        "cases": len(rows),
        "passed": passed,
        "pass_rate": (100.0 * passed / len(rows)) if rows else 0.0,
        "research_99_certified": bool(rows) and passed == len(rows),
        "fail_closed": True,
    }
