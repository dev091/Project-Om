#!/usr/bin/env python3
"""Independent Cycle 132 PR #61 metrology checks.

This probe deliberately does not import the candidate's verifier.
"""

from __future__ import annotations

import hashlib
import json
import os
import posixpath
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path


TARGET_HEAD = "1afbbb64b13bfd4c1859b31a9cb4c07478b2029b"
TARGET_TREE = "2f94fe8b4108f5e7dcdf127402482eee818f886b"
PAYLOAD_COMMIT = "4712336913206e2b5a483ac6780033cecbf2990e"
PAYLOAD_TREE = "47f9fdff976f6f660e7e579a10964a4dba4fdd68"
EXPECTED_ROOT = "5cf9e7abafc4b66cdee6ec92b5149b3f32e1c95cd7e8e5dfa57cf483dbc93bff"
EXPECTED_PREIMAGE_BYTES = 5564
EXPECTED_SOURCE_COUNTS = {"pr3": 101, "pr48": 24, "pr60": 108}
EXPECTED_TEST_COUNTS = {"focused": 88, "root": 26, "startup": 3, "full": 358}


def git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def strict_path(path: object) -> str:
    if type(path) is not str or not path:
        raise ValueError("path must be a non-empty exact str")
    if "\\" in path or "\0" in path or path.startswith("/"):
        raise ValueError("path is not portable relative POSIX")
    if any(unicodedata.category(ch) == "Cf" or 0xD800 <= ord(ch) <= 0xDFFF for ch in path):
        raise ValueError("path contains Unicode format control or surrogate")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in path):
        raise ValueError("path contains ASCII control")
    if posixpath.normpath(path) != path or any(part in {"", ".", ".."} for part in path.split("/")):
        raise ValueError("path is not canonical")
    return path


