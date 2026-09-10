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
    """Check required metadata only; this does not execute or verify a rerun."""
    placeholders = {"unknown", "none", "null", "n/a", "na", "tbd", "placeholder", "unspecified", "pending", "unresolved"}

    def supplied(value: str) -> bool:
        return bool(value and value.strip() and value.strip().lower() not in placeholders)

    missing = []
    if not supplied(manifest.code_revision):
        missing.append("code_revision")
    if not supplied(manifest.model_or_solver):
        missing.append("model_or_solver")
    if not manifest.data_sources or not all(supplied(source) for source in manifest.data_sources):
        missing.append("data_sources")
    return {
        "reproducible_manifest": not missing,
        "missing": missing,
        "fingerprint": manifest.fingerprint(),
        "validation_scope": "metadata_only",
    }
