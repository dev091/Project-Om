from __future__ import annotations

import hashlib
import json
import pathlib
import sys


HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def git_blob_sha1(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def main() -> int:
    document = json.loads((HERE / "source-map.json").read_text(encoding="utf-8"))
    failures: list[str] = []
    for entry in document["entries"]:
        path = ROOT / entry["path"]
        if not path.is_file():
            failures.append(f"MISSING {entry['path']}")
            continue
        raw = path.read_bytes()
        observed = {
            "bytes": len(raw),
            "git_blob_sha1": git_blob_sha1(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
        }
        for field, value in observed.items():
            if value != entry[field]:
                failures.append(
                    f"MISMATCH {entry['path']} {field} expected={entry[field]} observed={value}"
                )
    if len(document["entries"]) != document["file_count"]:
        failures.append("FILE_COUNT_MISMATCH")
    if failures:
        print("\n".join(failures))
        return 1
    print(f"PASS source-map entries={document['file_count']}")
    print(f"PASS selected_counts={document['selected_counts']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
