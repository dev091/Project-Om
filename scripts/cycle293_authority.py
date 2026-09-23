from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import subprocess
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path, PurePosixPath
from types import MappingProxyType
from typing import Any, Mapping, Protocol


HEX40 = re.compile(r"[0-9a-f]{40}\Z")
SHA256 = re.compile(r"[0-9a-f]{64}\Z")
REPOSITORY = "dev091/Project-Om"
MAIN_REF = "refs/heads/main"
WORKFLOW_PATH = ".github/workflows/cycle293-exact-revision-dispatch.yml"
VERIFIER_PATH = "scripts/cycle293_authority.py"
FINALIZER_PATH = "scripts/cycle293_finalize.py"
VALIDATOR_PATH = "scripts/validate_cycle293_dispatcher.py"
TRUSTED_NAMES = {
    VERIFIER_PATH: "authority.py",
    FINALIZER_PATH: "finalize.py",
    VALIDATOR_PATH: "validate.py",
}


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


def exact_list(value: Any, code: str) -> list[Any]:
    if type(value) is not list:
        fail(code)
    return value


def exact_str(value: Any, code: str, pattern: re.Pattern[str] | None = None) -> str:
    if type(value) is not str or (pattern is not None and pattern.fullmatch(value) is None):
        fail(code)
    return value


def exact_int(value: Any, code: str) -> int:
    if type(value) is not int or value < 0:
        fail(code)
    return value


def safe_path(value: Any, code: str) -> str:
    path = exact_str(value, code)
    pure = PurePosixPath(path)
    if not path or pure.is_absolute() or ".." in pure.parts or path != pure.as_posix():
        fail(code)
    return path


