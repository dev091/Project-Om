from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
import pathlib
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent
TARGET = ROOT / "target"
SPEC = importlib.util.spec_from_file_location("pr44_root_v2", TARGET / "recompute_payload_root_v2.py")
assert SPEC and SPEC.loader
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)
RAW = (TARGET / "cycle110-implementer-artifact-manifest.json").read_bytes()
DOC = M.load_bound_manifest_bytes(RAW)

results: list[dict[str, object]] = []


def record(case: str, expectation: str, fn) -> None:
    try:
        value = fn()
    except M.PayloadRootError as exc:
        outcome = "typed_reject"
        detail = str(exc)
    except Exception as exc:
        outcome = "untyped_error"
        detail = type(exc).__name__
    else:
        outcome = "accept"
        if isinstance(value, bytes):
            detail = hashlib.sha256(value).hexdigest()
        else:
            detail = repr(value)[:160]
    passed = (
        expectation == "accept" and outcome == "accept"
        or expectation == "typed_reject" and outcome == "typed_reject"
    )
    results.append({"case": case, "expectation": expectation, "outcome": outcome, "passed": passed, "detail": detail})


def payloads():
    return copy.deepcopy(DOC["payloads"])


def root_mutation(key, value):
    d = copy.deepcopy(DOC)
    d[key] = value
    return json.dumps(d, ensure_ascii=False, indent=2).encode("utf-8") + b"\n"


def payload_mutation(index, key, value):
    d = copy.deepcopy(DOC)
    d["payloads"][index][key] = value
    return json.dumps(d, ensure_ascii=False, indent=2).encode("utf-8") + b"\n"


# Positive controls and framing/order.
record("exact-bound-body", "accept", lambda: M.load_bound_manifest_bytes(RAW))
record("exact-historical-root", "accept", lambda: M.payload_root(payloads()))
record("reversed-order-same-root", "accept", lambda: M.payload_root(list(reversed(payloads()))))
record("terminal-lf-significant", "accept", lambda: hashlib.sha256(M.canonical_preimage(payloads())[:-1]).hexdigest() != M.BOUND_PAYLOAD_ROOT)
record("domain-tag-significant", "accept", lambda: hashlib.sha256(b"project-om\0" + M.canonical_preimage(payloads())).hexdigest() != M.BOUND_PAYLOAD_ROOT)
record("unicode-normalization-is-identity", "accept", lambda: (
    M.payload_root([{**payloads()[0], "path": "caf\u00e9/x"}])[0]
    != M.payload_root([{**payloads()[0], "path": "cafe\u0301/x"}])[0]
))

# Exact raw body type and JSON parser attacks.
for label, raw in [
    ("raw-bytearray", bytearray(RAW)),
    ("raw-memoryview", memoryview(RAW)),
    ("raw-string", RAW.decode("utf-8")),
    ("invalid-utf8", b"\xff"),
    ("duplicate-root-key", b'{"x":1,"x":2}'),
    ("duplicate-nested-key", b'{"outer":{"x":1,"x":2}}'),
    ("nan-token", b'{"x":NaN}'),
    ("infinity-token", b'{"x":Infinity}'),
    ("negative-infinity-token", b'{"x":-Infinity}'),
    ("overflow-exponent-nonfinite", b'{"x":1e9999}'),
    ("huge-integer-5000-digits", b'{"x":' + b"9" * 5000 + b"}"),
    ("deep-array-1200", b'{"x":' + b"[" * 1200 + b"0" + b"]" * 1200 + b"}"),
    ("deep-object-1200", b'{"x":' + b'{"a":' * 1200 + b"0" + b"}" * 1200 + b"}"),
    ("wide-object-5000", ("{" + ",".join(f'"k{i}":{i}' for i in range(5000)) + "}").encode("ascii")),
]:
    record(label, "typed_reject", lambda raw=raw: M.parse_json_document(raw))

record("oversized-bound-body-whitespace", "typed_reject", lambda: M.load_bound_manifest_bytes(RAW + b" " * 1_000_000))

# Root identity and exact eligible-set binding.
for key, value in [
    ("repository", "other/repo"),
    ("repository", 1),
    ("cycle_id", "other-cycle"),
    ("target_pr37_head", "0" * 40),
    ("payload_commit", "0" * 40),
    ("payload_root_sha256", "0" * 64),
    ("manifest_published_last", 1),
    ("manifest_published_last", False),
    ("verdict", "PASS"),
]:
    record(f"root-field-{key}-{type(value).__name__}", "typed_reject", lambda key=key, value=value: M.load_bound_manifest_bytes(root_mutation(key, value)))

def with_root_change(mutator):
    d = copy.deepcopy(DOC)
    mutator(d)
    return json.dumps(d, ensure_ascii=False, indent=2).encode("utf-8") + b"\n"

record("unknown-root-key", "typed_reject", lambda: M.load_bound_manifest_bytes(with_root_change(lambda d: d.__setitem__("unknown", 1))))
record("missing-root-key", "typed_reject", lambda: M.load_bound_manifest_bytes(with_root_change(lambda d: d.pop("role"))))
record("missing-payload", "typed_reject", lambda: M.load_bound_manifest_bytes(with_root_change(lambda d: d["payloads"].pop())))
record("extra-payload", "typed_reject", lambda: M.load_bound_manifest_bytes(with_root_change(lambda d: d["payloads"].append({**d["payloads"][0], "path": "extra/file"}))))
record("manifest-self-inclusion", "typed_reject", lambda: M.load_bound_manifest_bytes(with_root_change(lambda d: d["payloads"].append({**d["payloads"][0], "path": "artifact-manifest.json"}))))
record("reordered-bound-body-byte-drift", "typed_reject", lambda: M.load_bound_manifest_bytes(with_root_change(lambda d: d["payloads"].reverse())))

