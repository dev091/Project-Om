from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .quality import ResearchQualityScore


@dataclass(frozen=True)
class BenchmarkCaseResult:
    case_id: str
    quality: ResearchQualityScore
    evidence_complete: bool
    reproducible: bool
    physics_gate_passed: bool
    red_team_passed: bool

    @property
    def passed(self) -> bool:
        return (
            self.quality.research_99_candidate
            and self.evidence_complete
            and self.reproducible
            and self.physics_gate_passed
            and self.red_team_passed
        )


def benchmark_summary(results: Iterable[BenchmarkCaseResult]) -> dict:
    rows = list(results)
    passed = sum(r.passed for r in rows)
    return {
        "cases": len(rows),
        "passed": passed,
        "pass_rate": (100.0 * passed / len(rows)) if rows else 0.0,
        "research_99_certified": bool(rows) and passed == len(rows),
    }
