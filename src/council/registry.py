from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable
import yaml


@dataclass(frozen=True)
class AgentSpec:
    team_id: str
    role: str
    domains: tuple[str, ...]


class CouncilRegistry:
    """Loads the machine-readable Om Research Council definition.

    The registry dynamically materializes one logical specialist agent for every
    (team, standard_role) pair. With the current 13 teams x 8 roles this yields
    104 logical agents without duplicating configuration files.
    """

    def __init__(self, config_path: str | Path = "agents/council.yaml") -> None:
        self.config_path = Path(config_path)
        self.config = yaml.safe_load(self.config_path.read_text(encoding="utf-8"))

    @property
    def teams(self) -> list[dict]:
        return list(self.config.get("teams", []))

    @property
    def standard_roles(self) -> list[str]:
        return list(self.config.get("standard_roles", []))

    def all_agents(self) -> list[AgentSpec]:
        agents: list[AgentSpec] = []
        for team in self.teams:
            for role in self.standard_roles:
                agents.append(
                    AgentSpec(
                        team_id=team["id"],
                        role=role,
                        domains=tuple(team.get("domains", [])),
                    )
                )
        return agents

    def agents_for_teams(self, team_ids: Iterable[str]) -> list[AgentSpec]:
        wanted = set(team_ids)
        return [a for a in self.all_agents() if a.team_id in wanted]

    def summary(self) -> dict:
        return {
            "council": self.config.get("council"),
            "team_count": len(self.teams),
            "roles_per_team": len(self.standard_roles),
            "logical_agent_count": len(self.all_agents()),
            "principles": self.config.get("principles", []),
            "gates": self.config.get("gates", {}),
        }
