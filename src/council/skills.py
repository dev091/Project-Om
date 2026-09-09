from __future__ import annotations

from pathlib import Path
import yaml


class SkillRegistry:
    """Loads Project Om skills into the council runtime.

    'Installed' here means available to the Project Om runtime through its
    registry. It does not imply installation into the ChatGPT product itself.
    """

    def __init__(self, root: str | Path = ".") -> None:
        self.root = Path(root)
        self.registry_path = self.root / "skills" / "registry.yaml"
        self.registry = yaml.safe_load(self.registry_path.read_text(encoding="utf-8"))
        master = self.registry.get("installation", {}).get("master_skill")
        self.master_skill_path = self.root / master if master else None

    def list_skills(self) -> list[dict]:
        return list(self.registry.get("skills", []))

    def status(self) -> dict:
        master_loaded = bool(
            self.master_skill_path
            and self.master_skill_path.exists()
            and self.master_skill_path.read_text(encoding="utf-8").strip()
        )
        return {
            "registered_skill_count": len(self.list_skills()),
            "master_skill_loaded": master_loaded,
            "installation_mode": self.registry.get("installation", {}).get("mode"),
            "skills": [s["id"] for s in self.list_skills()],
        }
