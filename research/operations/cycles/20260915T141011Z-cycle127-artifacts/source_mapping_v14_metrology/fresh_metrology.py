from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import pathlib
import random
import sys


EXPECTED_HEAD = "f768a39c4a12ffb1e8f7f05a6d77c0158ab20cfd"
EXPECTED_TREE = "d98cd424b925f3830664f17e48ed4db6600ec32a"
EXPECTED_MANIFEST_BLOB = "edda906ffe56fe83fcb8473e61a78c67e720da2b"
EXPECTED_COUNT = 26
EXPECTED_BYTES = 6703
EXPECTED_ROOT = "80423a0868f4e394eb5d7348c18c1edec31eaa04ce18b70b491321921735796e"
ARTIFACT_REL = pathlib.Path(
    "research/operations/cycles/20260915T141011Z-cycle127-artifacts/source_mapping_v14"
)


class HostileKey:
    def __init__(self, equal_to: str) -> None:
        self.equal_to = equal_to
        self.hash_calls = 0
        self.eq_calls = 0

    def __hash__(self) -> int:
        self.hash_calls += 1
        return hash(self.equal_to)

    def __eq__(self, other: object) -> bool:
        self.eq_calls += 1
        raise RuntimeError("hostile equality invoked")


class StrSubclass(str):
    pass


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(
        b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw
    ).hexdigest()


def canonical_line(entry: dict[str, object]) -> bytes:
    return (
        json.dumps(
            entry,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        )
        + "\n"
    ).encode("utf-8", "strict")


