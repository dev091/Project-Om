from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class LiteratureRecord:
    title: str
    authors: list[str]
    year: int | None
    doi_or_url: str
    source_type: str
    retracted: bool | None = None
    peer_reviewed: bool | None = None


class LiteratureBackend(Protocol):
    def search(self, query: str, limit: int = 20) -> list[LiteratureRecord]: ...


def grade_source(record: LiteratureRecord) -> str:
    if record.retracted is True:
        return "reject"
    if record.source_type in {"systematic_review", "standard", "authoritative_dataset"}:
        return "high"
    if record.peer_reviewed:
        return "high"
    if record.source_type in {"preprint", "conference"}:
        return "provisional"
    return "context_only"


def contradiction_queries(claim: str) -> list[str]:
    return [
        claim,
        f"{claim} replication",
        f"{claim} contradiction",
        f"{claim} failed replication",
        f"{claim} retraction",
    ]
