from __future__ import annotations

import copy
import hashlib
import json
import os
import pathlib
import tempfile
from unittest import mock

from test_manifest_verifier_v5 import VerifierV5Tests, V, run


def one(name, fn):
    try:
        detail = fn()
        return {"name": name, "outcome": "ACCEPT", "detail": detail}
    except V.ManifestError as exc:
        return {"name": name, "outcome": "TYPED_REJECT", "detail": str(exc)}
    except Exception as exc:
        return {"name": name, "outcome": "UNTYPED_ERROR", "detail": type(exc).__name__ + ": " + str(exc)}


def fresh_fixture():
    fixture = VerifierV5Tests("test_positive_repository_backed_verification")
    fixture.setUp()
    return fixture


def baseline():
    fixture = fresh_fixture()
    try:
        return V.verify_manifest(fixture.raw, fixture.root)
    finally:
        fixture.tearDown()


def surrogate_path():
    fixture = fresh_fixture()
    try:
        value = copy.deepcopy(fixture.doc)
        value["payloads"][0]["path"] = "bad\ud800.log"
        raw = json.dumps(value, sort_keys=True, ensure_ascii=True).encode() + b"\n"
        with mock.patch.object(V, "RepositoryReader") as reader:
            try:
                V.verify_manifest(raw, fixture.root)
            finally:
                if reader.called:
                    raise AssertionError("repository callback occurred")
        return "unexpected"
    finally:
        fixture.tearDown()


def alternate_payload(path: str, executable: bool = False):
    fixture = fresh_fixture()
    try:
        base = V.REJECTED_PARENT_COMMIT
        run(fixture.root, "checkout", "-q", "--detach", base)
        target = fixture.root / pathlib.PurePosixPath(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(b"independent safety review\n")
        if executable:
            target.chmod(0o755)
        run(fixture.root, "add", "--", path)
        run(fixture.root, "commit", "-q", "-m", "alternate payload")
        commit = run(fixture.root, "rev-parse", "HEAD")
        tree = run(fixture.root, "rev-parse", "HEAD^{tree}")
        blob = run(fixture.root, "rev-parse", "HEAD:" + path)
        body = target.read_bytes()
        value = copy.deepcopy(fixture.doc)
        value["payload_commit"] = commit
        value["payload_tree"] = tree
        value["payloads"] = [{
            "path": path,
            "git_blob_sha1": blob,
            "bytes": len(body),
            "sha256": hashlib.sha256(body).hexdigest(),
        }]
        raw = fixture.reroot(value)
        manifest = fixture.root / pathlib.PurePosixPath(V.MANIFEST_PATH)
        manifest.parent.mkdir(parents=True, exist_ok=True)
        manifest.write_bytes(raw)
        run(fixture.root, "add", "--", V.MANIFEST_PATH)
        run(fixture.root, "commit", "-q", "-m", "alternate manifest")
        result = V.verify_manifest(raw, fixture.root)
        mode = run(fixture.root, "ls-tree", commit, "--", path).split()[0]
        return {"verification": result, "payload_commit": commit, "mode": mode, "path_repr": repr(path)}
    finally:
        fixture.tearDown()


def alternate_head():
    fixture = fresh_fixture()
    try:
        tree = run(fixture.root, "rev-parse", "HEAD^{tree}")
        alternate = run(fixture.root, "commit-tree", tree, "-p", fixture.commit, "-m", "different publication head")
        run(fixture.root, "checkout", "-q", "--detach", alternate)
        result = V.verify_manifest(fixture.raw, fixture.root)
        return {"verification": result, "alternate_head": alternate}
    finally:
        fixture.tearDown()


def symlinked_parent_root():
    fixture = fresh_fixture()
    alias = tempfile.TemporaryDirectory()
    try:
        via = pathlib.Path(alias.name) / "via"
        via.symlink_to(fixture.root.parent, target_is_directory=True)
        aliased_root = via / fixture.root.name
        result = V.verify_manifest(fixture.raw, aliased_root)
        return {"verification": result, "alias": os.fspath(aliased_root)}
    finally:
        alias.cleanup()
        fixture.tearDown()


def main():
    prefix = V.PAYLOAD_PREFIX
    cases = [
        one("baseline_positive", baseline),
        one("lone_surrogate_path", surrogate_path),
        one("alternate_unpinned_payload_commit", lambda: alternate_payload(prefix + "alternate.log")),
        one("newline_control_path", lambda: alternate_payload(prefix + "line\nbreak.log")),
        one("tab_control_path", lambda: alternate_payload(prefix + "tab\tbreak.log")),
        one("del_control_path", lambda: alternate_payload(prefix + "del\x7fbreak.log")),
        one("trailing_space_path", lambda: alternate_payload(prefix + "trailing-space.log ")),
        one("executable_mode_unbound", lambda: alternate_payload(prefix + "executable.log", True)),
        one("alternate_unpinned_publication_head", alternate_head),
        one("symlinked_parent_component_root", symlinked_parent_root),
    ]
    print(json.dumps(cases, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

