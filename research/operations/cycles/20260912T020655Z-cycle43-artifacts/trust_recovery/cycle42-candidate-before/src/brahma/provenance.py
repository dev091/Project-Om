from __future__ import annotations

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
        "request": {
            "intent": request.intent,
            "target_name": request.target_name,
            "required_properties": dict(request.required_properties),
            "constraints": dict(request.constraints),
            "allowed_scope": request.allowed_scope.value,
        },
        "code_revision": code_revision,
        "inputs": inputs or {},
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)
    return sha256(canonical.encode("utf-8")).hexdigest()
