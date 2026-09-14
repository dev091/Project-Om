#!/usr/bin/env python3
"""Cycle 108 independent post-freeze Safety holdout for authority path-policy v4."""
from __future__ import annotations

import copy
import hashlib
import json
import os
import stat
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "evidence"

import portable_authority_path_v2 as policy
import validate_authority_join_v7_core as core

RESULTS: list[dict[str, Any]] = []


def record(case_id: str, category: str, expected: str, fn: Callable[[], Any]) -> None:
    observed, diagnostic = "PASS", None
    try:
        fn()
    except (policy.PolicyError, core.ContractError, core.AuthorityUnavailable) as exc:
        observed, diagnostic = "REJECT", f"{type(exc).__name__}: {exc}"
    except Exception as exc:
        observed, diagnostic = "ERROR_UNTYPED", f"{type(exc).__name__}: {exc}"
    RESULTS.append({
        "case_id": case_id, "category": category, "expected": expected,
        "observed": observed, "matched": observed == expected,
        "diagnostic": diagnostic,
    })


def must_reject(fn: Callable[[], Any], message: str) -> None:
    try:
        fn()
    except (policy.PolicyError, core.ContractError, core.AuthorityUnavailable):
        return
    raise core.ContractError(message)


def spec(path: Any = "safe/evidence.json") -> dict[str, Any]:
    return {
        "record_id": "C108-SYNTHETIC", "commit": "a" * 40, "path": path,
        "mode": "100644", "object_type": "blob", "git_blob": "b" * 40,
        "bytes": 1, "sha256": "c" * 64, "namespace": "SYNTHETIC_NON_AUTHORITY",
    }


def selection() -> dict[str, Any]:
    return json.loads((ROOT / "repository-policy-selection.v4.json").read_text("utf-8"))


