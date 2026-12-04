from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
from dataclasses import dataclass
from pathlib import PurePosixPath
from types import MappingProxyType
from typing import Any, Mapping, Protocol


HEX40 = re.compile(r"[0-9a-f]{40}\Z")
SHA256 = re.compile(r"[0-9a-f]{64}\Z")
REPOSITORY = "dev091/Project-Om"
MAIN_REF = "refs/heads/main"
WORKFLOW_PATH = ".github/workflows/cycle292-exact-revision-dispatch.yml"
VERIFIER_PATH = "scripts/cycle292_authority.py"
FINALIZER_PATH = "scripts/cycle292_finalize.py"


class AuthorityError(RuntimeError):
    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


def fail(code: str) -> None:
    raise AuthorityError(code)


def exact_dict(value: Any, keys: set[str], code: str) -> dict[str, Any]:
    if type(value) is not dict or set(value) != keys:
        fail(code)
    return value


def exact_str(value: Any, code: str, pattern: re.Pattern[str] | None = None) -> str:
    if type(value) is not str or (pattern is not None and not pattern.fullmatch(value)):
        fail(code)
    return value


def exact_int(value: Any, code: str) -> int:
    if type(value) is not int or value < 0:
        fail(code)
    return value


def safe_path(value: Any, code: str) -> str:
    path = exact_str(value, code)
    pure = PurePosixPath(path)
    if not path or pure.is_absolute() or ".." in pure.parts:
        fail(code)
    return path


@dataclass(frozen=True, slots=True)
class DispatchContext:
    repository: str
    ref: str
    workflow_sha: str
    checkout_head: str
    remote_main: str
    checkout_tree: str

    def validate(self) -> None:
        if self.repository != REPOSITORY:
            fail("DISPATCH_REPOSITORY_MISMATCH")
        if self.ref != MAIN_REF:
            fail("DISPATCH_REF_NOT_MAIN")
        for value in (self.workflow_sha, self.checkout_head, self.remote_main, self.checkout_tree):
            exact_str(value, "DISPATCH_IDENTITY_INVALID", HEX40)
        if self.workflow_sha != self.checkout_head or self.remote_main != self.checkout_head:
            fail("DISPATCH_HEAD_MISMATCH")


@dataclass(frozen=True, slots=True)
class CandidateContext:
    revision: str
    resolved_head: str
    tree: str

    def validate(self) -> None:
        for value in (self.revision, self.resolved_head, self.tree):
            exact_str(value, "CANDIDATE_IDENTITY_INVALID", HEX40)
        if self.revision != self.resolved_head:
            fail("CANDIDATE_HEAD_MISMATCH")


@dataclass(frozen=True, slots=True)
class Identity:
    path: str
    git_blob_sha: str
    sha256: str
    size_bytes: int

    @classmethod
    def parse(cls, value: Any, code: str = "IDENTITY_SCHEMA_INVALID") -> "Identity":
        obj = exact_dict(value, {"path", "git_blob_sha", "sha256", "size_bytes"}, code)
        return cls(
            safe_path(obj["path"], code),
            exact_str(obj["git_blob_sha"], code, HEX40),
            exact_str(obj["sha256"], code, SHA256),
            exact_int(obj["size_bytes"], code),
        )


class Repository(Protocol):
    def bytes_at(self, revision: str, path: str) -> bytes: ...
    def blob_at(self, revision: str, path: str) -> str: ...
    def tree_at(self, revision: str) -> str: ...
    def is_ancestor(self, ancestor: str, descendant: str) -> bool: ...


