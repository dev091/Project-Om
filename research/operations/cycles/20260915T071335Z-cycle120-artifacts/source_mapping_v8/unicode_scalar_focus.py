from __future__ import annotations

import json
import pathlib
import sys
from typing import Callable


ROOT = pathlib.Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
import src.council.source_mapping as target  # noqa: E402


class StrSubclass(str):
    pass


class DictSubclass(dict):
    pass


class ListSubclass(list):
    pass


class IntSubclass(int):
    pass


Case = tuple[str, str, Callable[[], object]]
cases: list[Case] = [
    ("escaped-lone-high", "UNICODE_SURROGATE_REJECTED", lambda: target.strict_json(b'{"x":"\\ud800"}')),
    ("escaped-lone-low", "UNICODE_SURROGATE_REJECTED", lambda: target.strict_json(b'{"x":"\\udfff"}')),
    ("escaped-reversed-pair", "UNICODE_SURROGATE_REJECTED", lambda: target.strict_json(b'{"x":"\\udfff\\ud800"}')),
    ("raw-utf8-high", "MALFORMED_JSON", lambda: target.strict_json(b'{"x":"\xed\xa0\x80"}')),
    ("raw-utf8-low", "MALFORMED_JSON", lambda: target.strict_json(b'{"x":"\xed\xbf\xbf"}')),
    ("nested-dict-value", "UNICODE_SURROGATE_REJECTED", lambda: target.strict_json(b'{"outer":{"x":"\\ud800"}}')),
    ("nested-list-value", "UNICODE_SURROGATE_REJECTED", lambda: target.strict_json(b'{"outer":["\\udfff"]}')),
    ("top-level-key", "UNICODE_SURROGATE_REJECTED", lambda: target.strict_json(b'{"\\ud800":"x"}')),
    ("nested-key", "UNICODE_SURROGATE_REJECTED", lambda: target.strict_json(b'{"outer":{"\\udfff":"x"}}')),
    ("helper-high", "UNICODE_SURROGATE_REJECTED", lambda: target._reject_unicode_surrogates("\ud800")),
    ("helper-low", "UNICODE_SURROGATE_REJECTED", lambda: target._reject_unicode_surrogates("\udfff")),
    ("helper-nested", "UNICODE_SURROGATE_REJECTED", lambda: target._reject_unicode_surrogates({"x": [{"y": "\ud800"}]})),
    ("str-subclass", "JSON_VALUE_TYPE_REQUIRED", lambda: target._reject_unicode_surrogates(StrSubclass("x"))),
    ("dict-subclass", "JSON_VALUE_TYPE_REQUIRED", lambda: target._reject_unicode_surrogates(DictSubclass(x="ok"))),
    ("list-subclass", "JSON_VALUE_TYPE_REQUIRED", lambda: target._reject_unicode_surrogates(ListSubclass(["ok"]))),
    ("int-subclass", "JSON_VALUE_TYPE_REQUIRED", lambda: target._reject_unicode_surrogates(IntSubclass(1))),
    ("str-subclass-key", "TYPED_STRING_REQUIRED", lambda: target._reject_unicode_surrogates({StrSubclass("x"): "ok"})),
    ("valid-escaped-pair", "ACCEPT", lambda: target.strict_json(b'{"x":"\\ud83d\\ude00"}')),
    ("valid-raw-emoji", "ACCEPT", lambda: target.strict_json('{"x":"\U0001f600"}'.encode("utf-8"))),
]


rows = []
for name, expected, function in cases:
    try:
        value = function()
        actual = "ACCEPT"
        detail = repr(value)
    except target.MappingAuthorityError as exc:
        actual = exc.code
        detail = str(exc)
    except Exception as exc:
        actual = "UNTYPED_ERROR"
        detail = type(exc).__name__ + ":" + str(exc)
    rows.append({"name": name, "expected": expected, "actual": actual, "detail": detail, "match": actual == expected})

summary = {
    "schema_version": "project-om.cycle120-mapping-v8-unicode-scalar-focus.v1",
    "cases": len(rows),
    "matched": sum(row["match"] for row in rows),
    "unexpected_accepts": sum(row["expected"] != "ACCEPT" and row["actual"] == "ACCEPT" for row in rows),
    "false_rejects": sum(row["expected"] == "ACCEPT" and row["actual"] != "ACCEPT" for row in rows),
    "untyped_errors": sum(row["actual"] == "UNTYPED_ERROR" for row in rows),
    "rows": rows,
}
encoded = (json.dumps(summary, ensure_ascii=True, sort_keys=True, separators=(",", ":")) + "\n").encode()
if len(sys.argv) == 2:
    pathlib.Path(sys.argv[1]).write_bytes(encoded)
print(json.dumps({key: summary[key] for key in ("cases", "matched", "unexpected_accepts", "false_rejects", "untyped_errors")}, sort_keys=True, separators=(",", ":")))
raise SystemExit(0 if summary["matched"] == summary["cases"] else 1)
