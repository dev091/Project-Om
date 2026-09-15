from __future__ import annotations

import hashlib
import json
import pathlib
import sys
from typing import Any, Callable

ROOT = pathlib.Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
import src.council.source_mapping as target


class BytesSubclass(bytes):
    pass


class IntSubclass(int):
    pass


class StrSubclass(str):
    pass


Case = tuple[str, Callable[[], Any], str]
cases: list[Case] = []


def add(name: str, fn: Callable[[], Any], expected: str = "TYPED_REJECT") -> None:
    cases.append((name, fn, expected))


raw = b'{"x":[]}'
raw_wrong = (
    bytearray(raw), memoryview(raw), BytesSubclass(raw), raw.decode(),
    StrSubclass(raw.decode()), list(raw), tuple(raw), None, False, len(raw),
)
for value in raw_wrong:
    add(f"raw-{type(value).__name__}", lambda value=value: target._enforce_json_depth(value))

limit_wrong = (
    None, False, True, 0.0, "64", StrSubclass("64"), IntSubclass(64), [], {}, b"64",
)
for index, value in enumerate(limit_wrong):
    add(
        f"limit-type-{index}-{type(value).__name__}",
        lambda value=value: target._enforce_json_depth(raw, max_depth=value),
    )

for value in (0, -1, target.MAX_JSON_DEPTH + 1):
    add(
        f"limit-range-{value}",
        lambda value=value: target._enforce_json_depth(raw, max_depth=value),
    )

add("control-default", lambda: target._enforce_json_depth(raw), "ACCEPT")
add("control-limit-one", lambda: target._enforce_json_depth(b"{}", max_depth=1), "ACCEPT")
add("control-string-brackets", lambda: target._enforce_json_depth(b'{"x":"[{}]"}'), "ACCEPT")
add(
    "reject-depth-two-at-one",
    lambda: target._enforce_json_depth(b'{"x":[]}', max_depth=1),
)
add(
    "reject-default-plus-one-array",
    lambda: target._enforce_json_depth(b"[" * 65 + b"0" + b"]" * 65),
)
add(
    "reject-default-plus-one-object",
    lambda: target._enforce_json_depth(b'{"x":' * 65 + b"0" + b"}" * 65),
)
add("control-empty", lambda: target._enforce_json_depth(b""), "ACCEPT")
add("control-flat-array", lambda: target._enforce_json_depth(b"[]"), "ACCEPT")

assert len(cases) == 31
rows = []
for name, fn, expected in cases:
    try:
        fn()
        actual, detail = "ACCEPT", ""
    except target.MappingAuthorityError as exc:
        actual, detail = "TYPED_REJECT", exc.code
    except Exception as exc:
        actual, detail = "UNTYPED_ERROR", type(exc).__name__
    rows.append({"name": name, "expected": expected, "actual": actual, "detail": detail, "match": actual == expected})

summary = {
    "schema_version": "project-om.cycle119-mapping-v7-retained-metrology31.v1",
    "cases": len(rows),
    "matched": sum(row["match"] for row in rows),
    "unsafe_accepts": sum(row["expected"] != "ACCEPT" and row["actual"] == "ACCEPT" for row in rows),
    "false_rejects": sum(row["expected"] == "ACCEPT" and row["actual"] != "ACCEPT" for row in rows),
    "untyped_errors": sum(row["actual"] == "UNTYPED_ERROR" for row in rows),
    "rows": rows,
}
encoded = (json.dumps(summary, ensure_ascii=True, sort_keys=True, separators=(",", ":")) + "\n").encode()
if len(sys.argv) == 2:
    pathlib.Path(sys.argv[1]).write_bytes(encoded)
print(json.dumps({k: summary[k] for k in ("cases", "matched", "unsafe_accepts", "false_rejects", "untyped_errors")}, sort_keys=True, separators=(",", ":")))
print("receipt_sha256=" + hashlib.sha256(encoded).hexdigest())
raise SystemExit(0 if summary["matched"] == summary["cases"] else 1)