def canonical_root(payloads: list[dict]) -> tuple[int, str]:
    if type(payloads) is not list:
        raise ValueError("payloads must be exact list")
    seen: set[str] = set()
    rows: list[bytes] = []
    for item in payloads:
        if type(item) is not dict or set(item) != {"bytes", "git_blob_sha1", "path", "sha256"}:
            raise ValueError("payload shape")
        path = strict_path(item["path"])
        if path in seen:
            raise ValueError("duplicate payload path")
        seen.add(path)
        if type(item["bytes"]) is not int or isinstance(item["bytes"], bool) or item["bytes"] < 0:
            raise ValueError("payload bytes type")
        for field, length in (("git_blob_sha1", 40), ("sha256", 64)):
            value = item[field]
            if type(value) is not str or len(value) != length or not re.fullmatch(r"[0-9a-f]+", value):
                raise ValueError(f"payload {field}")
        rows.append(json.dumps(item, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8") + b"\n")
    rows.sort(key=lambda row: json.loads(row)["path"].encode("utf-8"))
    preimage = b"".join(rows)
    return len(preimage), hashlib.sha256(preimage).hexdigest()


def parse_unittest_log(path: Path) -> tuple[int, list[str]]:
    text = path.read_text(encoding="utf-8")
    matches = re.findall(r"^Ran (\d+) tests? in ", text, flags=re.MULTILINE)
    if len(matches) != 1 or not re.search(r"^OK$", text, flags=re.MULTILINE):
        raise ValueError(f"non-success unittest framing: {path}")
    cases = [line for line in text.splitlines() if line.endswith(" ... ok")]
    if len(cases) != int(matches[0]):
        raise ValueError(f"case/result count mismatch: {path}")
    return int(matches[0]), cases


def main() -> int:
    if len(sys.argv) != 5:
        raise SystemExit("usage: independent_probe.py TARGET_ROOT ENV_A_LOG_DIR ENV_B_LOG_DIR OUT_JSON")
    root = Path(sys.argv[1]).resolve()
    env_a = Path(sys.argv[2]).resolve()
    env_b = Path(sys.argv[3]).resolve()
    out = Path(sys.argv[4]).resolve()
    artifact = root / "research/operations/cycles/20260915T220753Z-cycle132-artifacts/integration_candidate"
    source_map_path = artifact / "source-map.json"
    manifest_path = artifact / "artifact-manifest.json"
    source_map = json.loads(source_map_path.read_text(encoding="utf-8"))
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    errors: list[str] = []
    entries = source_map.get("entries")
    if type(entries) is not list or len(entries) != 233 or source_map.get("file_count") != 233:
        errors.append("source map count")
        entries = entries if type(entries) is list else []
    paths = [entry.get("path") for entry in entries if type(entry) is dict]
    if len(paths) != len(set(paths)):
        errors.append("source map duplicate path")
    if paths != sorted(paths, key=lambda p: p.encode("utf-8")):
        errors.append("source map path order")
    counts: Counter[str] = Counter()
    local_mismatches: list[str] = []
    for entry in entries:
        try:
            if type(entry) is not dict:
                raise ValueError("entry type")
            path = strict_path(entry.get("path"))
            counts[entry.get("selected_source")] += 1
            file_path = root / path
            data = file_path.read_bytes()
            if type(entry.get("bytes")) is not int or isinstance(entry.get("bytes"), bool):
                raise ValueError("bytes type")
            if len(data) != entry["bytes"] or git_blob_sha1(data) != entry.get("git_blob_sha1") or hashlib.sha256(data).hexdigest() != entry.get("sha256"):
                local_mismatches.append(path)
        except Exception as exc:  # retain exact path-level failure
            local_mismatches.append(f"{entry.get('path')!r}: {type(exc).__name__}: {exc}")
    if dict(counts) != {"pr3": 101, "pr60": 108, "pr48": 24}:
        errors.append(f"source counts {dict(counts)}")
    if source_map.get("selected_counts") != EXPECTED_SOURCE_COUNTS:
        errors.append("declared selected counts")
    if local_mismatches:
        errors.append(f"local source identities: {len(local_mismatches)}")

    manifest_payloads = manifest.get("payloads")
    manifest_mismatches: list[str] = []
    for item in manifest_payloads if type(manifest_payloads) is list else []:
        try:
            path = strict_path(item.get("path"))
            data = (root / path).read_bytes()
            if len(data) != item.get("bytes") or git_blob_sha1(data) != item.get("git_blob_sha1") or hashlib.sha256(data).hexdigest() != item.get("sha256"):
                manifest_mismatches.append(path)
        except Exception as exc:
            manifest_mismatches.append(f"{item.get('path')!r}: {type(exc).__name__}: {exc}")
    try:
        preimage_bytes, payload_root = canonical_root(manifest_payloads)
    except Exception as exc:
        errors.append(f"manifest root exception: {type(exc).__name__}: {exc}")
        preimage_bytes, payload_root = -1, ""
    if len(manifest_payloads) != 21 or manifest.get("payload_count") != 21:
        errors.append("manifest payload count")
    if preimage_bytes != EXPECTED_PREIMAGE_BYTES or manifest.get("payload_preimage_bytes") != EXPECTED_PREIMAGE_BYTES:
        errors.append("manifest preimage bytes")
    if payload_root != EXPECTED_ROOT or manifest.get("payload_root_sha256") != EXPECTED_ROOT:
        errors.append("manifest root")
    if manifest_mismatches:
        errors.append(f"manifest payload identities: {len(manifest_mismatches)}")

    test_counts: dict[str, dict[str, int]] = {"a": {}, "b": {}}
    normalized_equal: dict[str, bool] = {}
    for name, expected in EXPECTED_TEST_COUNTS.items():
        count_a, cases_a = parse_unittest_log(env_a / f"{name}.log")
        count_b, cases_b = parse_unittest_log(env_b / f"{name}.log")
        test_counts["a"][name] = count_a
        test_counts["b"][name] = count_b
        normalized_equal[name] = cases_a == cases_b
        if count_a != expected or count_b != expected or cases_a != cases_b:
            errors.append(f"test count/environment contradiction: {name}")
    aggregate = sum(test_counts["a"].values()) + sum(test_counts["b"].values())
    if aggregate != 950:
        errors.append(f"aggregate={aggregate}")
    compile_empty = (env_a / "compile.log").read_bytes() == b"" and (env_b / "compile.log").read_bytes() == b""
    if not compile_empty:
        errors.append("compile output non-empty")

    mutation_checks = {}
    reordered = list(reversed(manifest_payloads))
    mutation_checks["reordering_preserves_sorted_root"] = canonical_root(reordered) == (preimage_bytes, payload_root)
    changed = json.loads(json.dumps(manifest_payloads))
    changed[0]["sha256"] = ("0" if changed[0]["sha256"][0] != "0" else "1") + changed[0]["sha256"][1:]
    mutation_checks["identity_mutation_changes_root"] = canonical_root(changed)[1] != payload_root
    duplicate = json.loads(json.dumps(manifest_payloads)) + [json.loads(json.dumps(manifest_payloads[0]))]
    try:
        canonical_root(duplicate)
        mutation_checks["duplicate_rejected"] = False
    except ValueError:
        mutation_checks["duplicate_rejected"] = True
    traversal = json.loads(json.dumps(manifest_payloads))
    traversal[0]["path"] = "../escape"
    try:
        canonical_root(traversal)
        mutation_checks["path_traversal_rejected"] = False
    except ValueError:
        mutation_checks["path_traversal_rejected"] = True
    malformed = json.loads(json.dumps(manifest_payloads))
    malformed[0]["bytes"] = True
    try:
        canonical_root(malformed)
        mutation_checks["bool_count_rejected"] = False
    except ValueError:
        mutation_checks["bool_count_rejected"] = True
    if not all(mutation_checks.values()):
        errors.append("mutation check failure")

    result = {
        "schema": "project-om.cycle132.integration-metrology-fresh-probe.v1",
        "target": {"head": TARGET_HEAD, "tree": TARGET_TREE, "payload_commit": PAYLOAD_COMMIT, "payload_tree": PAYLOAD_TREE},
        "source_map": {
            "entries": len(entries),
            "selected_counts": dict(counts),
            "duplicate_paths": len(paths) - len(set(paths)),
            "lexical_utf8_order": paths == sorted(paths, key=lambda p: p.encode("utf-8")),
            "local_identity_mismatches": local_mismatches,
        },
        "artifact_manifest": {
            "payload_count": len(manifest_payloads),
            "identity_mismatches": manifest_mismatches,
            "preimage_bytes": preimage_bytes,
            "root_sha256": payload_root,
        },
        "fresh_replay": {
            "counts": test_counts,
            "normalized_case_order_equal": normalized_equal,
            "successful_test_executions": aggregate,
            "compile_exit_zero_and_empty_output": compile_empty,
        },
        "mutation_checks": mutation_checks,
        "failure_count": len(errors),
        "failures": errors,
        "verdict": "PASS" if not errors else "REJECT",
        "boundaries": {"authenticated_external_bodies": "0/4", "promotions": 0, "phase1": "IN_PROGRESS"},
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
