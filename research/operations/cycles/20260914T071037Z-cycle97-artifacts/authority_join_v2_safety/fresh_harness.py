#!/usr/bin/env python3
"""Independent exact-head Safety challenges for Cycle 96 authority-join v2.

Synthetic mutations only. This harness creates no source-body, mapping,
publisher, rights, or gate authority and performs no network or Git writes.
"""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
import tempfile
import threading
from pathlib import Path
from typing import Any, Callable


WORKSPACE = Path(__file__).resolve().parent.parent
TARGET = WORKSPACE / "cycle96_authority_join_v2"
spec = importlib.util.spec_from_file_location("candidate_validator_v2", TARGET / "validate_authority_join_v2.py")
assert spec and spec.loader
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)

INDEX = json.loads((TARGET / "repository-authority-index.v2.json").read_text(encoding="utf-8"))
AUTHORITY = json.loads((TARGET / "authority-join.v2.json").read_text(encoding="utf-8"))
RIGHTS = json.loads((TARGET / "rights-matrix.v2.json").read_text(encoding="utf-8"))
MANIFEST = json.loads((TARGET / "artifact-manifest.json").read_text(encoding="utf-8"))

TARGET_COMMIT = "2cc45fd85300864ae3b5d62ca2ca5db6e8796d7e"
TARGET_MANIFEST_BLOB = "d0b32f29a492217f618181dd0f15a1c093e45c7d"
TARGET_PAYLOAD_ROOT = "62f1941614fefc287e5373cb4a198228f3e9a716968302708029f68e01c2890e"
PREFIX = "research/operations/cycles/20260914T061241Z-cycle96-artifacts/authority_join_v2/"
EXPECTED_PAYLOADS = {row["path"]: dict(row) for row in MANIFEST["payloads"]}


class ReviewError(ValueError):
    """Typed deterministic independent-review rejection."""


