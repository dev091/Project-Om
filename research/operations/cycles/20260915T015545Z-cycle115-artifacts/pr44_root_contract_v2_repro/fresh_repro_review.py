#!/usr/bin/env python3
"""Independent bounded reproduction and adversarial review of PR #44.

The root recomputations below intentionally do not call the candidate's root
functions.  The candidate module is loaded only for the separate adversarial
boundary matrix.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import pathlib
import random
import sys
from typing import Any, Callable

REPO = pathlib.Path(__file__).resolve().parents[5]
TARGET = REPO / "research/operations/cycles/20260915T010331Z-cycle114-artifacts/pr41_root_contract_v2"
BOUND = TARGET / "cycle110-implementer-artifact-manifest.json"
PACKAGE = TARGET / "artifact-manifest.json"
EXPECTED_HISTORICAL = "bf474cfb53d686fdd635291c92b22747dbb61c330ae89533e1ea0ae24a75b856"
EXPECTED_PACKAGE = "1c9b4f3af5590648334e6784d22c8110a81e16368eea3bef89c658ef90131fc0"


def strict_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate key")
        result[key] = value
    return result


def independent_manifest(raw: bytes) -> dict[str, Any]:
    return json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=strict_pairs)


def independent_compact_root(payloads: list[dict[str, Any]]) -> tuple[str, int, bytes]:
    ordered = sorted(payloads, key=lambda item: item["path"].encode("utf-8", "strict"))
    projected = [
        {
            "path": item["path"],
            "git_blob_sha": item["git_blob_sha"],
            "sha256": item["sha256"],
            "size_bytes": item["size_bytes"],
        }
        for item in ordered
    ]
    preimage = json.dumps(projected, ensure_ascii=False, separators=(",", ":")).encode("utf-8", "strict") + b"\n"
    return hashlib.sha256(preimage).hexdigest(), len(preimage), preimage


def independent_line_root(payloads: list[dict[str, Any]]) -> tuple[str, int, bytes]:
    preimage = b"".join(
        item["path"].encode("utf-8", "strict")
        + b"\0"
        + item["sha256"].encode("ascii")
        + b"\0"
        + str(item["size_bytes"]).encode("ascii")
        + b"\n"
        for item in sorted(payloads, key=lambda item: item["path"].encode("utf-8", "strict"))
    )
    return hashlib.sha256(preimage).hexdigest(), len(preimage), preimage


def load_target():
    spec = importlib.util.spec_from_file_location("candidate_v2", TARGET / "recompute_payload_root_v2.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def classify_reject(module: Any, thunk: Callable[[], Any]) -> tuple[str, str]:
    try:
        thunk()
    except module.PayloadRootError as exc:
        return "typed_reject", type(exc).__name__
    except BaseException as exc:  # evidence must retain untyped failures
        return "untyped_error", type(exc).__name__
    return "accept", "none"


def main() -> int:
    bound_raw = BOUND.read_bytes()
    package_raw = PACKAGE.read_bytes()
    bound = independent_manifest(bound_raw)
    package = independent_manifest(package_raw)

    historical_runs = []
    package_runs = []
    for seed in (17, 91):
        historical_payloads = list(bound["payloads"])
        package_payloads = list(package["payloads"])
        random.Random(seed).shuffle(historical_payloads)
        random.Random(seed + 1).shuffle(package_payloads)
        h_digest, h_size, h_preimage = independent_compact_root(historical_payloads)
        p_digest, p_size, p_preimage = independent_line_root(package_payloads)
        historical_runs.append({
            "seed": seed,
            "payloads": len(historical_payloads),
            "preimage_bytes": h_size,
            "preimage_sha256": hashlib.sha256(h_preimage).hexdigest(),
            "root": h_digest,
            "matches": h_digest == EXPECTED_HISTORICAL and h_size == 1277,
        })
        package_runs.append({
            "seed": seed + 1,
            "payloads": len(package_payloads),
            "preimage_bytes": p_size,
            "preimage_sha256": hashlib.sha256(p_preimage).hexdigest(),
            "root": p_digest,
            "matches": p_digest == EXPECTED_PACKAGE and p_digest == package["payload_root_sha256"],
        })

    payload_checks = []
    for item in package["payloads"]:
        body = (REPO / item["path"]).read_bytes()
        payload_checks.append({
            "path": item["path"],
            "bytes": len(body),
            "sha256": hashlib.sha256(body).hexdigest(),
            "size_match": len(body) == item["size_bytes"],
            "sha256_match": hashlib.sha256(body).hexdigest() == item["sha256"],
        })

    module = load_target()
    fresh: list[dict[str, Any]] = []

    def case(case_id: str, expected: str, thunk: Callable[[], Any]) -> None:
        outcome, error = classify_reject(module, thunk)
        fresh.append({"case_id": case_id, "expected": expected, "outcome": outcome, "error_type": error})

    # Published contract regressions and direct raw-document boundaries.
    case("valid-bound-body", "accept", lambda: (_ for _ in ()).throw(AssertionError()) if not module.load_bound_manifest_bytes(bound_raw) else None)
    for label, raw in (
        ("raw-bytearray", bytearray(bound_raw)),
        ("raw-memoryview", memoryview(bound_raw)),
        ("raw-text", bound_raw.decode("utf-8")),
        ("invalid-utf8", b"{\"x\":\xff}"),
        ("top-duplicate", b'{"x":1,"x":2}'),
        ("nested-duplicate", b'{"x":{"y":1,"y":2}}'),
        ("nan", b'{"x":NaN}'),
        ("infinity", b'{"x":Infinity}'),
    ):
        case(label, "typed_reject", lambda raw=raw: module.parse_json_document(raw))

    # Fresh parser stress and Unicode cases.
    case("huge-integer-5000-digits", "typed_reject", lambda: module.parse_json_document(b'{"x":' + b"9" * 5000 + b"}"))
    case("deep-json-10000", "typed_reject", lambda: module.parse_json_document(b'{"x":' + b"[" * 10000 + b"0" + b"]" * 10000 + b"}"))
    case("escaped-lone-surrogate-value", "typed_reject", lambda: module.parse_json_document(b'{"x":"\\ud800"}'))
    case("escaped-lone-surrogate-key", "typed_reject", lambda: module.parse_json_document(b'{"\\udfff":1}'))

    payloads = [dict(item) for item in bound["payloads"]]
    path_values = (
        ("absolute", "/a"),
        ("backslash", "a\\b"),
        ("dot", "a/./b"),
        ("dotdot", "a/../b"),
        ("empty-segment", "a//b"),
        ("nul", "a\x00b"),
        ("del", "a\x7fb"),
        ("lone-surrogate", "bad\ud800/x"),
    )
    for label, value in path_values:
        mutated = [dict(item) for item in payloads]
        mutated[0]["path"] = value
        case("path-" + label, "typed_reject", lambda mutated=mutated: module.canonical_preimage(mutated))

    # Public object boundary: an exact built-in string is required for a path.
    class CraftedPath(str):
        def encode(self, *args: Any, **kwargs: Any) -> bytes:
            return b"safe"

        def startswith(self, *args: Any, **kwargs: Any) -> bool:
            return False

        def split(self, *args: Any, **kwargs: Any) -> list[str]:
            return [str(self)]

    for label, value in (("subclass-absolute", "/a"), ("subclass-nul", "a\x00b"), ("subclass-del", "a\x7fb")):
        mutated = [dict(item) for item in payloads]
        mutated[0]["path"] = CraftedPath(value)
        case(label, "typed_reject", lambda mutated=mutated: module.canonical_preimage(mutated))

    # Framing and environment checks: all must differ from the historical root.
    _, _, canonical = independent_compact_root(bound["payloads"])
    framing_variants = {
        "no-terminal-lf": canonical[:-1],
        "crlf": canonical[:-1] + b"\r\n",
        "domain-prefix": b"project-om\0" + canonical,
        "utf8-bom": b"\xef\xbb\xbf" + canonical,
        "trailing-space": canonical[:-1] + b" \n",
    }
    framing = {
        key: {
            "sha256": hashlib.sha256(value).hexdigest(),
            "differs_from_historical": hashlib.sha256(value).hexdigest() != EXPECTED_HISTORICAL,
        }
        for key, value in framing_variants.items()
    }

    counts = {
        "fresh_total": len(fresh),
        "typed_reject": sum(item["outcome"] == "typed_reject" for item in fresh),
        "unexpected_accept": sum(item["expected"] == "typed_reject" and item["outcome"] == "accept" for item in fresh),
        "untyped_error": sum(item["outcome"] == "untyped_error" for item in fresh),
    }
    # valid-bound-body is an intentional accepted positive control.
    counts["contract_failures"] = sum(
        item["expected"] == "typed_reject" and item["outcome"] != "typed_reject" for item in fresh
    )
    receipt = {
        "schema_version": "1.0",
        "runtime_id": "/root/cycle115_pr44_repro",
        "target_head": "a3c336e2ec2e697d328631f193c582790eecfa49",
        "target_tree": "eea3879fa649a80874ac92fe9fe2aacab816ed8a",
        "python": sys.version,
        "environment": {
            "TZ": os.environ.get("TZ"),
            "LC_ALL": os.environ.get("LC_ALL"),
            "PYTHONHASHSEED": os.environ.get("PYTHONHASHSEED"),
            "executable": sys.executable,
        },
        "bound_manifest": {
            "bytes": len(bound_raw),
            "sha256": hashlib.sha256(bound_raw).hexdigest(),
        },
        "historical_root_runs": historical_runs,
        "package_root_runs": package_runs,
        "payload_checks": payload_checks,
        "fresh_cases": fresh,
        "counts": counts,
        "framing_variants": framing,
    }
    print(json.dumps(receipt, ensure_ascii=True, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
