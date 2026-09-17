#!/usr/bin/env python3
"""Reproduce Project OM's pinned ASCII-target UTS #39 comparison profile."""

from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path


UPSTREAM_BYTES = 763128
UPSTREAM_SHA256 = "6ed3ee967c9dfdf6677d563c9985182fbc50a2efb7d6059cd57b2e2ce18f5b92"
HEADER = """# project-om-unicode-confusable-profile/v1
# upstream=Unicode UTS #39 confusables.txt
# version=18.0.0
# date=2026-08-06, 01:05:35 GMT
# upstream_bytes=763128
# upstream_sha256=6ed3ee967c9dfdf6677d563c9985182fbc50a2efb7d6059cd57b2e2ce18f5b92
# selection=single-code-point source rows with entirely ASCII target sequences
# entries={entries}
# runtime_network=forbidden
"""


def build(raw: bytes) -> bytes:
    if len(raw) != UPSTREAM_BYTES or sha256(raw).hexdigest() != UPSTREAM_SHA256:
        raise ValueError("input is not the pinned Unicode 18.0.0 confusables.txt")
    text = raw.decode("utf-8", errors="strict")
    records: list[tuple[int, tuple[int, ...]]] = []
    seen: set[int] = set()
    for line in text.splitlines():
        body = line.split("#", 1)[0].strip()
        if not body:
            continue
        fields = [field.strip() for field in body.split(";")]
        if len(fields) < 2:
            raise ValueError("malformed upstream record")
        sources = tuple(int(value, 16) for value in fields[0].split())
        targets = tuple(int(value, 16) for value in fields[1].split())
        if len(sources) != 1:
            raise ValueError("v18 profile unexpectedly contains multi-code-point source")
        source = sources[0]
        if source in seen:
            raise ValueError("duplicate upstream source")
        seen.add(source)
        if targets and all(value < 0x80 for value in targets):
            records.append((source, targets))
    rows = [HEADER.format(entries=len(records)).rstrip("\n")]
    rows.extend(
        f"{source:06X};" + " ".join(f"{target:04X}" for target in targets)
        for source, targets in records
    )
    return ("\n".join(rows) + "\n").encode("ascii")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_bytes(build(args.source.read_bytes()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
