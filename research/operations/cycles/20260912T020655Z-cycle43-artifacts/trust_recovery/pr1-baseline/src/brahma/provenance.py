from __future__ import annotations

from dataclasses import asdict
from hashlib import sha256
import json
from typing import Any

from .schemas import BrahmaResearchRequest


def build_provenance_fingerprint(
    request: BrahmaResearchRequest,
    *,
    code_revision: str,
    inputs: dict[str, Any] | None = None,
) -> str:
    payload = {
        "request": asdict(request),
        "code_revision": code_revision,
        "inputs": inputs or {},
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)
    return sha256(canonical.encode("utf-8")).hexdigest()
