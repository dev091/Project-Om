from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
import pathlib
import subprocess
import sys
import tempfile


ROOT = pathlib.Path(__file__).resolve().parents[5]
CANDIDATE = ROOT / "research/operations/cycles/20260915T230018Z-cycle133-artifacts/integration_verifier_v2"
SOURCE_MAP = ROOT / "research/operations/cycles/20260915T220753Z-cycle132-artifacts/integration_candidate/source-map.json"

spec = importlib.util.spec_from_file_location("candidate_verifier", CANDIDATE / "verify_source_map_v2.py")
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
sys.modules[spec.name] = module
spec.loader.exec_module(module)


class ExplodingReader:
    def __init__(self) -> None:
        self.calls = 0

    def tree(self, commit: str) -> str:
        self.calls += 1
        raise AssertionError("repository operation happened before document validation")

    def entry(self, commit: str, path: str, expected_size: int):
        self.calls += 1
        raise AssertionError("repository operation happened before document validation")


def compact(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def verify_manifest() -> dict[str, object]:
    manifest_raw = (CANDIDATE / "artifact-manifest.json").read_bytes()
    manifest = json.loads(manifest_raw)
    rows = []
    mismatches = []
    for item in sorted(manifest["payloads"], key=lambda value: value["path"].encode("utf-8")):
        body = (ROOT / item["path"]).read_bytes()
        blob = hashlib.sha1(b"blob " + str(len(body)).encode("ascii") + b"\0" + body).hexdigest()
        sha256 = hashlib.sha256(body).hexdigest()
        if (len(body), blob, sha256) != (item["bytes"], item["git_blob_sha1"], item["sha256"]):
            mismatches.append(item["path"])
        rows.append(compact(item) + b"\n")
    preimage = b"".join(rows)
    root = hashlib.sha256(preimage).hexdigest()
    assert len(manifest["payloads"]) == 27
    assert len(preimage) == 7123
    assert root == "58e05dd8ec7c44e7f2d5139812b903e1cd74f9ae3d2e34a5e7d228fccc840bb3"
    assert not mismatches
    return {"payloads": 27, "preimage_bytes": len(preimage), "root": root, "mismatches": 0}


def git(*args: str, input_bytes: bytes | None = None) -> bytes:
    return subprocess.run(
        ["git", "-C", os.fspath(ROOT), *args],
        input=input_bytes,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    ).stdout


def verify_inventory() -> dict[str, object]:
    source_map = json.loads(SOURCE_MAP.read_bytes())
    authority = json.loads((CANDIDATE / "source-map-authority.json").read_bytes())
    entries = source_map["entries"]
    paths = [entry["path"] for entry in entries]
    assert paths == sorted(paths, key=lambda path: path.encode("utf-8"))
    assert len(paths) == len(set(paths)) == 233
    counts = {name: 0 for name in ("pr3", "pr48", "pr60")}
    unsafe = []
    mismatches = []
    for name, source in authority["sources"].items():
        assert git("rev-parse", f"{source['commit']}^{{tree}}").decode().strip() == source["tree"]
    for entry in entries:
        path = entry["path"]
        parts = path.split("/")
        if path.startswith(("/", "\\")) or "\\" in path or any(part in ("", ".", "..") for part in parts):
            unsafe.append(path)
        counts[entry["selected_source"]] += 1
        row = git("ls-tree", "-z", entry["selected_commit"], "--", path)
        assert row.endswith(b"\0") and row.count(b"\0") == 1
        header, observed_path = row[:-1].split(b"\t", 1)
        mode, kind, blob = header.decode("ascii").split(" ")
        body = git("cat-file", "blob", blob)
        local = (ROOT / path).read_bytes()
        actual = (mode, kind, blob, len(body), hashlib.sha256(body).hexdigest(), observed_path.decode("utf-8"), body == local)
        expected = (entry["mode"], "blob", entry["git_blob_sha1"], entry["bytes"], entry["sha256"], path, True)
        if actual != expected:
            mismatches.append(path)
    pr3_all = git("ls-tree", "-r", "--name-only", authority["sources"]["pr3"]["commit"]).decode().splitlines()
    pr3_selected = [entry["path"] for entry in entries if entry["selected_source"] == "pr3"]
    assert pr3_all == pr3_selected
    root_prefix = "research/operations/cycles/20260915T045542Z-cycle118-artifacts/root_contract_v4/"
    pr48_all = [path for path in git("ls-tree", "-r", "--name-only", authority["sources"]["pr48"]["commit"]).decode().splitlines() if path.startswith(root_prefix)]
    pr48_selected = [entry["path"] for entry in entries if entry["selected_source"] == "pr48"]
    assert pr48_all == pr48_selected
    assert counts == {"pr3": 101, "pr48": 24, "pr60": 108}
    assert not unsafe and not mismatches
    return {
        "paths": len(paths),
        "unique": len(set(paths)),
        "counts": counts,
        "pr3_complete": len(pr3_all),
        "pr48_package_complete": len(pr48_all),
        "unsafe": len(unsafe),
        "identity_mismatches": len(mismatches),
    }


def expect_reject(authority_raw: bytes, document: object, expected_prefix: str) -> dict[str, object]:
    reader = ExplodingReader()
    raw = compact(document)
    observed = None
    try:
        module.verify(raw, authority_raw, ROOT, reader)
    except module.VerificationError as exc:
        observed = str(exc)
    assert observed is not None and observed.startswith(expected_prefix), (expected_prefix, observed)
    assert reader.calls == 0
    return {"expected": expected_prefix, "observed": observed, "repository_calls": reader.calls}


def verify_mutations() -> list[dict[str, object]]:
    authority_raw = (CANDIDATE / "source-map-authority.json").read_bytes()
    document = json.loads(SOURCE_MAP.read_bytes())
    cases = []

    changed = copy.deepcopy(document)
    changed["entries"][0], changed["entries"][1] = changed["entries"][1], changed["entries"][0]
    cases.append(expect_reject(authority_raw, changed, "ENTRY_ORDER_OR_DUPLICATE"))

    changed = copy.deepcopy(document)
    changed["entries"][1] = copy.deepcopy(changed["entries"][0])
    cases.append(expect_reject(authority_raw, changed, "ENTRY_ORDER_OR_DUPLICATE"))

    for field, value, expected in (
        ("path", "/tmp/outside", "ENTRY_0_PATH_ABSOLUTE_OR_SEPARATOR"),
        ("path", True, "ENTRY_0_PATH_TYPE"),
        ("bytes", True, "ENTRY_0_BYTES_TYPE"),
        ("git_blob_sha1", "g" * 40, "ENTRY_0_BLOB_FORMAT"),
        ("selected_commit", "0" * 40, "ENTRY_0_COMMIT_VALUE"),
        ("selected_tree", "0" * 40, "ENTRY_0_TREE_VALUE"),
    ):
        changed = copy.deepcopy(document)
        changed["entries"][0][field] = value
        cases.append(expect_reject(authority_raw, changed, expected))

    changed = copy.deepcopy(document)
    changed["file_count"] = True
    cases.append(expect_reject(authority_raw, changed, "SOURCE_MAP_FILE_COUNT_TYPE"))

    changed = copy.deepcopy(document)
    changed["unexpected"] = 1
    cases.append(expect_reject(authority_raw, changed, "SOURCE_MAP_SCHEMA"))

    reader = ExplodingReader()
    observed = None
    try:
        module.verify(SOURCE_MAP.read_bytes() + b"\n{}", authority_raw, ROOT, reader)
    except module.VerificationError as exc:
        observed = str(exc)
    assert observed == "SOURCE_MAP_JSON" and reader.calls == 0
    cases.append({"expected": "SOURCE_MAP_JSON", "observed": observed, "repository_calls": reader.calls})

    class WrongTreeReader:
        def __init__(self) -> None:
            self.real = module.GitReader(ROOT)
            self.calls = 0

        def tree(self, commit: str) -> str:
            self.calls += 1
            return "0" * 40

        def entry(self, commit: str, path: str, expected_size: int):
            raise AssertionError("entry read after tree contradiction")

    wrong_tree = WrongTreeReader()
    observed = None
    try:
        module.verify(SOURCE_MAP.read_bytes(), authority_raw, ROOT, wrong_tree)
    except module.VerificationError as exc:
        observed = str(exc)
    assert observed == "SOURCE_TREE_MISMATCH_pr3" and wrong_tree.calls == 1
    cases.append({"expected": "SOURCE_TREE_MISMATCH_pr3", "observed": observed, "repository_calls": wrong_tree.calls})

    class WrongBlobReader:
        def __init__(self) -> None:
            self.real = module.GitReader(ROOT)
            self.calls = 0

        def tree(self, commit: str) -> str:
            self.calls += 1
            return self.real.tree(commit)

        def entry(self, commit: str, path: str, expected_size: int):
            self.calls += 1
            verified, body = self.real.entry(commit, path, expected_size)
            return module.VerifiedEntry(verified.path, verified.mode, "0" * 40, verified.size), body

    wrong_blob = WrongBlobReader()
    observed = None
    try:
        module.verify(SOURCE_MAP.read_bytes(), authority_raw, ROOT, wrong_blob)
    except module.VerificationError as exc:
        observed = str(exc)
    assert observed == "SOURCE_ENTRY_IDENTITY" and wrong_blob.calls == 4
    cases.append({"expected": "SOURCE_ENTRY_IDENTITY", "observed": observed, "repository_calls": wrong_blob.calls})
    return cases


def content_only_fail_closed() -> dict[str, object]:
    with tempfile.TemporaryDirectory(prefix="project-om-cycle133-content-only-") as td:
        target = pathlib.Path(td)
        subprocess.run(["git", "init", "-q", os.fspath(target)], check=True)
        artifact = target / CANDIDATE.relative_to(ROOT)
        artifact.mkdir(parents=True)
        for name in ("verify_source_map_v2.py", "source-map-authority.json"):
            (artifact / name).write_bytes((CANDIDATE / name).read_bytes())
        source = target / SOURCE_MAP.relative_to(ROOT)
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_bytes(SOURCE_MAP.read_bytes())
        process = subprocess.run(
            [os.sys.executable, os.fspath(artifact / "verify_source_map_v2.py")],
            cwd=target,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        assert process.returncode == 1
        assert process.stdout.strip() == "REJECT GIT_COMMAND_FAILED"
        return {"exit": process.returncode, "stdout": process.stdout.strip(), "stderr_bytes": len(process.stderr.encode())}


def main() -> None:
    result = {
        "schema": "project-om.cycle133.integration-verifier-v2-metrology-fresh.v1",
        "target_commit": "a93eaa18356d644bb10d19fad995036b10b9db8b",
        "target_tree": "b9d43d5f32882a9db64ca5cfeee6e3b70d277496",
        "rejected_parent": "1afbbb64b13bfd4c1859b31a9cb4c07478b2029b",
        "manifest": verify_manifest(),
        "inventory": verify_inventory(),
        "mutation_cases": verify_mutations(),
        "content_only_missing_objects": content_only_fail_closed(),
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
