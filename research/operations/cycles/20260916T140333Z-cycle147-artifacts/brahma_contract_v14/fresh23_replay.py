#!/usr/bin/env python3
"""Replay Cycle146's 23 exact-type and portable-identity safety cases."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))

from src.council.artifact_manifest import (  # noqa: E402
    git_blob_sha1,
    identity_entry,
    parse_canonical_json,
    validate_entries,
)


class CallbackBytes(bytes):
    callbacks = 0

    def __len__(self) -> int:
        type(self).callbacks += 1
        return super().__len__()


class CallbackStr(str):
    callbacks = 0

    def __len__(self) -> int:
        type(self).callbacks += 1
        return super().__len__()


def entry(path: object = "a.txt") -> dict[str, object]:
    return {
        "bytes": 1,
        "git_blob_sha1": "0" * 40,
        "mode": "100644",
        "path": path,
        "sha256": "0" * 64,
    }


rows: list[dict[str, object]] = []


def record(name: str, category: str, expected: str, operation, callback=None) -> None:
    before = callback() if callback else 0
    try:
        operation()
    except (TypeError, ValueError) as exc:
        observed, typed, exception = "reject", True, type(exc).__name__
    except Exception as exc:  # pragma: no cover - retained fail-closed classifier
        observed, typed, exception = "error", False, type(exc).__name__
    else:
        observed, typed, exception = "accept", True, None
    after = callback() if callback else before
    work = after - before
    rows.append({
        "category": category,
        "exception": exception,
        "expected": expected,
        "name": name,
        "observed": observed,
        "pass": observed == expected and typed and (expected != "reject" or work == 0),
        "prevalidation_callbacks": work,
        "typed": typed,
    })


for alias in ("COM\u00b9", "COM\u00b2", "COM\u00b3", "LPT\u00b9", "LPT\u00b2", "LPT\u00b3"):
    record(
        f"windows_device_{alias}",
        "path",
        "reject",
        lambda path=f"{alias}.txt": validate_entries([entry(path)], "fixture"),
    )

for codepoint in (0xFDD0, 0xFDEF, 0xFFFE, 0xFFFF, 0x1FFFE, 0x1FFFF):
    record(
        f"unicode_noncharacter_U+{codepoint:04X}",
        "unicode",
        "reject",
        lambda path=f"safe{chr(codepoint)}.txt": validate_entries(
            [entry(path)], "fixture"
        ),
    )

for codepoint in (0xD800, 0xDFFF):
    with patch("src.council.artifact_manifest.git_blob_sha1") as blob_hash:
        try:
            identity_entry(f"safe{chr(codepoint)}.txt", b"payload")
        except (TypeError, ValueError) as exc:
            observed, typed, exception = "reject", True, type(exc).__name__
        except Exception as exc:  # pragma: no cover - retained fail-closed classifier
            observed, typed, exception = "error", False, type(exc).__name__
        else:
            observed, typed, exception = "accept", True, None
        rows.append({
            "category": "unicode",
            "exception": exception,
            "expected": "reject",
            "name": f"direct_lone_surrogate_U+{codepoint:04X}",
            "observed": observed,
            "pass": observed == "reject" and typed and blob_hash.call_count == 0,
            "prevalidation_callbacks": blob_hash.call_count,
            "typed": typed,
        })

CallbackBytes.callbacks = 0
record(
    "bytes_subclass_identity",
    "type",
    "reject",
    lambda: identity_entry("a.txt", CallbackBytes(b"a")),
    lambda: CallbackBytes.callbacks,
)
CallbackBytes.callbacks = 0
record(
    "bytes_subclass_blob",
    "type",
    "reject",
    lambda: git_blob_sha1(CallbackBytes(b"a")),
    lambda: CallbackBytes.callbacks,
)
CallbackStr.callbacks = 0
record(
    "str_subclass_path",
    "type",
    "reject",
    lambda: identity_entry(CallbackStr("a.txt"), b"a"),
    lambda: CallbackStr.callbacks,
)

for name, raw, expected in (
    ("canonical_control", b'{\n  "a": 1\n}\n', "accept"),
    ("nonfinite_nan", b'{\n  "a": NaN\n}\n', "reject"),
    ("nonfinite_inf", b'{\n  "a": Infinity\n}\n', "reject"),
    ("nonfinite_ninf", b'{\n  "a": -Infinity\n}\n', "reject"),
    ("json_lone_surrogate", b'{\n  "a": "\\ud800"\n}\n', "reject"),
):
    record(name, "publication", expected, lambda value=raw: parse_canonical_json(value))

record(
    "ordinary_path",
    "control",
    "accept",
    lambda: validate_entries([entry("docs/safe-file_1.txt")], "fixture"),
)

unexpected_accepts = sum(
    row["expected"] == "reject" and row["observed"] == "accept" for row in rows
)
false_rejects = sum(
    row["expected"] == "accept" and row["observed"] == "reject" for row in rows
)
untyped_errors = sum(not row["typed"] or row["observed"] == "error" for row in rows)
prevalidation_work = sum(int(row["prevalidation_callbacks"]) for row in rows)
result = {
    "candidate_basis": "PR75 0ecaaa3ea7645ffc215b1159da90a59cf8279d3b",
    "false_rejects": false_rejects,
    "prevalidation_work": prevalidation_work,
    "rows": rows,
    "schema_version": "project-om.cycle147.contract-v14-fresh23.v1",
    "total": len(rows),
    "unexpected_accepts": unexpected_accepts,
    "untyped_errors": untyped_errors,
    "verdict": "PASS" if not (
        unexpected_accepts or false_rejects or untyped_errors or prevalidation_work
    ) else "REJECT",
}
print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=True))
