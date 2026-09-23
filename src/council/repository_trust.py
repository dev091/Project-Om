"""Repository-backed identities for trusted Project Om execution.

The loader authenticates a manifest and every declared file against an exact local
Git commit.  It is deliberately small: Git history is the immutable authority and
the caller cannot turn a string flag into authenticated provenance.  This module
does not make arbitrary code safe to execute.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import partial
from hashlib import sha256
from pathlib import Path
from typing import Any, Callable, Mapping
import inspect
import json
import re
import subprocess
import unicodedata


_HEX40 = re.compile(r"[0-9a-f]{40}")
_HEX64 = re.compile(r"[0-9a-f]{64}")
_VERIFIED_AUTHORITY_TOKEN = object()


def _canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _digest(value: Any) -> str:
    return sha256(_canonical(value)).hexdigest()


def _git(root: Path, *args: str, text: bool = False) -> bytes | str:
    completed = subprocess.run(
        ["git", "-C", str(root), *args], check=True, stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    return completed.stdout.decode("utf-8") if text else completed.stdout


def _repo_path(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value or len(value.encode("utf-8")) > 4096:
        raise ValueError(f"{field} must be a canonical repository-relative path")
    if "\\" in value or any(
        character == "\x00" or unicodedata.category(character) in {"Cc", "Cf", "Cs"}
        for character in value
    ):
        raise ValueError(f"{field} must be a canonical repository-relative path")
    path = Path(value)
    if (path.is_absolute() or ".." in path.parts or "." in path.parts
            or str(path) != value):
        raise ValueError(f"{field} must be a canonical repository-relative path")
    return value


def _workflow_path(value: Any) -> str:
    path = _repo_path(value, "execution_workflow.path")
    parsed = Path(path)
    if (parsed.parent != Path(".github/workflows")
            or parsed.suffix not in {".yml", ".yaml"}
            or parsed.stem.casefold() in {"latest", "generic", "workflow", "dispatch"}):
        raise ValueError("execution workflow path must identify one exact workflow")
    return path


@dataclass(frozen=True)
class AuthenticatedFile:
    path: str
    git_blob_sha: str
    sha256: str
    size_bytes: int


@dataclass(frozen=True)
class _CandidateProof:
    """Opaque process-local proof bound to one complete candidate identity."""

    identity: tuple[Any, ...]
    token: object
    authority: Any


@dataclass(frozen=True)
class RepositoryAuthority:
    """Identity minted only after an exact Git-object and worktree verification."""

    root: Path
    source_revision: str
    manifest_path: str
    manifest_git_blob_sha: str
    manifest_sha256: str
    authority_id: str
    policy: Mapping[str, Any]
    policy_sha256: str
    files: Mapping[str, AuthenticatedFile]
    candidate_specs: Mapping[str, Mapping[str, Any]]
    case_allocation_path: str | None
    execution_task_contracts: Mapping[str, Mapping[str, Any]]
    required_artifacts: tuple[str, ...]
    execution_workflow: AuthenticatedFile | None
    public_fixture_development_only: bool
    _verification_token: object

    def verify_candidate(self, candidate: Any) -> bool:
        """Accept only an identity proof minted by this verified authority."""
        proof = getattr(candidate, "_repository_proof", None)
        if not self.verified or not isinstance(proof, _CandidateProof) or proof.token is not _VERIFIED_AUTHORITY_TOKEN:
            return False
        expected = (
            self.authority_id, self.source_revision, candidate.identity_sha256,
            candidate.source_path, candidate.callable_qualname, candidate.config_sha256,
            candidate.dependencies_sha256, candidate.source_sha256, candidate.version,
            candidate.predict,
        )
        return proof.identity == expected

    @property
    def verified(self) -> bool:
        return self._verification_token is _VERIFIED_AUTHORITY_TOKEN

    def bind_candidate(
        self, candidate_id: str, predict: Callable[..., float], *,
        config: Mapping[str, Any], dependencies: Mapping[str, str], candidate_type: type,
    ) -> Any:
        """Return a candidate whose callable/config/dependencies match the manifest."""
        if not self.verified:
            raise ValueError("repository authority was not minted by the verifier")
        if candidate_id not in self.candidate_specs:
            raise ValueError("candidate is not declared by repository authority")
        spec = self.candidate_specs[candidate_id]
        target = predict.func if isinstance(predict, partial) else inspect.unwrap(predict)
        source_file = inspect.getsourcefile(target)
        if source_file is None:
            raise ValueError("candidate callable source is unavailable")
        path = Path(source_file).resolve(strict=True)
        try:
            relative = str(path.relative_to(self.root))
        except ValueError as exc:
            raise ValueError("candidate callable is outside authenticated repository") from exc
        if relative != spec.get("source_path") or relative not in self.files:
            raise ValueError("candidate callable source path mismatch")
        if getattr(target, "__qualname__", None) != spec.get("callable_qualname"):
            raise ValueError("candidate callable identity mismatch")
        config_sha = _digest(dict(config))
        dependency_sha = _digest(dict(sorted(dependencies.items())))
        if config_sha != spec.get("config_sha256") or dependency_sha != spec.get("dependencies_sha256"):
            raise ValueError("candidate config/dependency identity mismatch")
        identity = {
            "authority_id": self.authority_id,
            "repository_revision": self.source_revision,
            "source_path": relative,
            "source_git_blob_sha": self.files[relative].git_blob_sha,
            "source_sha256": self.files[relative].sha256,
            "callable_qualname": spec["callable_qualname"],
            "config_sha256": config_sha,
            "dependencies_sha256": dependency_sha,
            "candidate_id": candidate_id,
            "version": spec["version"],
        }
        identity_sha = _digest(identity)
        proof = _CandidateProof((
            self.authority_id, self.source_revision, identity_sha, relative,
            spec["callable_qualname"], config_sha, dependency_sha,
            self.files[relative].sha256, spec["version"],
            predict,
        ), _VERIFIED_AUTHORITY_TOKEN, self)
        return candidate_type(
            spec["version"], self.files[relative].sha256, predict,
            authority_id=self.authority_id,
            repository_revision=self.source_revision,
            identity_sha256=identity_sha,
            source_path=relative,
            callable_qualname=spec["callable_qualname"],
            config_sha256=config_sha,
            dependencies_sha256=dependency_sha,
            _repository_proof=proof,
        )


def load_repository_authority(
    root: str | Path, *, manifest_path: str = "research/operations/evaluation-authority.json",
    revision: str = "HEAD",
) -> RepositoryAuthority:
    """Authenticate a committed manifest, its policy and current source bytes.

    ``revision`` must resolve locally to a commit.  Shape-only or nonexistent SHA
    strings fail.  Every declared blob is read from the commit and compared with
    both its Git blob ID and the current checkout bytes.
    """
    root = Path(root).resolve(strict=True)
    manifest_path = _repo_path(manifest_path, "manifest_path")
    resolved = str(_git(root, "rev-parse", "--verify", f"{revision}^{{commit}}", text=True)).strip()
    if not _HEX40.fullmatch(resolved):
        raise ValueError("Git did not resolve an exact commit")
    manifest_bytes = _git(root, "show", f"{resolved}:{manifest_path}")
    assert isinstance(manifest_bytes, bytes)
    work_manifest = (root / manifest_path).resolve(strict=True)
    if not work_manifest.is_relative_to(root) or work_manifest.read_bytes() != manifest_bytes:
        raise ValueError("worktree authority manifest differs from exact revision")
    manifest_blob = str(_git(root, "rev-parse", f"{resolved}:{manifest_path}", text=True)).strip()
    try:
        value = json.loads(manifest_bytes)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("invalid authority manifest") from exc
    required = {
        "schema_version", "authority_id", "files", "policy_path", "policy_sha256",
        "candidate_specs", "required_artifacts", "public_fixture_development_only",
    }
    if value.get("schema_version") in {"2.0", "2.2"}:
        required.add("case_allocation_path")
    if value.get("schema_version") == "1.0":
        required.add("execution_workflow")
    if value.get("schema_version") in {"2.1", "2.2"}:
        required.update({"execution_task_contracts", "execution_workflow"})
    if set(value) != required or value.get("schema_version") not in {"1.0", "2.0", "2.1", "2.2"}:
        raise ValueError("unsupported or incomplete authority manifest")
    if value["public_fixture_development_only"] is not True:
        raise ValueError("public fixture must remain development-only")
    policy_path = _repo_path(value["policy_path"], "policy_path")
    policy_bytes = _git(root, "show", f"{resolved}:{policy_path}")
    assert isinstance(policy_bytes, bytes)
    if sha256(policy_bytes).hexdigest() != value["policy_sha256"]:
        raise ValueError("trusted policy digest mismatch")
    policy = json.loads(policy_bytes)
    replay = policy.get("replay_tolerance")
    if not isinstance(replay, (int, float)) or isinstance(replay, bool) or not 0 <= replay <= 1e-12:
        raise ValueError("trusted replay tolerance exceeds hard safety bound")
    files: dict[str, AuthenticatedFile] = {}
    if not isinstance(value["files"], list) or not value["files"]:
        raise ValueError("authority must declare source files")
    for item in value["files"]:
        if set(item) != {"path", "git_blob_sha", "sha256", "size_bytes"}:
            raise ValueError("invalid authority file record")
        path = _repo_path(item["path"], "file.path")
        if path in files or not _HEX40.fullmatch(item["git_blob_sha"]) or not _HEX64.fullmatch(item["sha256"]):
            raise ValueError("duplicate or malformed authority file record")
        committed = _git(root, "show", f"{resolved}:{path}")
        assert isinstance(committed, bytes)
        blob = str(_git(root, "rev-parse", f"{resolved}:{path}", text=True)).strip()
        current = (root / path).resolve(strict=True)
        if not current.is_relative_to(root) or not current.is_file():
            raise ValueError("authority file escapes repository")
        if (blob != item["git_blob_sha"] or sha256(committed).hexdigest() != item["sha256"]
                or len(committed) != item["size_bytes"] or current.read_bytes() != committed):
            raise ValueError("repository authority file mismatch")
        files[path] = AuthenticatedFile(path, blob, item["sha256"], item["size_bytes"])
    if policy_path not in files:
        raise ValueError("trusted policy must be included in authority files")
    execution_workflow = None
    if value["schema_version"] in {"1.0", "2.1", "2.2"}:
        workflow_record = value["execution_workflow"]
        if (not isinstance(workflow_record, dict)
                or set(workflow_record) != {"path", "git_blob_sha", "sha256", "size_bytes"}):
            raise ValueError("execution workflow identity is incomplete")
        workflow_path = _workflow_path(workflow_record.get("path"))
        if (not _HEX40.fullmatch(workflow_record.get("git_blob_sha", ""))
                or not _HEX64.fullmatch(workflow_record.get("sha256", ""))
                or not isinstance(workflow_record.get("size_bytes"), int)
                or isinstance(workflow_record.get("size_bytes"), bool)
                or workflow_record["size_bytes"] < 0):
            raise ValueError("execution workflow identity is malformed")
        execution_workflow = AuthenticatedFile(
            workflow_path, workflow_record["git_blob_sha"],
            workflow_record["sha256"], workflow_record["size_bytes"],
        )
        if files.get(workflow_path) != execution_workflow:
            raise ValueError("execution workflow is not exactly bound in authority files")
    specs = value["candidate_specs"]
    if not isinstance(specs, dict):
        raise ValueError("candidate_specs must be an object")
    for candidate_id, spec in specs.items():
        expected_spec = {
            "version", "source_path", "callable_qualname", "config_sha256", "dependencies_sha256"
        }
        if value["schema_version"] in {"2.0", "2.2"}:
            expected_spec.add("dependency_modules")
        if not isinstance(candidate_id, str) or set(spec) != expected_spec:
            raise ValueError("invalid candidate specification")
        if spec["source_path"] not in files or not _HEX64.fullmatch(spec["config_sha256"]) \
                or not _HEX64.fullmatch(spec["dependencies_sha256"]):
            raise ValueError("candidate specification is not bound to authority")
        if value["schema_version"] in {"2.0", "2.2"} and (
                not isinstance(spec["dependency_modules"], list) or not spec["dependency_modules"]
                or len(spec["dependency_modules"]) != len(set(spec["dependency_modules"]))
                or any(not isinstance(name, str) or not name for name in spec["dependency_modules"])):
            raise ValueError("candidate dependency closure must be nonempty unique module names")
    allocation_path = value.get("case_allocation_path")
    if value["schema_version"] in {"2.0", "2.2"}:
        allocation_path = _repo_path(allocation_path, "case_allocation_path")
        if allocation_path not in files:
            raise ValueError("case allocation must be bound to repository authority")
    task_records = value.get("execution_task_contracts", [])
    if value["schema_version"] in {"2.1", "2.2"} and (
        not isinstance(task_records, list) or not task_records
    ):
        raise ValueError("execution_task_contracts must be a nonempty list")
    task_contracts: dict[str, Mapping[str, Any]] = {}
    task_keys = {
        "task_id", "task_id_sha256", "source_path", "owner_role",
        "argv_tail", "dependencies", "authentication_eligible",
    }
    for spec in task_records:
        if not isinstance(spec, dict) or set(spec) != task_keys:
            raise ValueError("invalid authentication-eligible task contract")
        task_id = spec.get("task_id")
        if (not isinstance(task_id, str)
                or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,99}", task_id)
                or task_id in task_contracts
                or spec.get("task_id_sha256") != sha256(task_id.encode()).hexdigest()
                or spec.get("source_path") not in files
                or not isinstance(spec.get("owner_role"), str)
                or not re.fullmatch(
                    r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,99}", spec["owner_role"]
                )
                or not isinstance(spec.get("argv_tail"), list)
                or not spec["argv_tail"]
                or any(not isinstance(item, str) or not item or "\x00" in item
                       for item in spec["argv_tail"])
                or not isinstance(spec.get("dependencies"), list)
                or len(spec["dependencies"]) != len(set(spec["dependencies"]))
                or any(not isinstance(item, str) for item in spec["dependencies"])
                or not isinstance(spec.get("authentication_eligible"), bool)):
            raise ValueError("execution task contract is malformed")
        task_contracts[task_id] = dict(spec)
    if list(task_contracts) != sorted(task_contracts):
        raise ValueError("execution task contracts must be sorted")
    if value["schema_version"] in {"2.1", "2.2"} and not any(
        spec["authentication_eligible"] for spec in task_contracts.values()
    ):
        raise ValueError("at least one execution task must be authentication eligible")
    artifacts = value["required_artifacts"]
    if not isinstance(artifacts, list) or not artifacts or any(not isinstance(x, str) or not x for x in artifacts):
        raise ValueError("required_artifacts must be nonempty strings")
    core_artifacts = {"report.json", "checkpoint.json", "receipts", "logs"}
    evidence_artifacts = {
        "evaluation.json", "learning-ledger.jsonl", "ledger-entry.json", "ledger-head.json",
    }
    expected_artifacts = core_artifacts | (
        evidence_artifacts if value["schema_version"] in {"2.0", "2.1", "2.2"} else set()
    )
    if set(artifacts) != expected_artifacts:
        raise ValueError("authority artifact contract is incomplete")
    return RepositoryAuthority(
        root=root, source_revision=resolved, manifest_path=manifest_path,
        manifest_git_blob_sha=manifest_blob, manifest_sha256=sha256(manifest_bytes).hexdigest(),
        authority_id=value["authority_id"], policy=policy, policy_sha256=value["policy_sha256"],
        files=files, candidate_specs=specs, case_allocation_path=allocation_path,
        execution_task_contracts=task_contracts,
        required_artifacts=tuple(artifacts),
        execution_workflow=execution_workflow, public_fixture_development_only=True,
        _verification_token=_VERIFIED_AUTHORITY_TOKEN,
    )
