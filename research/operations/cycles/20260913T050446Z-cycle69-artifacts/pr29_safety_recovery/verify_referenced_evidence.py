#!/usr/bin/env python3
"""Verify local copies of the exact published Cycle 68 evidence."""

from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys


EXPECTED = {
    "result.json": "b16dfc583551de33fff56f95d68e9f269b4edd5b",
    "artifact-manifest.json": "2fdd380f60de11917eff6f750bb3be090111fa28",
}
PRIOR_RESULT = "b218fbeaa67db7027c2e7cd2cd8eecb0d18a6da3"


def blob(path: Path) -> str:
    return subprocess.run(
        ("/usr/bin/git", "hash-object", os_fspath(path)),
        check=True, capture_output=True, text=True,
    ).stdout.strip()


def os_fspath(path: Path) -> str:
    return str(path)


def main() -> int:
    if len(sys.argv) != 3:
        raise SystemExit("usage: verify_referenced_evidence.py IMPLEMENTATION_DIR PRIOR_RESULT")
    root = Path(sys.argv[1]).resolve()
    prior = Path(sys.argv[2]).resolve()
    manifest_path = root / "artifact-manifest.json"
    manifest = json.loads(manifest_path.read_bytes())
    rows = []
    for item in manifest["artifacts"]:
        path = root / item["path"]
        data = path.read_bytes()
        actual = {
            "path": item["path"], "bytes": len(data),
            "sha256": sha256(data).hexdigest(), "blob": blob(path),
        }
        actual["verified"] = all(actual[k] == item[k] for k in ("bytes", "sha256", "blob"))
        rows.append(actual)
    named = {}
    for name, expected in EXPECTED.items():
        actual = blob(root / name)
        named[name] = {"expected": expected, "actual": actual, "verified": actual == expected}
    prior_actual = blob(prior)
    named["prior_pr28_result"] = {
        "expected": PRIOR_RESULT, "actual": prior_actual,
        "verified": prior_actual == PRIOR_RESULT,
    }
    result = {
        "manifest_entries": len(rows),
        "manifest_entries_verified": sum(int(x["verified"]) for x in rows),
        "entries": rows, "named_records": named,
    }
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if all(x["verified"] for x in rows) and all(x["verified"] for x in named.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
