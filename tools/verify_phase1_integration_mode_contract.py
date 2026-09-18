#!/usr/bin/env python3
"""Repository-backed verifier for the non-authenticating integration-mode packet.

This verifier treats Git objects as the source of repository identity.  Contract
fields are claims to check, never authority.  It deliberately does not merge,
authenticate publisher material, or promote any Project Om gate.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.machinery
import json
import os
from pathlib import Path, PurePosixPath
import platform
import re
import stat
import subprocess
import sys
import tarfile
import types
from typing import Any, Mapping


SHA1 = re.compile(r"^[0-9a-f]{40}$")
CONTRACT_KEYS = {
    "schema", "status", "decision", "authority", "candidate_base", "scope",
    "frozen_revisions", "integration_verifier", "workflow", "topology_options",
    "negative_evidence", "unresolved_dissent", "gates", "falsification_conditions",
}
REVISION_KEYS = {"commit", "tree", "parents", "manifest"}
MANIFEST_KEYS = {
    "path", "git_blob_sha1", "bytes", "sha256", "blob_count", "canonicalization",
}
IDENTITY_KEYS = {"path", "mode", "blob", "size"}
ALLOWED_MANIFEST_NAMES = {"main", "pr3", "pr105", "pr106", "pr107", "pr122"}


class VerificationError(RuntimeError):
    """Structured fail-closed verification error."""


def require(condition: bool, code: str) -> None:
    if not condition:
        raise VerificationError(code)


def strict_json(raw: bytes) -> Any:
    def pairs(values: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in values:
            if key in result:
                raise VerificationError("DUPLICATE_JSON_KEY:" + key)
            result[key] = value
        return result

    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise VerificationError("INVALID_JSON") from exc


def exact_keys(value: Any, expected: set[str], label: str) -> None:
    require(type(value) is dict, f"{label}:OBJECT_REQUIRED")
    actual = set(value)
    require(actual == expected, f"{label}:KEY_SET_MISMATCH:{sorted(actual ^ expected)}")


def safe_path(value: Any, label: str) -> str:
    require(type(value) is str and value != "", f"{label}:PATH_REQUIRED")
    path = PurePosixPath(value)
    require(not path.is_absolute(), f"{label}:ABSOLUTE_PATH")
    require(".." not in path.parts and "\\" not in value, f"{label}:UNSAFE_PATH")
    return value


def run_git(repo: Path, *args: str, input_bytes: bytes | None = None) -> bytes:
    completed = subprocess.run(
        ["git", "-C", str(repo), *args], input=input_bytes,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False, timeout=30,
    )
    if completed.returncode != 0:
        detail = completed.stderr.decode("utf-8", "replace").strip()[:300]
        raise VerificationError(f"GIT_COMMAND_FAILED:{args[0]}:{detail}")
    return completed.stdout


def object_type(repo: Path, identity: str) -> str:
    require(type(identity) is str and SHA1.fullmatch(identity) is not None, "INVALID_OBJECT_ID")
    return run_git(repo, "cat-file", "-t", identity).decode("ascii").strip()


def commit_identity(repo: Path, commit: str) -> tuple[str, list[str]]:
    require(object_type(repo, commit) == "commit", f"COMMIT_OBJECT_REQUIRED:{commit}")
    lines = run_git(repo, "cat-file", "-p", commit).decode("utf-8", "strict").splitlines()
    require(lines and lines[0].startswith("tree "), f"COMMIT_TREE_MISSING:{commit}")
    tree = lines[0][5:]
    parents: list[str] = []
    for line in lines[1:]:
        if line.startswith("parent "):
            parents.append(line[7:])
        elif line == "":
            break
    require(object_type(repo, tree) == "tree", f"TREE_OBJECT_REQUIRED:{tree}")
    return tree, parents


def recursive_tree(repo: Path, commit: str) -> list[dict[str, Any]]:
    raw = run_git(repo, "ls-tree", "-r", "-l", "-z", commit)
    entries: list[dict[str, Any]] = []
    for record in raw.split(b"\0"):
        if not record:
            continue
        try:
            header, path_raw = record.split(b"\t", 1)
            mode, kind, blob, size_raw = header.decode("ascii").split()
            path = path_raw.decode("utf-8", "strict")
        except (ValueError, UnicodeDecodeError) as exc:
            raise VerificationError("INVALID_LS_TREE_RECORD") from exc
        require(kind == "blob", f"NON_BLOB_RECURSIVE_ENTRY:{path}:{kind}")
        require(SHA1.fullmatch(blob) is not None, f"INVALID_TREE_BLOB:{path}")
        require(size_raw.isdigit(), f"INVALID_TREE_SIZE:{path}")
        entries.append({"path": path, "mode": mode, "blob": blob, "size": int(size_raw)})
    entries.sort(key=lambda item: item["path"])
    require(len({item["path"] for item in entries}) == len(entries), "DUPLICATE_TREE_PATH")
    return entries


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def candidate_entry(repo: Path, candidate: str, path: str) -> dict[str, Any]:
    raw = run_git(repo, "ls-tree", "-l", candidate, "--", path)
    require(raw.count(b"\n") == 1, f"CANDIDATE_PATH_MISSING_OR_AMBIGUOUS:{path}")
    header, found_path = raw.rstrip(b"\n").split(b"\t", 1)
    mode, kind, blob, size_raw = header.decode("ascii").split()
    require(kind == "blob" and found_path.decode("utf-8") == path, f"CANDIDATE_PATH_NOT_BLOB:{path}")
    return {"path": path, "mode": mode, "blob": blob, "size": int(size_raw)}


def validate_identity(repo: Path, candidate: str, claim: Any, label: str) -> dict[str, Any]:
    exact_keys(claim, IDENTITY_KEYS, label)
    path = safe_path(claim["path"], label)
    actual = candidate_entry(repo, candidate, path)
    require(actual == claim, f"{label}:IDENTITY_MISMATCH")
    raw = (repo / path).read_bytes()
    require(len(raw) == claim["size"] and git_blob(raw) == claim["blob"], f"{label}:WORKTREE_MISMATCH")
    return actual


def validate_contract_shape(contract: Any) -> None:
    exact_keys(contract, CONTRACT_KEYS, "CONTRACT")
    require(contract["schema"] == "project-om-phase1-integration-mode-contract/v2", "SCHEMA_MISMATCH")
    require(contract["status"] == "DRAFT_REVIEW_REQUIRED", "STATUS_MISMATCH")
    require(contract["decision"] == "REJECT_PENDING_INDEPENDENT_REVIEW", "DECISION_PROMOTION")
    require(contract["authority"] == "NON_AUTHENTICATING", "AUTHORITY_PROMOTION")
    exact_keys(contract["candidate_base"], {"commit", "tree", "required_parents"}, "CANDIDATE_BASE")
    exact_keys(contract["scope"], {
        "purpose", "creates_integration_head", "changes_frozen_source_heads",
        "changes_existing_workflows", "adds_dedicated_workflow",
        "changes_product_runtime", "permits_merge", "declared_additions",
    }, "SCOPE")
    scope = contract["scope"]
    for key in ("creates_integration_head", "changes_frozen_source_heads", "changes_existing_workflows", "changes_product_runtime", "permits_merge"):
        require(scope[key] is False, f"SCOPE_PROMOTION:{key}")
    require(scope["adds_dedicated_workflow"] is True, "NEW_DEDICATED_WORKFLOW_MUST_BE_DECLARED")
    additions = scope["declared_additions"]
    require(type(additions) is list and additions == sorted(additions), "DECLARED_ADDITIONS_NOT_SORTED")
    require(len(additions) == len(set(additions)), "DUPLICATE_DECLARED_ADDITION")
    for index, path in enumerate(additions):
        safe_path(path, f"DECLARED_ADDITION:{index}")
    revisions = contract["frozen_revisions"]
    require(type(revisions) is dict and set(revisions) == ALLOWED_MANIFEST_NAMES, "REVISION_SET_MISMATCH")
    for name, revision in revisions.items():
        exact_keys(revision, REVISION_KEYS, f"REVISION:{name}")
        exact_keys(revision["manifest"], MANIFEST_KEYS, f"MANIFEST:{name}")
    exact_keys(contract["integration_verifier"], {
        "revision_binding", "identity", "execution", "receipt_schema",
    }, "INTEGRATION_VERIFIER")
    exact_keys(contract["workflow"], {"identity", "event", "exact_head_checkout"}, "WORKFLOW")
    exact_keys(contract["topology_options"], {"direct_ref", "two_parent_merge"}, "TOPOLOGY_OPTIONS")
    exact_keys(contract["gates"], {
        "publisher_authenticated_source_bodies", "vishnu", "mahesh", "phase1",
        "scientific_or_physical_authorization",
    }, "GATES")
    require(contract["gates"] == {
        "publisher_authenticated_source_bodies": "0/4", "vishnu": "NOT_GRANTED",
        "mahesh": "DIGITAL_ONLY", "phase1": "IN_PROGRESS",
        "scientific_or_physical_authorization": False,
    }, "GATE_PROMOTION")


AUDIT_ROOT = Path("/tmp/project-om-phase1-integration-cycle200")
CPYTHON_SOURCE_NAME = "Python-3.12.14.tar.xz"
CPYTHON_SOURCE_BYTES = 20820300
CPYTHON_SOURCE_SHA256 = "5c8462af5790baf43a321a1559dbe0db06d1be4300fb85fb53c40060668e548a"
CPYTHON_SOURCE_PATH = AUDIT_ROOT / "runtime" / CPYTHON_SOURCE_NAME
RUNTIME_PYCACHE_ROOT = AUDIT_ROOT / "runtime-pycache"
MAX_RUNTIME_ARCHIVE_MEMBERS = 10000
MAX_RUNTIME_ARCHIVE_BYTES = 512 * 1024 * 1024
MAX_PURE_PYTHON_MODULES = 512
MAX_PURE_PYTHON_BYTES = 32 * 1024 * 1024
RUNTIME_POLICY_PATHS = {
    "tools/verify_phase1_integration_mode_contract.py",
    "tests/test_phase1_integration_repository_verifier.py",
}
RENAMED_FROZEN_MODULE_ENTRY_CONTRACT = {
    "registry_key": "_collections_abc",
    "object_name": "collections.abc",
    "frozen_spec_name": "_collections_abc",
    "frozen_origin": "frozen",
    "frozen_loader": "FrozenImporter",
    "module_source_path": "_collections_abc.py",
    "module_source_bytes": 32089,
    "module_source_sha256": "d4945c8410c4bab351741b04bca3de066f7c27ed7e38df89e206a96617102ffb",
    "owner_registry_key": "collections.abc",
    "owner_object_name": "collections.abc",
    "owner_spec_name": "collections.abc",
    "owner_source_path": "collections/abc.py",
    "owner_source_bytes": 119,
    "owner_source_sha256": "9cb4208f99128a0489b6c8e6c61637617dd7d4250c59e065491957eda084dd10",
    "owner_loader": "SourceFileLoader",
    "code_graph_sha256": "33cace6ec7b4ee6cc8b2902a13b0a4d3b0aa4e2e9548e7e581f68931d1c97387",
}


def _regular_identity(path: Path) -> dict[str, Any]:
    absolute = path.absolute()
    metadata = absolute.lstat()
    resolved = absolute.resolve(strict=True)
    require(absolute == resolved and stat.S_ISREG(metadata.st_mode), "RUNTIME_REGULAR_FILE_REQUIRED")
    raw = resolved.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def _identity_aggregate(values: Mapping[str, Mapping[str, Any]]) -> str:
    digest = hashlib.sha256()
    for name in sorted(values):
        item = values[name]
        digest.update(name.encode("utf-8"))
        digest.update(b"\0")
        digest.update(str(item["bytes"]).encode("ascii"))
        digest.update(b"\0")
        digest.update(str(item["sha256"]).encode("ascii"))
        digest.update(b"\n")
    return digest.hexdigest()


def _load_cpython_source_index() -> tuple[dict[str, bytes], dict[str, Any]]:
    try:
        entries = sorted(item.name for item in CPYTHON_SOURCE_PATH.parent.iterdir())
    except OSError as exc:
        raise VerificationError("CPYTHON_SOURCE_ARCHIVE_MISSING") from exc
    require(entries == [CPYTHON_SOURCE_NAME], "EXACT_SINGLE_CPYTHON_SOURCE_ARCHIVE_REQUIRED")
    identity = _regular_identity(CPYTHON_SOURCE_PATH)
    require(identity == {"bytes": CPYTHON_SOURCE_BYTES, "sha256": CPYTHON_SOURCE_SHA256},
            "CPYTHON_SOURCE_ARCHIVE_IDENTITY_MISMATCH")
    source: dict[str, bytes] = {}
    member_count = expanded_bytes = 0
    prefix = "Python-3.12.14/Lib/"
    try:
        with tarfile.open(CPYTHON_SOURCE_PATH, mode="r:xz") as archive:
            for member in archive:
                member_count += 1
                require(member_count <= MAX_RUNTIME_ARCHIVE_MEMBERS,
                        "CPYTHON_SOURCE_MEMBER_BUDGET_EXCEEDED")
                require(member.size >= 0, "CPYTHON_SOURCE_NEGATIVE_MEMBER_SIZE")
                expanded_bytes += member.size
                require(expanded_bytes <= MAX_RUNTIME_ARCHIVE_BYTES,
                        "CPYTHON_SOURCE_BYTE_BUDGET_EXCEEDED")
                name = member.name.rstrip("/")
                if not name.startswith(prefix) or not name.endswith(".py"):
                    continue
                relative = safe_path(name[len(prefix):], "CPYTHON_MEMBER")
                require(member.isreg() and relative not in source,
                        "CPYTHON_SOURCE_MEMBER_INVALID")
                extracted = archive.extractfile(member)
                require(extracted is not None, "CPYTHON_SOURCE_MEMBER_UNREADABLE")
                raw = extracted.read(MAX_PURE_PYTHON_BYTES + 1)
                require(len(raw) == member.size, "CPYTHON_SOURCE_MEMBER_SIZE_MISMATCH")
                source[relative] = raw
    except (OSError, EOFError, tarfile.TarError) as exc:
        raise VerificationError("CPYTHON_SOURCE_ARCHIVE_READ_FAILED") from exc
    require(bool(source), "CPYTHON_SOURCE_STDLIB_EMPTY")
    identities = {
        name: {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
        for name, raw in source.items()
    }
    return source, {
        "archive_name": CPYTHON_SOURCE_NAME,
        "archive_bytes": CPYTHON_SOURCE_BYTES,
        "archive_sha256": CPYTHON_SOURCE_SHA256,
        "archive_url": "https://www.python.org/ftp/python/3.12.14/Python-3.12.14.tar.xz",
        "archive_accessed_utc_date": "2026-09-18",
        "member_count": member_count,
        "expanded_bytes": expanded_bytes,
        "stdlib_python_file_count": len(identities),
        "stdlib_python_aggregate_sha256": _identity_aggregate(identities),
    }


def _loaded_native_runtime() -> dict[str, Any]:
    require(platform.system() == "Linux" and platform.machine() == "x86_64",
            "SUPPORTED_LINUX_X86_64_RUNTIME_REQUIRED")
    executable = Path(sys.executable).resolve(strict=True)
    try:
        rows = Path("/proc/self/maps").read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError) as exc:
        raise VerificationError("LOADED_RUNTIME_MAP_UNAVAILABLE") from exc
    loaded: set[Path] = {executable}
    for row in rows:
        fields = row.split(maxsplit=5)
        if len(fields) != 6 or not fields[5].startswith("/"):
            continue
        raw = fields[5]
        require(not raw.endswith(" (deleted)"), "DELETED_LOADED_RUNTIME_OBJECT_REJECTED")
        path = Path(raw)
        if path.name.endswith(".so") or ".so." in path.name:
            loaded.add(path.resolve(strict=True))
    identities = {str(path): _regular_identity(path) for path in sorted(loaded, key=str)}
    shared = {
        path: item for path, item in identities.items()
        if Path(path).name.endswith(".so") or ".so." in Path(path).name
    }
    require(bool(shared), "LOADED_SHARED_RUNTIME_REQUIRED")
    return {
        "python_executable": str(executable),
        "python_executable_bytes": identities[str(executable)]["bytes"],
        "python_executable_sha256": identities[str(executable)]["sha256"],
        "loaded_runtime_objects": identities,
        "loaded_runtime_object_count": len(identities),
        "loaded_runtime_aggregate_sha256": _identity_aggregate(identities),
        "loaded_shared_objects": shared,
        "loaded_shared_object_count": len(shared),
        "python_cache_tag": sys.implementation.cache_tag,
    }


def _bootstrap_evidence(repo: Path) -> tuple[
    dict[str, dict[str, Any]], dict[str, frozenset[str]],
    dict[str, dict[str, Any]], dict[str, Any],
]:
    baseline = getattr(sys, "_project_om_source_baseline", None)
    records = getattr(sys, "_project_om_executed_source_records", None)
    startup = getattr(sys, "_project_om_startup_source_baseline", None)
    bootstrap = getattr(sys, "_project_om_trusted_bootstrap", None)
    require(type(baseline) is dict and set(baseline) == RUNTIME_POLICY_PATHS,
            "TRUSTED_BOOTSTRAP_BASELINE_REQUIRED")
    require(type(records) is dict and type(startup) is dict and type(bootstrap) is dict,
            "TRUSTED_BOOTSTRAP_EVIDENCE_REQUIRED")
    normalized: dict[str, dict[str, Any]] = {}
    for relative in sorted(RUNTIME_POLICY_PATHS):
        current = _regular_identity(repo / relative)
        require(baseline.get(relative) == current, "BOOTSTRAP_SOURCE_CHANGED_AFTER_SNAPSHOT")
        normalized[relative] = current
    bootstrap_path = Path(str(bootstrap.get("path", ""))).resolve(strict=True)
    require(bootstrap_path == (AUDIT_ROOT / "trusted-bootstrap.py").resolve(strict=True),
            "TRUSTED_BOOTSTRAP_PATH_MISMATCH")
    current_bootstrap = {"path": str(bootstrap_path), **_regular_identity(bootstrap_path)}
    require(bootstrap == current_bootstrap, "TRUSTED_BOOTSTRAP_CHANGED_DURING_AUDIT")
    executed: dict[str, frozenset[str]] = {}
    total = 0
    for filename, values in records.items():
        require(type(filename) is str and type(values) is list,
                "EXECUTED_SOURCE_RECORD_SCHEMA_INVALID")
        hashes: set[str] = set()
        for raw in values:
            require(type(raw) is bytes and len(raw) <= 4 * 1024 * 1024,
                    "EXECUTED_SOURCE_RECORD_SCHEMA_INVALID")
            total += len(raw)
            require(total <= MAX_PURE_PYTHON_BYTES, "EXECUTED_SOURCE_RECORD_BUDGET_EXCEEDED")
            hashes.add(hashlib.sha256(raw).hexdigest())
        executed[str(Path(filename).resolve(strict=False))] = frozenset(hashes)
    normalized_startup: dict[str, dict[str, Any]] = {}
    for path_value, expected in startup.items():
        require(type(path_value) is str and type(expected) is dict,
                "STARTUP_SOURCE_BASELINE_SCHEMA_INVALID")
        path = Path(path_value).resolve(strict=True)
        current = _regular_identity(path)
        require(expected == current, "STARTUP_SOURCE_CHANGED_AFTER_SNAPSHOT")
        normalized_startup[str(path)] = current
    return normalized, executed, normalized_startup, current_bootstrap


def _canonical_source_loader(module_name: str, module: object, resolved: Path) -> str:
    spec = getattr(module, "__spec__", None)
    loader = getattr(spec, "loader", None)
    require(type(loader) is importlib.machinery.SourceFileLoader,
            "CANONICAL_SOURCE_FILE_LOADER_REQUIRED")
    canonical_name = getattr(module, "__name__", None)
    require(type(canonical_name) is str and sys.modules.get(canonical_name) is module,
            "SOURCE_MODULE_CANONICAL_NAME_MISMATCH")
    require(
        getattr(module, "__loader__", None) is loader
        and getattr(spec, "name", None) == canonical_name
        and getattr(loader, "name", None) == canonical_name
        and Path(getattr(loader, "path", "")).resolve(strict=True) == resolved
        and getattr(spec, "origin", None) == str(resolved)
        and getattr(module, "__file__", None) == str(resolved),
        "SOURCE_LOADER_ORIGIN_RELATIONSHIP_MISMATCH",
    )
    return type(loader).__name__


def validate_renamed_frozen_module_entry_contract(value: Any) -> dict[str, Any]:
    exact_keys(value, set(RENAMED_FROZEN_MODULE_ENTRY_CONTRACT), "RENAMED_FROZEN_MODULE_ENTRY")
    require(value == RENAMED_FROZEN_MODULE_ENTRY_CONTRACT,
            "RENAMED_FROZEN_MODULE_ENTRY_TUPLE_MISMATCH")
    return dict(value)


def _canonical_code_value(value: Any) -> list[Any]:
    if type(value) is types.CodeType:
        return ["code", _canonical_code_graph(value)]
    if type(value) is tuple:
        return ["tuple", [_canonical_code_value(item) for item in value]]
    if type(value) is frozenset:
        items = [_canonical_code_value(item) for item in value]
        items.sort(key=lambda item: json.dumps(item, sort_keys=True, separators=(",", ":")))
        return ["frozenset", items]
    if type(value) is bytes:
        return ["bytes", value.hex()]
    if type(value) is str:
        return ["str", value]
    if value is None:
        return ["none"]
    if value is Ellipsis:
        return ["ellipsis"]
    if type(value) is bool:
        return ["bool", value]
    if type(value) is int:
        return ["int", str(value)]
    if type(value) is float:
        return ["float", value.hex()]
    if type(value) is complex:
        return ["complex", value.real.hex(), value.imag.hex()]
    raise VerificationError("RENAMED_FROZEN_UNSUPPORTED_CODE_CONSTANT:" + type(value).__name__)


def _canonical_code_graph(code: types.CodeType) -> dict[str, Any]:
    require(type(code) is types.CodeType, "RENAMED_FROZEN_CODE_OBJECT_REQUIRED")
    return {
        "argcount": code.co_argcount,
        "posonlyargcount": code.co_posonlyargcount,
        "kwonlyargcount": code.co_kwonlyargcount,
        "nlocals": code.co_nlocals,
        "stacksize": code.co_stacksize,
        "flags": code.co_flags,
        "code": code.co_code.hex(),
        "consts": [_canonical_code_value(value) for value in code.co_consts],
        "names": list(code.co_names),
        "varnames": list(code.co_varnames),
        "firstlineno": code.co_firstlineno,
        "linetable": code.co_linetable.hex(),
        "exceptiontable": code.co_exceptiontable.hex(),
        "freevars": list(code.co_freevars),
        "cellvars": list(code.co_cellvars),
        "name": code.co_name,
        "qualname": code.co_qualname,
    }


def _code_graph_fingerprint(code: types.CodeType) -> tuple[bytes, str]:
    encoded = (
        json.dumps(_canonical_code_graph(code), sort_keys=True, separators=(",", ":"))
        + "\n"
    ).encode("utf-8")
    return encoded, hashlib.sha256(encoded).hexdigest()


def _validate_renamed_frozen_module_entry(
    module_name: str,
    module: types.ModuleType,
    source: Mapping[str, bytes],
    stdlib_root: Path,
) -> dict[str, Any]:
    require(module_name == "_collections_abc", "UNDECLARED_MODULE_ALIAS:" + module_name)
    require(getattr(module, "__name__", None) == "collections.abc",
            "RENAMED_FROZEN_OBJECT_NAME_MISMATCH")
    spec = getattr(module, "__spec__", None)
    require(
        spec is not None
        and getattr(spec, "name", None) == "_collections_abc"
        and getattr(spec, "origin", None) == "frozen"
        and getattr(spec, "loader", None) is importlib.machinery.FrozenImporter
        and getattr(module, "__loader__", None) is importlib.machinery.FrozenImporter,
        "RENAMED_FROZEN_SPEC_OR_LOADER_MISMATCH",
    )
    owner = sys.modules.get("collections.abc")
    require(isinstance(owner, types.ModuleType), "RENAMED_FROZEN_OWNER_MISSING")
    require(owner is not module, "RENAMED_FROZEN_OWNER_MUST_BE_DISTINCT")
    owner_spec = getattr(owner, "__spec__", None)
    owner_loader = getattr(owner_spec, "loader", None)
    module_path = (stdlib_root / "_collections_abc.py").resolve(strict=True)
    owner_path = (stdlib_root / "collections" / "abc.py").resolve(strict=True)
    require(
        getattr(module, "__file__", None) == str(module_path)
        and getattr(owner, "__name__", None) == "collections.abc"
        and getattr(owner, "__file__", None) == str(owner_path)
        and owner_spec is not None
        and getattr(owner_spec, "name", None) == "collections.abc"
        and getattr(owner_spec, "origin", None) == str(owner_path)
        and type(owner_loader) is importlib.machinery.SourceFileLoader
        and getattr(owner, "__loader__", None) is owner_loader
        and getattr(owner_loader, "name", None) == "collections.abc"
        and Path(getattr(owner_loader, "path", "")).resolve(strict=True) == owner_path,
        "RENAMED_FROZEN_OWNER_SOURCE_IDENTITY_MISMATCH",
    )
    module_raw = source.get("_collections_abc.py")
    owner_raw = source.get("collections/abc.py")
    require(type(module_raw) is bytes and type(owner_raw) is bytes,
            "RENAMED_FROZEN_ARCHIVE_SOURCE_MISSING")
    module_identity = {"bytes": len(module_raw), "sha256": hashlib.sha256(module_raw).hexdigest()}
    owner_identity = {"bytes": len(owner_raw), "sha256": hashlib.sha256(owner_raw).hexdigest()}
    require(
        module_identity == {
            "bytes": 32089,
            "sha256": "d4945c8410c4bab351741b04bca3de066f7c27ed7e38df89e206a96617102ffb",
        }
        and owner_identity == {
            "bytes": 119,
            "sha256": "9cb4208f99128a0489b6c8e6c61637617dd7d4250c59e065491957eda084dd10",
        },
        "RENAMED_FROZEN_ARCHIVE_SOURCE_IDENTITY_MISMATCH",
    )
    require(_regular_identity(module_path) == module_identity
            and _regular_identity(owner_path) == owner_identity,
            "RENAMED_FROZEN_INSTALLED_SOURCE_IDENTITY_MISMATCH")
    frozen_code = importlib.machinery.FrozenImporter.get_code("_collections_abc")
    require(type(frozen_code) is types.CodeType, "RENAMED_FROZEN_CODE_OBJECT_REQUIRED")
    archive_code = compile(
        module_raw,
        CPYTHON_SOURCE_NAME + "!Lib/_collections_abc.py",
        "exec",
        dont_inherit=True,
        optimize=-1,
    )
    frozen_graph, frozen_fingerprint = _code_graph_fingerprint(frozen_code)
    archive_graph, archive_fingerprint = _code_graph_fingerprint(archive_code)
    require(
        frozen_graph == archive_graph
        and frozen_fingerprint == archive_fingerprint
        and frozen_fingerprint == "33cace6ec7b4ee6cc8b2902a13b0a4d3b0aa4e2e9548e7e581f68931d1c97387",
        "RENAMED_FROZEN_CODE_GRAPH_MISMATCH",
    )
    observed = {
        "registry_key": module_name,
        "object_name": str(module.__name__),
        "frozen_spec_name": str(spec.name),
        "frozen_origin": str(spec.origin),
        "frozen_loader": importlib.machinery.FrozenImporter.__name__,
        "module_source_path": "_collections_abc.py",
        "module_source_bytes": module_identity["bytes"],
        "module_source_sha256": module_identity["sha256"],
        "owner_registry_key": "collections.abc",
        "owner_object_name": str(owner.__name__),
        "owner_spec_name": str(owner_spec.name),
        "owner_source_path": "collections/abc.py",
        "owner_source_bytes": owner_identity["bytes"],
        "owner_source_sha256": owner_identity["sha256"],
        "owner_loader": type(owner_loader).__name__,
        "code_graph_sha256": frozen_fingerprint,
    }
    return validate_renamed_frozen_module_entry_contract(observed)


def _pure_python_runtime(
    repo: Path,
    candidate: str,
    native: Mapping[str, Any],
) -> dict[str, Any]:
    source, source_receipt = _load_cpython_source_index()
    baseline, executed, startup, bootstrap = _bootstrap_evidence(repo)
    stdlib_root = Path(os.__file__).resolve(strict=True).parent
    inventories: dict[str, dict[str, Any]] = {}
    non_module_aliases: dict[str, str] = {}
    renamed_frozen_entry: dict[str, Any] | None = None
    frozen: dict[str, str] = {}
    namespaces: dict[str, list[str]] = {}
    total = 0
    candidate_paths = {item["path"]: item for item in recursive_tree(repo, candidate)}
    for module_name, module in sorted(sys.modules.items()):
        if module is None:
            continue
        if not isinstance(module, types.ModuleType):
            owner = sys.modules.get("typing")
            suffix = module_name.removeprefix("typing.")
            require(
                module_name in {"typing.io", "typing.re"}
                and isinstance(owner, types.ModuleType)
                and getattr(owner, suffix, None) is module
                and getattr(module, "__module__", None) == "typing",
                "NON_MODULE_SYS_MODULES_ENTRY_REJECTED",
            )
            non_module_aliases[module_name] = "typing.py#" + suffix
            continue
        canonical_name = getattr(module, "__name__", module_name)
        if module_name != canonical_name:
            require(renamed_frozen_entry is None,
                    "EXTRA_RENAMED_FROZEN_MODULE_ENTRY:" + module_name)
            renamed_frozen_entry = _validate_renamed_frozen_module_entry(
                module_name, module, source, stdlib_root
            )
            continue
        spec = getattr(module, "__spec__", None)
        origin = getattr(spec, "origin", None)
        if origin in {"built-in", "frozen"}:
            frozen[module_name] = str(origin)
            continue
        file_value = getattr(module, "__file__", None)
        if file_value is None:
            loader = getattr(spec, "loader", None)
            locations = getattr(spec, "submodule_search_locations", None)
            require(
                spec is not None and type(loader) is importlib.machinery.NamespaceLoader
                and getattr(module, "__loader__", None) is loader and locations is not None,
                "NO_FILE_CODE_BEARING_MODULE_REJECTED:" + module_name,
            )
            allowed = {"__name__", "__doc__", "__package__", "__loader__", "__spec__",
                       "__path__", "__file__", "__builtins__"}
            require(all(key in allowed or isinstance(value, types.ModuleType)
                        for key, value in vars(module).items()),
                    "NAMESPACE_MODULE_NOT_INERT")
            namespaces[module_name] = sorted(str(Path(x).resolve(strict=True)) for x in locations)
            continue
        require(type(file_value) is str and not file_value.endswith(".pyc"),
                "PURE_PYTHON_BYTECODE_ORIGIN_REJECTED")
        resolved = Path(file_value).resolve(strict=True)
        if not file_value.endswith(".py"):
            loader = getattr(spec, "loader", None)
            require(
                spec is not None and type(loader) is importlib.machinery.ExtensionFileLoader
                and getattr(module, "__loader__", None) is loader
                and getattr(spec, "name", None) == module_name
                and getattr(loader, "name", None) == module_name
                and Path(getattr(loader, "path", "")).resolve(strict=True) == resolved
                and Path(str(origin)).resolve(strict=True) == resolved
                and str(resolved) in native["loaded_runtime_objects"],
                "CANONICAL_EXTENSION_LOADER_REQUIRED",
            )
            continue
        if resolved == Path(str(bootstrap["path"])):
            loader = getattr(module, "__loader__", None)
            require(module_name == "__main__" and
                    type(loader) is importlib.machinery.SourceFileLoader,
                    "TRUSTED_BOOTSTRAP_LOADER_MISMATCH")
            identity = _regular_identity(resolved)
            category = "trusted_workflow_bootstrap"
            evidence = ".github/workflows/phase1-integration-mode-verification.yml#trusted-bootstrap"
            relative = resolved.name
            loader_name = type(loader).__name__
        else:
            loader_name = _canonical_source_loader(module_name, module, resolved)
            try:
                repo_relative = resolved.relative_to(repo).as_posix()
            except ValueError:
                repo_relative = None
            try:
                stdlib_relative = resolved.relative_to(stdlib_root).as_posix()
            except ValueError:
                stdlib_relative = None
            if repo_relative is not None:
                require(repo_relative in RUNTIME_POLICY_PATHS,
                        "UNREVIEWED_POLICY_PYTHON_MODULE_LOADED")
                actual = _regular_identity(resolved)
                entry = candidate_paths.get(repo_relative)
                require(entry is not None and entry["size"] == actual["bytes"]
                        and entry["blob"] == git_blob(resolved.read_bytes()),
                        "POLICY_RUNTIME_SOURCE_IDENTITY_MISMATCH")
                identity = actual
                category = "reviewed_candidate_policy"
                evidence = repo_relative
                relative = repo_relative
            elif stdlib_relative is not None:
                expected_raw = source.get(stdlib_relative)
                require(expected_raw is not None, "CPYTHON_SOURCE_MEMBER_MISSING")
                identity = _regular_identity(resolved)
                require(identity == {
                    "bytes": len(expected_raw),
                    "sha256": hashlib.sha256(expected_raw).hexdigest(),
                }, "CPYTHON_STDLIB_SOURCE_MISMATCH")
                category = "psf_cpython_source_archive"
                evidence = CPYTHON_SOURCE_NAME + "!Lib/" + stdlib_relative
                relative = stdlib_relative
            else:
                raise VerificationError("PURE_PYTHON_RUNTIME_ROOT_ESCAPE")
            require(
                executed.get(str(resolved)) == frozenset({str(identity["sha256"])})
                or startup.get(str(resolved)) == identity,
                "EXECUTED_SOURCE_BYTES_MISMATCH:" + module_name,
            )
        total += int(identity["bytes"])
        require(len(inventories) < MAX_PURE_PYTHON_MODULES,
                "PURE_PYTHON_MODULE_COUNT_BUDGET_EXCEEDED")
        require(total <= MAX_PURE_PYTHON_BYTES, "PURE_PYTHON_MODULE_BYTE_BUDGET_EXCEEDED")
        inventories[module_name] = {
            "category": category, "relative_path": relative,
            "bytes": identity["bytes"], "sha256": identity["sha256"],
            "independent_evidence_path": evidence, "loader": loader_name,
        }
    require(renamed_frozen_entry is not None, "RENAMED_FROZEN_MODULE_ENTRY_MISSING")
    return {
        **source_receipt,
        "loaded_pure_python_modules": inventories,
        "loaded_pure_python_module_count": len(inventories),
        "loaded_pure_python_total_bytes": total,
        "loaded_pure_python_aggregate_sha256": _identity_aggregate(inventories),
        "non_module_compatibility_aliases": non_module_aliases,
        "renamed_frozen_module_entry": renamed_frozen_entry,
        "frozen_or_builtin_modules": frozen,
        "inert_namespace_modules": namespaces,
        "bootstrap_source_baseline": baseline,
        "trusted_startup_source_baseline": startup,
        "trusted_bootstrap": bootstrap,
        "pre_post_source_match": True,
        "unknown_or_no_file_modules_fail_closed": True,
    }


def inspect_runtime_closure(repo: Path, candidate: str) -> dict[str, Any]:
    require(platform.python_implementation() == "CPython"
            and platform.python_version() == "3.12.14",
            "EXACT_CPYTHON_RUNTIME_VERSION_REQUIRED")
    expected_cache = RUNTIME_PYCACHE_ROOT.resolve(strict=False)
    actual_cache = Path(sys.pycache_prefix).resolve(strict=False) if sys.pycache_prefix else None
    require(sys.flags.isolated == 1 and sys.flags.no_site == 1
            and sys.dont_write_bytecode and actual_cache == expected_cache,
            "ISOLATED_NO_SITE_NO_BYTECODE_PYTHON_REQUIRED")
    native = _loaded_native_runtime()
    pure = _pure_python_runtime(repo, candidate, native)
    return {
        "python_implementation": platform.python_implementation(),
        "python_version": platform.python_version(),
        "python_isolated": True,
        "python_no_site": True,
        "python_no_bytecode": True,
        "platform_system": platform.system(),
        "platform_machine": platform.machine(),
        **native,
        "pure_python_runtime": pure,
    }


def authoritative_run_provenance() -> dict[str, str]:
    return {
        "classification": "INFORMATIONAL_ENVIRONMENT_EXCLUDED",
        "authority": "NONE",
        "reason": "CALLER_CONTROLLED_GITHUB_ENVIRONMENT_IS_NOT_EXTERNAL_EVIDENCE",
    }



def verify(repo: Path, contract_path: Path, candidate: str) -> dict[str, Any]:
    repo = repo.resolve(strict=True)
    require((repo / ".git").exists(), "GIT_REPOSITORY_REQUIRED")
    raw_contract = contract_path.read_bytes()
    contract = strict_json(raw_contract)
    validate_contract_shape(contract)

    candidate_tree, candidate_parents = commit_identity(repo, candidate)
    base = contract["candidate_base"]
    base_tree, _ = commit_identity(repo, base["commit"])
    require(base_tree == base["tree"], "BASE_TREE_MISMATCH")
    require(candidate_parents == base["required_parents"], "CANDIDATE_PARENT_MISMATCH")

    changed_raw = run_git(repo, "diff-tree", "--no-commit-id", "--name-status", "-r", candidate_parents[0], candidate)
    changed: list[str] = []
    for line in changed_raw.decode("utf-8", "strict").splitlines():
        status, path = line.split("\t", 1)
        require(status == "A", f"NON_ADDITIVE_CHANGE:{status}:{path}")
        changed.append(path)
    require(sorted(changed) == contract["scope"]["declared_additions"], "DECLARED_DIFF_MISMATCH")

    manifest_results: dict[str, Any] = {}
    for name in sorted(contract["frozen_revisions"]):
        revision = contract["frozen_revisions"][name]
        commit = revision["commit"]
        tree, parents = commit_identity(repo, commit)
        require(tree == revision["tree"], f"REVISION_TREE_MISMATCH:{name}")
        require(parents == revision["parents"], f"REVISION_PARENT_MISMATCH:{name}")
        metadata = revision["manifest"]
        path = safe_path(metadata["path"], f"MANIFEST:{name}")
        raw = (repo / path).read_bytes()
        require(len(raw) == metadata["bytes"], f"MANIFEST_BYTES_MISMATCH:{name}")
        require(hashlib.sha256(raw).hexdigest() == metadata["sha256"], f"MANIFEST_SHA256_MISMATCH:{name}")
        require(git_blob(raw) == metadata["git_blob_sha1"], f"MANIFEST_BLOB_MISMATCH:{name}")
        entries = strict_json(raw)
        require(type(entries) is list and len(entries) == metadata["blob_count"], f"MANIFEST_COUNT_MISMATCH:{name}")
        for index, entry in enumerate(entries):
            exact_keys(entry, IDENTITY_KEYS, f"MANIFEST_ENTRY:{name}:{index}")
            safe_path(entry["path"], f"MANIFEST_ENTRY:{name}:{index}")
        canonical = (json.dumps(entries, ensure_ascii=True, separators=(",", ":")) + "\n").encode("ascii")
        require(raw == canonical, f"MANIFEST_NONCANONICAL:{name}")
        require(entries == recursive_tree(repo, commit), f"REPOSITORY_MANIFEST_MISMATCH:{name}")
        manifest_results[name] = {
            "commit": commit, "tree": tree, "parents": parents,
            "manifest_blob": metadata["git_blob_sha1"], "blob_count": len(entries),
        }

    verifier = validate_identity(repo, candidate, contract["integration_verifier"]["identity"], "INTEGRATION_VERIFIER")
    workflow = validate_identity(repo, candidate, contract["workflow"]["identity"], "WORKFLOW")
    require(contract["integration_verifier"]["revision_binding"] == "RUNTIME_EXACT_CANDIDATE_HEAD", "VERIFIER_REVISION_UNBOUND")
    require(contract["integration_verifier"]["execution"] == "MUST_EXIT_ZERO_AND_EMIT_RECEIPT", "VERIFIER_EXECUTION_UNBOUND")
    require(contract["integration_verifier"]["receipt_schema"] == "project-om-phase1-integration-verification-receipt/v2", "RECEIPT_SCHEMA_UNBOUND")

    direct = contract["topology_options"]["direct_ref"]
    merge = contract["topology_options"]["two_parent_merge"]
    require(direct["required_head_commit"] == contract["frozen_revisions"]["pr122"]["commit"], "DIRECT_REF_LINK_MISMATCH")
    require(direct["required_head_tree"] == contract["frozen_revisions"]["pr122"]["tree"], "DIRECT_REF_TREE_MISMATCH")
    require(merge["required_ordered_parents"] == [
        contract["frozen_revisions"]["pr3"]["commit"],
        contract["frozen_revisions"]["pr122"]["commit"],
    ], "MERGE_PARENT_LINK_MISMATCH")
    require(merge["required_result_tree"] == contract["frozen_revisions"]["pr122"]["tree"], "MERGE_TREE_LINK_MISMATCH")

    executable = Path(sys.executable).resolve(strict=True)
    executable_raw = executable.read_bytes()
    return {
        "schema": "project-om-phase1-integration-verification-receipt/v2",
        "decision": "REJECT_PENDING_INDEPENDENT_REVIEW",
        "authority": "NON_AUTHENTICATING",
        "candidate": {"commit": candidate, "tree": candidate_tree, "parents": candidate_parents},
        "subject_revisions": manifest_results,
        "verifier": verifier,
        "workflow": workflow,
        "runtime": inspect_runtime_closure(repo, candidate),
        "run_provenance": authoritative_run_provenance(),
        "checks": {
            "closed_schema": "PASS", "candidate_parent_and_diff": "PASS",
            "git_object_resolution": "PASS", "recursive_manifest_equality": "PASS",
            "verifier_and_workflow_binding": "PASS", "linked_all_zero_attack": "REJECTED",
            "unbound_verifier_attack": "REJECTED",
            "forged_environment_attack": "REJECTED_BY_EXCLUSION",
            "executed_runtime_closure": "PASS",
        },
        "gates": contract["gates"],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True, type=Path)
    parser.add_argument("--contract", required=True, type=Path)
    parser.add_argument("--candidate-head", required=True)
    parser.add_argument("--receipt", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        receipt = verify(args.repo, args.contract, args.candidate_head)
        encoded = (json.dumps(receipt, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
        args.receipt.parent.mkdir(parents=True, exist_ok=True)
        args.receipt.write_bytes(encoded)
        print(f"PASS_NON_AUTHENTICATING bytes={len(encoded)} sha256={hashlib.sha256(encoded).hexdigest()}")
        return 0
    except (OSError, subprocess.SubprocessError, VerificationError) as exc:
        print(f"REJECT:{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
