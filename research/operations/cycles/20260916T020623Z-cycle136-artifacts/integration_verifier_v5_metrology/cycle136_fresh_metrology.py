from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile


HERE = pathlib.Path("cycle136_v5").resolve()
spec = importlib.util.spec_from_file_location("cycle136_v5_tests_fresh", HERE / "test_manifest_verifier_v5.py")
assert spec and spec.loader
tests = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = tests
spec.loader.exec_module(tests)
V = tests.V


def git(root: pathlib.Path, *args: str, data: bytes | None = None) -> str:
    return subprocess.run(
        ["/usr/bin/git", "-C", str(root), *args],
        input=data,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    ).stdout.decode().strip()


def outcome(fn) -> tuple[str, str]:
    try:
        fn()
    except V.ManifestError as exc:
        return "TYPED_REJECT", str(exc)
    except Exception as exc:  # evidence: distinguish unexpected runtime failures
        return "UNTYPED_ERROR", type(exc).__name__ + ":" + str(exc)
    return "ACCEPT", ""


def mutate(case, edit, reroot=False):
    value = copy.deepcopy(case.doc)
    edit(value)
    raw = case.reroot(value) if reroot else case.encode(value)
    return lambda: V.verify_manifest(raw, case.root)


def make_commit(root: pathlib.Path, tree: str, parents: list[str], message: str) -> str:
    args = ["commit-tree", tree]
    for parent in parents:
        args.extend(["-p", parent])
    args.extend(["-m", message])
    return git(root, *args)


