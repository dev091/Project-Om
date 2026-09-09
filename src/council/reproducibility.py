from __future__ import annotations

from dataclasses import dataclass, asdict
from hashlib import sha256
import json
from typing import Any


@dataclass(frozen=True)
class RunManifest:
    question: str
    code_revision: str
    model_or_solver: str
    parameters: dict[str, Any]
    data_sources: list[str]
    random_seed: int | None = None

    def canonical_json(self) -> str:
        return json.dumps(asdict(self), sort_keys=True, separators=(",", ":"))

    def fingerprint(self) -> str:
        return sha256(self.canonical_json().encode("utf-8")).hexdigest()


def reproducibility_check(manifest: RunManifest) -> dict[str, Any]:
    missing = []
    if not manifest.code_revision:
        missing.append("code_revision")
    if not manifest.model_or_solver:
        missing.append("model_or_solver")
    if not manifest.data_sources:
        missing.append("data_sources")
    return {
        "reproducible_manifest": not missing,
        "missing": missing,
        "fingerprint": manifest.fingerprint(),
    }
