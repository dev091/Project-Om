from __future__ import annotations

import copy
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time
from typing import Any, Callable


ROOT = pathlib.Path(__file__).resolve().parents[5]
HERE = pathlib.Path(__file__).resolve().parent
V9 = ROOT / "research/operations/cycles/20260915T090428Z-cycle121-artifacts/source_mapping_v9"
V1 = ROOT / "research/operations/cycles/20260914T215606Z-cycle111-artifacts/source_mapping"
MAPPING_RAW = (V9 / "shared-key-mapping.v9.json").read_bytes()
WATER_RAW = (V1 / "water-reference.snapshot.json").read_bytes()
ENVELOPE_RAW = (ROOT / "research/operations/cycles/20260914T024049Z-cycle93-artifacts/archive_free_remediation/envelope.json").read_bytes()
RIGHTS_RAW = (V1 / "source-rights-ledger.snapshot.json").read_bytes()

sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(V9))
import acceptance_accounting as accounting  # noqa: E402
import src.council.source_mapping as mapping  # noqa: E402


ENV = {
    "PATH": f"{pathlib.Path(sys.executable).parent}:/usr/bin:/bin",
    "PYTHONHASHSEED": "0",
    "LC_ALL": "C.UTF-8",
    "TZ": "UTC",
}


class IntSubclass(int):
    pass


class DictSubclass(dict):
    pass


class StrSubclass(str):
    pass


class EqualityBomb:
    def __eq__(self, other: object) -> bool:
        raise RuntimeError("caller equality executed")


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(f"blob {len(raw)}\0".encode("ascii") + raw).hexdigest()


