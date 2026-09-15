from __future__ import annotations

import hashlib
import json
import pathlib
import sys


EXPECTED_COUNT = 26
EXPECTED_PREIMAGE_BYTES = 6818
EXPECTED_ROOT = "c60ce347f5dee2a04a62c632f02d40d8bc95b23f4ba48e6a432bd5ac157428ef"
ART_REL = pathlib.Path(
    "research/operations/cycles/20260915T165833Z-cycle129-artifacts/source_mapping_v16"
)


def git_blob_sha1(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit("usage: reproduce_payload_root.py PAYLOAD_SOURCE_ROOT")
    root = pathlib.Path(sys.argv[1]).resolve()
    paths = [p.relative_to(root) for p in (root / ART_REL).iterdir() if p.is_file()]
    paths.append(pathlib.Path("tests/test_count_provenance_v16.py"))
    paths.sort(key=lambda path: path.as_posix().encode("utf-8"))
    entries = []
    for path in paths:
        raw = (root / path).read_bytes()
        entries.append({
            "bytes": len(raw),
            "git_blob_sha1": git_blob_sha1(raw),
            "path": path.as_posix(),
            "sha256": hashlib.sha256(raw).hexdigest(),
        })
    preimage = b"".join(
        (json.dumps(entry, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
        for entry in entries
    )
    result = {
        "entries": entries,
        "payload_count": len(entries),
        "payload_preimage_bytes": len(preimage),
        "payload_root_sha256": hashlib.sha256(preimage).hexdigest(),
    }
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))
    return 0 if (
        result["payload_count"] == EXPECTED_COUNT
        and result["payload_preimage_bytes"] == EXPECTED_PREIMAGE_BYTES
        and result["payload_root_sha256"] == EXPECTED_ROOT
    ) else 1


if __name__ == "__main__":
    raise SystemExit(main())