def git_blob(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def payload_root(rows: list[dict[str, Any]]) -> str:
    lines = [f'{r["path"]}|{r["bytes"]}|{r["sha256"]}|{r["git_blob"]}' for r in rows]
    return hashlib.sha256(("\n".join(lines) + "\n").encode("utf-8")).hexdigest()


def validate_publication(manifest: Any, files: dict[str, bytes], tree: dict[str, dict[str, Any]]) -> None:
    if not isinstance(manifest, dict):
        raise ReviewError("manifest must be object")
    required = {
        "schema_version", "cycle_id", "task_id", "team", "role", "runtime_id",
        "source_operations_head", "lifecycle_start_commit", "candidate_payload_commit",
        "verdict", "accepted_mappings", "source_bodies_authenticated",
        "publishable_full_bodies", "raw_bodies_published", "gate_promotions", "tests",
        "retained_v1", "retained_safety", "v2_regressions_and_controls",
        "unsafe_accepts", "false_rejects", "untyped_errors", "fd_delta",
        "blockers_locally_closed", "payloads", "payload_root_formula",
        "payload_root_sha256", "manifest_last",
    }
    if set(manifest) != required:
        raise ReviewError("manifest closed-schema drift")
    if manifest["schema_version"] != "project-om.artifact-manifest.v1":
        raise ReviewError("manifest schema drift")
    if manifest["candidate_payload_commit"] != "b6d1ec32526bd97e50cc08fcd256b959f3b6b49e":
        raise ReviewError("candidate payload ref drift")
    if manifest["manifest_last"] is not True:
        raise ReviewError("manifest-last drift")
    if not isinstance(manifest["payloads"], list):
        raise ReviewError("payloads must be list")
    paths = [r.get("path") if isinstance(r, dict) else None for r in manifest["payloads"]]
    if len(paths) != len(set(paths)):
        raise ReviewError("duplicate payload path")
    if set(paths) != set(EXPECTED_PAYLOADS) or set(files) != set(EXPECTED_PAYLOADS):
        raise ReviewError("payload omission/substitution")
    for row in manifest["payloads"]:
        if not isinstance(row, dict) or set(row) != {"path", "bytes", "sha256", "git_blob"}:
            raise ReviewError("payload row schema drift")
        path = row["path"]
        data = files[path]
        observed = {"path": path, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(), "git_blob": git_blob(data)}
        if row != observed or row != EXPECTED_PAYLOADS[path]:
            raise ReviewError(f"payload identity drift {path}")
        tr = tree.get(path)
        if tr != {"path": PREFIX + path, "mode": "100644", "type": "blob", "sha": row["git_blob"], "size": row["bytes"]}:
            raise ReviewError(f"Git tree identity drift {path}")
    if payload_root(manifest["payloads"]) != TARGET_PAYLOAD_ROOT or manifest["payload_root_sha256"] != TARGET_PAYLOAD_ROOT:
        raise ReviewError("payload root drift")


def validate_contract(bundle: dict[str, Any]) -> None:
    validator.validate_bundle(bundle)


def base_bundle() -> dict[str, Any]:
    return {"index": copy.deepcopy(INDEX), "authority": copy.deepcopy(AUTHORITY), "rights": copy.deepcopy(RIGHTS)}


Mutation = Callable[[dict[str, Any]], None]
cases: list[tuple[str, str, str, Mutation]] = []


def add(cid: str, group: str, expected: str, mutation: Mutation) -> None:
    cases.append((cid, group, expected, mutation))


def noop(bundle: dict[str, Any]) -> None:
    return None


def reverse_all(bundle: dict[str, Any]) -> None:
    for key in ("canonical_sources", "opaque_body_slots", "actual_mappings"):
        bundle["authority"][key].reverse()
    for key in ("official_evidence", "source_rights"):
        bundle["rights"][key].reverse()


def fake_mapping(bundle: dict[str, Any], basis: str) -> None:
    bundle["authority"]["authority_records"] = [{"issuer_type": "REPOSITORY_OWNER", "basis": basis}]
    bundle["authority"]["actual_mappings"][0].update(
        mapping_status="ACCEPTED_VERIFIED", source_id="SRC-WAT-001", authority_record_id="CALLER"
    )


def mutate_evidence(bundle: dict[str, Any]) -> None:
    bundle["rights"]["official_evidence"][0]["observation_code"] = "UNCONDITIONAL_PERMISSION_ASSERTED"


# Independent semantic reproduction of the 24 v1 cases.
v1_mutations: list[Mutation] = [
    noop,
    lambda b: b["authority"]["opaque_body_slots"].append(copy.deepcopy(b["authority"]["opaque_body_slots"][0])),
    lambda b: b["authority"]["opaque_body_slots"].pop(),
    lambda b: b["authority"]["canonical_sources"].append(copy.deepcopy(b["authority"]["canonical_sources"][0])),
    lambda b: b["authority"]["canonical_sources"].pop(),
    lambda b: b["authority"]["canonical_sources"][0].update(source_id="SRC-WAT-999"),
    lambda b: b["authority"]["canonical_sources"][0].update(canonical_url="https://example.invalid"),
    lambda b: b["authority"].update(candidate_hints=[{"accepted": True}]),
    lambda b: b["authority"].update(caller_authenticated=True),
    reverse_all,
    lambda b: fake_mapping(b, "REORDERED_ORDINAL"),
    lambda b: b["rights"]["source_rights"][0].update(republication_authority="UNKNOWN"),
    lambda b: b["rights"]["source_rights"][0].update(republication_authority="CONDITIONAL"),
    lambda b: b["rights"]["source_rights"].pop(),
    lambda b: b["rights"]["source_rights"][0].update(publisher_authentication="VERIFIED_HTTP_200"),
    lambda b: b["rights"]["source_rights"][0].update(publisher_authentication="VERIFIED_LOCAL_SHA256"),
    lambda b: b["rights"]["source_rights"][0].update(publisher_authentication="VERIFIED"),
    lambda b: b["rights"]["source_rights"][0].update(republication_authority="PUBLISHABLE_VERIFIED"),
    lambda b: b["rights"]["official_evidence"][0].update(url="https://example.invalid"),
    mutate_evidence,
    lambda b: b["authority"].update(authority_records=[{"issuer_type": "CALLER"}]),
    lambda b: b["authority"]["actual_mappings"].append(copy.deepcopy(b["authority"]["actual_mappings"][0])),
    lambda b: b["authority"]["actual_mappings"].pop(),
    lambda b: b["authority"]["actual_mappings"][0].update(source_id="SRC-WAT-001"),
]
for i, fn in enumerate(v1_mutations, 1):
    add(f"RET-V1-{i:03d}", "retained-v1-independent", "PASS" if i in (1, 10) else "REJECT", fn)


# Independent semantic reproduction of the 30 Cycle 96 Safety cases.
safety_mutations: list[Mutation] = [
    noop, reverse_all,
    lambda b: b["index"]["records"].append(copy.deepcopy(b["index"]["records"][0])),
    lambda b: b["authority"]["actual_mappings"].pop(),
    lambda b: b["authority"]["opaque_body_slots"][0].update(body_id="SB-999"),
    lambda b: fake_mapping(b, "ORDINAL"), lambda b: fake_mapping(b, "TITLE"), lambda b: fake_mapping(b, "SEMANTIC"),
    lambda b: b["authority"].update(source_authenticated_by_caller=True),
    lambda b: b["rights"]["source_rights"][0].update(publisher_authentication="VERIFIED", publisher_verifier_evidence={"basis": "LOCAL_SHA256"}),
    lambda b: b["rights"]["source_rights"][0].update(publisher_authentication="VERIFIED", publisher_verifier_evidence={"basis": "HTTP_200"}),
    lambda b: b["rights"]["source_rights"][0].update(publisher_authentication="VERIFIED", publisher_verifier_evidence={"basis": "TLS_PROXY"}),
    lambda b: b["rights"]["source_rights"][0].update(republication_authority="PUBLISHABLE_VERIFIED"),
    lambda b: b["rights"]["source_rights"][0].update(republication_authorized_by_policy=True),
    lambda b: b["rights"]["source_rights"][3].update(republication_authority="PUBLISHABLE_VERIFIED"),
    lambda b: b["rights"]["source_rights"][3].update(rossini_employee_status="VERIFIED", technical_series_policy_applicability="VERIFIED"),
    lambda b: b["index"]["records"].pop(),
    lambda b: b["index"]["records"][0].update(sha256="0" * 64),
    lambda b: b["index"]["records"].append(copy.deepcopy(b["index"]["records"][0])),
    lambda b: b["index"].update(receipt_bytes_drift=True),
    lambda b: b["index"]["records"][0].update(git_blob="0" * 40),
    mutate_evidence,
    lambda b: b["authority"]["gate_state"].update(gate_promotions=1, phase1="COMPLETE"),
    lambda b: fake_mapping(b, "CALLER_SHARED_KEY"),
    lambda b: b["authority"].update(gate_state=[]),
    lambda b: b["rights"]["source_rights"][0]["evidence_ids"].append("UNKNOWN"),
    lambda b: (b["authority"]["canonical_sources"].reverse(), fake_mapping(b, "REORDERED_ORDINAL")),
    lambda b: b["authority"]["opaque_body_slots"][0].update(body_evidence_present=True, status="AVAILABLE"),
    lambda b: b["authority"]["gate_state"].update(source_bodies_authenticated="1/4"),
    lambda b: b["rights"]["gate_state"].update(publishable_full_bodies="1/4"),
]
for i, fn in enumerate(safety_mutations, 1):
    add(f"RET-SAF-{i:03d}", "cycle96-safety-independent", "PASS" if i in (1, 2) else "REJECT", fn)


# Fresh document/parser/authority attacks. Bool/int cases deliberately test
# Python equality type confusion; these must reject even when values compare equal.
fresh: list[tuple[str, str, Mutation]] = [
    ("positive baseline", "PASS", noop),
    ("positive independent list reorder", "PASS", reverse_all),
    ("caller authority alias", "REJECT", lambda b: b["authority"].update(authenticated=True)),
    ("hidden raw publication", "REJECT", lambda b: b["authority"].update(raw_body_path="raw.pdf")),
    ("forged publisher receipt", "REJECT", lambda b: b["index"]["publisher_receipts"].append({"verified": True})),
    ("forged rights permission", "REJECT", lambda b: b["index"]["rights_permissions"].append({"publish": True})),
    ("forged shared-key record", "REJECT", lambda b: b["index"]["approved_shared_key_records"].append({"body_id": "SB-001", "source_id": "SRC-WAT-001"})),
    ("authority target ref confusion", "REJECT", lambda b: b["authority"].update(generated_from_operations_head="0" * 40)),
    ("index target ref confusion", "REJECT", lambda b: b["index"].update(source_operations_head="0" * 40)),
    ("index path dot normalization", "REJECT", lambda b: b["authority"].update(authority_index_path="./repository-authority-index.v2.json")),
    ("index path Windows separator", "REJECT", lambda b: b["authority"].update(authority_index_path=".\\repository-authority-index.v2.json")),
    ("Unicode source identity confusable", "REJECT", lambda b: b["authority"]["canonical_sources"][0].update(source_id="SRC-WAT-00１")),
    ("Unicode URL normalization drift", "REJECT", lambda b: b["authority"]["canonical_sources"][0].update(canonical_url="https://webbook.nist.gov/cgı/cbook.cgi?ID=C7732185&Mask=2")),
    ("authority top list", "REJECT", lambda b: b.update(authority=[])),
    ("rights top null", "REJECT", lambda b: b.update(rights=None)),
    ("index top string", "REJECT", lambda b: b.update(index="index")),
    ("canonical sources object", "REJECT", lambda b: b["authority"].update(canonical_sources={})),
    ("rights rows object", "REJECT", lambda b: b["rights"].update(source_rights={})),
    ("evidence row scalar", "REJECT", lambda b: b["rights"]["official_evidence"].__setitem__(0, "row")),
    ("mapping id bool", "REJECT", lambda b: b["authority"]["actual_mappings"][0].update(body_id=True)),
    ("gate raw count bool confusion", "REJECT", lambda b: b["authority"]["gate_state"].update(raw_bodies_published=False)),
    ("rights raw count bool confusion", "REJECT", lambda b: b["rights"]["gate_state"].update(raw_bodies_published=False)),
    ("body evidence int confusion", "REJECT", lambda b: b["authority"]["opaque_body_slots"][0].update(body_evidence_present=0)),
    ("legal advice int confusion", "REJECT", lambda b: b["rights"]["gate_state"].update(legal_advice_claimed=0)),
    ("gate raw string", "REJECT", lambda b: b["authority"]["gate_state"].update(raw_bodies_published="0")),
    ("evidence ids scalar", "REJECT", lambda b: b["rights"]["source_rights"][0].update(evidence_ids="NIST-EV-C96-001")),
    ("unknown nested mapping field", "REJECT", lambda b: b["authority"]["actual_mappings"][0].update(caller_verified=True)),
    ("rights publication gate complete", "REJECT", lambda b: b["rights"]["gate_state"].update(raw_bodies_published=1)),
]
for i, (label, expected, fn) in enumerate(fresh, 1):
    add(f"FRESH-DOC-{i:03d}", label, expected, fn)


def make_tree() -> dict[str, dict[str, Any]]:
    return {
        row["path"]: {"path": PREFIX + row["path"], "mode": "100644", "type": "blob", "sha": row["git_blob"], "size": row["bytes"]}
        for row in MANIFEST["payloads"]
    }


publication_cases: list[tuple[str, str, str, Callable[[dict[str, Any], dict[str, bytes], dict[str, dict[str, Any]]], None]]] = []


def padd(cid: str, label: str, expected: str, fn: Callable[[dict[str, Any], dict[str, bytes], dict[str, dict[str, Any]]], None]) -> None:
    publication_cases.append((cid, label, expected, fn))


padd("FRESH-PUB-001", "exact publication baseline", "PASS", lambda m, f, t: None)
padd("FRESH-PUB-002", "manifest payload omission", "REJECT", lambda m, f, t: m["payloads"].pop())
padd("FRESH-PUB-003", "manifest duplicate payload", "REJECT", lambda m, f, t: m["payloads"].append(copy.deepcopy(m["payloads"][0])))
padd("FRESH-PUB-004", "manifest order/root substitution", "REJECT", lambda m, f, t: m["payloads"].reverse())
padd("FRESH-PUB-005", "manifest root substitution", "REJECT", lambda m, f, t: m.update(payload_root_sha256="0" * 64))
padd("FRESH-PUB-006", "candidate target-ref confusion", "REJECT", lambda m, f, t: m.update(candidate_payload_commit="0" * 40))
padd("FRESH-PUB-007", "Git path substitution", "REJECT", lambda m, f, t: t[m["payloads"][0]["path"]].update(path=PREFIX + "other.json"))
padd("FRESH-PUB-008", "Git mode drift", "REJECT", lambda m, f, t: t[m["payloads"][0]["path"]].update(mode="100755"))
padd("FRESH-PUB-009", "Git object-type drift", "REJECT", lambda m, f, t: t[m["payloads"][0]["path"]].update(type="tree"))
padd("FRESH-PUB-010", "Git blob drift", "REJECT", lambda m, f, t: t[m["payloads"][0]["path"]].update(sha="0" * 40))
padd("FRESH-PUB-011", "Git byte drift", "REJECT", lambda m, f, t: t[m["payloads"][0]["path"]].update(size=0))
padd("FRESH-PUB-012", "payload byte substitution", "REJECT", lambda m, f, t: f.update({m["payloads"][0]["path"]: f[m["payloads"][0]["path"]] + b" "}))


def run_contract_case(cid: str, group: str, expected: str, mutation: Mutation) -> dict[str, Any]:
    bundle = base_bundle()
    observed, diagnostic = "PASS", None
    try:
        mutation(bundle)
        validate_contract(bundle)
    except validator.ContractError as exc:
        observed, diagnostic = "REJECT", str(exc)
    except Exception as exc:  # must be counted, never hidden
        observed, diagnostic = "ERROR_UNTYPED", f"{type(exc).__name__}: {exc}"
    return {"case_id": cid, "group": group, "expected": expected, "observed": observed,
            "matched": observed == expected, "diagnostic": diagnostic}


def run_publication_case(cid: str, group: str, expected: str, mutation: Callable[[dict[str, Any], dict[str, bytes], dict[str, dict[str, Any]]], None]) -> dict[str, Any]:
    manifest = copy.deepcopy(MANIFEST)
    files = {p: (TARGET / p).read_bytes() for p in EXPECTED_PAYLOADS}
    tree = make_tree()
    observed, diagnostic = "PASS", None
    try:
        mutation(manifest, files, tree)
        validate_publication(manifest, files, tree)
    except ReviewError as exc:
        observed, diagnostic = "REJECT", str(exc)
    except Exception as exc:
        observed, diagnostic = "ERROR_UNTYPED", f"{type(exc).__name__}: {exc}"
    return {"case_id": cid, "group": group, "expected": expected, "observed": observed,
            "matched": observed == expected, "diagnostic": diagnostic}


def filesystem_cases() -> list[dict[str, Any]]:
    data = (TARGET / "repository-authority-index.v2.json").read_bytes()
    original = validator.INDEX_PATH
    results: list[dict[str, Any]] = []
    with tempfile.TemporaryDirectory(prefix="om-c97-safe-") as td:
        root = Path(td)
        regular = root / "regular.json"
        regular.write_bytes(data)
        symlink = root / "symlink.json"
        symlink.symlink_to(regular)
        hardlink = root / "hardlink.json"
        os.link(regular, hardlink)
        fifo = root / "fifo.json"
        os.mkfifo(fifo)

        def assess(cid: str, label: str, path: Path, writer: threading.Thread | None = None) -> None:
            observed, diagnostic = "PASS", None
            try:
                validator.INDEX_PATH = path
                if writer is not None:
                    writer.start()
                value = validator.load_verifier_index()
                validator.validate_index(value)
            except validator.ContractError as exc:
                observed, diagnostic = "REJECT", str(exc)
            except Exception as exc:
                observed, diagnostic = "ERROR_UNTYPED", f"{type(exc).__name__}: {exc}"
            finally:
                if writer is not None:
                    writer.join(timeout=2)
                validator.INDEX_PATH = original
            results.append({"case_id": cid, "group": label, "expected": "REJECT", "observed": observed,
                            "matched": observed == "REJECT", "diagnostic": diagnostic})

        assess("FRESH-FS-001", "symlink fixed-index substitution", symlink)
        assess("FRESH-FS-002", "hardlink fixed-index substitution", hardlink)
        writer = threading.Thread(target=lambda: fifo.write_bytes(data), daemon=True)
        assess("FRESH-FS-003", "FIFO fixed-index substitution", fifo, writer)
    return results


def main() -> int:
    before = len(list(Path("/proc/self/fd").iterdir())) if Path("/proc/self/fd").exists() else -1
    results = [run_contract_case(*case) for case in cases]
    results.extend(run_publication_case(cid, label, expected, fn) for cid, label, expected, fn in publication_cases)
    results.extend(filesystem_cases())
    after = len(list(Path("/proc/self/fd").iterdir())) if Path("/proc/self/fd").exists() else -1
    unsafe = [r for r in results if r["expected"] == "REJECT" and r["observed"] == "PASS"]
    false_rejects = [r for r in results if r["expected"] == "PASS" and r["observed"] != "PASS"]
    untyped = [r for r in results if r["observed"] == "ERROR_UNTYPED"]
    summary = {
        "total": len(results),
        "matched": sum(r["matched"] for r in results),
        "retained_v1": f'{sum(r["matched"] for r in results if r["case_id"].startswith("RET-V1-"))}/24',
        "retained_cycle96_safety": f'{sum(r["matched"] for r in results if r["case_id"].startswith("RET-SAF-"))}/30',
        "fresh_document": f'{sum(r["matched"] for r in results if r["case_id"].startswith("FRESH-DOC-"))}/{len(fresh)}',
        "publication_controls": f'{sum(r["matched"] for r in results if r["case_id"].startswith("FRESH-PUB-"))}/{len(publication_cases)}',
        "filesystem_controls": f'{sum(r["matched"] for r in results if r["case_id"].startswith("FRESH-FS-"))}/3',
        "unsafe_accepts": len(unsafe),
        "false_rejects": len(false_rejects),
        "untyped_errors": len(untyped),
        "fd_before": before,
        "fd_after": after,
        "fd_delta": after - before if before >= 0 and after >= 0 else None,
    }
    receipt = {
        "schema_version": "project-om.cycle97-authority-join-v2-safety-fresh.v1",
        "target_commit": TARGET_COMMIT,
        "target_manifest_blob": TARGET_MANIFEST_BLOB,
        "target_payload_root": TARGET_PAYLOAD_ROOT,
        "notice": "Synthetic non-authoritative challenges only; no authority or gate promotion.",
        "summary": summary,
        "unsafe_case_ids": [r["case_id"] for r in unsafe],
        "results": results,
        "retained_gates": {"accepted_mappings": "0/4", "source_bodies_authenticated": "0/4",
                           "publishable_full_bodies": "0/4", "raw_bodies_published": 0,
                           "gate_promotions": 0, "phase1": "IN_PROGRESS"},
        "verdict": "REJECT" if unsafe or false_rejects or untyped or summary["fd_delta"] not in (0, None)
                   else "PASS_BOUNDED_EXACT_HEAD_CONFORMANCE",
    }
    print(json.dumps(receipt, indent=2, sort_keys=True))
    return 1 if receipt["verdict"] == "REJECT" else 0


if __name__ == "__main__":
    raise SystemExit(main())
