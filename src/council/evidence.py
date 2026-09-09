from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class EvidenceGrade(str, Enum):
    DEMONSTRATED = "demonstrated"
    ENGINEERING_FEASIBLE = "engineering_feasible"
    FRONTIER = "frontier"
    SPECULATIVE = "speculative"


@dataclass(frozen=True)
class EvidenceRecord:
    claim: str
    source: str
    source_type: str
    grade: EvidenceGrade
    independently_corrobated: bool = False
    notes: str = ""


@dataclass
class ClaimLedger:
    records: list[EvidenceRecord] = field(default_factory=list)

    def add(self, record: EvidenceRecord) -> None:
        self.records.append(record)

    def claims_without_sources(self) -> list[str]:
        return [r.claim for r in self.records if not r.source.strip()]

    def frontier_or_speculative(self) -> list[EvidenceRecord]:
        return [r for r in self.records if r.grade in {EvidenceGrade.FRONTIER, EvidenceGrade.SPECULATIVE}]

    def verification_summary(self) -> dict:
        total = len(self.records)
        corroborated = sum(r.independently_corrobated for r in self.records)
        return {
            "total_claim_records": total,
            "independently_corrobated": corroborated,
            "corroboration_fraction": (corroborated / total) if total else 0.0,
            "missing_sources": self.claims_without_sources(),
            "frontier_or_speculative_count": len(self.frontier_or_speculative()),
        }
