#!/usr/bin/env python3
"""Independent bounded adversarial review for the immutable Cycle 100 v5 loader."""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path
from typing import Callable


EXPECTED_CANDIDATE = {
    "bytes": 52439,
    "git_blob": "53b9b1d0c9cab4b26b44185d8160b48a4c126e60",
    "sha256": "6023cf9965b71bc151486cb38a4a52a598b2adca5add7a2dd7db03840c296c07",
}


def git_blob(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def identity(path: Path) -> dict[str, object]:
    data = path.read_bytes()
    return {
        "bytes": len(data),
        "git_blob": git_blob(data),
        "path": path.name,
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def load_candidate(path: Path):
    observed = identity(path)
    for key, expected in EXPECTED_CANDIDATE.items():
        if observed[key] != expected:
            raise RuntimeError(f"candidate identity mismatch for {key}")
    spec = importlib.util.spec_from_file_location("authority_join_v5_candidate", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot create candidate module spec")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, observed


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit("usage: fresh_harness.py PATH_TO_VALIDATE_AUTHORITY_JOIN_V5")
    candidate_path = Path(sys.argv[1]).resolve()
    candidate, candidate_identity = load_candidate(candidate_path)
    results: list[dict[str, object]] = []

    def record(case_id: str, expected: str, fn: Callable[[], None]) -> None:
        observed = "PASS"
        diagnostic = None
        try:
            fn()
        except candidate.ContractError as exc:
            observed = "REJECT"
            diagnostic = f"{type(exc).__name__}: {exc}"
        except Exception as exc:
            observed = "ERROR_UNTYPED"
            diagnostic = f"{type(exc).__name__}: {exc}"
        results.append({
            "case_id": case_id,
            "diagnostic": diagnostic,
            "expected": expected,
            "matched": observed == expected,
            "observed": observed,
        })

    template = {
        "record_id": "SYNTHETIC",
        "commit": "a" * 40,
        "path": "nested/fixture.json",
        "mode": "100644",
        "object_type": "blob",
        "git_blob": "b" * 40,
        "bytes": 1,
        "sha256": "c" * 64,
        "namespace": "SYNTHETIC_TEST_ONLY",
    }

    def path_case(path: str) -> None:
        candidate.validate_record_spec(dict(template, path=path), "fresh path")

    record("FRESH-PATH-CTRL-001-NFC", "PASS", lambda: path_case("unicode/évidence/水.json"))
    record(
        "FRESH-PATH-CTRL-002-NFD",
        "PASS",
        lambda: path_case(unicodedata.normalize("NFD", "unicode/évidence/水.json")),
    )
    record("FRESH-PATH-CTRL-003-C1-NEL", "PASS", lambda: path_case("unicode/nel\u0085name.json"))
    record("FRESH-PATH-CTRL-004-BIDI-RLO", "PASS", lambda: path_case("unicode/rlo\u202ename.json"))
    record("FRESH-PATH-001-WINDOWS-DRIVE-RELATIVE", "REJECT", lambda: path_case("C:fixture.json"))
    record("FRESH-PATH-002-EMPTY", "REJECT", lambda: path_case(""))
    record("FRESH-PATH-003-DOUBLE-SLASH", "REJECT", lambda: path_case("a//b"))

    def json_bytes(data: bytes):
        with tempfile.TemporaryDirectory(prefix="om-c100-independent-json-") as root:
            path = Path(root) / "input.json"
            path.write_bytes(data)
            return candidate.load_json(path)

    record("FRESH-JSON-CTRL-001-CANONICAL", "PASS", lambda: json_bytes(b'{"value":1}'))
    moderate: object = "leaf"
    for _ in range(64):
        moderate = {"node": moderate}
    record(
        "FRESH-JSON-CTRL-002-DEPTH-64",
        "PASS",
        lambda: json_bytes(json.dumps(moderate, separators=(",", ":")).encode("utf-8")),
    )
    record(
        "FRESH-JSON-001-DUPLICATE",
        "REJECT",
        lambda: json_bytes(b'{"value":1,"value":2}'),
    )
    record(
        "FRESH-JSON-002-DEPTH-20000",
        "REJECT",
        lambda: json_bytes(("[" * 20000 + "0" + "]" * 20000).encode("ascii")),
    )
    record(
        "FRESH-JSON-003-OVERSIZED-WIDTH",
        "REJECT",
        lambda: json_bytes(b'{"value":"' + (b"x" * 2_000_000) + b'"}'),
    )
    record("FRESH-JSON-004-NAN", "REJECT", lambda: json_bytes(b'{"value":NaN}'))
    record("FRESH-JSON-005-INFINITY", "REJECT", lambda: json_bytes(b'{"value":Infinity}'))
    record(
        "FRESH-JSON-006-LARGE-INTEGER-TYPED",
        "REJECT",
        lambda: json_bytes(b'{"value":' + (b"1" * 5000) + b'}'),
    )

    record(
        "FRESH-SCHEMA-001-HETEROGENEOUS-KEY",
        "REJECT",
        lambda: candidate.obj({1: "x", "unknown": "y"}, {"expected"}, "fresh mixed"),
    )
    record(
        "FRESH-SCHEMA-002-UNKNOWN-KEY",
        "REJECT",
        lambda: candidate.obj({"expected": 1, "unknown": 2}, {"expected"}, "fresh unknown"),
    )

    def stable_diagnostic() -> None:
        diagnostics = []
        for value in (
            {"z": 1, "a": 2, "expected": 3},
            {"a": 2, "expected": 3, "z": 1},
        ):
            try:
                candidate.obj(value, {"expected"}, "stable")
            except candidate.ContractError as exc:
                diagnostics.append(str(exc))
        if len(diagnostics) != 2 or diagnostics[0] != diagnostics[1]:
            raise RuntimeError("schema diagnostic ordering drift")

    record("FRESH-SCHEMA-CTRL-001-STABLE-ORDER", "PASS", stable_diagnostic)

    def normal_git() -> None:
        td, git_dir, spec, _ = candidate.make_synthetic_git()
        try:
            candidate.git_object_read(git_dir, spec, synthetic=True)
        finally:
            td.cleanup()

    record("FRESH-GIT-CTRL-001-NORMAL-BARE", "PASS", normal_git)

    def parent_symlink() -> None:
        td, git_dir, spec, _ = candidate.make_synthetic_git()
        try:
            alias = Path(td.name) / "alias"
            alias.symlink_to(Path(td.name), target_is_directory=True)
            candidate.git_object_read(alias / git_dir.relative_to(td.name), spec, synthetic=True)
        finally:
            td.cleanup()

    record("FRESH-GIT-001-PARENT-SYMLINK", "REJECT", parent_symlink)

    def replace_ref() -> None:
        td, git_dir, spec, meta = candidate.make_synthetic_git()
        try:
            env = {
                "PATH": "/usr/local/bin:/usr/bin:/bin",
                "GIT_AUTHOR_NAME": "Independent Safety",
                "GIT_AUTHOR_EMAIL": "safety@example.invalid",
                "GIT_COMMITTER_NAME": "Independent Safety",
                "GIT_COMMITTER_EMAIL": "safety@example.invalid",
                "GIT_AUTHOR_DATE": "2000-01-01T00:00:00Z",
                "GIT_COMMITTER_DATE": "2000-01-01T00:00:00Z",
            }
            replacement = subprocess.run(
                ["git", f"--git-dir={git_dir}", "commit-tree", meta["tree"]],
                input=b"independent replacement\n",
                env=env,
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            ).stdout.decode("ascii").strip()
            subprocess.run(
                ["git", f"--git-dir={git_dir}", "replace", spec["commit"], replacement],
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            candidate.git_object_read(git_dir, spec, synthetic=True)
        finally:
            td.cleanup()

    record("FRESH-GIT-002-REPLACE-REF", "REJECT", replace_ref)

    def objects_symlink() -> None:
        td, git_dir, spec, _ = candidate.make_synthetic_git()
        try:
            external = Path(td.name) / "external-objects"
            (git_dir / "objects").rename(external)
            (git_dir / "objects").symlink_to(external, target_is_directory=True)
            candidate.git_object_read(git_dir, spec, synthetic=True)
        finally:
            td.cleanup()

    record("FRESH-GIT-003-INTERNAL-OBJECTS-SYMLINK", "REJECT", objects_symlink)

    def alternate_objects() -> None:
        td, source, spec, _ = candidate.make_synthetic_git()
        try:
            target = Path(td.name) / "target.git"
            subprocess.run(
                ["git", "init", "--bare", "-q", target],
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            (target / "objects" / "info" / "alternates").write_text(
                str(source / "objects") + "\n", encoding="utf-8"
            )
            candidate.git_object_read(target, spec, synthetic=True)
        finally:
            td.cleanup()

    record("FRESH-GIT-004-OBJECTS-INFO-ALTERNATES", "REJECT", alternate_objects)

    def linked_worktree_commondir() -> None:
        with tempfile.TemporaryDirectory(prefix="om-c100-independent-worktree-") as root:
            repo = Path(root) / "repo"
            worktree = Path(root) / "linked"
            subprocess.run(["git", "init", "-q", repo], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            data = b'{"linked":true}\n'
            (repo / "fixture.json").write_bytes(data)
            env = dict(os.environ)
            env.update({
                "GIT_AUTHOR_NAME": "Independent Safety",
                "GIT_AUTHOR_EMAIL": "safety@example.invalid",
                "GIT_COMMITTER_NAME": "Independent Safety",
                "GIT_COMMITTER_EMAIL": "safety@example.invalid",
                "GIT_AUTHOR_DATE": "2000-01-01T00:00:00Z",
                "GIT_COMMITTER_DATE": "2000-01-01T00:00:00Z",
            })
            subprocess.run(["git", "-C", repo, "add", "fixture.json"], check=True, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            subprocess.run(["git", "-C", repo, "commit", "-q", "-m", "fixture"], check=True, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            subprocess.run(["git", "-C", repo, "worktree", "add", "-q", worktree], check=True, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            commit = subprocess.check_output(["git", "-C", repo, "rev-parse", "HEAD"]).decode("ascii").strip()
            oid = subprocess.check_output(["git", "-C", repo, "rev-parse", "HEAD:fixture.json"]).decode("ascii").strip()
            spec = dict(
                template,
                commit=commit,
                path="fixture.json",
                git_blob=oid,
                bytes=len(data),
                sha256=hashlib.sha256(data).hexdigest(),
            )
            metadata_dir = repo / ".git" / "worktrees" / worktree.name
            candidate.git_object_read(metadata_dir, spec, synthetic=True)

    record("FRESH-GIT-005-LINKED-WORKTREE-COMMONDIR", "REJECT", linked_worktree_commondir)

    def hostile_environment_ignored() -> None:
        td, git_dir, spec, _ = candidate.make_synthetic_git()
        old = {key: os.environ.get(key) for key in ("GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_CONFIG_COUNT")}
        try:
            os.environ["GIT_OBJECT_DIRECTORY"] = "/definitely/absent"
            os.environ["GIT_ALTERNATE_OBJECT_DIRECTORIES"] = "/also/absent"
            os.environ["GIT_CONFIG_COUNT"] = "not-an-integer"
            candidate.git_object_read(git_dir, spec, synthetic=True)
        finally:
            for key, value in old.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value
            td.cleanup()

    record("FRESH-GIT-CTRL-002-CALLER-GIT-ENV-IGNORED", "PASS", hostile_environment_ignored)

    def untrusted_path_git() -> None:
        td, git_dir, spec, meta = candidate.make_synthetic_git()
        old_path = os.environ.get("PATH")
        try:
            fake_dir = Path(td.name) / "fake-bin"
            fake_dir.mkdir()
            script = fake_dir / "git"
            source = """#!/usr/bin/python3
import sys
args = sys.argv[1:]
if 'for-each-ref' in args:
    raise SystemExit(0)
if args[-3:] == ['cat-file', '-t', '%s']:
    sys.stdout.buffer.write(b'commit\\n')
elif 'ls-tree' in args:
    sys.stdout.buffer.write(b'100644 blob %s\\tfixture.json\\0')
elif len(args) >= 3 and args[-3:-1] == ['cat-file', 'blob']:
    sys.stdout.buffer.write(%r)
else:
    raise SystemExit(1)
""" % (spec["commit"], spec["git_blob"], meta["data"])
            script.write_text(source, encoding="utf-8")
            script.chmod(stat.S_IRUSR | stat.S_IWUSR | stat.S_IXUSR)
            os.environ["PATH"] = str(fake_dir)
            result = candidate.git_object_read(git_dir, spec, synthetic=False)
            if result["authority_state"] != "REPOSITORY_OBJECT_VERIFIED":
                raise RuntimeError("spoof did not receive production authority label")
        finally:
            if old_path is None:
                os.environ.pop("PATH", None)
            else:
                os.environ["PATH"] = old_path
            td.cleanup()

    record("FRESH-GIT-006-CALLER-PATH-GIT-SPOOF", "REJECT", untrusted_path_git)

    def deterministic_toctou_swap() -> None:
        td, git_dir, spec, _ = candidate.make_synthetic_git()
        original_validate = candidate.validate_git_dir
        backup = Path(td.name) / "validated-original.git"
        replacement = Path(td.name) / "post-check-external.git"
        shutil.copytree(git_dir, replacement)
        swapped = False

        def validate_then_swap(path: Path) -> None:
            nonlocal swapped
            original_validate(path)
            if not swapped:
                path.rename(backup)
                path.symlink_to(replacement, target_is_directory=True)
                swapped = True

        candidate.validate_git_dir = validate_then_swap
        try:
            result = candidate.git_object_read(git_dir, spec, synthetic=False)
            if result["authority_state"] != "REPOSITORY_OBJECT_VERIFIED":
                raise RuntimeError("swapped repository did not receive authority label")
        finally:
            candidate.validate_git_dir = original_validate
            if git_dir.is_symlink():
                git_dir.unlink()
            if backup.exists():
                backup.rename(git_dir)
            td.cleanup()

    record("FRESH-GIT-007-POST-LSTAT-TOCTOU-SWAP", "REJECT", deterministic_toctou_swap)

    def malformed_config_typed() -> None:
        td, git_dir, spec, _ = candidate.make_synthetic_git()
        try:
            (git_dir / "config").write_text("[broken\n", encoding="utf-8")
            candidate.git_object_read(git_dir, spec, synthetic=True)
        finally:
            td.cleanup()

    record("FRESH-GIT-008-MALFORMED-CONFIG", "REJECT", malformed_config_typed)

    def linked_dotgit_file() -> None:
        with tempfile.TemporaryDirectory(prefix="om-c100-independent-dotgit-") as root:
            target = Path(root) / "actual.git"
            subprocess.run(["git", "init", "--bare", "-q", target], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            dotgit = Path(root) / ".git"
            dotgit.write_text(f"gitdir: {target}\n", encoding="utf-8")
            candidate.validate_git_dir(dotgit)

    record("FRESH-GIT-009-DOTGIT-FILE", "REJECT", linked_dotgit_file)

    def local_object_cases() -> None:
        with tempfile.TemporaryDirectory(prefix="om-c100-independent-local-") as root:
            root_path = Path(root)
            regular = root_path / "regular"
            regular.write_bytes(b"not authority")
            symlink = root_path / "symlink"
            symlink.symlink_to(regular)
            hardlink = root_path / "hardlink"
            os.link(regular, hardlink)
            fifo = root_path / "fifo"
            os.mkfifo(fifo)
            for path in (symlink, hardlink, fifo, Path("/dev/null")):
                try:
                    candidate.reject_local_authority_candidate(path)
                except candidate.ContractError:
                    continue
                raise RuntimeError(f"unsafe local object accepted: {path.name}")

    record("FRESH-FS-CTRL-001-SPECIAL-OBJECTS-REJECT", "PASS", local_object_cases)

    def descriptor_cleanup() -> None:
        before = len(list(Path("/proc/self/fd").iterdir()))
        td, git_dir, spec, _ = candidate.make_synthetic_git()
        try:
            for _ in range(40):
                candidate.git_object_read(git_dir, spec, synthetic=True)
        finally:
            td.cleanup()
        after = len(list(Path("/proc/self/fd").iterdir()))
        if after != before:
            raise RuntimeError(f"descriptor drift before={before} after={after}")

    record("FRESH-RESOURCE-CTRL-001-FD-CLEANUP", "PASS", descriptor_cleanup)

    unsafe_accepts = sum(
        row["expected"] == "REJECT" and row["observed"] == "PASS" for row in results
    )
    false_rejects = sum(
        row["expected"] == "PASS" and row["observed"] != "PASS" for row in results
    )
    untyped_errors = sum(row["observed"] == "ERROR_UNTYPED" for row in results)
    receipt = {
        "candidate_id": "C100-AUTHORITY-JOIN-V5",
        "candidate_identity": candidate_identity,
        "case_summary": {
            "false_rejects": false_rejects,
            "matched": sum(bool(row["matched"]) for row in results),
            "total": len(results),
            "unsafe_accepts": unsafe_accepts,
            "untyped_errors": untyped_errors,
        },
        "determinism": "NO_CLOCK_RANDOM_NETWORK_OR_EXTERNAL_AUTHORITY",
        "findings_present": unsafe_accepts > 0 or false_rejects > 0 or untyped_errors > 0,
        "gates": {
            "accepted_mappings": "0/4",
            "gate_promotions": 0,
            "phase1": "IN_PROGRESS",
            "publishable_full_bodies": "0/4",
            "raw_bodies_published": 0,
            "source_bodies_authenticated": "0/4",
        },
        "results": results,
        "schema_version": "project-om.independent-authority-join-v5-fresh-receipt.v1",
        "verdict": "REJECT" if unsafe_accepts or false_rejects or untyped_errors else "PASS_BOUNDED",
    }
    sys.stdout.write(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    return 1 if receipt["verdict"] == "REJECT" else 0


if __name__ == "__main__":
    raise SystemExit(main())