def load_module(path: pathlib.Path):
    spec = importlib.util.spec_from_file_location("reviewed_v14_evidence_root", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("module spec unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def typed_reject(module, action, expected: str) -> tuple[bool, bool]:
    try:
        action()
    except module.EvidenceRootError as exc:
        return str(exc) == expected, False
    except Exception:
        return False, True
    return False, False


def main() -> int:
    if len(sys.argv) != 3:
        raise SystemExit("usage: fresh_metrology.py ROOT OUT")
    root = pathlib.Path(sys.argv[1]).resolve()
    out_path = pathlib.Path(sys.argv[2]).resolve()
    artifact = root / ARTIFACT_REL
    manifest_path = artifact / "artifact-manifest.json"
    manifest_raw = manifest_path.read_bytes()
    manifest = json.loads(manifest_raw)
    module = load_module(artifact / "evidence_root.py")

    identity_mismatches: list[str] = []
    actual_entries: list[dict[str, object]] = []
    for entry in manifest["entries"]:
        raw = (root / entry["path"]).read_bytes()
        actual = {
            "bytes": len(raw),
            "git_blob_sha1": git_blob(raw),
            "path": entry["path"],
            "sha256": hashlib.sha256(raw).hexdigest(),
        }
        actual_entries.append(actual)
        if actual != entry:
            identity_mismatches.append(entry["path"])

    independently_sorted = sorted(
        actual_entries, key=lambda item: item["path"].encode("utf-8", "strict")
    )
    independent_preimage = b"".join(canonical_line(entry) for entry in independently_sorted)
    independent_root = hashlib.sha256(independent_preimage).hexdigest()
    target_preimage = module.canonical_preimage(list(reversed(actual_entries)))

    rng = random.Random(12756)
    permutation_mismatches = 0
    for _ in range(256):
        candidate = list(actual_entries)
        rng.shuffle(candidate)
        if module.canonical_preimage(candidate) != independent_preimage:
            permutation_mismatches += 1

    negative_variants = [
        b"".join(sorted(canonical_line(entry) for entry in actual_entries)),
        independent_preimage.rstrip(b"\n"),
        independent_preimage.replace(b"\n", b"\r\n", 1),
        independent_preimage + b"\n",
    ]
    negative_collisions = sum(
        hashlib.sha256(value).hexdigest() == independent_root
        for value in negative_variants
    )

    policy_rows = [
        ("C:/host/path", "PATH_COLON_FORBIDDEN"),
        ("z:relative", "PATH_COLON_FORBIDDEN"),
        ("dir/a:b", "PATH_COLON_FORBIDDEN"),
        ("CON/file", "PATH_WINDOWS_DEVICE_NAME_FORBIDDEN"),
        ("cOn.TxT/file", "PATH_WINDOWS_DEVICE_NAME_FORBIDDEN"),
        ("PrN.any.ext", "PATH_WINDOWS_DEVICE_NAME_FORBIDDEN"),
        ("aux.json", "PATH_WINDOWS_DEVICE_NAME_FORBIDDEN"),
        ("NuL.dat", "PATH_WINDOWS_DEVICE_NAME_FORBIDDEN"),
        ("COM1.txt", "PATH_WINDOWS_DEVICE_NAME_FORBIDDEN"),
        ("com9.log", "PATH_WINDOWS_DEVICE_NAME_FORBIDDEN"),
        ("LPT1.cfg", "PATH_WINDOWS_DEVICE_NAME_FORBIDDEN"),
        ("lPt9.bin", "PATH_WINDOWS_DEVICE_NAME_FORBIDDEN"),
        ("CLOCK$.txt", "PATH_WINDOWS_DEVICE_NAME_FORBIDDEN"),
        ("conin$.txt", "PATH_WINDOWS_DEVICE_NAME_FORBIDDEN"),
        ("ConOut$.json", "PATH_WINDOWS_DEVICE_NAME_FORBIDDEN"),
        ("COM¹.txt", "PATH_WINDOWS_DEVICE_NAME_FORBIDDEN"),
        ("com².bin", "PATH_WINDOWS_DEVICE_NAME_FORBIDDEN"),
        ("LPT³.log", "PATH_WINDOWS_DEVICE_NAME_FORBIDDEN"),
        ("dir/name./file", "PATH_TRAILING_DOT_OR_SPACE_FORBIDDEN"),
        ("dir/name /file", "PATH_TRAILING_DOT_OR_SPACE_FORBIDDEN"),
        ("file.", "PATH_TRAILING_DOT_OR_SPACE_FORBIDDEN"),
        ("file ", "PATH_TRAILING_DOT_OR_SPACE_FORBIDDEN"),
        ("bad\x00/file", "PATH_CONTROL_CHARACTER_FORBIDDEN"),
        ("bad\x1f/file", "PATH_CONTROL_CHARACTER_FORBIDDEN"),
        ("bad\x7f/file", "PATH_CONTROL_CHARACTER_FORBIDDEN"),
        ("bad\u0080/file", "PATH_CONTROL_CHARACTER_FORBIDDEN"),
        ("bad\u009f/file", "PATH_CONTROL_CHARACTER_FORBIDDEN"),
        ("bad\u061c/file", "PATH_BIDI_CONTROL_FORBIDDEN"),
        ("bad\u200e/file", "PATH_BIDI_CONTROL_FORBIDDEN"),
        ("bad\u200f/file", "PATH_BIDI_CONTROL_FORBIDDEN"),
        ("bad\u202a/file", "PATH_BIDI_CONTROL_FORBIDDEN"),
        ("bad\u202e/file", "PATH_BIDI_CONTROL_FORBIDDEN"),
        ("bad\u2066/file", "PATH_BIDI_CONTROL_FORBIDDEN"),
        ("bad\u2069/file", "PATH_BIDI_CONTROL_FORBIDDEN"),
        ("cafe\u0301/data", "PATH_NFC_REQUIRED"),
        ("a\\b", "REPOSITORY_RELATIVE_PATH_REQUIRED"),
        # The portable suffix rule intentionally runs before PurePosixPath;
        # the raw ".." segment is therefore rejected by that earlier policy.
        ("a/../b", "PATH_TRAILING_DOT_OR_SPACE_FORBIDDEN"),
    ]
    policy_matched = 0
    policy_mismatches: list[dict[str, str]] = []
    policy_untyped_errors = 0
    for path, expected in policy_rows:
        actual = "ACCEPT"
        untyped = False
        try:
            module.entry_for(path, b"x")
        except module.EvidenceRootError as exc:
            actual = str(exc)
        except Exception as exc:
            actual = f"UNTYPED:{type(exc).__name__}"
            untyped = True
        matched = actual == expected
        policy_matched += int(matched)
        policy_untyped_errors += int(untyped)
        if not matched:
            policy_mismatches.append({"path": repr(path), "expected": expected, "actual": actual})

    positive_paths = [
        "research/数据/δοκιμή.json",
        "evidence/café/Δelta.txt",
        "artifacts/U0001f52c/result.bin",
        "docs/com10/lpt10.txt",
        "docs/context/auxiliary.txt",
        "docs/CaseSensitive/case.txt",
        "docs/casesensitive/Case.txt",
    ]
    positive_accepts = 0
    positive_false_rejects = 0
    for path in positive_paths:
        try:
            entry = module.entry_for(path, b"valid")
            positive_accepts += int(
                entry["path"] == path and module.verify_entry(entry, b"valid") == entry
            )
        except module.EvidenceRootError:
            positive_false_rejects += 1

    exemplar = module.entry_for("review/item.bin", b"payload")
    typed_key_rejects = 0
    hostile_hash_calls = 0
    hostile_equality_calls = 0
    key_untyped_errors = 0
    for replaced in ("bytes", "git_blob_sha1", "path", "sha256"):
        subclass_entry: dict[object, object] = {StrSubclass(replaced): exemplar[replaced]}
        subclass_entry.update(
            (key, value) for key, value in exemplar.items() if key != replaced
        )
        matched, untyped = typed_reject(
            module,
            lambda subclass_entry=subclass_entry: module.canonical_preimage([subclass_entry]),
            "ENTRY_KEY_STRING_REQUIRED",
        )
        typed_key_rejects += int(matched)
        key_untyped_errors += int(untyped)

        hostile = HostileKey(replaced)
        hostile_entry: dict[object, object] = {hostile: exemplar[replaced]}
        hostile_entry.update(
            (key, value) for key, value in exemplar.items() if key != replaced
        )
        hostile.hash_calls = 0
        hostile.eq_calls = 0
        matched, untyped = typed_reject(
            module,
            lambda hostile_entry=hostile_entry: module.canonical_preimage([hostile_entry]),
            "ENTRY_KEY_STRING_REQUIRED",
        )
        typed_key_rejects += int(matched)
        key_untyped_errors += int(untyped)
        hostile_hash_calls += hostile.hash_calls
        hostile_equality_calls += hostile.eq_calls

    path_policy_callbacks = 0
    original_normalize = module.unicodedata.normalize
    original_pure_path = module.pathlib.PurePosixPath

    def tracked_normalize(*args, **kwargs):
        nonlocal path_policy_callbacks
        path_policy_callbacks += 1
        return original_normalize(*args, **kwargs)

    def tracked_pure_path(*args, **kwargs):
        nonlocal path_policy_callbacks
        path_policy_callbacks += 1
        return original_pure_path(*args, **kwargs)

    module.unicodedata.normalize = tracked_normalize
    module.pathlib.PurePosixPath = tracked_pure_path
    pre_policy_rejects = 0
    try:
        for path, expected in policy_rows:
            if expected not in {
                "PATH_COLON_FORBIDDEN",
                "PATH_WINDOWS_DEVICE_NAME_FORBIDDEN",
                "PATH_TRAILING_DOT_OR_SPACE_FORBIDDEN",
                "PATH_CONTROL_CHARACTER_FORBIDDEN",
                "PATH_BIDI_CONTROL_FORBIDDEN",
            }:
                continue
            before = path_policy_callbacks
            matched, untyped = typed_reject(
                module, lambda path=path: module.entry_for(path, b"x"), expected
            )
            pre_policy_rejects += int(matched and not untyped and path_policy_callbacks == before)
    finally:
        module.unicodedata.normalize = original_normalize
        module.pathlib.PurePosixPath = original_pure_path

    test_results = json.loads((artifact / "test-results.json").read_text("utf-8"))
    declared = {
        "v12": test_results["root_contract"]["v12_unit_cases_per_environment"],
        "v13": test_results["root_contract"]["v13_unit_cases_per_environment"],
        "v14": test_results["root_contract"]["v14_unit_cases_per_environment"],
        "boundary": test_results["root_contract"]["v14_boundary_cases_per_environment"],
        "mapping_executions": test_results["retained_mapping"]["component_executions_per_run"],
        "mapping_assertions": test_results["retained_mapping"]["observed_assertions_per_run"],
        "safety": test_results["retained_safety"]["cases_per_environment"],
        "repository": int(test_results["repository_gate"]["run_1"].split("/")[0]),
    }
    command_cases_per_environment = sum(
        declared[key]
        for key in ("v12", "v13", "v14", "boundary", "mapping_executions", "safety", "repository")
    )
    retained_arithmetic = 2714 + 19 * 2 + 260 * 2 + (71 - 63) * 2 + 20 * 2
    pre_policy_expected = sum(
        expected.startswith("PATH_") and expected != "PATH_NFC_REQUIRED"
        for _, expected in policy_rows
    )

    failures = {
        "manifest_blob_mismatches": int(git_blob(manifest_raw) != EXPECTED_MANIFEST_BLOB),
        "manifest_declared_count_mismatches": int(
            manifest.get("payload_count") != EXPECTED_COUNT
            or len(actual_entries) != EXPECTED_COUNT
        ),
        "manifest_declared_byte_mismatches": int(
            manifest.get("payload_preimage_bytes") != EXPECTED_BYTES
        ),
        "manifest_declared_root_mismatches": int(
            manifest.get("payload_root_sha256") != EXPECTED_ROOT
        ),
        "identity_mismatches": len(identity_mismatches),
        "root_mismatches": int(independent_root != EXPECTED_ROOT),
        "preimage_byte_mismatches": int(len(independent_preimage) != EXPECTED_BYTES),
        "target_preimage_mismatches": int(target_preimage != independent_preimage),
        "permutation_mismatches": permutation_mismatches,
        "negative_variant_collisions": negative_collisions,
        "policy_classification_mismatches": len(policy_rows) - policy_matched,
        "policy_untyped_errors": policy_untyped_errors,
        "positive_false_rejects": positive_false_rejects,
        "positive_accept_shortfall": len(positive_paths) - positive_accepts,
        "typed_key_reject_shortfall": 8 - typed_key_rejects,
        "key_untyped_errors": key_untyped_errors,
        "hostile_hash_calls": hostile_hash_calls,
        "hostile_equality_calls": hostile_equality_calls,
        "pre_policy_reject_shortfall": pre_policy_expected - pre_policy_rejects,
        "pre_policy_callback_calls": path_policy_callbacks,
        "declared_count_pair_mismatches": int(
            test_results["repository_gate"]["run_1"] != "118/118"
            or test_results["repository_gate"]["run_2"] != "118/118"
            or test_results["retained_mapping"]["runs"] != 2
            or test_results["retained_safety"]["environments"] != 2
        ),
        "retained_arithmetic_mismatches": int(
            retained_arithmetic != declared["mapping_executions"]
        ),
        "command_case_arithmetic_mismatches": int(command_cases_per_environment != 3856),
    }
    receipt = {
        "schema": "project-om.cycle127.mapping-v14-metrology-fresh.v1",
        "target": {
            "head": EXPECTED_HEAD,
            "tree": EXPECTED_TREE,
            "manifest_blob": EXPECTED_MANIFEST_BLOB,
        },
        "environment": {
            "python": sys.version.split()[0],
            "hash_seed": os.environ.get("PYTHONHASHSEED"),
            "locale": os.environ.get("LC_ALL"),
            "timezone": os.environ.get("TZ"),
        },
        "manifest": {
            "entries_verified": len(actual_entries),
            "preimage_bytes": len(independent_preimage),
            "root_sha256": independent_root,
            "manifest_blob_actual": git_blob(manifest_raw),
        },
        "fresh": {
            "permutations": 256,
            "negative_variants": len(negative_variants),
            "policy_cases": len(policy_rows),
            "policy_cases_matched": policy_matched,
            "policy_mismatches": policy_mismatches,
            "positive_paths": len(positive_paths),
            "positive_paths_accepted": positive_accepts,
            "typed_key_call_order_rejects": typed_key_rejects,
            "pre_canonicalization_policy_rejects": pre_policy_rejects,
        },
        "declared_counts": declared,
        "retained_mapping_arithmetic": {
            "expression": "2714 + 19*2 + 260*2 + (71-63)*2 + 20*2",
            "result": retained_arithmetic,
        },
        "command_case_executions_per_environment": command_cases_per_environment,
        "mapping_assertions_per_environment": declared["mapping_assertions"],
        "failures": failures,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(
        json.dumps(receipt, sort_keys=True, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
    return 0 if all(value == 0 for value in failures.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