def execute() -> list[dict[str, str]]:
    case = tests.VerifierV5Tests("test_positive_repository_backed_verification")
    case.setUp()
    results: list[dict[str, str]] = []
    try:
        def add(name, expected, fn):
            observed, code = outcome(fn)
            results.append({"name": name, "expected": expected, "observed": observed, "code": code})

        add("positive_fixture", "ACCEPT", lambda: V.verify_manifest(case.raw, case.root))
        add("framing_crlf", "TYPED_REJECT", lambda: V.verify_manifest(case.raw[:-1] + b"\r\n", case.root))
        add("framing_bom", "TYPED_REJECT", lambda: V.verify_manifest(b"\xef\xbb\xbf" + case.raw, case.root))
        add("framing_terminal_tab", "TYPED_REJECT", lambda: V.verify_manifest(case.raw[:-1] + b"\t\n", case.root))
        add("schema_missing_verdict", "TYPED_REJECT", mutate(case, lambda v: v.pop("verdict")))
        add("schema_extra_gate_key", "TYPED_REJECT", mutate(case, lambda v: v["gate_boundaries"].update(extra=False)))
        add("type_float_payload_count", "TYPED_REJECT", mutate(case, lambda v: v.update(payload_count=2.0)))
        add("type_string_payload_bytes", "TYPED_REJECT", mutate(case, lambda v: v["payloads"][0].update(bytes="6")))
        nested_duplicate = case.raw.replace(b'"bytes": 6,', b'"bytes": 6,\n      "bytes": 6,', 1)
        add("duplicate_nested_payload_key", "TYPED_REJECT", lambda: V.verify_manifest(nested_duplicate, case.root))
        add("path_backslash", "TYPED_REJECT", mutate(case, lambda v: v["payloads"][0].update(path="a\\b"), True))
        add("path_drive", "TYPED_REJECT", mutate(case, lambda v: v["payloads"][0].update(path="C:evil"), True))
        add("path_empty_segment", "TYPED_REJECT", mutate(case, lambda v: v["payloads"][0].update(path="a//b"), True))
        add("path_self_manifest", "TYPED_REJECT", mutate(case, lambda v: v["payloads"][0].update(path=V.MANIFEST_PATH), True))
        add("set_extra_declared", "TYPED_REJECT", mutate(case, lambda v: v["payloads"].append({"path": V.PAYLOAD_PREFIX+"extra", "git_blob_sha1":"0"*40, "bytes":0, "sha256":hashlib.sha256(b"").hexdigest()}), True))
        add("commit_missing_object", "TYPED_REJECT", mutate(case, lambda v: v.update(payload_commit="1"*40)))
        add("tree_wrong_value", "TYPED_REJECT", mutate(case, lambda v: v.update(payload_tree="2"*40)))
        add("parent_wrong_value", "TYPED_REJECT", mutate(case, lambda v: v.update(rejected_parent_commit="3"*40)))
        add("root_uppercase_hex", "TYPED_REJECT", mutate(case, lambda v: v.update(payload_root_sha256=v["payload_root_sha256"].upper())))
        add("gate_bodies_changed", "TYPED_REJECT", mutate(case, lambda v: v["gate_boundaries"].update(authenticated_external_bodies="1/4")))
        add("gate_promotions_bool", "TYPED_REJECT", mutate(case, lambda v: v["gate_boundaries"].update(promotions=False)))
        add("gate_merged_true", "TYPED_REJECT", mutate(case, lambda v: v["gate_boundaries"].update(merged=True)))
        add("gate_certification_true", "TYPED_REJECT", mutate(case, lambda v: v["gate_boundaries"].update(scientific_or_physical_certification=True)))

        head = git(case.root, "rev-parse", "HEAD")
        payload = git(case.root, "rev-parse", "HEAD^1")
        head_tree = git(case.root, "rev-parse", "HEAD^{tree}")
        alternate = make_commit(case.root, head_tree, [payload], "alternate metadata")
        git(case.root, "update-ref", "HEAD", alternate)
        add("publication_alternate_commit_metadata", "ACCEPT_EQUIVALENT_CONTENT", lambda: V.verify_manifest(case.raw, case.root))
        git(case.root, "update-ref", "HEAD", head)

        second_parent = make_commit(case.root, head_tree, [], "independent parent")
        merge = make_commit(case.root, head_tree, [payload, second_parent], "merge publication")
        git(case.root, "update-ref", "HEAD", merge)
        add("publication_second_parent", "TYPED_REJECT", lambda: V.verify_manifest(case.raw, case.root))
        git(case.root, "update-ref", "HEAD", head)

        git(case.root, "update-index", "--chmod=+x", V.MANIFEST_PATH)
        executable_tree = git(case.root, "write-tree")
        executable_head = make_commit(case.root, executable_tree, [payload], "executable manifest")
        git(case.root, "update-ref", "HEAD", executable_head)
        add("publication_manifest_mode_100755", "ACCEPT_EQUIVALENT_CONTENT", lambda: V.verify_manifest(case.raw, case.root))
        git(case.root, "update-ref", "HEAD", head)
        git(case.root, "reset", "-q", "HEAD", "--", V.MANIFEST_PATH)

        with tempfile.TemporaryDirectory() as temp:
            outer = pathlib.Path(temp)
            real_parent = outer / "real"
            real_parent.mkdir()
            relocated = real_parent / "repo"
            shutil.copytree(case.root, relocated)
            link_parent = outer / "linked"
            link_parent.symlink_to(real_parent, target_is_directory=True)
            add("repository_symlink_ancestor", "ACCEPT_EQUIVALENT_OBJECT_GRAPH", lambda: V.verify_manifest(case.raw, link_parent / "repo"))

        old_git_dir = os.environ.get("GIT_DIR")
        with tempfile.TemporaryDirectory() as temp:
            empty_root = pathlib.Path(temp)
            os.environ["GIT_DIR"] = str((case.root / ".git").resolve())
            add("repository_root_overridden_by_git_dir", "TYPED_REJECT", lambda: V.verify_manifest(case.raw, empty_root))
        if old_git_dir is None:
            os.environ.pop("GIT_DIR", None)
        else:
            os.environ["GIT_DIR"] = old_git_dir

        return results
    finally:
        case.tearDown()


if __name__ == "__main__":
    print(json.dumps(execute(), indent=2, sort_keys=True))