def git_blob(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def make_git(path: str = "fixture.json") -> tuple[tempfile.TemporaryDirectory[str], Path, dict[str, Any]]:
    holder = tempfile.TemporaryDirectory(prefix="om-c108-safety-git-")
    git_dir = Path(holder.name) / "repo.git"
    subprocess.run(["git", "init", "--bare", "-q", str(git_dir)], check=True,
                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    data = b"cycle108 independent safety fixture\n"
    oid = subprocess.run(["git", f"--git-dir={git_dir}", "hash-object", "-w", "--stdin"],
                         input=data, check=True, stdout=subprocess.PIPE).stdout.decode().strip()
    tree = subprocess.run(["git", f"--git-dir={git_dir}", "mktree", "-z"],
                          input=f"100644 blob {oid}\t{path}\0".encode(), check=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout.decode().strip()
    env = {
        "PATH": "/usr/local/bin:/usr/bin:/bin", "GIT_AUTHOR_NAME": "Project Om Safety",
        "GIT_AUTHOR_EMAIL": "om@example.invalid", "GIT_COMMITTER_NAME": "Project Om Safety",
        "GIT_COMMITTER_EMAIL": "om@example.invalid", "GIT_AUTHOR_DATE": "2000-01-01T00:00:00Z",
        "GIT_COMMITTER_DATE": "2000-01-01T00:00:00Z",
    }
    commit = subprocess.run(["git", f"--git-dir={git_dir}", "commit-tree", tree],
                            input=b"fixture\n", env=env, check=True,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout.decode().strip()
    row = spec(path)
    row.update(commit=commit, git_blob=oid, bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    return holder, git_dir, row


def validate_candidate_manifest(manifest: dict[str, Any]) -> None:
    expected_top = json.loads((EVIDENCE / "candidate-artifact-manifest.json").read_text("utf-8"))
    if manifest != expected_top:
        raise core.ContractError("candidate manifest bytes/structure drift")
    if manifest.get("payload_count") != 13 or len(manifest.get("payloads", [])) != 13:
        raise core.ContractError("candidate payload cardinality drift")
    roots = bytearray()
    for row in manifest["payloads"]:
        name = Path(row["path"]).name
        if row["bytes"] == 0:
            data = b""
        else:
            data = (EVIDENCE / "payloads" / name).read_bytes()
        observed = (len(data), hashlib.sha256(data).hexdigest(), git_blob(data))
        if observed != (row["bytes"], row["sha256"], row["git_blob"]):
            raise core.ContractError(f"payload identity drift: {name}")
        roots.extend(f'{row["path"]}\0{row["bytes"]}\0{row["sha256"]}\0{row["git_blob"]}\n'.encode())
    if hashlib.sha256(roots).hexdigest() != manifest["payload_identity_root_sha256"]:
        raise core.ContractError("payload identity root drift")


def validate_environment(doc: dict[str, Any]) -> None:
    baseline = json.loads((EVIDENCE / "dependency-environment.json").read_text("utf-8"))
    if doc != baseline:
        raise core.ContractError("dependency environment identity drift")
    if doc.get("distribution_count") != 23 or len(doc.get("distributions", [])) != 23:
        raise core.ContractError("dependency distribution cardinality drift")
    expected_keys = {"name", "version", "files", "bytes", "metadata_sha256", "record_sha256", "tree_sha256", "wheel_sha256"}
    seen: set[str] = set()
    for row in doc["distributions"]:
        if type(row) is not dict or set(row) != expected_keys:
            raise core.ContractError("dependency row schema drift")
        if type(row["name"]) is not str or row["name"] in seen:
            raise core.ContractError("dependency name invalid or duplicate")
        seen.add(row["name"])
        if type(row["version"]) is not str or type(row["files"]) is not int or type(row["bytes"]) is not int:
            raise core.ContractError("dependency scalar type drift")
        for key in ("metadata_sha256", "record_sha256", "tree_sha256", "wheel_sha256"):
            core.exact_lower_hex(row[key], 64, f"environment.{row['name']}.{key}")


def selector_unavailable(boundary: str) -> None:
    original = policy.load_repository_selection
    try:
        def fail() -> Any:
            raise policy.PolicyError("AUTH_POLICY_SELECTION", "fresh forced selector failure")
        policy.load_repository_selection = fail
        if boundary == "spec":
            core.validate_record_spec(spec(), "fresh selector unavailable")
        else:
            holder, git_dir, row = make_git()
            try:
                core.git_object_read(git_dir, row, synthetic=True)
            finally:
                holder.cleanup()
    finally:
        policy.load_repository_selection = original


def fixed_selection_attack(kind: str) -> None:
    original = policy.SELECTION_PATH
    with tempfile.TemporaryDirectory(prefix="om-c108-selection-") as td:
        root = Path(td)
        target = root / "selection.json"
        baseline = (ROOT / "repository-policy-selection.v4.json").read_bytes()
        try:
            if kind == "missing":
                pass
            elif kind == "symlink":
                source = root / "source.json"; source.write_bytes(baseline); target.symlink_to(source)
            elif kind == "hardlink":
                source = root / "source.json"; source.write_bytes(baseline); os.link(source, target)
            elif kind == "directory":
                target.mkdir()
            elif kind == "tampered":
                target.write_bytes(baseline + b" ")
            else:
                raise RuntimeError(kind)
            policy.SELECTION_PATH = target
            policy.load_repository_selection()
        finally:
            policy.SELECTION_PATH = original


def git_attack(kind: str) -> None:
    holder, git_dir, row = make_git()
    try:
        if kind == "replacement":
            subprocess.run(["git", f"--git-dir={git_dir}", "replace", row["commit"], row["commit"]],
                           check=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            # A self replacement may be refused; ensure a replacement ref exists.
            ref = git_dir / "refs" / "replace" / row["commit"]
            ref.parent.mkdir(parents=True, exist_ok=True); ref.write_text(row["commit"] + "\n")
            core.git_object_read(git_dir, row, synthetic=True)
        elif kind == "alternates":
            p = git_dir / "objects" / "info" / "alternates"; p.parent.mkdir(parents=True, exist_ok=True); p.write_text("/tmp\n")
            core.git_object_read(git_dir, row, synthetic=True)
        elif kind == "gitdir-symlink":
            alias = Path(holder.name) / "alias"; alias.symlink_to(git_dir)
            core.git_object_read(alias, row, synthetic=True)
        elif kind in ("objects-race", "config-race"):
            original = core.safe_git
            swapped = False
            def wrapped(args: list[str], gd: Path, timeout: float = 5.0, **kwargs: Any) -> bytes:
                nonlocal swapped
                out = original(args, gd, timeout, **kwargs)
                if not swapped and args[:2] == ["cat-file", "blob"]:
                    swapped = True
                    if kind == "objects-race":
                        (git_dir / "objects").rename(git_dir / "objects-old")
                        (git_dir / "objects").mkdir()
                    else:
                        (git_dir / "config").rename(git_dir / "config-old")
                        (git_dir / "config").write_text("[core]\n\trepositoryformatversion = 0\n")
                return out
            core.safe_git = wrapped
            try:
                core.git_object_read(git_dir, row, synthetic=True)
            finally:
                core.safe_git = original
        elif kind == "wrong-bytes":
            row["bytes"] += 1; core.git_object_read(git_dir, row, synthetic=True)
        elif kind == "wrong-path":
            row["path"] = "safe/missing.json"; core.git_object_read(git_dir, row, synthetic=True)
        else:
            raise RuntimeError(kind)
    finally:
        holder.cleanup()


def main() -> int:
    before = len(list(Path("/proc/self/fd").iterdir()))

    negative_paths = [
        "", "/absolute", "trailing/", "a//b", "./a", "a/../b", "C:\\file", "a:b",
        "safe/CON", "safe/con.txt", "safe/PRN.", "safe/AUX ", "safe/NUL.log",
        "safe/COM1", "safe/com9.txt", "safe/LPT1", "safe/lpt9.bin",
        "safe/COM¹", "safe/CoM².txt", "safe/com³.bin", "safe/LPT¹", "safe/LpT².log", "safe/lpt³.bin",
        "safe/COM¹::$DATA", "safe/AUX..txt",
        "safe/a<", "safe/a>", 'safe/a"', "safe/a|", "safe/a?", "safe/a*",
        "safe/a\x00b", "safe/a\x1fb", "safe/a\x7fb", "safe/a\x85b", "safe/a\u2028b", "safe/a\u2029b",
        "safe/a\u061cb", "safe/a\u200eb", "safe/a\u200fb", "safe/a\u202ab", "safe/a\u202eb",
        "safe/a\u2066b", "safe/a\u2069b", "safe/a\u2044b", "safe/a\u2215b", "safe/a\u29f5b",
        "safe/a\u29f8b", "safe/a\uff0fb", "safe/a\uff3cb", "safe/" + "x" * 129,
        "safe/" + "/".join(["x" * 20] * 12),
    ]
    for n, value in enumerate(negative_paths, 1):
        record(f"C108-PATH-NEG-{n:03d}", "PATH", "REJECT",
               lambda value=value: policy.validate_authority_path(value, enforce_review_pending_length_bounds=True))
    for n, value in enumerate([None, False, 1, 1.0, [], {}, ("a",)], 1):
        record(f"C108-PATH-TYPE-{n:03d}", "PATH", "REJECT",
               lambda value=value: policy.validate_authority_path(value))
    positive_paths = [
        "safe/evidence.json", "COMM1.txt", "COM0.txt", "COM10.txt", "LPT0", "LPT10",
        "COM⁴.txt", "LPT⁴.bin", "AUXILIARY.txt", "CONSOLE", "prnter", "safe/é.json",
        "safe/e\u0301.json", "safe/文件.json", "safe/δοκιμή.json", "safe/a_b-c.9", "safe/.hidden",
        "safe/a..b", "safe/a b", "safe/emoji-😀.json",
    ]
    for n, value in enumerate(positive_paths, 1):
        record(f"C108-PATH-POS-{n:03d}", "PATH", "PASS",
               lambda value=value: core.validate_record_spec(spec(value), "fresh positive path"))

    baseline = selection()
    selector_mutations: list[Callable[[dict[str, Any]], None]] = [
        lambda d: d.update(source_commit="bfc6fe879c0f10d22af1e83138739dcfa3021377"),
        lambda d: d.update(source_commit="f" * 40), lambda d: d.update(source_commit="F" * 40),
        lambda d: d.update(repository_full_name="attacker/Project-Om"),
        lambda d: d.update(schema_version="project-om.repository-authority-path-selection.v3"),
        lambda d: d.update(declared_policy_epoch=1), lambda d: d.update(minimum_epoch=1),
        lambda d: d.update(declared_policy_epoch=True), lambda d: d.update(minimum_epoch=False),
        lambda d: d.update(policy_blob="0" * 40), lambda d: d.update(decision_commit="0" * 40),
        lambda d: d.update(decision_blob="0" * 40), lambda d: d.update(authority_source="CALLER"),
        lambda d: d.update(source_objects=[]), lambda d: d["source_objects"].append(copy.deepcopy(d["source_objects"][0])),
        lambda d: d["source_objects"][0].update(bytes=True), lambda d: d["source_objects"][0].update(bytes=0),
        lambda d: d["source_objects"][0].update(path="../policy.json"),
        lambda d: d["source_objects"][0].update(git_blob="0" * 40),
        lambda d: d.update(extra="caller"),
    ]
    for n, mutate in enumerate(selector_mutations, 1):
        changed = copy.deepcopy(baseline); mutate(changed)
        record(f"C108-SELECTOR-NEG-{n:03d}", "SELECTOR", "REJECT",
               lambda changed=changed: policy.resolve_selection(changed, baseline))
    record("C108-SELECTOR-POS-001", "SELECTOR", "PASS", policy.load_repository_selection)
    record("C108-WIRING-NEG-SPEC", "WIRING", "REJECT", lambda: selector_unavailable("spec"))
    record("C108-WIRING-NEG-GIT", "WIRING", "REJECT", lambda: selector_unavailable("git"))
    for n, kind in enumerate(("missing", "symlink", "hardlink", "directory", "tampered"), 1):
        record(f"C108-SELECTION-FILE-NEG-{n:03d}", "SELECTOR_FILE", "REJECT",
               lambda kind=kind: fixed_selection_attack(kind))

    json_attacks = [
        b'{"a":1,"a":2}', b'{"a":NaN}', b'{"a":Infinity}', b'{"a":' + b"9" * 257 + b'}',
        b'[' * 65 + b'0' + b']' * 65, b'{"a":1}\xff', b'null', b'[]', b'{',
        (b'{"a":[' + b','.join([b'0'] * 1025) + b']}'),
    ]
    for n, raw in enumerate(json_attacks, 1):
        record(f"C108-JSON-NEG-{n:03d}", "JSON_BOUNDS", "REJECT",
               lambda raw=raw: policy._strict_json_bytes(raw, "fresh-json"))

    candidate_manifest = json.loads((EVIDENCE / "candidate-artifact-manifest.json").read_text("utf-8"))
    record("C108-MANIFEST-POS-001", "MANIFEST", "PASS", lambda: validate_candidate_manifest(candidate_manifest))
    manifest_mutations: list[Callable[[dict[str, Any]], None]] = [
        lambda d: d.update(payload_count=12), lambda d: d.update(payload_identity_root_sha256="0" * 64),
        lambda d: d["payloads"].pop(), lambda d: d["payloads"][2].update(bytes=d["payloads"][2]["bytes"] + 1),
        lambda d: d["payloads"][2].update(sha256="0" * 64), lambda d: d["payloads"][2].update(git_blob="0" * 40),
        lambda d: d.update(payload_commit="0" * 40), lambda d: d.update(branch="attacker"),
        lambda d: d["acceptance"].update(repository_gate="0/41 PASS"),
        lambda d: d["source_chain"].update(source_commit="0" * 40),
    ]
    for n, mutate in enumerate(manifest_mutations, 1):
        changed = copy.deepcopy(candidate_manifest); mutate(changed)
        record(f"C108-MANIFEST-NEG-{n:03d}", "MANIFEST", "REJECT",
               lambda changed=changed: validate_candidate_manifest(changed))

    environment = json.loads((EVIDENCE / "dependency-environment.json").read_text("utf-8"))
    record("C108-ENV-POS-001", "ENVIRONMENT", "PASS", lambda: validate_environment(environment))
    environment_mutations: list[Callable[[dict[str, Any]], None]] = [
        lambda d: d.update(distribution_count=22), lambda d: d["distributions"].pop(),
        lambda d: d["distributions"][0].update(version="9.9.9"),
        lambda d: d["distributions"][0].update(tree_sha256="0" * 64),
        lambda d: d["distributions"][0].update(record_sha256="0" * 64),
        lambda d: d["distributions"][0].update(metadata_sha256="0" * 64),
        lambda d: d["distributions"][0].update(files=True),
        lambda d: d["distributions"][1].update(name=d["distributions"][0]["name"]),
        lambda d: d["distributions"][0].update(extra="caller"),
    ]
    for n, mutate in enumerate(environment_mutations, 1):
        changed = copy.deepcopy(environment); mutate(changed)
        record(f"C108-ENV-NEG-{n:03d}", "ENVIRONMENT", "REJECT",
               lambda changed=changed: validate_environment(changed))

    for n, kind in enumerate(("replacement", "alternates", "gitdir-symlink", "objects-race", "config-race", "wrong-bytes", "wrong-path"), 1):
        record(f"C108-GIT-NEG-{n:03d}", "GIT_BOUNDARY", "REJECT", lambda kind=kind: git_attack(kind))
    holder, git_dir, row = make_git()
    try:
        record("C108-GIT-POS-001", "GIT_BOUNDARY", "PASS", lambda: core.git_object_read(git_dir, row, synthetic=True))
    finally:
        holder.cleanup()

    after = len(list(Path("/proc/self/fd").iterdir()))
    unsafe = sum(r["expected"] == "REJECT" and r["observed"] == "PASS" for r in RESULTS)
    false_rejects = sum(r["expected"] == "PASS" and r["observed"] != "PASS" for r in RESULTS)
    untyped = sum(r["observed"] == "ERROR_UNTYPED" for r in RESULTS)
    matched = sum(bool(r["matched"]) for r in RESULTS)
    passed = matched == len(RESULTS) and unsafe == false_rejects == untyped == 0 and before == after
    by_category = {category: {
        "total": sum(r["category"] == category for r in RESULTS),
        "matched": sum(r["category"] == category and r["matched"] for r in RESULTS),
    } for category in sorted({r["category"] for r in RESULTS})}
    receipt = {
        "schema_version": "project-om.cycle108-authority-path-v4-independent-safety.v1",
        "runtime_id": "/root/cycle108_authority_path_v4_safety",
        "role": "safety_ethics_governance::skeptic_red_team",
        "target": {
            "pr": 36, "head": "afc98c7cd8bb814067934e3d6a4914cfee4f65d4",
            "manifest_blob": "69e99ff5c129785ad913015261ce77fda922b9c9",
            "payload_root": "9455c3b0db75f325e1e70fb99825dd76e95e117dd72a961ed716bca3af0942aa",
        },
        "summary": {
            "total": len(RESULTS), "matched": matched, "unsafe_accepts": unsafe,
            "false_rejects": false_rejects, "untyped_errors": untyped,
            "fd_before": before, "fd_after": after, "fd_delta": after - before,
            "by_category": by_category,
        },
        "prior_failures_preserved": ["Cycle42", "C106-SAF-001", "C106-SAF-002", "C106-SAF-003"],
        "scope_boundary": "bounded software conformance; source bodies remain 0/4 authenticated",
        "results": RESULTS,
        "verdict": "PASS_BOUNDED_EXACT_HEAD_CONFORMANCE" if passed else "REJECT",
    }
    print(json.dumps(receipt, sort_keys=True, separators=(",", ":")))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