class GitRepository:
    def _run(self, *args: str, text: bool = False) -> bytes | str:
        return subprocess.run(
            ["git", *args], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=text,
        ).stdout

    def bytes_at(self, revision: str, path: str) -> bytes:
        safe_path(path, "UNSAFE_PATH")
        return self._run("show", f"{revision}:{path}")  # type: ignore[return-value]

    def blob_at(self, revision: str, path: str) -> str:
        value = str(self._run("rev-parse", f"{revision}:{path}", text=True)).strip()
        return exact_str(value, "BLOB_IDENTITY_INVALID", HEX40)

    def tree_at(self, revision: str) -> str:
        value = str(self._run("rev-parse", f"{revision}^{{tree}}", text=True)).strip()
        return exact_str(value, "TREE_IDENTITY_INVALID", HEX40)

    def is_ancestor(self, ancestor: str, descendant: str) -> bool:
        completed = subprocess.run(
            ["git", "merge-base", "--is-ancestor", ancestor, descendant],
            check=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        if completed.returncode == 0:
            return True
        if completed.returncode == 1:
            return False
        fail("ANCESTRY_COMMAND_FAILED")


def load_json(repo: Repository, revision: str, path: str, code: str) -> dict[str, Any]:
    try:
        parsed = json.loads(repo.bytes_at(revision, safe_path(path, code)))
    except (KeyError, OSError, subprocess.CalledProcessError, json.JSONDecodeError):
        fail(code)
    if type(parsed) is not dict:
        fail(code)
    return parsed


def verify_identity(repo: Repository, revision: str, raw: Any, expected_path: str | None = None) -> Identity:
    identity = Identity.parse(raw)
    if expected_path is not None and identity.path != expected_path:
        fail("IDENTITY_PATH_MISMATCH")
    try:
        data = repo.bytes_at(revision, identity.path)
        blob = repo.blob_at(revision, identity.path)
    except (KeyError, OSError, subprocess.CalledProcessError):
        fail("IDENTITY_OBJECT_MISSING")
    if blob != identity.git_blob_sha:
        fail("IDENTITY_BLOB_MISMATCH")
    if len(data) != identity.size_bytes:
        fail("IDENTITY_SIZE_MISMATCH")
    if hashlib.sha256(data).hexdigest() != identity.sha256:
        fail("IDENTITY_SHA256_MISMATCH")
    return identity


def verify_dispatcher(
    repo: Repository, operations_head: str, context: DispatchContext, record: Mapping[str, Any] | None = None
) -> Mapping[str, Any]:
    context.validate()
    path = f"research/operations/dispatcher-authority/by-revision/{context.workflow_sha}.json"
    raw = dict(record) if record is not None else load_json(repo, operations_head, path, "DISPATCH_AUTHORITY_MISSING")
    obj = exact_dict(raw, {
        "kind", "repository", "ref", "dispatcher_revision", "dispatcher_tree_sha",
        "workflow", "verifier_module", "finalizer_module",
    }, "DISPATCH_AUTHORITY_SCHEMA_INVALID")
    if obj["kind"] != "project_om_reviewed_dispatcher_authority_v2":
        fail("DISPATCH_AUTHORITY_KIND_INVALID")
    if obj["repository"] != context.repository or obj["ref"] != context.ref:
        fail("DISPATCH_AUTHORITY_SCOPE_MISMATCH")
    if obj["dispatcher_revision"] != context.workflow_sha:
        fail("DISPATCH_AUTHORITY_REVISION_MISMATCH")
    if obj["dispatcher_tree_sha"] != context.checkout_tree:
        fail("DISPATCH_AUTHORITY_TREE_MISMATCH")
    verify_identity(repo, context.workflow_sha, obj["workflow"], WORKFLOW_PATH)
    verify_identity(repo, context.workflow_sha, obj["verifier_module"], VERIFIER_PATH)
    verify_identity(repo, context.workflow_sha, obj["finalizer_module"], FINALIZER_PATH)
    return MappingProxyType({"authority_path": path, "dispatcher_revision": context.workflow_sha})


def verify_candidate(
    repo: Repository, operations_head: str, context: CandidateContext,
    readiness: Mapping[str, Any] | None = None,
) -> Mapping[str, Any]:
    context.validate()
    if repo.tree_at(context.revision) != context.tree:
        fail("CANDIDATE_TREE_MISMATCH")
    path = f"research/operations/readiness/by-revision/{context.revision}.json"
    ready = dict(readiness) if readiness is not None else load_json(repo, operations_head, path, "READINESS_MISSING")
    ready = exact_dict(ready, {
        "kind", "candidate_revision", "candidate_tree_sha", "records_revision", "revision_registry"
    }, "READINESS_SCHEMA_INVALID")
    if ready["kind"] != "project_om_workbench_readiness":
        fail("READINESS_KIND_INVALID")
    if ready["candidate_revision"] != context.revision:
        fail("READINESS_CANDIDATE_MISMATCH")
    if ready["candidate_tree_sha"] != context.tree:
        fail("READINESS_TREE_MISMATCH")
    records = exact_str(ready["records_revision"], "RECORDS_REVISION_INVALID", HEX40)
    if not repo.is_ancestor(records, operations_head):
        fail("RECORDS_NOT_ANCESTOR")
    expected_index = f"research/operations/authority-index/{context.revision}.json"
    index_id = verify_identity(repo, records, ready["revision_registry"], expected_index)
    index = load_json(repo, records, index_id.path, "INDEX_INVALID")
    index = exact_dict(index, {"kind", "candidate_revision", "source_authority_record"}, "INDEX_SCHEMA_INVALID")
    if index["kind"] != "project_om_workbench_source_authority_index":
        fail("INDEX_KIND_INVALID")
    if index["candidate_revision"] != context.revision:
        fail("INDEX_CANDIDATE_MISMATCH")
    authority_id = Identity.parse(index["source_authority_record"], "AUTHORITY_IDENTITY_INVALID")
    if not authority_id.path.startswith("research/operations/authorities/"):
        fail("AUTHORITY_PATH_INVALID")
    verify_identity(repo, records, index["source_authority_record"], authority_id.path)
    authority = load_json(repo, records, authority_id.path, "AUTHORITY_INVALID")
    authority = exact_dict(authority, {
        "kind", "candidate_revision", "candidate_tree_sha", "manifest",
        "required_files", "execution_workflow", "source_body_status",
    }, "AUTHORITY_SCHEMA_INVALID")
    if authority["kind"] != "project_om_approved_workbench_source":
        fail("AUTHORITY_KIND_INVALID")
    if authority["candidate_revision"] != context.revision:
        fail("AUTHORITY_CANDIDATE_MISMATCH")
    if authority["candidate_tree_sha"] != context.tree:
        fail("AUTHORITY_TREE_MISMATCH")
    if authority["source_body_status"] != "UNVERIFIED_0_OF_4":
        fail("SOURCE_BODY_STATUS_INVALID")
    manifest_id = verify_identity(repo, context.revision, authority["manifest"])
    manifest = load_json(repo, context.revision, manifest_id.path, "MANIFEST_INVALID")
    required = authority["required_files"]
    if type(required) is not list or not required:
        fail("REQUIRED_FILES_INVALID")
    identities = [verify_identity(repo, context.revision, item) for item in required]
    paths = [item.path for item in identities]
    if len(paths) != len(set(paths)):
        fail("REQUIRED_FILES_DUPLICATE")
    if manifest_id not in identities:
        fail("MANIFEST_NOT_IN_CLOSURE")
    workflow = Identity.parse(authority["execution_workflow"], "WORKFLOW_IDENTITY_INVALID")
    if workflow not in identities:
        fail("WORKFLOW_NOT_IN_CLOSURE")
    if manifest.get("execution_workflow") != authority["execution_workflow"]:
        fail("MANIFEST_WORKFLOW_MISMATCH")
    return MappingProxyType({
        "candidate_revision": context.revision,
        "candidate_tree_sha": context.tree,
        "operations_head": operations_head,
        "records_revision": records,
        "readiness_path": path,
        "required_file_count": len(identities),
    })


def assert_credentials_scrubbed() -> None:
    forbidden = ("GITHUB_TOKEN", "GH_TOKEN")
    if any(os.environ.get(name) for name in forbidden):
        fail("CREDENTIAL_ENV_PRESENT")
    completed = subprocess.run(
        ["git", "config", "--local", "--get-all", "http.https://github.com/.extraheader"],
        check=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    if completed.returncode == 0 and completed.stdout.strip():
        fail("CREDENTIAL_GIT_HEADER_PRESENT")
    if completed.returncode not in (0, 1):
        fail("CREDENTIAL_CHECK_FAILED")


def atomic_json(path: str, value: Mapping[str, Any]) -> None:
    data = (json.dumps(dict(value), indent=2, sort_keys=True) + "\n").encode()
    temp = path + ".tmp"
    with open(temp, "xb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temp, path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    dispatcher = sub.add_parser("dispatcher")
    dispatcher.add_argument("--operations-head", required=True)
    dispatcher.add_argument("--output", required=True)
    candidate = sub.add_parser("candidate")
    candidate.add_argument("--operations-head", required=True)
    candidate.add_argument("--revision", required=True)
    candidate.add_argument("--resolved-head", required=True)
    candidate.add_argument("--tree", required=True)
    candidate.add_argument("--output", required=True)
    sub.add_parser("credentials")
    args = parser.parse_args(argv)
    try:
        if args.command == "dispatcher":
            ctx = DispatchContext(
                os.environ["DISPATCH_REPOSITORY"], os.environ["DISPATCH_REF"],
                os.environ["DISPATCH_WORKFLOW_SHA"], os.environ["CHECKOUT_HEAD"],
                os.environ["REMOTE_MAIN"], os.environ["CHECKOUT_TREE"],
            )
            proof = verify_dispatcher(GitRepository(), args.operations_head, ctx)
            atomic_json(args.output, proof)
        elif args.command == "candidate":
            proof = verify_candidate(
                GitRepository(), args.operations_head,
                CandidateContext(args.revision, args.resolved_head, args.tree),
            )
            atomic_json(args.output, proof)
        else:
            assert_credentials_scrubbed()
    except (AuthorityError, KeyError, subprocess.CalledProcessError) as exc:
        code = exc.code if isinstance(exc, AuthorityError) else "AUTHORITY_COMMAND_FAILED"
        print(code, file=os.sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
