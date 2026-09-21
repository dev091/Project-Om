"""Reference-isolated, repository-bound numerical evaluation helpers.

This is a protocol boundary for inspected Project Om numerical fixtures, not an
untrusted-code sandbox and not a scientific-capability certificate.  Candidate
processes receive input vectors and return predictions; reference values remain in
the controller and are scored only after the process exits.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from hashlib import sha256
from importlib import metadata, util
from math import comb, fsum, isfinite
from pathlib import Path
from typing import Any, Mapping, Sequence
import ast
import json
import os
import platform
import re
import subprocess
import sys

from .self_improvement import ImprovementPolicy, canonical, digest
from .improvement_ledger import EMPTY_LEDGER_HEAD, read_ledger, record_cycle
from .repository_trust import RepositoryAuthority


ALLOCATION_PATH = "research/operations/evaluation-case-allocation-v5.json"
WORKFLOW_PATH = ".github/workflows/cycle273-workbench-evidence.yml"
OPERATIONS_READINESS_PATH = "research/operations/workbench/readiness/cycle273.json"
OPERATIONS_AUTHORITY_PATH = "research/operations/workbench/authorities/cycle273.json"
OPERATIONS_RESERVATION_ID = "cycle273-p1-w01-recovery-6"
OPERATIONS_BRANCH = "om-research-operations"
EXPECTED_ORIGIN = "https://github.com/dev091/Project-Om.git"
_OPERATIONS_LEASE_TOKEN = object()


def _hex64(value: object, field: str) -> str:
    if not isinstance(value, str) or len(value) != 64 or any(c not in "0123456789abcdef" for c in value):
        raise ValueError(f"{field} must be a lowercase SHA-256 digest")
    return value


def case_identity(inputs: Sequence[float]) -> str:
    values = []
    for value in inputs:
        number = float(value)
        if not isfinite(number):
            raise ValueError("case inputs must be finite")
        values.append(number)
    return digest({"inputs": values})


def allocation_digest(records: Sequence[Mapping[str, Any]]) -> str:
    """Order-independent identity for the complete repository allocation."""
    normalized = []
    for record in records:
        if set(record) != {"case_id", "inputs", "split"}:
            raise ValueError("case allocation record has unknown or missing fields")
        case_id, split = record["case_id"], record["split"]
        if not isinstance(case_id, str) or not case_id or split not in {"development", "validation", "holdout"}:
            raise ValueError("invalid case allocation identity or split")
        inputs = [float(value) for value in record["inputs"]]
        normalized.append({"case_id": case_id, "inputs": inputs, "split": split,
                           "case_identity": case_identity(inputs)})
    if len({row["case_id"] for row in normalized}) != len(normalized) \
            or len({row["case_identity"] for row in normalized}) != len(normalized):
        raise ValueError("duplicate case ID or input identity across splits")
    return digest(sorted(normalized, key=lambda row: row["case_id"]))


def _require_repository_authority(authority: object) -> RepositoryAuthority:
    if not isinstance(authority, RepositoryAuthority) or not authority.verified:
        raise ValueError("concrete verifier-minted RepositoryAuthority is required")
    if WORKFLOW_PATH not in authority.files:
        raise ValueError("repository authority lacks the immutable Cycle 273 workflow")
    return authority


def load_case_allocation(authority: RepositoryAuthority, *,
                         ledger_rows: Sequence[Mapping[str, Any]] = ()) -> dict[str, Any]:
    """Load the one repository-authorized allocation and reject history reuse.

    Neither a filesystem path nor a digest is accepted from the caller.  The
    verified authority fixes both the repository path and exact committed bytes.
    """
    authority = _require_repository_authority(authority)
    if authority.case_allocation_path != ALLOCATION_PATH or ALLOCATION_PATH not in authority.files:
        raise ValueError("repository authority lacks the fixed case allocation")
    identity = authority.files[ALLOCATION_PATH]
    raw = (authority.root / ALLOCATION_PATH).read_bytes()
    if sha256(raw).hexdigest() != identity.sha256 or len(raw) != identity.size_bytes:
        raise ValueError("case allocation bytes do not match repository-owned identity")
    value = json.loads(raw)
    if set(value) != {"schema_version", "allocation_id", "cases"} or value["schema_version"] != "1.0":
        raise ValueError("unsupported or incomplete case allocation")
    records = value["cases"]
    if not isinstance(records, list) or not records:
        raise ValueError("case allocation must be nonempty")
    ids = [row.get("case_id") for row in records]
    identities = [case_identity(row.get("inputs", ())) for row in records]
    if len(ids) != len(set(ids)) or len(identities) != len(set(identities)):
        raise ValueError("duplicate case ID or input identity across splits")
    value["allocation_digest"] = allocation_digest(records)
    consumed: set[str] = set()
    for row in ledger_rows:
        payload = row.get("payload", {})
        if payload.get("validation_consumed"):
            previous = payload.get("validation_case_identities")
            if not isinstance(previous, list) or any(not isinstance(item, str) for item in previous):
                raise ValueError("ledger validation history lacks case-level identities")
            consumed.update(previous)
    current = {identities[index] for index, row in enumerate(records) if row["split"] == "validation"}
    if consumed & current:
        raise ValueError("validation case identity already consumed; overlap/replay rejected")
    return value


def _git(root: Path, *args: str, text: bool = False) -> bytes | str:
    completed = subprocess.run(
        ["git", "-C", str(root), *args], check=True, stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    return completed.stdout.decode("utf-8") if text else completed.stdout


def _canonical_record(raw: bytes, label: str) -> dict[str, Any]:
    try:
        value = json.loads(raw)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"invalid {label} JSON") from exc
    expected = (canonical(value) + "\n").encode("utf-8")
    if raw != expected:
        raise ValueError(f"{label} is not canonical newline-terminated JSON")
    return value


def _ops_path(root: Path, value: object, label: str) -> tuple[str, Path]:
    if not isinstance(value, str) or not value or Path(value).is_absolute() or ".." in Path(value).parts:
        raise ValueError(f"{label} must be an operations-repository path")
    path = (root / value).resolve(strict=True)
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError(f"{label} escapes or is missing")
    return value, path


def _canonical_origin(value: str) -> str:
    """Normalize exactly the authorized GitHub repository, rejecting lookalikes."""
    candidate = value.strip()
    match = re.fullmatch(
        r"(?:https://github\.com/|git@github\.com:)([^/\s:]+)/([^/\s]+?)(?:\.git)?", candidate)
    if not match:
        raise ValueError("operations origin is malformed or unsupported")
    owner, repository = match.groups()
    normalized = f"https://github.com/{owner}/{repository}.git"
    if normalized != EXPECTED_ORIGIN:
        raise ValueError("operations origin is not dev091/Project-Om")
    return normalized


def _authenticated_remote_head(root: Path) -> tuple[str, str]:
    """Fetch the protected operations branch and return its authenticated head."""
    remotes = [line for line in str(_git(root, "remote", text=True)).splitlines() if line]
    if remotes != ["origin"]:
        raise ValueError("operations checkout requires exactly one origin remote and URL")
    try:
        urls = [line for line in str(_git(root, "config", "--get-all", "remote.origin.url",
                                          text=True)).splitlines() if line]
    except subprocess.CalledProcessError as exc:
        raise ValueError("operations checkout requires exactly one origin remote and URL") from exc
    if len(urls) != 1:
        raise ValueError("operations checkout requires exactly one origin remote and URL")
    origin = _canonical_origin(urls[0])
    try:
        _git(root, "fetch", "--no-tags", "--quiet", "origin",
             f"refs/heads/{OPERATIONS_BRANCH}")
    except subprocess.CalledProcessError as exc:
        raise ValueError("operations origin could not authenticate the protected branch") from exc
    fetched = str(_git(root, "rev-parse", "--verify", "FETCH_HEAD^{commit}", text=True)).strip()
    if not re.fullmatch(r"[0-9a-f]{40}", fetched):
        raise ValueError("authenticated operations branch did not resolve an exact commit")
    return origin, fetched


@dataclass
class OperationsLedgerLease:
    operations_root: Path
    operations_revision: str
    readiness_path: str
    pointer_path: str
    ledger_path: str
    reservation_id: str
    source_revision: str
    expected_head: str
    expected_sequence: int
    rows: list[dict[str, Any]]
    identity_sha256: str
    origin_url: str
    remote_branch: str
    execution_nonce: str
    run_id: str
    _token: object
    _claimed: bool = False


def load_operations_ledger(operations_root: str | Path,
                           authority: RepositoryAuthority) -> OperationsLedgerLease:
    """Authenticate the current repository-owned single-writer reservation.

    The caller supplies only the checkout location.  The readiness path,
    reservation identity, allocation and pointer identities are fixed by source
    code plus repository records.  A dirty/copy-only directory is not authority.
    """
    authority = _require_repository_authority(authority)
    root = Path(operations_root).resolve(strict=True)
    if root == authority.root:
        raise ValueError("source and operations repositories must be distinct")
    workspace_value = os.environ.get("GITHUB_WORKSPACE")
    if workspace_value:
        workspace = Path(workspace_value).resolve(strict=True)
        if authority.root.parent != workspace or root.parent != workspace:
            raise ValueError("source and operations repositories must be siblings under GITHUB_WORKSPACE")
    origin_url, remote_head = _authenticated_remote_head(root)
    revision = str(_git(root, "rev-parse", "--verify", "HEAD^{commit}", text=True)).strip()
    if not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("operations repository did not resolve an exact commit")
    if revision != remote_head:
        raise ValueError("operations checkout is not the authenticated current remote head")
    status = str(_git(root, "status", "--porcelain=v1", "--untracked-files=all", text=True))
    if status:
        raise ValueError("operations repository must be clean before reservation use")
    readiness_rel, readiness_file = _ops_path(root, OPERATIONS_READINESS_PATH, "readiness path")
    readiness_raw = bytes(_git(root, "show", f"{revision}:{readiness_rel}"))
    if readiness_file.read_bytes() != readiness_raw:
        raise ValueError("operations readiness bytes differ from exact revision")
    readiness = _canonical_record(readiness_raw, "operations readiness")
    required_readiness = {
        "schema_version", "state", "task_id", "reservation_id", "source_revision",
        "source_tree", "operations_parent", "authority", "allocation", "workflow", "pointer",
        "execution_nonce", "run_id", "origin_url", "remote_branch", "authorized_execution",
    }
    if (set(readiness) != required_readiness or readiness["schema_version"] != "1.0"
            or readiness["state"] != "reserved"
            or readiness["task_id"] != "P1-W01-recovery-6"
            or readiness["reservation_id"] != OPERATIONS_RESERVATION_ID
            or readiness["source_revision"] != authority.source_revision
            or _hex64(readiness["execution_nonce"], "execution nonce") != readiness["execution_nonce"]
            or readiness["run_id"] != f"cycle273-{readiness['execution_nonce'][:24]}"
            or readiness["origin_url"] != origin_url
            or readiness["remote_branch"] != OPERATIONS_BRANCH
            or readiness["authorized_execution"] != "cycle273-exact-head-workbench-evidence"):
        raise ValueError("operations readiness does not authorize this exact source run")
    operations_parent = str(_git(root, "rev-parse", f"{revision}^", text=True)).strip()
    if readiness["operations_parent"] != operations_parent:
        raise ValueError("operations readiness parent/ancestry mismatch")
    try:
        _git(root, "merge-base", "--is-ancestor", operations_parent, revision)
    except subprocess.CalledProcessError as exc:
        raise ValueError("operations readiness ancestry is not linear") from exc
    source_tree = str(_git(authority.root, "rev-parse", f"{authority.source_revision}^{{tree}}", text=True)).strip()
    if readiness["source_tree"] != source_tree:
        raise ValueError("operations readiness source tree mismatch")
    authority_record = readiness["authority"]
    if not isinstance(authority_record, dict) or set(authority_record) != {
        "path", "git_blob_sha", "sha256", "size_bytes"
    } or authority_record["path"] != OPERATIONS_AUTHORITY_PATH:
        raise ValueError("operations authority identity is incomplete")
    operations_authority_rel, operations_authority_file = _ops_path(
        root, authority_record["path"], "operations authority path")
    operations_authority_raw = bytes(_git(root, "show", f"{revision}:{operations_authority_rel}"))
    operations_authority_blob = str(_git(
        root, "rev-parse", f"{revision}:{operations_authority_rel}", text=True)).strip()
    if (operations_authority_file.read_bytes() != operations_authority_raw
            or operations_authority_blob != authority_record["git_blob_sha"]
            or sha256(operations_authority_raw).hexdigest() != authority_record["sha256"]
            or len(operations_authority_raw) != authority_record["size_bytes"]):
        raise ValueError("operations authority bytes do not match readiness identity")
    operations_authority = _canonical_record(operations_authority_raw, "operations authority")
    expected_operations_authority = {
        "schema_version": "1.0", "state": "reserved", "task_id": "P1-W01-recovery-6",
        "reservation_id": OPERATIONS_RESERVATION_ID,
        "source_revision": authority.source_revision, "source_tree": source_tree,
        "execution_nonce": readiness["execution_nonce"], "run_id": readiness["run_id"],
        "origin_url": origin_url, "remote_branch": OPERATIONS_BRANCH,
        "repository_authority": {
            "path": authority.manifest_path, "git_blob_sha": authority.manifest_git_blob_sha,
            "sha256": authority.manifest_sha256,
            "size_bytes": len((authority.root / authority.manifest_path).read_bytes()),
        },
        "authorized_execution": "cycle273-exact-head-workbench-evidence",
    }
    if operations_authority != expected_operations_authority:
        raise ValueError("operations authority does not bind the exact repository authority")
    allocation = readiness["allocation"]
    allocation_identity = authority.files[ALLOCATION_PATH]
    if allocation != {
        "path": ALLOCATION_PATH, "git_blob_sha": allocation_identity.git_blob_sha,
        "sha256": allocation_identity.sha256, "size_bytes": allocation_identity.size_bytes,
    }:
        raise ValueError("operations readiness allocation identity mismatch")
    workflow_identity = authority.files[WORKFLOW_PATH]
    if readiness["workflow"] != {
        "path": WORKFLOW_PATH, "git_blob_sha": workflow_identity.git_blob_sha,
        "sha256": workflow_identity.sha256, "size_bytes": workflow_identity.size_bytes,
    }:
        raise ValueError("operations readiness workflow identity mismatch")
    pointer_record = readiness["pointer"]
    if not isinstance(pointer_record, dict) or set(pointer_record) != {
        "path", "git_blob_sha", "sha256", "size_bytes"
    }:
        raise ValueError("operations pointer identity is incomplete")
    pointer_rel, pointer_file = _ops_path(root, pointer_record["path"], "pointer path")
    pointer_raw = bytes(_git(root, "show", f"{revision}:{pointer_rel}"))
    pointer_blob = str(_git(root, "rev-parse", f"{revision}:{pointer_rel}", text=True)).strip()
    if (pointer_file.read_bytes() != pointer_raw or pointer_blob != pointer_record["git_blob_sha"]
            or sha256(pointer_raw).hexdigest() != pointer_record["sha256"]
            or len(pointer_raw) != pointer_record["size_bytes"]):
        raise ValueError("operations pointer bytes do not match readiness identity")
    pointer = _canonical_record(pointer_raw, "operations pointer")
    required_pointer = {
        "schema_version", "state", "reservation_id", "source_revision", "ledger",
        "authority_sha256", "allocation_sha256", "workflow_sha256", "history_digest",
        "execution_nonce", "run_id", "origin_url", "remote_branch", "authorized_execution",
    }
    if (set(pointer) != required_pointer or pointer["schema_version"] != "1.0"
            or pointer["state"] != "reserved"
            or pointer["reservation_id"] != OPERATIONS_RESERVATION_ID
            or pointer["source_revision"] != authority.source_revision
            or pointer["authority_sha256"] != authority_record["sha256"]
            or pointer["allocation_sha256"] != allocation_identity.sha256
            or pointer["workflow_sha256"] != workflow_identity.sha256
            or pointer["execution_nonce"] != readiness["execution_nonce"]
            or pointer["run_id"] != readiness["run_id"]
            or pointer["origin_url"] != origin_url
            or pointer["remote_branch"] != OPERATIONS_BRANCH
            or pointer["authorized_execution"] != readiness["authorized_execution"]):
        raise ValueError("operations pointer is not the authorized current reservation")
    ledger_record = pointer["ledger"]
    if not isinstance(ledger_record, dict) or set(ledger_record) != {
        "path", "git_blob_sha", "sha256", "size_bytes", "head", "sequence"
    }:
        raise ValueError("operations ledger identity is incomplete")
    ledger_rel, ledger_file = _ops_path(root, ledger_record["path"], "ledger path")
    if not ledger_rel.startswith("research/operations/workbench/ledgers/"):
        raise ValueError("ledger is outside the repository-owned workbench namespace")
    ledger_raw = bytes(_git(root, "show", f"{revision}:{ledger_rel}"))
    ledger_blob = str(_git(root, "rev-parse", f"{revision}:{ledger_rel}", text=True)).strip()
    if (ledger_file.read_bytes() != ledger_raw or ledger_blob != ledger_record["git_blob_sha"]
            or sha256(ledger_raw).hexdigest() != ledger_record["sha256"]
            or len(ledger_raw) != ledger_record["size_bytes"]):
        raise ValueError("operations ledger bytes do not match current pointer")
    head = _hex64(ledger_record["head"], "operations ledger head")
    if head == EMPTY_LEDGER_HEAD:
        raise ValueError("empty ledger head cannot authorize evaluation")
    rows = read_ledger(ledger_file, head)
    if not rows or rows[-1]["sequence"] != ledger_record["sequence"]:
        raise ValueError("operations ledger sequence/head mismatch")
    history = sorted({identity for row in rows if row.get("payload", {}).get("validation_consumed")
                      for identity in row["payload"].get("validation_case_identities", ())})
    if digest(history) != pointer["history_digest"]:
        raise ValueError("operations pointer does not bind complete case history")
    identity = digest({"operations_revision": revision, "authority": operations_authority,
                       "origin_url": origin_url, "remote_branch": OPERATIONS_BRANCH,
                       "execution_nonce": readiness["execution_nonce"], "run_id": readiness["run_id"],
                       "readiness": readiness, "pointer": pointer, "ledger_head": head})
    return OperationsLedgerLease(
        root, revision, readiness_rel, pointer_rel, ledger_rel, OPERATIONS_RESERVATION_ID,
        authority.source_revision, head, ledger_record["sequence"], rows, identity,
        origin_url, OPERATIONS_BRANCH, readiness["execution_nonce"], readiness["run_id"],
        _OPERATIONS_LEASE_TOKEN,
    )


def append_reserved_ledger(lease: OperationsLedgerLease, authority: RepositoryAuthority,
                           report: dict[str, Any], lessons: list[str]) -> tuple[str, list[dict[str, Any]]]:
    """Consume one verifier-minted reservation exactly once in this checkout."""
    if not isinstance(lease, OperationsLedgerLease) or lease._token is not _OPERATIONS_LEASE_TOKEN:
        raise ValueError("verifier-minted operations ledger lease is required")
    if lease._claimed:
        raise ValueError("operations reservation already claimed; sibling fork rejected")
    current = load_operations_ledger(lease.operations_root, authority)
    if current.identity_sha256 != lease.identity_sha256:
        raise ValueError("operations reservation changed before append")
    if report.get("run_id") != lease.run_id or report.get("execution_nonce") != lease.execution_nonce:
        raise ValueError("evaluation identity is not repository-issued by the active reservation")
    lease._claimed = True
    ledger_path = lease.operations_root / lease.ledger_path
    head = record_cycle(ledger_path, report, lessons, expected_head=lease.expected_head)
    return head, read_ledger(ledger_path, head)


def candidate_payload(records: Sequence[Mapping[str, Any]]) -> bytes:
    """Serialize candidate-facing inputs. Reference answers cannot appear here."""
    payload = [{"case_id": row["case_id"], "inputs": list(row["inputs"])} for row in records]
    if any(set(row) != {"case_id", "inputs"} for row in payload):
        raise AssertionError("candidate payload contains protected fields")
    return (canonical(payload) + "\n").encode("utf-8")


def _file_identity(path: Path) -> dict[str, Any]:
    data = path.read_bytes()
    return {"path": str(path.resolve()), "size_bytes": len(data), "sha256": sha256(data).hexdigest()}


def observed_runtime_identity(module_names: Sequence[str]) -> dict[str, Any]:
    """Bind the observed interpreter and resolved dependency/module artifacts."""
    executable = Path(sys.executable).resolve(strict=True)
    modules = []
    for name in sorted(set(module_names)):
        spec = util.find_spec(name)
        if spec is None or spec.origin is None:
            raise ValueError(f"dependency {name!r} is not resolvable")
        origin = spec.origin
        record: dict[str, Any] = {"name": name, "origin": origin}
        if origin in {"built-in", "frozen"}:
            record["runtime_identity"] = {
                "implementation": platform.python_implementation(),
                "version": platform.python_version(),
                "cache_tag": sys.implementation.cache_tag,
            }
        else:
            record["artifact"] = _file_identity(Path(origin).resolve(strict=True))
        try:
            record["distribution_version"] = metadata.version(name)
        except metadata.PackageNotFoundError:
            record["distribution_version"] = None
        modules.append(record)
    value = {
        "schema_version": "1.0",
        "interpreter": {**_file_identity(executable), "version": sys.version,
                        "implementation": platform.python_implementation(),
                        "cache_tag": sys.implementation.cache_tag},
        "modules": modules,
        "module_names_sha256": digest([record["name"] for record in modules]),
    }
    value["identity_sha256"] = digest(value)
    return value


@dataclass(frozen=True)
class FrozenCandidate:
    candidate_id: str
    version: str
    source_revision: str
    source_path: str
    source_sha256: str
    callable_qualname: str
    config: tuple[tuple[str, Any], ...]
    config_sha256: str
    dependencies_sha256: str
    runtime_identity_sha256: str
    identity_sha256: str


def freeze_candidate(authority: RepositoryAuthority, candidate_id: str, config: Mapping[str, Any],
                     runtime_identity: Mapping[str, Any]) -> FrozenCandidate:
    """Reconstruct immutable execution identity immediately before launch."""
    authority = _require_repository_authority(authority)
    if candidate_id not in authority.candidate_specs:
        raise ValueError("candidate is not authorized by repository records")
    spec = authority.candidate_specs[candidate_id]
    frozen_config = tuple(sorted(dict(config).items()))
    config_sha = digest(dict(frozen_config))
    if config_sha != spec["config_sha256"]:
        raise ValueError("live candidate configuration differs from repository authority")
    dependency_modules = spec.get("dependency_modules")
    if not isinstance(dependency_modules, list) or not dependency_modules \
            or any(not isinstance(name, str) or not name for name in dependency_modules):
        raise ValueError("repository dependency closure must be complete and nonempty")
    if len(dependency_modules) != len(set(dependency_modules)):
        raise ValueError("repository dependency closure contains duplicates")
    expected_modules = sorted(dependency_modules)
    source = authority.files[spec["source_path"]]
    tree = ast.parse((authority.root / source.path).read_text(encoding="utf-8"), filename=source.path)
    imported_modules = sorted({
        alias.name.split(".", 1)[0]
        for node in tree.body
        if isinstance(node, ast.Import)
        for alias in node.names
    } | {
        node.module.split(".", 1)[0]
        for node in tree.body
        if isinstance(node, ast.ImportFrom) and node.module and node.module != "__future__"
    })
    if expected_modules != imported_modules:
        raise ValueError("repository dependency closure is incomplete or contains undeclared modules")
    observed_modules = runtime_identity.get("modules")
    if not isinstance(observed_modules, list) or [row.get("name") for row in observed_modules] != expected_modules:
        raise ValueError("observed runtime does not match repository dependency closure")
    if runtime_identity.get("module_names_sha256") != digest(expected_modules):
        raise ValueError("observed dependency-name identity mismatch")
    if any(set(row) - {"name", "origin", "runtime_identity", "artifact", "distribution_version"}
           or not ({"runtime_identity", "artifact"} & set(row)) for row in observed_modules):
        raise ValueError("observed dependency artifact identity is incomplete")
    dependency_sha = digest(expected_modules)
    if dependency_sha != spec["dependencies_sha256"]:
        raise ValueError("repository dependency closure digest mismatch")
    runtime_sha = _hex64(runtime_identity.get("identity_sha256"), "runtime identity")
    if not any(isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
               and node.name == spec["callable_qualname"] for node in tree.body):
        raise ValueError("authorized candidate callable does not exist in authenticated source")
    identity = {
        "candidate_id": candidate_id, "version": spec["version"],
        "source_revision": authority.source_revision, "source_path": source.path,
        "source_sha256": source.sha256, "callable_qualname": spec["callable_qualname"],
        "config_sha256": config_sha, "dependencies_sha256": dependency_sha,
        "runtime_identity_sha256": runtime_sha,
    }
    return FrozenCandidate(**identity, config=frozen_config, identity_sha256=digest(identity))


def run_prediction_subprocess(candidate: FrozenCandidate, payload: bytes, *, root: str | Path,
                              cache_dir: str | Path, timeout_seconds: float = 10,
                              maximum_output_bytes: int = 262144) -> dict[str, Any]:
    """Run the fixed repository predictor with inputs only; retain bounded output."""
    root, cache = Path(root).resolve(strict=True), Path(cache_dir).resolve()
    cache.mkdir(parents=True, exist_ok=True)
    command = [sys.executable, str(root / "examples/protected_candidate.py"),
               "--candidate-id", candidate.candidate_id,
               "--steps", str(dict(candidate.config)["steps"])]
    env = {"PATH": os.environ.get("PATH", ""), "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8",
           "PYTHONHASHSEED": "0", "PYTHONPYCACHEPREFIX": str(cache)}
    try:
        completed = subprocess.run(command, cwd=root, env=env, input=payload,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   timeout=timeout_seconds, check=False)
        status, returncode = "succeeded", completed.returncode
        stdout, stderr = completed.stdout, completed.stderr
        if returncode != 0:
            status = "failed"
    except subprocess.TimeoutExpired as exc:
        status, returncode = "timed_out", None
        stdout, stderr = exc.stdout or b"", exc.stderr or b""
    if len(stdout) > maximum_output_bytes or len(stderr) > maximum_output_bytes:
        status = "output_limit_exceeded"
        stdout, stderr = stdout[:maximum_output_bytes], stderr[:maximum_output_bytes]
    result = {"status": status, "returncode": returncode,
              "stdout": stdout.decode("utf-8", "replace"),
              "stderr": stderr.decode("utf-8", "replace"),
              "input_sha256": sha256(payload).hexdigest(),
              "candidate_identity_sha256": candidate.identity_sha256,
              "command": command}
    result["result_sha256"] = digest(result)
    return result


def score_predictions(records: Sequence[Mapping[str, Any]], baseline: Sequence[float],
                      candidate: Sequence[float], policy: ImprovementPolicy) -> dict[str, Any]:
    if not (len(records) == len(baseline) == len(candidate)) or not records:
        raise ValueError("prediction/result cardinality mismatch")
    baseline_losses, candidate_losses, rows = [], [], []
    for record, base, proposed in zip(records, baseline, candidate):
        expected = float(record["expected"])
        base, proposed = float(base), float(proposed)
        if not all(isfinite(x) for x in (expected, base, proposed)):
            raise ValueError("non-finite reference or prediction")
        scale = max(1.0, abs(expected))
        b_loss, c_loss = abs(base / scale - expected / scale), abs(proposed / scale - expected / scale)
        baseline_losses.append(b_loss); candidate_losses.append(c_loss)
        rows.append({"case_id": record["case_id"], "case_identity": case_identity(record["inputs"]),
                     "baseline_prediction": base, "candidate_prediction": proposed,
                     "baseline_loss": b_loss, "candidate_loss": c_loss})
    b_mean = fsum(x / len(rows) for x in baseline_losses)
    c_mean = fsum(x / len(rows) for x in candidate_losses)
    reduction = (b_mean - c_mean) / b_mean if b_mean > 0 else None
    deltas = [b - c for b, c in zip(baseline_losses, candidate_losses)]
    wins, regressions = sum(x > 0 for x in deltas), sum(x < 0 for x in deltas)
    n = wins + regressions
    p_value = sum(comb(n, k) for k in range(wins, n + 1)) / 2 ** n if n else 1.0
    accepted = (reduction is not None and reduction >= policy.target_relative_error_reduction
                and regressions == 0 and p_value <= policy.significance_level)
    return {"metric": "mean_normalized_absolute_error_lower_is_better",
            "baseline_mean": b_mean, "candidate_mean": c_mean,
            "relative_error_reduction": reduction, "wins": wins,
            "validation_regressions": regressions, "sign_test_p_value": p_value,
            "candidate_for_review": accepted, "production_promotion_performed": False,
            "scientific_capability_certified": False, "cases": rows}


def build_checksum_index(root: str | Path) -> dict[str, Any]:
    root = Path(root).resolve(strict=True)
    entries = []
    for path in sorted(p for p in root.rglob("*") if p.is_file() and p.name != "checksum-index.json"):
        data = path.read_bytes()
        entries.append({"path": str(path.relative_to(root)), "bytes": len(data),
                        "sha256": sha256(data).hexdigest()})
    value = {"schema_version": "1.0", "entries": entries}
    value["index_sha256"] = digest(value)
    return value


def verify_checksum_index(root: str | Path, index: Mapping[str, Any]) -> bool:
    root = Path(root).resolve(strict=True)
    if set(index) != {"schema_version", "entries", "index_sha256"} or index["schema_version"] != "1.0":
        return False
    payload = {"schema_version": index["schema_version"], "entries": index["entries"]}
    if digest(payload) != index["index_sha256"]:
        return False
    expected = build_checksum_index(root)
    return expected["entries"] == index["entries"]