def atomic_json(path: Path, value: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(dict(value), indent=2, sort_keys=True) + "\n").encode()
    fd, temp_name = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_name, path)
        directory_fd = os.open(path.parent, os.O_DIRECTORY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
    finally:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass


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

    def json(self) -> dict[str, Any]:
        return asdict(self)


class Repository(Protocol):
    def bytes_at(self, revision: str, path: str) -> bytes: ...
    def blob_at(self, revision: str, path: str) -> str: ...
    def tree_at(self, revision: str) -> str: ...
    def is_ancestor(self, ancestor: str, descendant: str) -> bool: ...


class GitRepository:
    def _run(self, *args: str, text: bool = False) -> bytes | str:
        return subprocess.run(
            ["/usr/bin/git", *args], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=text, env={"PATH": "/usr/bin:/bin", "LANG": "C", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null"},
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
            ["/usr/bin/git", "merge-base", "--is-ancestor", ancestor, descendant],
            check=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            env={"PATH": "/usr/bin:/bin", "LANG": "C", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null"},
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
    repo: Repository,
    operations_head: str,
    context: DispatchContext,
    record: Mapping[str, Any] | None = None,
) -> Mapping[str, Any]:
    context.validate()
    path = f"research/operations/dispatcher-authority/by-revision/{context.workflow_sha}.json"
    raw = dict(record) if record is not None else load_json(
        repo, operations_head, path, "DISPATCH_AUTHORITY_MISSING"
    )
    obj = exact_dict(raw, {
        "kind", "repository", "ref", "dispatcher_revision", "dispatcher_tree_sha",
        "workflow", "verifier_module", "finalizer_module", "validator_module",
    }, "DISPATCH_AUTHORITY_SCHEMA_INVALID")
    if obj["kind"] != "project_om_reviewed_dispatcher_authority_v3":
        fail("DISPATCH_AUTHORITY_KIND_INVALID")
    if obj["repository"] != context.repository or obj["ref"] != context.ref:
        fail("DISPATCH_AUTHORITY_SCOPE_MISMATCH")
    if obj["dispatcher_revision"] != context.workflow_sha:
        fail("DISPATCH_AUTHORITY_REVISION_MISMATCH")
    if obj["dispatcher_tree_sha"] != context.checkout_tree:
        fail("DISPATCH_AUTHORITY_TREE_MISMATCH")
    workflow = verify_identity(repo, context.workflow_sha, obj["workflow"], WORKFLOW_PATH)
    verifier = verify_identity(repo, context.workflow_sha, obj["verifier_module"], VERIFIER_PATH)
    finalizer = verify_identity(repo, context.workflow_sha, obj["finalizer_module"], FINALIZER_PATH)
    validator = verify_identity(repo, context.workflow_sha, obj["validator_module"], VALIDATOR_PATH)
    return MappingProxyType({
        "schema_version": 1,
        "authority_path": path,
        "dispatcher_revision": context.workflow_sha,
        "dispatcher_tree_sha": context.checkout_tree,
        "workflow": workflow.json(),
        "verifier_module": verifier.json(),
        "finalizer_module": finalizer.json(),
        "validator_module": validator.json(),
    })


def _proof_identity(proof: Mapping[str, Any], key: str, expected_path: str) -> Identity:
    return Identity.parse(proof.get(key), "STAGE_PROOF_SCHEMA_INVALID") if Identity.parse(
        proof.get(key), "STAGE_PROOF_SCHEMA_INVALID"
    ).path == expected_path else fail("STAGE_PROOF_PATH_MISMATCH")  # type: ignore[return-value]


def parse_dispatch_proof(raw: Any) -> dict[str, Any]:
    proof = exact_dict(raw, {
        "schema_version", "authority_path", "dispatcher_revision", "dispatcher_tree_sha",
        "workflow", "verifier_module", "finalizer_module", "validator_module",
    }, "STAGE_PROOF_SCHEMA_INVALID")
    if exact_int(proof["schema_version"], "STAGE_PROOF_SCHEMA_INVALID") != 1:
        fail("STAGE_PROOF_SCHEMA_INVALID")
    exact_str(proof["authority_path"], "STAGE_PROOF_SCHEMA_INVALID")
    exact_str(proof["dispatcher_revision"], "STAGE_PROOF_SCHEMA_INVALID", HEX40)
    exact_str(proof["dispatcher_tree_sha"], "STAGE_PROOF_SCHEMA_INVALID", HEX40)
    _proof_identity(proof, "workflow", WORKFLOW_PATH)
    _proof_identity(proof, "verifier_module", VERIFIER_PATH)
    _proof_identity(proof, "finalizer_module", FINALIZER_PATH)
    _proof_identity(proof, "validator_module", VALIDATOR_PATH)
    return proof


def load_proof(path: Path) -> dict[str, Any]:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        fail("STAGE_PROOF_UNREADABLE")
    return parse_dispatch_proof(raw)


def stage_trusted(repo: Repository, proof_path: Path, stage_dir: Path) -> Mapping[str, Any]:
    proof = load_proof(proof_path)
    revision = proof["dispatcher_revision"]
    if stage_dir.exists():
        fail("STAGE_ALREADY_EXISTS")
    stage_dir.mkdir(mode=0o700, parents=False)
    staged: dict[str, Any] = {}
    for key, source_path in (
        ("verifier_module", VERIFIER_PATH),
        ("finalizer_module", FINALIZER_PATH),
        ("validator_module", VALIDATOR_PATH),
    ):
        identity = _proof_identity(proof, key, source_path)
        verify_identity(repo, revision, identity.json(), source_path)
        data = repo.bytes_at(revision, source_path)
        target = stage_dir / TRUSTED_NAMES[source_path]
        fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o500)
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        staged[key] = {**identity.json(), "staged_name": target.name}
    manifest = {
        "schema_version": 1,
        "dispatcher_revision": revision,
        "dispatcher_tree_sha": proof["dispatcher_tree_sha"],
        "workflow": proof["workflow"],
        "verifier_module": staged["verifier_module"],
        "finalizer_module": staged["finalizer_module"],
        "validator_module": staged["validator_module"],
    }
    atomic_json(stage_dir / "stage-manifest.json", manifest)
    os.chmod(stage_dir / "stage-manifest.json", 0o400)
    os.chmod(stage_dir, 0o500)
    verify_stage(proof_path, stage_dir)
    return MappingProxyType(manifest)


def verify_stage(proof_path: Path, stage_dir: Path) -> Mapping[str, Any]:
    proof = load_proof(proof_path)
    try:
        manifest = json.loads((stage_dir / "stage-manifest.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        fail("STAGE_MANIFEST_UNREADABLE")
    obj = exact_dict(manifest, {
        "schema_version", "dispatcher_revision", "dispatcher_tree_sha", "workflow",
        "verifier_module", "finalizer_module", "validator_module",
    }, "STAGE_MANIFEST_SCHEMA_INVALID")
    if obj["schema_version"] != 1 or obj["dispatcher_revision"] != proof["dispatcher_revision"]:
        fail("STAGE_DISPATCHER_MISMATCH")
    if obj["dispatcher_tree_sha"] != proof["dispatcher_tree_sha"] or obj["workflow"] != proof["workflow"]:
        fail("STAGE_DISPATCHER_MISMATCH")
    for key, source_path in (
        ("verifier_module", VERIFIER_PATH),
        ("finalizer_module", FINALIZER_PATH),
        ("validator_module", VALIDATOR_PATH),
    ):
        item = exact_dict(obj[key], {
            "path", "git_blob_sha", "sha256", "size_bytes", "staged_name",
        }, "STAGE_IDENTITY_SCHEMA_INVALID")
        identity = Identity.parse({k: item[k] for k in ("path", "git_blob_sha", "sha256", "size_bytes")})
        expected = _proof_identity(proof, key, source_path)
        if identity != expected or item["staged_name"] != TRUSTED_NAMES[source_path]:
            fail("STAGE_IDENTITY_MISMATCH")
        target = stage_dir / item["staged_name"]
        try:
            info = target.lstat()
            data = target.read_bytes()
        except OSError:
            fail("STAGED_MODULE_MISSING")
        if not stat.S_ISREG(info.st_mode) or target.is_symlink() or (info.st_mode & 0o222):
            fail("STAGED_MODULE_MODE_INVALID")
        if len(data) != identity.size_bytes or hashlib.sha256(data).hexdigest() != identity.sha256:
            fail("STAGED_MODULE_BYTES_MISMATCH")
    return MappingProxyType(obj)


def verify_candidate(
    repo: Repository,
    operations_head: str,
    context: CandidateContext,
    dispatch_proof: Mapping[str, Any],
    readiness: Mapping[str, Any] | None = None,
) -> Mapping[str, Any]:
    context.validate()
    proof = parse_dispatch_proof(dict(dispatch_proof))
    if repo.tree_at(context.revision) != context.tree:
        fail("CANDIDATE_TREE_MISMATCH")
    path = f"research/operations/readiness/by-revision/{context.revision}.json"
    ready = dict(readiness) if readiness is not None else load_json(
        repo, operations_head, path, "READINESS_MISSING"
    )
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
    index = exact_dict(
        load_json(repo, records, index_id.path, "INDEX_INVALID"),
        {"kind", "candidate_revision", "source_authority_record"}, "INDEX_SCHEMA_INVALID",
    )
    if index["kind"] != "project_om_workbench_source_authority_index":
        fail("INDEX_KIND_INVALID")
    if index["candidate_revision"] != context.revision:
        fail("INDEX_CANDIDATE_MISMATCH")
    authority_id = Identity.parse(index["source_authority_record"], "AUTHORITY_IDENTITY_INVALID")
    if not authority_id.path.startswith("research/operations/authorities/"):
        fail("AUTHORITY_PATH_INVALID")
    verify_identity(repo, records, authority_id.json(), authority_id.path)
    authority = exact_dict(
        load_json(repo, records, authority_id.path, "AUTHORITY_INVALID"),
        {
            "kind", "candidate_revision", "candidate_tree_sha", "manifest", "required_files",
            "execution_workflow", "trusted_dispatcher", "source_body_status",
        }, "AUTHORITY_SCHEMA_INVALID",
    )
    if authority["kind"] != "project_om_approved_workbench_source_v3":
        fail("AUTHORITY_KIND_INVALID")
    if authority["candidate_revision"] != context.revision:
        fail("AUTHORITY_CANDIDATE_MISMATCH")
    if authority["candidate_tree_sha"] != context.tree:
        fail("AUTHORITY_TREE_MISMATCH")
    if authority["source_body_status"] != "UNVERIFIED_0_OF_4":
        fail("SOURCE_BODY_STATUS_INVALID")
    trusted = exact_dict(authority["trusted_dispatcher"], {
        "dispatcher_revision", "dispatcher_tree_sha", "workflow", "verifier_module",
        "finalizer_module", "validator_module",
    }, "TRUSTED_DISPATCHER_SCHEMA_INVALID")
    for key in trusted:
        if trusted[key] != proof[key]:
            fail("TRUSTED_DISPATCHER_IDENTITY_MISMATCH")
    manifest_id = verify_identity(repo, context.revision, authority["manifest"])
    manifest = load_json(repo, context.revision, manifest_id.path, "MANIFEST_INVALID")
    required_raw = exact_list(authority["required_files"], "REQUIRED_FILES_INVALID")
    if not required_raw:
        fail("REQUIRED_FILES_INVALID")
    identities = [verify_identity(repo, context.revision, item) for item in required_raw]
    if len({item.path for item in identities}) != len(identities):
        fail("REQUIRED_FILES_DUPLICATE")
    if manifest_id not in identities:
        fail("MANIFEST_NOT_IN_CLOSURE")
    workflow = Identity.parse(authority["execution_workflow"], "WORKFLOW_IDENTITY_INVALID")
    if workflow not in identities:
        fail("WORKFLOW_NOT_IN_CLOSURE")
    for key, expected_path in (
        ("verifier_module", VERIFIER_PATH),
        ("finalizer_module", FINALIZER_PATH),
        ("validator_module", VALIDATOR_PATH),
    ):
        expected = _proof_identity(proof, key, expected_path)
        candidate_copy = verify_identity(repo, context.revision, expected.json(), expected_path)
        if candidate_copy != expected or expected not in identities:
            fail("TRUSTED_MODULE_NOT_IN_CANDIDATE_CLOSURE")
    if manifest.get("execution_workflow") != authority["execution_workflow"]:
        fail("MANIFEST_WORKFLOW_MISMATCH")
    if manifest.get("trusted_dispatcher") != authority["trusted_dispatcher"]:
        fail("MANIFEST_TRUSTED_DISPATCHER_MISMATCH")
    return MappingProxyType({
        "candidate_revision": context.revision,
        "candidate_tree_sha": context.tree,
        "operations_head": operations_head,
        "records_revision": records,
        "readiness_path": path,
        "required_file_count": len(identities),
        "trusted_dispatcher_revision": proof["dispatcher_revision"],
    })


def assert_credentials_scrubbed() -> None:
    if any(os.environ.get(name) for name in ("GITHUB_TOKEN", "GH_TOKEN")):
        fail("CREDENTIAL_ENV_PRESENT")
    completed = subprocess.run(
        ["git", "config", "--local", "--get-all", "http.https://github.com/.extraheader"],
        check=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    if completed.returncode == 0 and completed.stdout.strip():
        fail("CREDENTIAL_GIT_HEADER_PRESENT")
    if completed.returncode not in (0, 1):
        fail("CREDENTIAL_CHECK_FAILED")


def acquire_remote_refs(candidate_revision: str, evidence: Path, trusted_root: Path,
                        expected_main: str, expected_operations: str) -> None:
    """Capture branch heads in one remote query before untrusted candidate execution.

    The receipt defines run-start snapshot semantics: later branch moves do not
    retroactively invalidate the acquired revision, but no local-only ref counts.
    """
    exact_str(candidate_revision, "CANDIDATE_REVISION_INVALID", HEX40)
    remote = subprocess.run(["/usr/bin/git", "remote", "get-url", "origin"],
                            check=True, capture_output=True, text=True).stdout.strip()
    if remote not in ("https://github.com/dev091/Project-Om.git", "https://github.com/dev091/Project-Om"):
        fail("REMOTE_IDENTITY_INVALID")
    result = subprocess.run(["/usr/bin/git", "ls-remote", "--exit-code", "--heads", "origin"],
                            check=True, capture_output=True, text=True)
    heads: dict[str, str] = {}
    for line in result.stdout.splitlines():
        match = re.fullmatch(r"([0-9a-f]{40})\t(refs/heads/[A-Za-z0-9._/-]+)", line)
        if match is None or match[2] in heads:
            fail("REMOTE_REF_RESPONSE_INVALID")
        heads[match[2]] = match[1]
    required = ("refs/heads/main", "refs/heads/om-research-operations")
    if not all(name in heads for name in required):
        fail("REMOTE_REQUIRED_REF_MISSING")
    if heads[required[0]] != expected_main or heads[required[1]] != expected_operations:
        fail("REMOTE_REF_MOVED_BEFORE_CANDIDATE_ACQUISITION")
    candidate_branches = sorted(name for name, sha in heads.items() if sha == candidate_revision)
    if not candidate_branches:
        fail("CANDIDATE_NOT_REMOTE_BRANCH_HEAD")
    receipt = {
        "schema_version": 1, "repository": REPOSITORY, "remote": remote,
        "main": heads[required[0]], "operations": heads[required[1]],
        "candidate_revision": candidate_revision,
        "candidate_branch": candidate_branches[0],
        "candidate_branch_head": heads[candidate_branches[0]],
        "semantics": "run-start-snapshot; later branch moves permitted",
    }
    atomic_json(evidence / "remote-ref-receipt.json", receipt)
    atomic_json(trusted_root.parent / "cycle293-run-start-receipt.json", receipt)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    dispatcher = sub.add_parser("dispatcher")
    for name in (
        "operations-head", "repository", "ref", "workflow-sha", "checkout-head",
        "remote-main", "checkout-tree", "output",
    ):
        dispatcher.add_argument("--" + name, required=True)
    stage = sub.add_parser("stage")
    stage.add_argument("--proof", required=True)
    stage.add_argument("--stage-dir", required=True)
    check_stage = sub.add_parser("verify-stage")
    check_stage.add_argument("--proof", required=True)
    check_stage.add_argument("--stage-dir", required=True)
    candidate = sub.add_parser("candidate")
    for name in ("operations-head", "revision", "resolved-head", "tree", "proof", "output"):
        candidate.add_argument("--" + name, required=True)
    sub.add_parser("credentials")
    receipt = sub.add_parser("remote-receipt")
    receipt.add_argument("--candidate", required=True)
    receipt.add_argument("--evidence", required=True)
    receipt.add_argument("--trusted-root", required=True)
    receipt.add_argument("--main", required=True)
    receipt.add_argument("--operations", required=True)
    args = parser.parse_args(argv)
    try:
        repo = GitRepository()
        if args.command == "dispatcher":
            context = DispatchContext(
                args.repository, args.ref, args.workflow_sha, args.checkout_head,
                args.remote_main, args.checkout_tree,
            )
            atomic_json(Path(args.output), verify_dispatcher(repo, args.operations_head, context))
        elif args.command == "stage":
            stage_trusted(repo, Path(args.proof), Path(args.stage_dir))
        elif args.command == "verify-stage":
            verify_stage(Path(args.proof), Path(args.stage_dir))
        elif args.command == "candidate":
            proof = load_proof(Path(args.proof))
            result = verify_candidate(
                repo, args.operations_head,
                CandidateContext(args.revision, args.resolved_head, args.tree), proof,
            )
            atomic_json(Path(args.output), result)
        elif args.command == "remote-receipt":
            acquire_remote_refs(args.candidate, Path(args.evidence), Path(args.trusted_root),
                                args.main, args.operations)
        else:
            assert_credentials_scrubbed()
    except (AuthorityError, KeyError, OSError, subprocess.CalledProcessError) as exc:
        code = exc.code if isinstance(exc, AuthorityError) else "AUTHORITY_COMMAND_FAILED"
        print(code, file=os.sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