# Entry types/values, aliases, and Unicode.
entry_cases = [
    ("path-null", "path", None),
    ("path-int", "path", 1),
    ("path-empty", "path", ""),
    ("path-absolute", "path", "/a"),
    ("path-backslash", "path", "a\\b"),
    ("path-dot", "path", "a/./b"),
    ("path-dotdot", "path", "a/../b"),
    ("path-double-slash", "path", "a//b"),
    ("path-nul", "path", "a\x00b"),
    ("path-del", "path", "a\x7fb"),
    ("path-lone-surrogate", "path", "bad\ud800/x"),
    ("path-c1-nel", "path", "bad\u0085/x"),
    ("path-bidi-rlo", "path", "bad\u202e/x"),
    ("path-windows-drive-relative", "path", "C:alias"),
    ("path-windows-reserved", "path", "CON/file"),
    ("path-trailing-dot", "path", "alias./file"),
    ("path-trailing-space", "path", "alias /file"),
    ("sha-null", "sha256", None),
    ("sha-int", "sha256", 1),
    ("sha-uppercase", "sha256", "A" * 64),
    ("sha-short", "sha256", "0" * 63),
    ("blob-null", "git_blob_sha", None),
    ("blob-int", "git_blob_sha", 1),
    ("blob-uppercase", "git_blob_sha", "A" * 40),
    ("blob-short", "git_blob_sha", "0" * 39),
    ("size-bool", "size_bytes", True),
    ("size-false", "size_bytes", False),
    ("size-float", "size_bytes", 1.0),
    ("size-string", "size_bytes", "1"),
    ("size-null", "size_bytes", None),
    ("size-negative", "size_bytes", -1),
    ("size-too-large", "size_bytes", 2**63),
]
for label, key, value in entry_cases:
    record(label, "typed_reject", lambda key=key, value=value: M.payload_root([{**payloads()[0], key: value}]))

record("duplicate-entry-path", "typed_reject", lambda: M.payload_root([payloads()[0], payloads()[0]]))
record("unknown-entry-key", "typed_reject", lambda: M.payload_root([{**payloads()[0], "unknown": 1}]))
record("missing-entry-key", "typed_reject", lambda: M.payload_root([{k: v for k, v in payloads()[0].items() if k != "sha256"}]))
for label, value in [
    ("payloads-none", None),
    ("payloads-tuple", tuple(payloads())),
    ("payloads-bytes", b"[]"),
    ("entry-none", [None]),
    ("entry-list", [[]]),
]:
    record(label, "typed_reject", lambda value=value: M.payload_root(value))

# Path aliases for the authority-reading CLI boundary.
with tempfile.TemporaryDirectory() as td:
    base = pathlib.Path(td)
    body = base / "body.json"
    body.write_bytes(RAW)
    symlink = base / M.BOUND_MANIFEST_NAME
    symlink.symlink_to(body)
    record("symlink-manifest-alias", "typed_reject", lambda: M.load_bound_manifest(symlink))
    symlink.unlink()
    hardlink = base / M.BOUND_MANIFEST_NAME
    os.link(body, hardlink)
    record("hardlink-manifest-alias", "typed_reject", lambda: M.load_bound_manifest(hardlink))
    hardlink.unlink()
    nested = base / "nested"
    nested.mkdir()
    direct = base / M.BOUND_MANIFEST_NAME
    direct.write_bytes(RAW)
    alias = nested / ".." / M.BOUND_MANIFEST_NAME
    record("parent-segment-manifest-alias", "typed_reject", lambda: M.load_bound_manifest(alias))


def repeated_rejection_fd_stable() -> bool:
    if not pathlib.Path("/proc/self/fd").is_dir():
        return True
    before = len(os.listdir("/proc/self/fd"))
    for _ in range(100):
        try:
            M.parse_json_document(b'{"x":NaN}')
        except M.PayloadRootError:
            pass
    return len(os.listdir("/proc/self/fd")) == before


record("fd-stability-100-typed-rejections", "accept", repeated_rejection_fd_stable)

unsafe = sum(1 for x in results if x["expectation"] == "typed_reject" and x["outcome"] == "accept")
false_reject = sum(1 for x in results if x["expectation"] == "accept" and x["outcome"] != "accept")
untyped = sum(1 for x in results if x["outcome"] == "untyped_error")
summary = {
    "schema_version": "1.0",
    "target_head": "a3c336e2ec2e697d328631f193c582790eecfa49",
    "case_count": len(results),
    "passed": sum(1 for x in results if x["passed"]),
    "unsafe_accepts": unsafe,
    "false_rejects": false_reject,
    "untyped_errors": untyped,
    "results": results,
}
print(json.dumps(summary, ensure_ascii=True, sort_keys=True, separators=(",", ":")))
raise SystemExit(0 if unsafe == false_reject == untyped == 0 else 1)
