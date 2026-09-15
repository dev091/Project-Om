from __future__ import annotations

import hashlib
import importlib.util
import itertools
import json
import os
import pathlib
import random
import sys


EXPECTED_HEAD = "496535934638c168f0ff3da978c2b9ebf1912019"
EXPECTED_TREE = "44f9051c2d6716b1abbf7f7164feb50e22e36660"
EXPECTED_MANIFEST_BLOB = "484ec3b8655d5444c8744d8ba88263a5cc1e97b6"
EXPECTED_COUNT = 24
EXPECTED_BYTES = 6211
EXPECTED_ROOT = "bfad9f1dcec6e7b4a34486099aba4d66f6fb6e90c3260468f6b3daf1dec50ec6"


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
    spec = importlib.util.spec_from_file_location("reviewed_evidence_root", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("module spec unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    if len(sys.argv) != 3:
        raise SystemExit("usage: fresh_metrology.py ROOT OUT")
    root = pathlib.Path(sys.argv[1]).resolve()
    out_path = pathlib.Path(sys.argv[2]).resolve()
    artifact = root / "research/operations/cycles/20260915T133531Z-cycle126-artifacts/source_mapping_v13"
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

    independent_preimage = b"".join(
        canonical_line(entry)
        for entry in sorted(actual_entries, key=lambda item: item["path"].encode("utf-8"))
    )
    independent_root = hashlib.sha256(independent_preimage).hexdigest()
    target_preimage = module.canonical_preimage(list(reversed(actual_entries)))

    permutation_mismatches = 0
    rng = random.Random(12655)
    for _ in range(240):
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

    exemplar = module.entry_for("review/item.bin", b"payload")
    typed_rejects = 0
    hostile_hash_calls = 0
    hostile_equality_calls = 0
    untyped_errors = 0
    for replaced in ("bytes", "git_blob_sha1", "path", "sha256"):
        subclass_entry: dict[object, object] = {}
        subclass_entry[StrSubclass(replaced)] = exemplar[replaced]
        for key, value in exemplar.items():
            if key != replaced:
                subclass_entry[key] = value
        try:
            module.canonical_preimage([subclass_entry])
        except module.EvidenceRootError as exc:
            if str(exc) == "ENTRY_KEY_STRING_REQUIRED":
                typed_rejects += 1
        except Exception:
            untyped_errors += 1

        hostile = HostileKey(replaced)
        hostile_entry: dict[object, object] = {hostile: exemplar[replaced]}
        for key, value in exemplar.items():
            if key != replaced:
                hostile_entry[key] = value
        hostile.hash_calls = 0
        hostile.eq_calls = 0
        try:
            module.canonical_preimage([hostile_entry])
        except module.EvidenceRootError as exc:
            if str(exc) == "ENTRY_KEY_STRING_REQUIRED":
                typed_rejects += 1
        except Exception:
            untyped_errors += 1
        hostile_hash_calls += hostile.hash_calls
        hostile_equality_calls += hostile.eq_calls

    test_results = json.loads((artifact / "test-results.json").read_text("utf-8"))
    declared = {
        "v12": test_results["root_contract"]["v12_unit_cases_per_environment"],
        "v13": test_results["root_contract"]["v13_unit_cases_per_environment"],
        "boundary": test_results["root_contract"]["v13_boundary_cases_per_environment"],
        "mapping_executions": test_results["retained_mapping"]["component_executions_per_runner"],
        "mapping_assertions": test_results["retained_mapping"]["observed_assertions_per_runner"],
        "safety": test_results["retained_safety"]["cases_per_environment"],
        "repository": int(test_results["repository_gate"]["run_1"].split("/")[0]),
    }
    case_executions_per_environment = sum(
        declared[key]
        for key in ("v12", "v13", "boundary", "mapping_executions", "safety", "repository")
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
        "untyped_errors": untyped_errors,
        "hostile_hash_calls": hostile_hash_calls,
        "hostile_equality_calls": hostile_equality_calls,
        "typed_reject_shortfall": 8 - typed_rejects,
        "declared_count_pair_mismatches": int(
            test_results["repository_gate"]["run_1"] != "101/101"
            or test_results["repository_gate"]["run_2"] != "101/101"
            or test_results["retained_mapping"]["runner_invocations"] != 2
            or test_results["retained_safety"]["environments"] != 2
        ),
    }
    receipt = {
        "schema": "project-om.cycle126.mapping-v13-metrology-fresh.v1",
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
            "permutations": 240,
            "negative_variants": 4,
            "typed_call_order_rejects": typed_rejects,
        },
        "declared_counts": declared,
        "case_executions_per_environment": case_executions_per_environment,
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
