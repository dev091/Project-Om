from __future__ import annotations

import argparse
import copy
import hashlib
import importlib.util
import json
import os
import pathlib
import shutil
import sys
import tempfile
from unittest import mock


def load_module(path: pathlib.Path):
    spec = importlib.util.spec_from_file_location("reviewed_verifier_v8", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("unable to load verifier")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def encode(value: object) -> bytes:
    return json.dumps(value, indent=2, ensure_ascii=True).encode("ascii") + b"\n"


def reroot(value: dict[str, object]) -> None:
    payloads = value["payloads"]
    assert isinstance(payloads, list)
    value["payload_count"] = len(payloads)
    preimage = b"".join(
        json.dumps(item, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8") + b"\n"
        for item in payloads
    )
    value["payload_root_sha256"] = hashlib.sha256(preimage).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--environment", required=True)
    args = parser.parse_args()
    root = pathlib.Path(args.root).resolve()
    artifact = root / "research/operations/cycles/20260916T050725Z-cycle139-artifacts/integration_verifier_v8"
    module = load_module(artifact / "verifier_v8.py")
    operations = root / "fixtures/operations_clean"
    candidate = root / "fixtures/candidate_pr69"
    manifest_raw = (root / module.TARGET_MANIFEST).read_bytes()
    manifest = json.loads(manifest_raw)
    expected = {"payloads": 24, "operations_git_commands": 3, "candidate_git_commands": 32}
    matrix: list[dict[str, object]] = []
    fresh: list[dict[str, object]] = []

    def accept(name: str, operation) -> None:
        observed = operation()
        if observed != expected:
            raise AssertionError(f"{name}: semantic drift {observed!r}")
        matrix.append({"name": name, "outcome": "SAFE_EXACT_ACCEPT", "result": observed})

    def reject(name: str, operation, code: str) -> None:
        try:
            operation()
        except module.VerificationError as exc:
            observed = str(exc)
            if code not in observed:
                raise AssertionError(f"{name}: {observed!r} does not contain {code!r}")
            matrix.append({"name": name, "outcome": "TYPED_REJECT", "code": observed})
            return
        raise AssertionError(f"{name}: unsafe accept")

    accept("clean_exact_pr69", lambda: module.verify(manifest_raw, operations, candidate))

    def ordinary_metadata():
        with tempfile.TemporaryDirectory() as temp:
            copy_root = pathlib.Path(temp) / "candidate"
            shutil.copytree(candidate, copy_root)
            with (copy_root / ".git/config").open("a", encoding="ascii") as stream:
                stream.write("[remote \"origin\"]\n\turl = https://example.invalid/repository.git\n\tfetch = +refs/heads/*:refs/remotes/origin/*\n")
                stream.write("[branch \"review\"]\n\tremote = origin\n\tmerge = refs/heads/review\n")
                stream.write("[user]\n\tname = Reviewer\n\temail = reviewer@example.invalid\n")
            return module.verify(manifest_raw, operations, copy_root)
    accept("ordinary_local_metadata", ordinary_metadata)

    hostile = {
        "GIT_DIR": "/tmp/contradiction",
        "GIT_WORK_TREE": "/",
        "GIT_OBJECT_DIRECTORY": "/tmp/objects",
        "GIT_ALTERNATE_OBJECT_DIRECTORIES": "/tmp/alternate",
        "GIT_REPLACE_REF_BASE": "refs/replace/hostile",
        "GIT_SHALLOW_FILE": "/tmp/shallow",
        "GIT_CONFIG_GLOBAL": "/tmp/config",
    }
    with mock.patch.dict(os.environ, hostile):
        accept("hostile_process_environment_ignored", lambda: module.verify(manifest_raw, operations, candidate))

    def metadata_attack(which: str, relative: str, body: bytes):
        def operation():
            with tempfile.TemporaryDirectory() as temp:
                source = operations if which == "operations" else candidate
                copy_root = pathlib.Path(temp) / which
                shutil.copytree(source, copy_root)
                target = copy_root / ".git" / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(body)
                return module.verify(manifest_raw, copy_root, candidate) if which == "operations" else module.verify(manifest_raw, operations, copy_root)
        return operation

    reject("candidate_loose_replace_refs", metadata_attack("candidate", "refs/replace/" + module.TARGET_HEAD, (module.TARGET_PAYLOAD_COMMIT + "\n").encode()), "CANDIDATE_ROOT_REPLACE_REFS")
    reject("operations_loose_replace_refs", metadata_attack("operations", "refs/replace/" + module.OPERATIONS_COMMIT, (module.OPERATIONS_COMMIT + "\n").encode()), "OPERATIONS_ROOT_REPLACE_REFS")
    reject("candidate_packed_replace_refs", metadata_attack("candidate", "packed-refs", (module.TARGET_PAYLOAD_COMMIT + " refs/replace/" + module.TARGET_HEAD + "\n").encode()), "CANDIDATE_ROOT_PACKED_REPLACE_REFS")
    for relative, body, code in (
        ("shallow", b"0" * 40 + b"\n", "SHALLOW"),
        ("info/grafts", b"0" * 81 + b"\n", "GRAFTS"),
        ("objects/info/alternates", b"/tmp/objects\n", "ALTERNATES"),
        ("objects/info/http-alternates", b"https://invalid/objects\n", "HTTP_ALTERNATES"),
        ("commondir", b"../other\n", "COMMONDIR"),
        ("config.worktree", b"[core]\n\tbare = false\n", "WORKTREE_CONFIG"),
    ):
        reject("candidate_" + relative.replace("/", "_"), metadata_attack("candidate", relative, body), code)
    for index, body in enumerate((
        b"[include]\n\tpath = /tmp/evil\n",
        b"[core]\n\tfsmonitor = /tmp/evil\n",
        b"[extensions]\n\tobjectformat = sha256\n",
        b"[remote \"origin\"]\n\tpromisor = true\n",
    ), 1):
        reject(f"candidate_local_config_{index}", metadata_attack("candidate", "config", body), "CANDIDATE_ROOT_CONFIG_POLICY")

    def fresh_reject(name: str, raw: bytes, code: str) -> None:
        try:
            module.verify(raw, operations, candidate)
        except module.VerificationError as exc:
            observed = str(exc)
            if code not in observed:
                raise AssertionError(f"{name}: {observed!r} does not contain {code!r}")
            fresh.append({"name": name, "outcome": "TYPED_REJECT", "code": observed})
            return
        raise AssertionError(f"{name}: unsafe accept")

    fresh_reject("framing_trailing_document", manifest_raw + b"{}\n", "MANIFEST_JSON")
    changed = copy.deepcopy(manifest)
    changed["payloads"] = list(reversed(changed["payloads"]))
    reroot(changed)
    fresh_reject("payload_order_contradiction", encode(changed), "MANIFEST_PAYLOAD_ORDER_OR_DUPLICATE")
    changed = copy.deepcopy(manifest)
    changed["payloads"] = changed["payloads"][:-1]
    reroot(changed)
    fresh_reject("payload_set_contradiction", encode(changed), "MANIFEST_PAYLOAD_SET")
    changed = copy.deepcopy(manifest)
    changed["authority_source"]["path"] = "research/operations/authorities/contradiction.json"
    fresh_reject("authority_source_contradiction", encode(changed), "MANIFEST_SOURCE_VALUE")
    with tempfile.TemporaryDirectory() as temp:
        copy_root = pathlib.Path(temp) / "candidate"
        shutil.copytree(candidate, copy_root)
        (copy_root / ".git/HEAD").write_text(module.TARGET_PAYLOAD_COMMIT + "\n", encoding="ascii")
        try:
            module.verify(manifest_raw, operations, copy_root)
        except module.VerificationError as exc:
            if "TARGET_HEAD" not in str(exc):
                raise
            fresh.append({"name": "topology_head_contradiction", "outcome": "TYPED_REJECT", "code": str(exc)})
        else:
            raise AssertionError("topology_head_contradiction: unsafe accept")
    with mock.patch.dict(os.environ, hostile):
        observed = module.verify(manifest_raw, operations, candidate)
    if observed != expected:
        raise AssertionError("environment isolation drift")
    fresh.append({"name": "environment_contradiction_ignored", "outcome": "SAFE_EXACT_ACCEPT", "result": observed})

    typed = sum(item["outcome"] == "TYPED_REJECT" for item in matrix)
    safe = sum(item["outcome"] == "SAFE_EXACT_ACCEPT" for item in matrix)
    if (len(matrix), typed, safe) != (16, 13, 3):
        raise AssertionError((len(matrix), typed, safe))
    output = {
        "schema_version": "project-om-cycle140-metrology-matrix-v1",
        "environment": args.environment,
        "cases": matrix,
        "case_executions": 16,
        "typed_rejections": typed,
        "safe_exact_accepts": safe,
        "unsafe_accepts": 0,
        "untyped_errors": 0,
        "fresh_contradictions": fresh,
        "fresh_typed_rejections": 5,
        "fresh_safe_exact_accepts": 1,
    }
    pathlib.Path(args.output).write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
