from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import random


ARTIFACT_REL = pathlib.Path(
    "research/operations/cycles/20260915T015545Z-cycle115-artifacts/source_mapping_v5"
)
EXPECTED_COUNT = 29
EXPECTED_PREIMAGE_BYTES = 6065
EXPECTED_ROOT = "76c277aef41e85150c5830c42de9fac1e62be30d268b9bc0f2295a0fb92adaec"


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(f"blob {len(raw)}\0".encode("ascii") + raw).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=pathlib.Path)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    root = args.root.resolve()
    artifact_dir = root / ARTIFACT_REL

    paths = [p.relative_to(root).as_posix() for p in artifact_dir.iterdir() if p.is_file()]
    paths.extend(["src/council/source_mapping.py", "tests/test_source_body_shared_key_mapping.py"])
    random.Random(args.seed).shuffle(paths)

    rows = []
    for path in paths:
        raw = (root / path).read_bytes()
        rows.append(
            {
                "path": path,
                "git_blob": git_blob(raw),
                "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
            }
        )
    preimage = b"".join(
        (
            row["path"]
            + "\0"
            + row["git_blob"]
            + "\0"
            + str(row["bytes"])
            + "\0"
            + row["sha256"]
            + "\n"
        ).encode("utf-8")
        for row in sorted(rows, key=lambda item: item["path"])
    )
    receipt = {
        "schema_version": "project-om.cycle116-mapping-v5-root-recompute.v1",
        "seed": args.seed,
        "hash_seed": os.environ.get("PYTHONHASHSEED"),
        "locale": os.environ.get("LC_ALL"),
        "timezone": os.environ.get("TZ"),
        "interpreter": os.path.realpath(os.sys.executable),
        "payload_count": len(rows),
        "preimage_bytes": len(preimage),
        "payload_root_sha256": hashlib.sha256(preimage).hexdigest(),
        "expected": {
            "payload_count": EXPECTED_COUNT,
            "preimage_bytes": EXPECTED_PREIMAGE_BYTES,
            "payload_root_sha256": EXPECTED_ROOT,
        },
    }
    receipt["pass"] = (
        receipt["payload_count"] == EXPECTED_COUNT
        and receipt["preimage_bytes"] == EXPECTED_PREIMAGE_BYTES
        and receipt["payload_root_sha256"] == EXPECTED_ROOT
    )
    print(json.dumps(receipt, sort_keys=True, separators=(",", ":")))
    return 0 if receipt["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
