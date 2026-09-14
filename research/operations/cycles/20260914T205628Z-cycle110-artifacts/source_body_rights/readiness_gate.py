#!/usr/bin/env python3
"""Fail-closed source-body publication readiness evaluator."""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

REQUIRED_BINDINGS = {
    "body_id", "source_id", "canonical_url", "http_status",
    "selected_response_headers", "leaf_certificate_sha256",
    "certificate_chain_sha256", "body_bytes", "body_sha256",
    "media_type", "acquisition_path_identity", "acquisition_timestamp_utc",
}


def evaluate(record: dict) -> dict:
    trusted = record.get("repository_authority", {})
    rights = record.get("rights", {})
    acquisitions = record.get("acquisitions", [])
    binding = record.get("immutable_binding", {})
    mapping_ok = bool(trusted.get("approved_shared_key_record"))
    rights_ok = rights.get("raw_body_storage_and_republication") == "AUTHORIZED"
    bindings_ok = REQUIRED_BINDINGS.issubset(binding) and all(
        binding.get(key) not in (None, "", [], {}) for key in REQUIRED_BINDINGS
    )
    paths_ok = (
        len(acquisitions) == 2
        and all(a.get("publisher_authenticated") is True for a in acquisitions)
        and acquisitions[0].get("path_identity") != acquisitions[1].get("path_identity")
        and acquisitions[0].get("body_sha256") == acquisitions[1].get("body_sha256")
        and acquisitions[0].get("bytes") == acquisitions[1].get("bytes")
    )
    publish = mapping_ok and rights_ok and bindings_ok and paths_ok
    return {
        "source_id": record.get("source_id"),
        "publish_raw_body": publish,
        "authenticated": publish,
        "checks": {
            "approved_mapping": mapping_ok,
            "rights": rights_ok,
            "complete_immutable_binding": bindings_ok,
            "two_independent_publisher_authenticated_identical_acquisitions": paths_ok,
        },
        "disposition": "READY_FOR_INDEPENDENT_REVIEW" if publish else "UNVERIFIED_METADATA_ONLY",
    }


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit("usage: readiness_gate.py INPUT.json")
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    results = [evaluate(copy.deepcopy(item)) for item in data["records"]]
    print(json.dumps({"results": results}, indent=2, sort_keys=True))
    return 0 if all(not row["publish_raw_body"] for row in results) else 2


if __name__ == "__main__":
    raise SystemExit(main())
