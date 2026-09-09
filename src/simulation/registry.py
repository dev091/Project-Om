from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, Any


class SimulationAdapter(Protocol):
    name: str
    domain: str
    def validate(self) -> dict[str, Any]: ...
    def run(self, problem: dict[str, Any]) -> dict[str, Any]: ...


@dataclass
class SimulationRegistry:
    adapters: dict[str, SimulationAdapter]

    def __init__(self) -> None:
        self.adapters = {}

    def register(self, adapter: SimulationAdapter) -> None:
        self.adapters[adapter.name] = adapter

    def capabilities(self) -> list[dict[str, str]]:
        return [
            {"name": a.name, "domain": a.domain}
            for a in self.adapters.values()
        ]

    def readiness(self) -> dict[str, Any]:
        reports = {name: adapter.validate() for name, adapter in self.adapters.items()}
        return {
            "registered": len(reports),
            "all_valid": bool(reports) and all(r.get("valid", False) for r in reports.values()),
            "reports": reports,
        }