def authenticate_target() -> dict[str, Any]:
    manifest_path = V9 / "artifact-manifest.json"
    preimage_path = V9 / "payload-preimage.txt"
    manifest_raw = manifest_path.read_bytes()
    manifest = json.loads(manifest_raw)
    rows = []
    canonical_lines = []
    for entry in sorted(manifest["entries"], key=lambda item: item["path"]):
        path = ROOT / entry["path"]
        raw = path.read_bytes()
        observed = {
            "bytes": len(raw),
            "git_blob_sha1": git_blob(raw),
            "path": entry["path"],
            "sha256": hashlib.sha256(raw).hexdigest(),
        }
        exact = observed == entry
        rows.append({"path": entry["path"], "exact": exact, "observed": observed})
        canonical_lines.append(json.dumps(observed, sort_keys=True, separators=(",", ":")))
    recomputed_preimage = ("\n".join(canonical_lines) + "\n").encode("utf-8")
    recorded_preimage = preimage_path.read_bytes()
    result = {
        "schema": "project-om.cycle122-pr51-safety-recovery-authentication.v1",
        "remote_receipts": {
            "pr": {
                "number": 51,
                "draft": True,
                "head": "847662b2566b86ebc450f1748d8f63a6ce75743c",
                "tree": "00d67c431d41a8c8245d92be4725fe38127459f5",
                "url": "https://github.com/dev091/Project-Om/pull/51",
            },
            "execution": {
                "commit": "816c02c82d2455ff0825c34930f11cff883a948e",
                "tree": "5c4d0b644b21da14a83e3dcccb5228e450a65223",
                "url": "https://github.com/dev091/Project-Om/commit/816c02c82d2455ff0825c34930f11cff883a948e",
            },
            "payload": {
                "commit": "cb79c407a5345c1de2d6dc4af3d7cd47f3850430",
                "tree": "1cd4a6e18598e13bb1daea7c07aa3878335c0d09",
                "directory_tree": "18d55c22f89558fdac7e9d0fae36bfbd04ee1e01",
            },
            "operations": {
                "commit": "d4d568ee9afb19619f0753ceaba7a64bcb1a7b63",
                "tree": "1466259fc412d5be1eedc46a09b508e7819bf303",
                "state_blob": "01a547670f3b59e3916efe6c99cd50cb6f68b337",
                "state_revision": 310,
            },
        },
        "manifest": {
            "expected_blob": "8cf68e1670d075932f5020412425730366df1059",
            "observed_blob": git_blob(manifest_raw),
            "expected_identities": 76,
            "observed_identities": len(rows),
            "exact_identities": sum(row["exact"] for row in rows),
            "expected_preimage_bytes": 19940,
            "observed_preimage_bytes": len(recorded_preimage),
            "expected_root_sha256": "71faf2c26a06e58e9b29b064e0299bfe1cacd154f28f7617d939e2554f8269f6",
            "observed_root_sha256": hashlib.sha256(recorded_preimage).hexdigest(),
            "preimage_recomputed_byte_identical": recomputed_preimage == recorded_preimage,
        },
        "pinned_blobs": {
            "src/council/source_mapping.py": git_blob((ROOT / "src/council/source_mapping.py").read_bytes()),
            "tests/test_source_body_shared_key_mapping.py": git_blob((ROOT / "tests/test_source_body_shared_key_mapping.py").read_bytes()),
            "artifact-manifest.json": git_blob(manifest_raw),
            "payload-preimage.txt": git_blob(recorded_preimage),
        },
        "rows": rows,
    }
    checks = [
        result["manifest"]["observed_blob"] == result["manifest"]["expected_blob"],
        result["manifest"]["observed_identities"] == result["manifest"]["expected_identities"],
        result["manifest"]["exact_identities"] == result["manifest"]["expected_identities"],
        result["manifest"]["observed_preimage_bytes"] == result["manifest"]["expected_preimage_bytes"],
        result["manifest"]["observed_root_sha256"] == result["manifest"]["expected_root_sha256"],
        result["manifest"]["preimage_recomputed_byte_identical"],
        result["pinned_blobs"]["src/council/source_mapping.py"] == "7d11014cd4deb9e75bd91843dcb9553766be0fef",
        result["pinned_blobs"]["tests/test_source_body_shared_key_mapping.py"] == "79aea8f4ba67ee82e469b4ce8ed2e04a28e4f638",
        result["pinned_blobs"]["payload-preimage.txt"] == "d17e3c23d844bd2306022c39e48bcb4e82034290",
    ]
    result["authenticated"] = all(checks)
    (HERE / "authentication.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    if not result["authenticated"]:
        raise SystemExit("target authentication failed")
    return result


def validate(raw: Any = MAPPING_RAW, water: Any = WATER_RAW, envelope: Any = ENVELOPE_RAW, rights: Any = RIGHTS_RAW) -> Any:
    return mapping.validate_mapping(raw, water_reference_raw=water, envelope_raw=envelope, rights_raw=rights)


def encode(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("utf-8")


def build_cases() -> list[tuple[str, str, str, Callable[[], Any], bool]]:
    cases: list[tuple[str, str, str, Callable[[], Any], bool]] = []

    def add(name: str, category: str, expected: str, fn: Callable[[], Any], prehash: bool = False) -> None:
        cases.append((name, category, expected, fn, prehash))

    base = copy.deepcopy(accounting.EXPECTED_COMPONENTS)
    add("accounting-exact", "accounting", "ACCEPT", lambda: accounting.assert_expected_total(copy.deepcopy(base), 3276))
    for total in (3272, 3275, 3277):
        add(f"declared-total-{total}", "accounting", "AGGREGATE_MISMATCH", lambda total=total: accounting.assert_expected_total(copy.deepcopy(base), total))
    for key in sorted(base):
        for delta in (-1, 1):
            changed = copy.deepcopy(base)
            changed[key] += delta
            add(f"component-drift-{key}-{delta}", "accounting", "COMPONENT_VALUE_MISMATCH", lambda changed=changed: accounting.assert_expected_total(changed, 3276))
        missing = copy.deepcopy(base)
        del missing[key]
        add(f"component-missing-{key}", "accounting", "COMPONENT_SET_MISMATCH", lambda missing=missing: accounting.derive_successful_executions(missing))
    extra = {**base, "extra": 1}
    add("component-extra", "accounting", "COMPONENT_SET_MISMATCH", lambda: accounting.derive_successful_executions(extra))
    for key in sorted(base):
        for value in (False, 1.0, "1", None, IntSubclass(1)):
            changed = copy.deepcopy(base)
            changed[key] = value
            add(f"component-type-{key}-{type(value).__name__}", "type", "EXACT_COMPONENT_TYPES_REQUIRED", lambda changed=changed: accounting.derive_successful_executions(changed))
    for value in (None, [], (), "x", 1, False, DictSubclass(base)):
        add(f"container-type-{type(value).__name__}", "type", "COMPONENTS_DICT_REQUIRED", lambda value=value: accounting.derive_successful_executions(value))

    # Compensating count changes must not become the new authority merely because
    # the module's public dict was mutated. Both attacks still sum to 3276.
    def global_attack(copy_first: bool) -> int:
        original = copy.deepcopy(accounting.EXPECTED_COMPONENTS)
        try:
            accounting.EXPECTED_COMPONENTS["corrected_pr49_total"] += 2
            accounting.EXPECTED_COMPONENTS["unicode_focus_cases"] -= 1
            supplied = copy.deepcopy(accounting.EXPECTED_COMPONENTS) if copy_first else accounting.EXPECTED_COMPONENTS
            return accounting.assert_expected_total(supplied, 3276)
        finally:
            accounting.EXPECTED_COMPONENTS.clear()
            accounting.EXPECTED_COMPONENTS.update(original)

    add("mutable-global-alias-compensating-drift", "accounting", "COMPONENT_VALUE_MISMATCH", lambda: global_attack(False))
    add("mutable-global-copy-compensating-drift", "accounting", "COMPONENT_VALUE_MISMATCH", lambda: global_attack(True))

    # Type validation should precede caller-controlled equality.
    for key in sorted(base):
        changed = copy.deepcopy(base)
        changed[key] = EqualityBomb()
        add(f"hostile-equality-{key}", "type", "EXACT_COMPONENT_TYPES_REQUIRED", lambda changed=changed: accounting.assert_expected_total(changed, 3276))

    # Bounded resource controls include direct calculator integers.
    for bits in (4096, 65536, 1_000_000):
        changed = copy.deepcopy(base)
        changed["corrected_pr49_total"] = 1 << bits
        add(f"component-integer-{bits}-bits", "resource", "COMPONENT_VALUE_OUT_OF_RANGE", lambda changed=changed: accounting.derive_successful_executions(changed))

    raw_values = [bytearray(b"{}"), memoryview(b"{}"), StrSubclass("{}"), None, False, 2, [], {}]
    for index, value in enumerate(raw_values):
        add(f"strict-json-raw-{index}", "raw-byte", "RAW_BYTES_REQUIRED", lambda value=value: mapping.strict_json(value), True)
        add(f"git-blob-raw-{index}", "raw-byte", "RAW_BYTES_REQUIRED", lambda value=value: mapping.git_blob_sha1(value), True)
    for parameter in ("mapping", "water", "envelope", "rights"):
        kwargs = {"mapping": MAPPING_RAW, "water": WATER_RAW, "envelope": ENVELOPE_RAW, "rights": RIGHTS_RAW}
        kwargs[parameter] = bytearray(kwargs[parameter])
        add(
            f"validate-raw-{parameter}", "raw-byte", "RAW_BYTES_REQUIRED",
            lambda kwargs=kwargs: mapping.validate_mapping(
                kwargs["mapping"], water_reference_raw=kwargs["water"],
                envelope_raw=kwargs["envelope"], rights_raw=kwargs["rights"],
            ), True,
        )

    json_cases = [
        ("valid-emoji", '{"x":"😀"}'.encode(), "ACCEPT"),
        ("escaped-pair", b'{"x":"\\ud83d\\ude00"}', "ACCEPT"),
        ("lone-high", b'{"x":"\\ud800"}', "UNICODE_SURROGATE_REJECTED"),
        ("lone-low", b'{"x":"\\udfff"}', "UNICODE_SURROGATE_REJECTED"),
        ("reversed", b'{"x":"\\udfff\\ud800"}', "UNICODE_SURROGATE_REJECTED"),
        ("duplicate", b'{"x":1,"x":1}', "DUPLICATE_JSON_KEY"),
        ("float", b'{"x":1.0}', "JSON_FLOAT_REJECTED"),
        ("nan", b'{"x":NaN}', "NONFINITE_NUMBER"),
        ("invalid-utf8", b'{"x":"\xff"}', "MALFORMED_JSON"),
        ("array-root", b'[]', "JSON_OBJECT_REQUIRED"),
        ("empty", b'', "JSON_SIZE_OUT_OF_RANGE"),
        ("huge-int", b'{"x":' + b'9' * 129 + b'}', "JSON_INTEGER_OUT_OF_RANGE"),
    ]
    for name, raw, expected in json_cases:
        add(f"strict-json-{name}", "json-unicode", expected, lambda raw=raw: mapping.strict_json(raw))

    add("json-size-exact", "resource", "ACCEPT", lambda: mapping.strict_json(b"{" + b" " * (mapping.MAX_JSON_BYTES - 2) + b"}"))
    add("json-size-over", "resource", "JSON_SIZE_OUT_OF_RANGE", lambda: mapping.strict_json(b"{" + b" " * mapping.MAX_JSON_BYTES + b"}"))
    depth64 = b'{"x":' + b'[' * 63 + b'0' + b']' * 63 + b'}'
    depth65 = b'{"x":' + b'[' * 64 + b'0' + b']' * 64 + b'}'
    add("json-depth-64", "resource", "ACCEPT", lambda: mapping.strict_json(depth64))
    add("json-depth-65", "resource", "JSON_DEPTH_OUT_OF_RANGE", lambda: mapping.strict_json(depth65))
    for value in (False, 1.0, IntSubclass(64), [], "64"):
        add(f"depth-limit-type-{type(value).__name__}", "resource", "TYPED_INTEGER_REQUIRED", lambda value=value: mapping._enforce_json_depth(b"{}", max_depth=value))
        add(f"size-limit-type-{type(value).__name__}", "resource", "TYPED_INTEGER_REQUIRED", lambda value=value: mapping.strict_json(b"{}", max_bytes=value))

    document = json.loads(MAPPING_RAW)
    def mutate(path: tuple[Any, ...], value: Any) -> bytes:
        changed = copy.deepcopy(document)
        cursor: Any = changed
        for part in path[:-1]:
            cursor = cursor[part]
        cursor[path[-1]] = value
        return encode(changed)

    identity_path = ("authority_records", 0, "path")
    aliases = [
        "./benchmarks/water_reference.json",
        "benchmarks//water_reference.json",
        "benchmarks/../benchmarks/water_reference.json",
        "benchmarks\\water_reference.json",
        "/benchmarks/water_reference.json",
        "benchmarks/water_reference.json/",
        "benchmarks/water_reference.json.",
        "benchmarks/water_reference.json ",
        "benchmarks/water_reference.json\x00",
        "benchmarks/\u202ewater_reference.json",
    ]
    for index, alias in enumerate(aliases):
        add(f"identity-path-alias-{index}", "path", "AUTHORITY_IDENTITY_DRIFT", lambda alias=alias: validate(mutate(identity_path, alias)))
    add("authority-path-drift", "path", "REVIEWED_AUTHORITY_PATH_DRIFT", lambda: validate(mutate(("authority_path", "candidate_head"), "0" * 40)))
    return cases


def classify(fn: Callable[[], Any], prehash: bool) -> tuple[str, str, list[str]]:
    hash_types: list[str] = []
    old1, old256 = mapping.hashlib.sha1, mapping.hashlib.sha256
    def sha1(value: object = b""):
        hash_types.append("sha1:" + type(value).__name__)
        return old1(value)
    def sha256(value: object = b""):
        hash_types.append("sha256:" + type(value).__name__)
        return old256(value)
    if prehash:
        mapping.hashlib.sha1, mapping.hashlib.sha256 = sha1, sha256
    try:
        value = fn()
        detail = f"accepted integer with bit_length={value.bit_length()}" if type(value) is int and value.bit_length() > 1024 else repr(value)[:240]
        return "ACCEPT", detail, hash_types
    except accounting.AccountingError as exc:
        return str(exc), str(exc), hash_types
    except mapping.MappingAuthorityError as exc:
        return exc.code, str(exc), hash_types
    except Exception as exc:
        return "UNTYPED_ERROR", f"{type(exc).__name__}:{exc}"[:240], hash_types
    finally:
        mapping.hashlib.sha1, mapping.hashlib.sha256 = old1, old256


def run_fresh(index: int) -> dict[str, Any]:
    cases = build_cases()
    fd_before = len(list(pathlib.Path("/proc/self/fd").iterdir()))
    started = time.monotonic()
    rows = []
    for name, category, expected, fn, prehash in cases:
        actual, detail, hash_types = classify(fn, prehash)
        wrong_hashes = [value for value in hash_types if not value.endswith(":bytes")]
        rows.append({
            "name": name,
            "category": category,
            "expected": expected,
            "actual": actual,
            "detail": detail,
            "wrong_type_hashes": wrong_hashes,
            "match": actual == expected and not wrong_hashes,
        })
    elapsed = time.monotonic() - started
    fd_after = len(list(pathlib.Path("/proc/self/fd").iterdir()))
    counts: dict[str, int] = {}
    for row in rows:
        counts[row["category"]] = counts.get(row["category"], 0) + 1
    result = {
        "schema": "project-om.cycle122-pr51-safety-recovery-fresh.v1",
        "run": "$RUN",
        "environment": {"python": sys.version.split()[0], **{key.lower(): value for key, value in ENV.items() if key != "PATH"}},
        "cases": len(rows),
        "matched": sum(row["match"] for row in rows),
        "unexpected_accepts": sum(row["expected"] != "ACCEPT" and row["actual"] == "ACCEPT" for row in rows),
        "false_rejects": sum(row["expected"] == "ACCEPT" and row["actual"] != "ACCEPT" for row in rows),
        "untyped_errors": sum(row["actual"] == "UNTYPED_ERROR" for row in rows),
        "wrong_type_hashes": sum(len(row["wrong_type_hashes"]) for row in rows),
        "fd_delta": fd_after - fd_before,
        "elapsed_seconds": "$ELAPSED",
        "category_counts": counts,
        "rows": rows,
    }
    path = HERE / f"fresh-receipt-{index}.json"
    path.write_text(json.dumps(result, ensure_ascii=True, sort_keys=True, separators=(",", ":")) + "\n", encoding="utf-8")
    return result


def replay_candidate(index: int) -> dict[str, Any]:
    with tempfile.TemporaryDirectory(prefix=f"om-c122-safety-recovery-{index}-") as temp:
        copy_root = pathlib.Path(temp) / "repo"
        shutil.copytree(ROOT, copy_root)
        runner = copy_root / V9.relative_to(ROOT) / "run_acceptance.py"
        started = time.monotonic()
        completed = subprocess.run(
            [sys.executable, str(runner)], cwd=copy_root, stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=180,
            check=False, env=ENV,
        )
        elapsed = time.monotonic() - started
        receipt_raw = (copy_root / V9.relative_to(ROOT) / "test-results.json").read_bytes()
        (HERE / f"candidate-replay-{index}.log").write_bytes(completed.stdout)
        (HERE / f"candidate-receipt-{index}.json").write_bytes(receipt_raw)
        receipt = json.loads(receipt_raw)
        return {
            "run": index,
            "exit_code": completed.returncode,
            "elapsed_seconds": round(elapsed, 6),
            "output_bytes": len(completed.stdout),
            "output_sha256": hashlib.sha256(completed.stdout).hexdigest(),
            "receipt_bytes": len(receipt_raw),
            "receipt_sha256": hashlib.sha256(receipt_raw).hexdigest(),
            "derived_total": receipt["counts"]["successful_executions"],
            "arithmetic": receipt["counts"]["arithmetic"],
            "all_observed_assertions": receipt["counts"]["all_observed_assertions"],
        }


def main() -> int:
    overall_started = time.monotonic()
    before = authenticate_target()
    candidate_runs = [replay_candidate(index) for index in (1, 2)]
    fresh_runs = [run_fresh(index) for index in (1, 2)]
    after = authenticate_target()
    auth_raw = (HERE / "authentication.json").read_bytes()
    fresh_raw = [(HERE / f"fresh-receipt-{index}.json").read_bytes() for index in (1, 2)]
    candidate_raw = [(HERE / f"candidate-receipt-{index}.json").read_bytes() for index in (1, 2)]
    summary = {
        "schema": "project-om.cycle122-pr51-safety-recovery-summary.v1",
        "target_authenticated_before_after": before["authenticated"] and after["authenticated"],
        "candidate_runs": candidate_runs,
        "candidate_receipts_identical": candidate_raw[0] == candidate_raw[1],
        "fresh_runs": [{key: run[key] for key in ("run", "cases", "matched", "unexpected_accepts", "false_rejects", "untyped_errors", "wrong_type_hashes", "fd_delta", "category_counts")} for run in fresh_runs],
        "fresh_receipts_identical": fresh_raw[0] == fresh_raw[1],
        "authentication_sha256": hashlib.sha256(auth_raw).hexdigest(),
        "overall_elapsed_seconds": round(time.monotonic() - overall_started, 6),
    }
    (HERE / "replay-summary.json").write_text(json.dumps(summary, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, sort_keys=True, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
