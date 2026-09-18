#!/usr/bin/env python3
"""Fail-closed, non-authenticating additive CI audit for the PR107 sidecar.

This tool only proves a narrow Git layout and replays the already bounded
publisher-manifest contract in a fresh Python process.  It does not authenticate
a publisher or source body, promote evidence, grant a scientific/safety gate,
or authorize physical work.  Run it only from an inspected trusted checkout.
"""
from __future__ import annotations

import argparse
import csv
from hashlib import sha1, sha256
import importlib.metadata
import importlib.machinery
import io
import json
import os
from pathlib import Path
import platform
import re
import stat
import subprocess
import sys
import tarfile
from typing import Mapping
import types
import zipfile

# The hash-locked wheel includes an optional Cython extension that creates an
# uninspectable in-memory module. This audit forces PyYAML's source-only path
# so every executed parser module has canonical source.
sys.modules["yaml.cyaml"] = None

try:
    import yaml
    from yaml.nodes import MappingNode, ScalarNode, SequenceNode
    from yaml.tokens import (
        AliasToken,
        AnchorToken,
        DirectiveToken,
        DocumentEndToken,
        DocumentStartToken,
        FlowMappingEndToken,
        FlowMappingStartToken,
        FlowSequenceEndToken,
        FlowSequenceStartToken,
        TagToken,
    )
except (ImportError, AttributeError):  # Fail closed when the declared dependency is absent.
    yaml = None
    MappingNode = None
    ScalarNode = None
    SequenceNode = None
    AliasToken = AnchorToken = DirectiveToken = None
    DocumentEndToken = DocumentStartToken = None
    FlowMappingEndToken = FlowMappingStartToken = None
    FlowSequenceEndToken = FlowSequenceStartToken = None
    TagToken = None


EXPECTED_PARENT = "9cb4dea3985ecfee3a735082e347bd5c6c170f06"
EXPECTED_PARENT_TREE = "fc8877e4a2c44f2bfdb7601b8c89ae35eca928f9"
VERIFIER_PATH = "tools/verify_pr107_sidecar_ci.py"
TEST_PATH = "tests/test_pr107_sidecar_ci.py"
WORKFLOW_PATH = ".github/workflows/pr107-sidecar-ci.yml"
DECLARED_ADDITIONS = frozenset({VERIFIER_PATH, TEST_PATH, WORKFLOW_PATH})
CONTRACT_PATH = "src/brahma/publisher_manifest_contract.py"
CONTRACT_TEST_PATH = "tests/test_publisher_manifest_contract.py"
ALLOWED_CONTRACT_CONSUMERS = frozenset({
    CONTRACT_PATH, CONTRACT_TEST_PATH, VERIFIER_PATH, TEST_PATH,
})
MAX_BLOB_BYTES = 4 * 1024 * 1024
MAX_WORKFLOW_BYTES = 128 * 1024
MAX_YAML_LINES = 4096
MAX_YAML_LINE_BYTES = 8192
MAX_YAML_INDENT_SPACES = 128
MAX_YAML_FLOW_DEPTH = 64
MAX_YAML_TOKENS = 8192
MAX_YAML_ANCHORS = 256
MAX_YAML_ALIASES = 512
MAX_YAML_UNIQUE_NODES = 4096
MAX_YAML_GRAPH_EDGES = 8192
MAX_YAML_EXPANDED_VISITS = 8192
MAX_RUNTIME_ARCHIVE_MEMBERS = 10000
MAX_RUNTIME_ARCHIVE_BYTES = 512 * 1024 * 1024
MAX_PURE_PYTHON_MODULES = 512
MAX_PURE_PYTHON_BYTES = 32 * 1024 * 1024
YAML_REQUIREMENT = "PyYAML>=6.0,<7.0"
YAML_RUNTIME_VERSION = "6.0.3"
YAML_REQUIREMENTS_PATH = "requirements.txt"
YAML_REQUIREMENTS_BLOB = "7656d7b21d8eec8fe452fede6681ae02b668815a"
YAML_REQUIREMENTS_BYTES = 102
PYYAML_WHEEL_NAME = (
    "pyyaml-6.0.3-cp312-cp312-manylinux2014_x86_64."
    "manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl"
)
PYYAML_WHEEL_BYTES = 807870
PYYAML_WHEEL_SHA256 = "ba1cc08a7ccde2d2ec775841541641e4548226580ab850948cbfda66a1befcdc"
AUDIT_ROOT = Path("/tmp/project-om-pr107-sidecar-cycle194")
PYYAML_WHEEL_PATH = AUDIT_ROOT / "wheels" / PYYAML_WHEEL_NAME
PYYAML_SITE_ROOT = AUDIT_ROOT / "pyyaml-site-packages"
PYYAML_DIST_INFO = "pyyaml-6.0.3.dist-info"
CPYTHON_RUNTIME_VERSION = "3.12.14"
CPYTHON_SOURCE_NAME = "Python-3.12.14.tar.xz"
CPYTHON_SOURCE_BYTES = 20820300
CPYTHON_SOURCE_SHA256 = "5c8462af5790baf43a321a1559dbe0db06d1be4300fb85fb53c40060668e548a"
CPYTHON_SOURCE_URL = (
    "https://www.python.org/ftp/python/3.12.14/Python-3.12.14.tar.xz"
)
CPYTHON_SOURCE_PATH = AUDIT_ROOT / "runtime" / CPYTHON_SOURCE_NAME
RUNTIME_PYCACHE_ROOT = AUDIT_ROOT / "runtime-pycache"
TRUSTED_BOOTSTRAP_PATH = AUDIT_ROOT / "trusted-bootstrap.py"
TRUSTED_BOOTSTRAP_BYTES = 4123
TRUSTED_BOOTSTRAP_SHA256 = "3bbaaa9b460ea108856af4ac44f41540cb73452936bb1d5ad30e42c063939ddd"
SELF_SHA256 = "94f4e3214abc6b03962303feeeda4f214b2fc1ed73a761409d303c90645e06b9"
DECLARED_CONTENT = {
    TEST_PATH: {
        "bytes": 33050,
        "sha256": "e19a1505aa3c1615044c90c2a496407f1f53aea943b929f510ae10d406cb34b7",
    },
    WORKFLOW_PATH: {
        "bytes": 12165,
        "sha256": "66259caf630a35f7399810c21d42c7908b16e2aca9ad3a12ebba606ee2858611",
    },
}
_SELF_PATTERN = re.compile(
    rb'^SELF_SHA256 = "[0-9a-f]{64}"$', re.MULTILINE
)
_HEX40 = re.compile(r"[0-9a-f]{40}")
_EXPRESSION_OPEN = re.compile(r"\$\{\{")
_RUNNER_TOKEN = re.compile(r"(?<![A-Za-z0-9_])runner(?![A-Za-z0-9_])", re.IGNORECASE)
_YAML_VERSION = re.compile(r"([0-9]+)\.([0-9]+)(?:\.|$)")


class SidecarAuditError(ValueError):
    """A bounded audit failure; never an acceptance or authority result."""


if yaml is not None:
    class UniqueSemanticBaseLoader(yaml.BaseLoader):
        """YAML scalar decoder with no object construction and unique mappings."""


    def _construct_unique_mapping(loader, node, deep=False):
        if MappingNode is None or not isinstance(node, MappingNode):
            raise SidecarAuditError("YAML_MAPPING_REQUIRED")
        mapping = {}
        for key_node, value_node in node.value:
            key = loader.construct_object(key_node, deep=deep)
            if type(key) is not str:
                raise SidecarAuditError("YAML_SCALAR_MAPPING_KEYS_REQUIRED")
            if key in mapping:
                raise SidecarAuditError("DUPLICATE_YAML_KEY_REJECTED")
            mapping[key] = loader.construct_object(value_node, deep=deep)
        return mapping


    UniqueSemanticBaseLoader.add_constructor(
        yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,
        _construct_unique_mapping,
    )
else:
    UniqueSemanticBaseLoader = None


def require_sha(value: object) -> str:
    if type(value) is not str or _HEX40.fullmatch(value) is None:
        raise SidecarAuditError("IMMUTABLE_GIT_SHA_REQUIRED")
    return value


def require_path(value: object) -> str:
    if (
        type(value) is not str
        or not value
        or value.startswith("/")
        or "\\" in value
        or any(part in {"", ".", ".."} for part in value.split("/"))
        or any(ord(character) < 32 or ord(character) == 127 for character in value)
    ):
        raise SidecarAuditError("INVALID_REPOSITORY_PATH")
    return value


def trusted_git() -> str:
    """Resolve Git independently of caller PATH and reject mutable binaries."""
    for candidate in (Path("/usr/bin/git"), Path("/bin/git")):
        try:
            resolved = candidate.resolve(strict=True)
            metadata = resolved.stat()
        except OSError:
            continue
        if (
            resolved.is_file()
            and os.access(resolved, os.X_OK)
            and not metadata.st_mode & (stat.S_IWGRP | stat.S_IWOTH)
        ):
            return str(resolved)
    raise SidecarAuditError("TRUSTED_GIT_NOT_AVAILABLE")


def git(repo: Path, *arguments: str) -> bytes:
    command = [trusted_git(), "-C", str(repo.resolve()), *arguments]
    environment = {
        "HOME": "/nonexistent",
        "LANG": "C",
        "LC_ALL": "C",
        "PATH": "/usr/bin:/bin",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": "/dev/null",
        "GIT_NO_REPLACE_OBJECTS": "1",
        "GIT_OPTIONAL_LOCKS": "0",
    }
    try:
        return subprocess.run(
            command,
            check=True,
            capture_output=True,
            timeout=60,
            env=environment,
        ).stdout
    except (OSError, subprocess.SubprocessError) as exc:
        raise SidecarAuditError("GIT_READ_FAILED") from exc


def blob_sha1(raw: bytes) -> str:
    return sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def read_blob(repo: Path, oid: str) -> bytes:
    require_sha(oid)
    if git(repo, "cat-file", "-t", oid).strip() != b"blob":
        raise SidecarAuditError("BLOB_REQUIRED")
    size_raw = git(repo, "cat-file", "-s", oid).strip()
    if not size_raw.isdigit():
        raise SidecarAuditError("INVALID_BLOB_SIZE")
    size = int(size_raw)
    if not 0 <= size <= MAX_BLOB_BYTES:
        raise SidecarAuditError("BLOB_SIZE_OUT_OF_POLICY")
    raw = git(repo, "cat-file", "blob", oid)
    if len(raw) != size or blob_sha1(raw) != oid:
        raise SidecarAuditError("BLOB_IDENTITY_MISMATCH")
    return raw


def tree(repo: Path, commit: str) -> dict[str, tuple[str, str, int]]:
    require_sha(commit)
    if git(repo, "cat-file", "-t", commit).strip() != b"commit":
        raise SidecarAuditError("COMMIT_REQUIRED")
    entries: dict[str, tuple[str, str, int]] = {}
    for row in git(repo, "ls-tree", "-rlz", "--full-tree", commit).split(b"\0"):
        if not row:
            continue
        try:
            metadata, encoded_path = row.split(b"\t", 1)
            mode, kind, oid, encoded_size = metadata.decode("ascii").split()
            path = require_path(encoded_path.decode("utf-8"))
            size = int(encoded_size)
        except (UnicodeError, ValueError) as exc:
            if isinstance(exc, SidecarAuditError):
                raise
            raise SidecarAuditError("INVALID_TREE_ENTRY") from exc
        require_sha(oid)
        if (
            path in entries
            or kind != "blob"
            or mode not in {"100644", "100755"}
            or not 0 <= size <= MAX_BLOB_BYTES
        ):
            raise SidecarAuditError("REGULAR_UNIQUE_BLOBS_REQUIRED")
        entries[path] = (mode, oid, size)
    return entries


def check_commit_shape(head: str, parents: list[str], expected_parent: str = EXPECTED_PARENT) -> None:
    require_sha(head)
    require_sha(expected_parent)
    if len(parents) != 1 or require_sha(parents[0]) != expected_parent:
        raise SidecarAuditError("EXACT_DIRECT_PARENT_REQUIRED")


def check_checkout_head(requested_ref: object, actual_head: object) -> str:
    requested = require_sha(requested_ref)
    actual = require_sha(actual_head)
    if requested != actual:
        raise SidecarAuditError("CALLER_REF_OR_CHECKOUT_HEAD_MISMATCH")
    return actual


def check_clean_status(porcelain: bytes, ignored: bytes = b"") -> None:
    if type(porcelain) is not bytes or type(ignored) is not bytes:
        raise SidecarAuditError("INVALID_GIT_STATUS_BYTES")
    if porcelain or ignored:
        raise SidecarAuditError("DIRTY_CHECKOUT_REJECTED")


def require_yaml_dependency() -> dict[str, str]:
    """Bind the semantic decoder to the declared, bounded repository dependency."""
    if yaml is None or UniqueSemanticBaseLoader is None:
        raise SidecarAuditError("PYYAML_DEPENDENCY_UNAVAILABLE")
    version = getattr(yaml, "__version__", None)
    if type(version) is not str:
        raise SidecarAuditError("PYYAML_VERSION_UNAVAILABLE")
    match = _YAML_VERSION.match(version)
    if match is None or int(match.group(1)) != 6 or version != YAML_RUNTIME_VERSION:
        raise SidecarAuditError("PYYAML_VERSION_OUT_OF_RANGE")
    return {
        "implementation": "PyYAML.BaseLoader+unique-semantic-keys",
        "requirement": YAML_REQUIREMENT,
        "installed_requirement": "PyYAML==" + YAML_RUNTIME_VERSION,
        "requirements_path": YAML_REQUIREMENTS_PATH,
        "requirements_blob_sha1": YAML_REQUIREMENTS_BLOB,
        "runtime_version": version,
    }


def _regular_file_identity(path: Path, root: Path) -> dict[str, object]:
    try:
        metadata = path.lstat()
        resolved = path.resolve(strict=True)
        resolved.relative_to(root.resolve(strict=True))
    except (OSError, ValueError) as exc:
        raise SidecarAuditError("DEPENDENCY_PATH_ESCAPE_OR_MISSING") from exc
    if stat.S_ISLNK(metadata.st_mode) or not stat.S_ISREG(metadata.st_mode):
        raise SidecarAuditError("DEPENDENCY_REGULAR_FILES_REQUIRED")
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def _identity_aggregate(identities: Mapping[str, Mapping[str, object]]) -> str:
    encoded = json.dumps(
        identities, ensure_ascii=True, sort_keys=True, separators=(",", ":")
    ).encode("ascii")
    return sha256(encoded).hexdigest()


def check_runtime_provenance_collision(
    baseline: Mapping[str, Mapping[str, object]],
    replay: Mapping[str, Mapping[str, object]],
) -> str:
    """Require exact loaded-runtime file identities, not a launcher/version label."""
    baseline_digest = _identity_aggregate(baseline)
    replay_digest = _identity_aggregate(replay)
    if baseline_digest != replay_digest or baseline != replay:
        raise SidecarAuditError("LOADED_RUNTIME_PROVENANCE_COLLISION")
    return baseline_digest


def inspect_loaded_runtime() -> dict[str, object]:
    """Bind the live CPython shared runtime and every currently mapped library."""
    maps = Path("/proc/self/maps")
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        raise SidecarAuditError("SUPPORTED_LINUX_X86_64_RUNTIME_REQUIRED")
    try:
        rows = maps.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError) as exc:
        raise SidecarAuditError("LOADED_RUNTIME_MAP_UNAVAILABLE") from exc
    loaded_paths: set[Path] = set()
    executable = Path(sys.executable).resolve(strict=True)
    for row in rows:
        fields = row.split(maxsplit=5)
        if len(fields) != 6 or not fields[5].startswith("/"):
            continue
        raw_path = fields[5]
        if raw_path.endswith(" (deleted)"):
            raise SidecarAuditError("DELETED_LOADED_RUNTIME_OBJECT_REJECTED")
        name = Path(raw_path).name
        if name.endswith(".so") or ".so." in name or Path(raw_path) == executable:
            try:
                loaded_paths.add(Path(raw_path).resolve(strict=True))
            except OSError as exc:
                raise SidecarAuditError("LOADED_RUNTIME_OBJECT_MISSING") from exc
    identities: dict[str, dict[str, object]] = {}
    for path in sorted(loaded_paths, key=str):
        identities[str(path)] = _regular_file_identity(path, path.parent)
    if not identities:
        raise SidecarAuditError("LOADED_SHARED_RUNTIME_REQUIRED")

    loaded_libpython = [
        Path(path)
        for path in identities
        if re.fullmatch(r"libpython3\.12\.so(?:\.1\.0)?", Path(path).name)
    ]
    if len(loaded_libpython) > 1:
        raise SidecarAuditError("AMBIGUOUS_CPYTHON_RUNTIME_IMAGES")
    if loaded_libpython:
        cpython_runtime = loaded_libpython[0]
        runtime_kind = "shared_library"
    elif str(executable) in identities:
        cpython_runtime = executable
        runtime_kind = "loaded_executable_image"
    else:
        raise SidecarAuditError("CPYTHON_RUNTIME_IMAGE_NOT_LOADED")
    aggregate = _identity_aggregate(identities)
    cpython_identity = identities[str(cpython_runtime)]
    shared_identities = {
        path: identity
        for path, identity in identities.items()
        if Path(path).name.endswith(".so") or ".so." in Path(path).name
    }
    return {
        "cpython_runtime_kind": runtime_kind,
        "cpython_runtime_path": str(cpython_runtime),
        "cpython_runtime_bytes": cpython_identity["bytes"],
        "cpython_runtime_sha256": cpython_identity["sha256"],
        "loaded_runtime_objects": identities,
        "loaded_runtime_object_count": len(identities),
        "loaded_runtime_objects_aggregate_sha256": aggregate,
        "loaded_shared_objects": shared_identities,
        "loaded_shared_object_count": len(shared_identities),
        "python_cache_tag": sys.implementation.cache_tag,
    }


def _load_cpython_source_index() -> tuple[dict[str, bytes], dict[str, object]]:
    """Load exact stdlib source evidence from the reviewed PSF release archive."""
    runtime_root = CPYTHON_SOURCE_PATH.parent
    try:
        runtime_entries = sorted(item.name for item in runtime_root.iterdir())
    except OSError as exc:
        raise SidecarAuditError("CPYTHON_SOURCE_ARCHIVE_MISSING") from exc
    if runtime_entries != [CPYTHON_SOURCE_NAME]:
        raise SidecarAuditError("EXACT_SINGLE_CPYTHON_SOURCE_ARCHIVE_REQUIRED")
    archive_identity = _regular_file_identity(CPYTHON_SOURCE_PATH, AUDIT_ROOT)
    if archive_identity != {
        "bytes": CPYTHON_SOURCE_BYTES,
        "sha256": CPYTHON_SOURCE_SHA256,
    }:
        raise SidecarAuditError("CPYTHON_SOURCE_ARCHIVE_IDENTITY_MISMATCH")
    source: dict[str, bytes] = {}
    source_identities: dict[str, dict[str, object]] = {}
    member_count = 0
    expanded_bytes = 0
    prefix = "Python-3.12.14/Lib/"
    try:
        with tarfile.open(CPYTHON_SOURCE_PATH, mode="r:xz") as archive:
            for member in archive:
                member_count += 1
                if member_count > MAX_RUNTIME_ARCHIVE_MEMBERS:
                    raise SidecarAuditError("CPYTHON_SOURCE_MEMBER_BUDGET_EXCEEDED")
                if member.size < 0:
                    raise SidecarAuditError("CPYTHON_SOURCE_NEGATIVE_MEMBER_SIZE")
                expanded_bytes += member.size
                if expanded_bytes > MAX_RUNTIME_ARCHIVE_BYTES:
                    raise SidecarAuditError("CPYTHON_SOURCE_BYTE_BUDGET_EXCEEDED")
                name = require_path(member.name.rstrip("/"))
                if not name.startswith(prefix) or not name.endswith(".py"):
                    continue
                if not member.isreg():
                    raise SidecarAuditError("CPYTHON_SOURCE_PYTHON_FILE_NOT_REGULAR")
                relative = require_path(name[len(prefix):])
                if relative in source:
                    raise SidecarAuditError("CPYTHON_SOURCE_DUPLICATE_MEMBER")
                extracted = archive.extractfile(member)
                if extracted is None:
                    raise SidecarAuditError("CPYTHON_SOURCE_MEMBER_UNREADABLE")
                raw = extracted.read(MAX_PURE_PYTHON_BYTES + 1)
                if len(raw) != member.size:
                    raise SidecarAuditError("CPYTHON_SOURCE_MEMBER_SIZE_MISMATCH")
                source[relative] = raw
                source_identities[relative] = {
                    "bytes": len(raw),
                    "sha256": sha256(raw).hexdigest(),
                }
    except (OSError, EOFError, tarfile.TarError) as exc:
        raise SidecarAuditError("CPYTHON_SOURCE_ARCHIVE_READ_FAILED") from exc
    if not source:
        raise SidecarAuditError("CPYTHON_SOURCE_STDLIB_EMPTY")
    return source, {
        "source_archive_name": CPYTHON_SOURCE_NAME,
        "source_archive_bytes": CPYTHON_SOURCE_BYTES,
        "source_archive_sha256": CPYTHON_SOURCE_SHA256,
        "source_archive_url": CPYTHON_SOURCE_URL,
        "source_archive_accessed_utc_date": "2026-09-18",
        "source_archive_member_count": member_count,
        "source_archive_expanded_bytes": expanded_bytes,
        "source_lib_python_file_count": len(source_identities),
        "source_lib_python_aggregate_sha256": _identity_aggregate(source_identities),
    }


def _check_pure_python_file(
    path: Path,
    root: Path,
    expected_identity: Mapping[str, object],
    mismatch_reason: str,
) -> dict[str, object]:
    """Bind a symlink-free regular source file below one canonical root."""
    try:
        root = root.resolve(strict=True)
        absolute = path.absolute()
        metadata = absolute.lstat()
        resolved = absolute.resolve(strict=True)
        relative = resolved.relative_to(root)
    except FileNotFoundError as exc:
        raise SidecarAuditError("PURE_PYTHON_RUNTIME_FILE_MISSING") from exc
    except (OSError, ValueError) as exc:
        raise SidecarAuditError("PURE_PYTHON_RUNTIME_ROOT_ESCAPE") from exc
    if absolute != resolved or stat.S_ISLNK(metadata.st_mode):
        raise SidecarAuditError("PURE_PYTHON_RUNTIME_SYMLINK_REJECTED")
    current = resolved
    while current != root:
        if current.is_symlink():
            raise SidecarAuditError("PURE_PYTHON_RUNTIME_SYMLINK_REJECTED")
        current = current.parent
    if not stat.S_ISREG(metadata.st_mode):
        raise SidecarAuditError("PURE_PYTHON_RUNTIME_REGULAR_FILE_REQUIRED")
    raw = resolved.read_bytes()
    identity = {"bytes": len(raw), "sha256": sha256(raw).hexdigest()}
    if identity != dict(expected_identity):
        raise SidecarAuditError(mismatch_reason)
    return {"path": relative.as_posix(), **identity}


def _execution_evidence() -> tuple[
    dict[str, dict[str, object]], dict[str, frozenset[str]],
    dict[str, dict[str, object]],
]:
    """Validate the workflow bootstrap's pre-execution and compile evidence."""
    baseline = getattr(sys, "_project_om_source_baseline", None)
    records = getattr(sys, "_project_om_executed_source_records", None)
    startup = getattr(sys, "_project_om_startup_source_baseline", None)
    bootstrap = getattr(sys, "_project_om_trusted_bootstrap", None)
    if (
        type(baseline) is not dict
        or set(baseline) != DECLARED_ADDITIONS
        or type(records) is not dict
        or type(startup) is not dict
        or type(bootstrap) is not dict
    ):
        raise SidecarAuditError("TRUSTED_BOOTSTRAP_EVIDENCE_REQUIRED")
    normalized_baseline: dict[str, dict[str, object]] = {}
    for relative in sorted(DECLARED_ADDITIONS):
        value = baseline.get(relative)
        path = Path(__file__).resolve(strict=True).parents[1] / relative
        raw = path.read_bytes()
        current = {"bytes": len(raw), "sha256": sha256(raw).hexdigest()}
        if (
            type(value) is not dict
            or set(value) != {"bytes", "sha256"}
            or value != current
        ):
            raise SidecarAuditError("BOOTSTRAP_SOURCE_CHANGED_AFTER_SNAPSHOT")
        normalized_baseline[relative] = current
    expected_bootstrap = {
        "path": str(TRUSTED_BOOTSTRAP_PATH),
        "bytes": TRUSTED_BOOTSTRAP_BYTES,
        "sha256": TRUSTED_BOOTSTRAP_SHA256,
    }
    if bootstrap != expected_bootstrap:
        raise SidecarAuditError("TRUSTED_BOOTSTRAP_IDENTITY_MISMATCH")
    if _regular_file_identity(TRUSTED_BOOTSTRAP_PATH, AUDIT_ROOT) != {
        "bytes": TRUSTED_BOOTSTRAP_BYTES,
        "sha256": TRUSTED_BOOTSTRAP_SHA256,
    }:
        raise SidecarAuditError("TRUSTED_BOOTSTRAP_CHANGED_DURING_AUDIT")
    executed: dict[str, set[str]] = {}
    total_record_bytes = 0
    for filename, values in records.items():
        if type(filename) is not str or type(values) is not list:
            raise SidecarAuditError("EXECUTED_SOURCE_RECORD_SCHEMA_INVALID")
        try:
            canonical = str(Path(filename).resolve(strict=False))
        except OSError as exc:
            raise SidecarAuditError("EXECUTED_SOURCE_RECORD_PATH_INVALID") from exc
        hashes = executed.setdefault(canonical, set())
        for raw in values:
            if type(raw) is not bytes or len(raw) > MAX_BLOB_BYTES:
                raise SidecarAuditError("EXECUTED_SOURCE_RECORD_SCHEMA_INVALID")
            total_record_bytes += len(raw)
            if total_record_bytes > MAX_PURE_PYTHON_BYTES:
                raise SidecarAuditError("EXECUTED_SOURCE_RECORD_BUDGET_EXCEEDED")
            hashes.add(sha256(raw).hexdigest())
    normalized_startup: dict[str, dict[str, object]] = {}
    for path_value, expected in startup.items():
        if type(path_value) is not str or type(expected) is not dict:
            raise SidecarAuditError("STARTUP_SOURCE_BASELINE_SCHEMA_INVALID")
        path = Path(path_value).resolve(strict=True)
        current = _regular_file_identity(path, path.parent)
        if expected != current:
            raise SidecarAuditError("STARTUP_SOURCE_CHANGED_AFTER_SNAPSHOT")
        normalized_startup[str(path)] = current
    return normalized_baseline, {
        path: frozenset(values) for path, values in executed.items()
    }, normalized_startup


def _require_canonical_source_loader(
    module_name: str,
    module: object,
    spec: object,
    resolved: Path,
) -> str:
    loader = getattr(spec, "loader", None)
    if type(loader) is not importlib.machinery.SourceFileLoader:
        raise SidecarAuditError("CANONICAL_SOURCE_FILE_LOADER_REQUIRED")
    if (
        getattr(module, "__loader__", None) is not loader
        or getattr(spec, "name", None) != module_name
        or getattr(loader, "name", None) != module_name
        or type(getattr(loader, "path", None)) is not str
        or Path(loader.path).resolve(strict=True) != resolved
        or getattr(spec, "origin", None) != str(resolved)
        or getattr(module, "__file__", None) != str(resolved)
    ):
        raise SidecarAuditError("SOURCE_LOADER_ORIGIN_RELATIONSHIP_MISMATCH")
    return type(loader).__name__


def _require_inert_namespace(module_name: str, module: object, spec: object) -> None:
    loader = getattr(spec, "loader", None)
    locations = getattr(spec, "submodule_search_locations", None)
    if (
        getattr(spec, "origin", None) is not None
        or getattr(module, "__file__", None) is not None
        or type(loader) is not importlib.machinery.NamespaceLoader
        or getattr(module, "__loader__", None) is not loader
        or getattr(spec, "name", None) != module_name
        or locations is None
    ):
        raise SidecarAuditError("NON_SOURCE_MODULE_REJECTED")
    allowed_metadata = {
        "__name__", "__doc__", "__package__", "__loader__", "__spec__",
        "__path__", "__file__", "__builtins__",
    }
    for key, value in vars(module).items():
        if key in allowed_metadata:
            continue
        if isinstance(value, types.ModuleType):
            continue
        raise SidecarAuditError("NAMESPACE_MODULE_NOT_INERT")


def inspect_pure_python_runtime(
    distribution_files: Mapping[str, Mapping[str, object]],
    loaded_runtime_objects: Mapping[str, Mapping[str, object]] | None = None,
) -> dict[str, object]:
    """Bind every loaded pure-Python source to independent immutable evidence."""
    source, source_receipt = _load_cpython_source_index()
    stdlib_root = Path(os.__file__).resolve(strict=True).parent
    parser_root = PYYAML_SITE_ROOT.resolve(strict=True)
    policy_root = Path(__file__).resolve(strict=True).parents[1]
    inventories: dict[str, dict[str, object]] = {}
    frozen_or_builtin: dict[str, str] = {}
    inert_namespaces: dict[str, list[str]] = {}
    total_bytes = 0
    baseline, executed, startup = _execution_evidence()
    for module_name, module in sorted(sys.modules.items()):
        if module is None:
            continue
        if not isinstance(module, types.ModuleType):
            owner = sys.modules.get("typing")
            suffix = module_name.removeprefix("typing.")
            if (
                module_name not in {"typing.io", "typing.re"}
                or not isinstance(owner, types.ModuleType)
                or getattr(owner, suffix, None) is not module
                or getattr(module, "__module__", None) != "typing"
                or getattr(module, "__doc__", None) is None
            ):
                raise SidecarAuditError("NON_MODULE_SYS_MODULES_ENTRY_REJECTED")
            inert_namespaces[module_name] = ["typing.py#" + suffix]
            continue
        spec = getattr(module, "__spec__", None)
        origin = getattr(spec, "origin", None)
        if origin in {"built-in", "frozen"}:
            frozen_or_builtin[module_name] = origin
            continue
        file_value = getattr(module, "__file__", None)
        if file_value is None:
            if spec is None:
                raise SidecarAuditError(
                    "NO_FILE_CODE_BEARING_MODULE_REJECTED: " + module_name
                )
            _require_inert_namespace(module_name, module, spec)
            inert_namespaces[module_name] = sorted(
                str(Path(item).resolve(strict=True))
                for item in spec.submodule_search_locations
            )
            continue
        if type(file_value) is not str:
            raise SidecarAuditError("PURE_PYTHON_RUNTIME_PATH_TYPE_INVALID")
        if file_value.endswith(".pyc"):
            raise SidecarAuditError("PURE_PYTHON_BYTECODE_ORIGIN_REJECTED")
        if not file_value.endswith(".py"):
            loader = getattr(spec, "loader", None)
            if (
                spec is None
                or type(loader) is not importlib.machinery.ExtensionFileLoader
                or getattr(module, "__loader__", None) is not loader
                or getattr(spec, "name", None) != module_name
                or getattr(loader, "name", None) != module_name
                or getattr(loader, "path", None) != file_value
                or origin != file_value
            ):
                raise SidecarAuditError("CANONICAL_EXTENSION_LOADER_REQUIRED")
            resolved_native = str(Path(file_value).resolve(strict=True))
            if (
                loaded_runtime_objects is None
                or resolved_native not in loaded_runtime_objects
            ):
                raise SidecarAuditError("LOADED_EXTENSION_NOT_RUNTIME_BOUND")
            continue
        path = Path(file_value)
        try:
            resolved = path.resolve(strict=True)
        except OSError as exc:
            raise SidecarAuditError("PURE_PYTHON_RUNTIME_FILE_MISSING") from exc
        if spec is None:
            if resolved == TRUSTED_BOOTSTRAP_PATH.resolve(strict=True):
                loader = getattr(module, "__loader__", None)
                if (
                    module_name != "__main__"
                    or type(loader) is not importlib.machinery.SourceFileLoader
                    or getattr(loader, "name", None) != "__main__"
                    or Path(getattr(loader, "path", "")).resolve(strict=True) != resolved
                ):
                    raise SidecarAuditError("TRUSTED_BOOTSTRAP_LOADER_MISMATCH")
                loader_name = type(loader).__name__
            else:
                raise SidecarAuditError("SOURCE_MODULE_SPEC_REQUIRED")
        else:
            loader_name = _require_canonical_source_loader(
                module_name, module, spec, resolved
            )
        try:
            parser_relative = resolved.relative_to(parser_root).as_posix()
        except ValueError:
            parser_relative = None
        try:
            policy_relative = resolved.relative_to(policy_root).as_posix()
        except ValueError:
            policy_relative = None
        try:
            stdlib_relative = resolved.relative_to(stdlib_root).as_posix()
        except ValueError:
            stdlib_relative = None

        if resolved == TRUSTED_BOOTSTRAP_PATH.resolve(strict=True):
            relative = TRUSTED_BOOTSTRAP_PATH.name
            expected = {
                "bytes": TRUSTED_BOOTSTRAP_BYTES,
                "sha256": TRUSTED_BOOTSTRAP_SHA256,
            }
            identity = _check_pure_python_file(
                path,
                AUDIT_ROOT,
                expected,
                "TRUSTED_BOOTSTRAP_CHANGED_DURING_AUDIT",
            )
            category = "trusted_workflow_bootstrap"
            evidence_path = ".github/workflows/pr107-sidecar-ci.yml#trusted-bootstrap"
        elif parser_relative is not None:
            relative = parser_relative
            expected = distribution_files.get(relative)
            if expected is None or not relative.endswith(".py"):
                raise SidecarAuditError("PYYAML_LOADED_SOURCE_NOT_IN_WHEEL")
            identity = _check_pure_python_file(
                path,
                parser_root,
                expected,
                "PYYAML_LOADED_SOURCE_WHEEL_MISMATCH",
            )
            category = "hash_locked_pyyaml_wheel"
            evidence_path = PYYAML_WHEEL_NAME + "!" + relative
        elif policy_relative is not None:
            relative = policy_relative
            if relative not in {VERIFIER_PATH, TEST_PATH}:
                raise SidecarAuditError("UNREVIEWED_POLICY_PYTHON_MODULE_LOADED")
            raw = resolved.read_bytes()
            if relative == VERIFIER_PATH:
                if sha256(normalize_self(raw)).hexdigest() != SELF_SHA256:
                    raise SidecarAuditError("POLICY_RUNTIME_SOURCE_IDENTITY_MISMATCH")
                expected = {"bytes": len(raw), "sha256": sha256(raw).hexdigest()}
            else:
                expected = DECLARED_CONTENT[TEST_PATH]
            identity = _check_pure_python_file(
                path,
                policy_root,
                expected,
                "POLICY_RUNTIME_SOURCE_CHANGED_DURING_AUDIT",
            )
            category = "reviewed_candidate_policy"
            evidence_path = relative
        elif stdlib_relative is not None:
            relative = stdlib_relative
            expected_raw = source.get(relative)
            if expected_raw is None:
                raise SidecarAuditError("CPYTHON_SOURCE_MEMBER_MISSING")
            expected = {
                "bytes": len(expected_raw),
                "sha256": sha256(expected_raw).hexdigest(),
            }
            identity = _check_pure_python_file(
                path,
                stdlib_root,
                expected,
                "CPYTHON_STDLIB_SOURCE_MISMATCH",
            )
            category = "psf_cpython_source_archive"
            evidence_path = CPYTHON_SOURCE_NAME + "!Lib/" + relative
        else:
            raise SidecarAuditError("PURE_PYTHON_RUNTIME_ROOT_ESCAPE")
        if category != "trusted_workflow_bootstrap":
            compiled = executed.get(str(resolved))
            startup_identity = startup.get(str(resolved))
            if (
                compiled != frozenset({str(identity["sha256"])})
                and startup_identity != {
                    "bytes": identity["bytes"],
                    "sha256": identity["sha256"],
                }
            ):
                raise SidecarAuditError(
                    "EXECUTED_SOURCE_BYTES_MISMATCH: " + module_name
                )
        total_bytes += int(identity["bytes"])
        if len(inventories) >= MAX_PURE_PYTHON_MODULES:
            raise SidecarAuditError("PURE_PYTHON_MODULE_COUNT_BUDGET_EXCEEDED")
        if total_bytes > MAX_PURE_PYTHON_BYTES:
            raise SidecarAuditError("PURE_PYTHON_MODULE_BYTE_BUDGET_EXCEEDED")
        inventories[module_name] = {
            "category": category,
            "canonical_root": str(
                parser_root
                if category == "hash_locked_pyyaml_wheel"
                else AUDIT_ROOT
                if category == "trusted_workflow_bootstrap"
                else policy_root
                if category == "reviewed_candidate_policy"
                else stdlib_root
            ),
            "relative_path": identity["path"],
            "bytes": identity["bytes"],
            "sha256": identity["sha256"],
            "independent_evidence_path": evidence_path,
            "loader": loader_name,
        }
    return {
        **source_receipt,
        "stdlib_root": str(stdlib_root),
        "parser_root": str(parser_root),
        "policy_root": str(policy_root),
        "loaded_pure_python_modules": inventories,
        "loaded_pure_python_module_count": len(inventories),
        "loaded_pure_python_total_bytes": total_bytes,
        "loaded_pure_python_aggregate_sha256": _identity_aggregate(inventories),
        "frozen_or_builtin_modules": frozen_or_builtin,
        "frozen_or_builtin_module_count": len(frozen_or_builtin),
        "inert_namespace_modules": inert_namespaces,
        "inert_namespace_module_count": len(inert_namespaces),
        "bootstrap_source_baseline": baseline,
        "trusted_startup_source_baseline": startup,
        "frozen_code_bound_by": "cpython_runtime_sha256",
        "external_source_authentication": False,
        "authority": "NON_AUTHENTICATING",
    }


def inspect_yaml_distribution() -> dict[str, object]:
    """Bind the installed parser bytes to one reviewed wheel and isolated root."""
    if (
        platform.python_implementation() != "CPython"
        or platform.python_version() != CPYTHON_RUNTIME_VERSION
    ):
        raise SidecarAuditError("EXACT_CPYTHON_RUNTIME_VERSION_REQUIRED")
    root = PYYAML_SITE_ROOT
    wheel = PYYAML_WHEEL_PATH
    wheel_identity = _regular_file_identity(wheel, AUDIT_ROOT)
    if (
        wheel.name != PYYAML_WHEEL_NAME
        or wheel_identity["bytes"] != PYYAML_WHEEL_BYTES
        or wheel_identity["sha256"] != PYYAML_WHEEL_SHA256
    ):
        raise SidecarAuditError("PYYAML_WHEEL_IDENTITY_MISMATCH")
    if not root.is_dir() or root.is_symlink():
        raise SidecarAuditError("PYYAML_DISTRIBUTION_ROOT_INVALID")

    try:
        distribution = importlib.metadata.distribution("PyYAML")
        distribution_root = Path(distribution.locate_file("")).resolve(strict=True)
    except (importlib.metadata.PackageNotFoundError, OSError) as exc:
        raise SidecarAuditError("PYYAML_DISTRIBUTION_UNAVAILABLE") from exc
    if distribution_root != root.resolve(strict=True):
        raise SidecarAuditError("PYYAML_DISTRIBUTION_ROOT_MISMATCH")

    expected: set[str] = set()
    wheel_bytes: dict[str, bytes] = {}
    try:
        with zipfile.ZipFile(wheel) as archive:
            for info in archive.infolist():
                if info.is_dir():
                    continue
                if stat.S_ISLNK(info.external_attr >> 16):
                    raise SidecarAuditError("PYYAML_WHEEL_SYMLINK_REJECTED")
                path = require_path(info.filename)
                expected.add(path)
                wheel_bytes[path] = archive.read(info)
            record = wheel_bytes.get(PYYAML_DIST_INFO + "/RECORD")
            if record is None:
                raise SidecarAuditError("PYYAML_WHEEL_RECORD_MISSING")
            record_paths = {
                require_path(row[0])
                for row in csv.reader(io.StringIO(record.decode("utf-8")))
                if row
            }
            if record_paths != expected:
                raise SidecarAuditError("PYYAML_WHEEL_RECORD_SET_MISMATCH")
    except (OSError, UnicodeError, ValueError, zipfile.BadZipFile) as exc:
        if isinstance(exc, SidecarAuditError):
            raise
        raise SidecarAuditError("PYYAML_WHEEL_READ_FAILED") from exc

    expected |= {
        PYYAML_DIST_INFO + "/INSTALLER",
        PYYAML_DIST_INFO + "/REQUESTED",
    }
    actual: set[str] = set()
    identities: dict[str, dict[str, object]] = {}
    for candidate in root.rglob("*"):
        relative = candidate.relative_to(root).as_posix()
        if candidate.is_symlink():
            raise SidecarAuditError("PYYAML_DISTRIBUTION_SYMLINK_REJECTED")
        if candidate.is_dir():
            continue
        if "__pycache__" in candidate.parts or candidate.suffix == ".pyc":
            raise SidecarAuditError("PYYAML_BYTECODE_FILE_REJECTED")
        path = require_path(relative)
        actual.add(path)
        identities[path] = _regular_file_identity(candidate, root)
    if actual != expected:
        raise SidecarAuditError("PYYAML_DISTRIBUTION_FILE_SET_MISMATCH")
    for path, raw in wheel_bytes.items():
        if path.endswith("/RECORD"):
            continue  # pip rewrites RECORD; its resulting bytes remain bound below.
        if identities[path] != {"bytes": len(raw), "sha256": sha256(raw).hexdigest()}:
            raise SidecarAuditError("PYYAML_INSTALLED_FILE_WHEEL_MISMATCH")
    if (root / PYYAML_DIST_INFO / "INSTALLER").read_bytes() != b"pip\n":
        raise SidecarAuditError("PYYAML_INSTALLER_METADATA_MISMATCH")
    if (root / PYYAML_DIST_INFO / "REQUESTED").read_bytes() != b"":
        raise SidecarAuditError("PYYAML_REQUESTED_METADATA_MISMATCH")

    aggregate = _identity_aggregate(identities)
    module = Path(yaml.__file__).resolve(strict=True)
    if module != (root / "yaml" / "__init__.py").resolve(strict=True):
        raise SidecarAuditError("PYYAML_MODULE_PATH_MISMATCH")
    executable = Path(sys.executable).resolve(strict=True)
    executable_raw = executable.read_bytes()
    runtime = inspect_loaded_runtime()
    pure_python_runtime = inspect_pure_python_runtime(
        identities, runtime["loaded_runtime_objects"]
    )
    return {
        "wheel_name": PYYAML_WHEEL_NAME,
        "wheel_bytes": PYYAML_WHEEL_BYTES,
        "wheel_sha256": PYYAML_WHEEL_SHA256,
        "distribution_root": str(root),
        "distribution_files": identities,
        "distribution_file_count": len(identities),
        "distribution_aggregate_sha256": aggregate,
        "yaml_module_path": str(module),
        "yaml_module_bytes": module.stat().st_size,
        "yaml_module_sha256": sha256(module.read_bytes()).hexdigest(),
        "python_implementation": platform.python_implementation(),
        "python_version": platform.python_version(),
        "python_executable": str(executable),
        "python_executable_bytes": len(executable_raw),
        "python_executable_sha256": sha256(executable_raw).hexdigest(),
        "python_isolated": True,
        "python_no_site": True,
        "python_no_bytecode": True,
        "os_system": platform.system(),
        "os_release": platform.release(),
        "platform_machine": platform.machine(),
        "pure_python_runtime": pure_python_runtime,
        **runtime,
    }


def check_yaml_dependency_provenance(
    target: Mapping[str, tuple[str, str, int]],
) -> dict[str, str]:
    expected = ("100644", YAML_REQUIREMENTS_BLOB, YAML_REQUIREMENTS_BYTES)
    if target.get(YAML_REQUIREMENTS_PATH) != expected:
        raise SidecarAuditError("PYYAML_REQUIREMENTS_PROVENANCE_MISMATCH")
    expected_cache = RUNTIME_PYCACHE_ROOT.resolve(strict=False)
    actual_cache = (
        Path(sys.pycache_prefix).resolve(strict=False)
        if sys.pycache_prefix is not None
        else None
    )
    if (
        sys.flags.isolated != 1
        or sys.flags.no_site != 1
        or not sys.dont_write_bytecode
        or actual_cache != expected_cache
    ):
        raise SidecarAuditError("ISOLATED_NO_SITE_NO_BYTECODE_PYTHON_REQUIRED")
    if RUNTIME_PYCACHE_ROOT.exists() and any(RUNTIME_PYCACHE_ROOT.rglob("*")):
        raise SidecarAuditError("RUNTIME_PYCACHE_MUST_BE_EMPTY")
    return {**require_yaml_dependency(), **inspect_yaml_distribution()}


class _VisitBudget:
    def __init__(self, limit: int = MAX_YAML_EXPANDED_VISITS):
        self.limit = limit
        self.visits = 0

    def tick(self) -> None:
        self.visits += 1
        if self.visits > self.limit:
            raise SidecarAuditError("YAML_ALIAS_EXPANSION_BUDGET_EXCEEDED")


def _iter_yaml_scalars(
    value: object,
    ancestors: set[int] | None = None,
    budget: _VisitBudget | None = None,
):
    if ancestors is None:
        ancestors = set()
    if budget is None:
        budget = _VisitBudget()
    budget.tick()
    if type(value) is str:
        yield value
        return
    if isinstance(value, (dict, list)):
        identity = id(value)
        if identity in ancestors:
            raise SidecarAuditError("CYCLIC_YAML_ALIAS_REJECTED")
        ancestors.add(identity)
        try:
            if isinstance(value, dict):
                for key, child in value.items():
                    if type(key) is not str:
                        raise SidecarAuditError("YAML_SCALAR_MAPPING_KEYS_REQUIRED")
                    budget.tick()
                    yield key
                    yield from _iter_yaml_scalars(child, ancestors, budget)
            else:
                for child in value:
                    yield from _iter_yaml_scalars(child, ancestors, budget)
        finally:
            ancestors.remove(identity)
        return
    if value is not None:
        raise SidecarAuditError("UNEXPECTED_YAML_NODE_TYPE")


def _check_expression_scalar(text: str) -> int:
    """Count expressions with GitHub-compatible single-quoted string boundaries."""
    count = 0
    cursor = 0
    while True:
        opening = _EXPRESSION_OPEN.search(text, cursor)
        if opening is None:
            return count
        index = opening.end()
        in_single_quote = False
        while index < len(text):
            if in_single_quote:
                if text[index] == "'":
                    if index + 1 < len(text) and text[index + 1] == "'":
                        index += 2
                        continue
                    in_single_quote = False
                index += 1
                continue
            if text.startswith("${{", index):
                raise SidecarAuditError("NESTED_WORKFLOW_EXPRESSION_REJECTED")
            if text[index] == "'":
                in_single_quote = True
                index += 1
                continue
            if text.startswith("}}", index):
                expression = text[opening.end():index]
                if _RUNNER_TOKEN.search(expression) is not None:
                    raise SidecarAuditError("RUNNER_CONTEXT_FORBIDDEN_IN_WORKFLOW")
                count += 1
                cursor = index + 2
                break
            index += 1
        else:
            if in_single_quote:
                raise SidecarAuditError("UNTERMINATED_WORKFLOW_EXPRESSION_STRING")
            raise SidecarAuditError("UNTERMINATED_WORKFLOW_EXPRESSION")


def _preflight_yaml_text(text: str) -> dict[str, int]:
    """Bound lexical depth before invoking any PyYAML parser/composer code."""
    lines = text.splitlines()
    if len(lines) > MAX_YAML_LINES:
        raise SidecarAuditError("YAML_LINE_BUDGET_EXCEEDED")
    flow_stack: list[str] = []
    maximum_depth = 0
    structural_characters = 0
    block_scalar_indent: int | None = None
    for line in lines:
        if len(line.encode("utf-8")) > MAX_YAML_LINE_BYTES:
            raise SidecarAuditError("YAML_LINE_BYTE_BUDGET_EXCEEDED")
        leading_whitespace = line[:len(line) - len(line.lstrip(" \t"))]
        leading = len(line) - len(line.lstrip(" "))
        if "\t" in leading_whitespace or leading > MAX_YAML_INDENT_SPACES:
            raise SidecarAuditError("YAML_INDENT_BUDGET_EXCEEDED")
        stripped = line.strip()
        if block_scalar_indent is not None:
            if not stripped or leading > block_scalar_indent:
                continue
            block_scalar_indent = None
        in_single = False
        in_double = False
        escaped = False
        semantic: list[str] = []
        index = 0
        while index < len(line):
            character = line[index]
            if in_double:
                semantic.append(character)
                if escaped:
                    escaped = False
                elif character == "\\":
                    escaped = True
                elif character == '"':
                    in_double = False
                index += 1
                continue
            if in_single:
                semantic.append(character)
                if character == "'":
                    if index + 1 < len(line) and line[index + 1] == "'":
                        semantic.append("'")
                        index += 2
                        continue
                    in_single = False
                index += 1
                continue
            if character == "#":
                break
            semantic.append(character)
            if character == '"':
                in_double = True
            elif character == "'":
                in_single = True
            elif character == "[":
                flow_stack.append(character)
                structural_characters += 1
                maximum_depth = max(maximum_depth, len(flow_stack))
                if maximum_depth > MAX_YAML_FLOW_DEPTH:
                    raise SidecarAuditError("YAML_FLOW_DEPTH_BUDGET_EXCEEDED")
            elif character == "]":
                structural_characters += 1
                if not flow_stack or flow_stack.pop() != "[":
                    raise SidecarAuditError("YAML_FLOW_DELIMITER_MISMATCH")
            elif not character.isspace():
                structural_characters += 1
            index += 1
        semantic_text = "".join(semantic).rstrip()
        if re.search(r":\s*[|>][0-9+-]*$", semantic_text):
            block_scalar_indent = leading
    if flow_stack:
        raise SidecarAuditError("YAML_FLOW_DELIMITER_MISMATCH")
    if structural_characters > MAX_YAML_TOKENS * 8:
        raise SidecarAuditError("YAML_LEXICAL_RESOURCE_BUDGET_EXCEEDED")
    return {
        "lines": len(lines),
        "maximum_flow_depth": maximum_depth,
        "structural_characters": structural_characters,
    }


def _scan_yaml_tokens(text: str) -> dict[str, int]:
    """Count scanner tokens and alias features before node composition."""
    count = anchors = aliases = documents = depth = maximum_depth = 0
    try:
        for token in yaml.scan(text, Loader=UniqueSemanticBaseLoader):
            count += 1
            if count > MAX_YAML_TOKENS:
                raise SidecarAuditError("YAML_TOKEN_BUDGET_EXCEEDED")
            if TagToken is not None and isinstance(token, TagToken):
                raise SidecarAuditError("YAML_EXPLICIT_TAG_REJECTED")
            if DirectiveToken is not None and isinstance(token, DirectiveToken):
                raise SidecarAuditError("YAML_DIRECTIVE_REJECTED")
            if DocumentStartToken is not None and isinstance(token, DocumentStartToken):
                documents += 1
                if documents > 1:
                    raise SidecarAuditError("MULTI_DOCUMENT_YAML_REJECTED")
            if DocumentEndToken is not None and isinstance(token, DocumentEndToken):
                raise SidecarAuditError("MULTI_DOCUMENT_YAML_REJECTED")
            if AnchorToken is not None and isinstance(token, AnchorToken):
                anchors += 1
                if anchors > MAX_YAML_ANCHORS:
                    raise SidecarAuditError("YAML_ANCHOR_BUDGET_EXCEEDED")
            if AliasToken is not None and isinstance(token, AliasToken):
                aliases += 1
                if aliases > MAX_YAML_ALIASES:
                    raise SidecarAuditError("YAML_ALIAS_BUDGET_EXCEEDED")
            if (
                FlowSequenceStartToken is not None
                and isinstance(token, (FlowSequenceStartToken, FlowMappingStartToken))
            ):
                depth += 1
                maximum_depth = max(maximum_depth, depth)
                if maximum_depth > MAX_YAML_FLOW_DEPTH:
                    raise SidecarAuditError("YAML_FLOW_DEPTH_BUDGET_EXCEEDED")
            if (
                FlowSequenceEndToken is not None
                and isinstance(token, (FlowSequenceEndToken, FlowMappingEndToken))
            ):
                depth -= 1
                if depth < 0:
                    raise SidecarAuditError("YAML_FLOW_DELIMITER_MISMATCH")
    except SidecarAuditError:
        raise
    except RecursionError as exc:
        raise SidecarAuditError("YAML_PARSER_RECURSION_REJECTED") from exc
    except MemoryError as exc:
        raise SidecarAuditError("YAML_PARSER_RESOURCE_EXHAUSTED") from exc
    except yaml.YAMLError as exc:
        raise SidecarAuditError("INVALID_WORKFLOW_YAML") from exc
    if depth != 0:
        raise SidecarAuditError("YAML_FLOW_DELIMITER_MISMATCH")
    return {
        "tokens": count,
        "anchors": anchors,
        "aliases": aliases,
        "maximum_flow_depth": maximum_depth,
    }


def _yaml_graph_stats(root: object) -> dict[str, int]:
    if root is None:
        return {"unique_nodes": 0, "edges": 0, "alias_edges": 0}
    seen: set[int] = set()
    active: set[int] = set()
    stack = [(root, False)]
    edges = 0
    alias_edges = 0
    while stack:
        node, leaving = stack.pop()
        identity = id(node)
        if leaving:
            active.remove(identity)
            continue
        if identity in active:
            raise SidecarAuditError("CYCLIC_YAML_ALIAS_REJECTED")
        if identity in seen:
            alias_edges += 1
            continue
        seen.add(identity)
        active.add(identity)
        if len(seen) > MAX_YAML_UNIQUE_NODES:
            raise SidecarAuditError("YAML_UNIQUE_NODE_BUDGET_EXCEEDED")
        if ScalarNode is not None and isinstance(node, ScalarNode):
            children = []
        elif SequenceNode is not None and isinstance(node, SequenceNode):
            children = list(node.value)
        elif MappingNode is not None and isinstance(node, MappingNode):
            children = [child for pair in node.value for child in pair]
        else:
            raise SidecarAuditError("UNEXPECTED_YAML_NODE_TYPE")
        edges += len(children)
        if edges > MAX_YAML_GRAPH_EDGES:
            raise SidecarAuditError("YAML_GRAPH_EDGE_BUDGET_EXCEEDED")
        stack.append((node, True))
        stack.extend((child, False) for child in reversed(children))
    return {"unique_nodes": len(seen), "edges": edges, "alias_edges": alias_edges}


def check_workflow_context_scope(raw: bytes) -> dict[str, object]:
    """Decode YAML scalars, reject duplicate keys, then inspect GitHub expressions."""
    if type(raw) is not bytes:
        raise SidecarAuditError("INVALID_WORKFLOW_BYTES")
    if len(raw) > MAX_WORKFLOW_BYTES:
        raise SidecarAuditError("WORKFLOW_BYTE_BUDGET_EXCEEDED")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise SidecarAuditError("INVALID_WORKFLOW_UTF8") from exc
    if "\x00" in text:
        raise SidecarAuditError("INVALID_WORKFLOW_NUL")
    dependency = require_yaml_dependency()
    lexical = _preflight_yaml_text(text)
    scanner = _scan_yaml_tokens(text)
    loader = None
    try:
        loader = UniqueSemanticBaseLoader(text)
        composed = loader.get_single_node()
        graph = _yaml_graph_stats(composed)
        decoded = loader.construct_document(composed) if composed is not None else None
    except SidecarAuditError:
        raise
    except RecursionError as exc:
        raise SidecarAuditError("YAML_PARSER_RECURSION_REJECTED") from exc
    except MemoryError as exc:
        raise SidecarAuditError("YAML_PARSER_RESOURCE_EXHAUSTED") from exc
    except yaml.YAMLError as exc:
        raise SidecarAuditError("INVALID_WORKFLOW_YAML") from exc
    finally:
        if loader is not None:
            loader.dispose()
    budget = _VisitBudget()
    scalars = list(_iter_yaml_scalars(decoded, budget=budget))
    expression_count = sum(_check_expression_scalar(value) for value in scalars)
    return {
        "forbidden_workflow_runner_contexts": 0,
        "github_expressions_checked": expression_count,
        "yaml_scalars_checked": len(scalars),
        "yaml_expanded_visits": budget.visits,
        "yaml_resource_limits": {
            "max_workflow_bytes": MAX_WORKFLOW_BYTES,
            "max_lines": MAX_YAML_LINES,
            "max_line_bytes": MAX_YAML_LINE_BYTES,
            "max_indent_spaces": MAX_YAML_INDENT_SPACES,
            "max_flow_depth": MAX_YAML_FLOW_DEPTH,
            "max_tokens": MAX_YAML_TOKENS,
            "max_anchors": MAX_YAML_ANCHORS,
            "max_aliases": MAX_YAML_ALIASES,
            "max_unique_nodes": MAX_YAML_UNIQUE_NODES,
            "max_graph_edges": MAX_YAML_GRAPH_EDGES,
            "max_expanded_visits": MAX_YAML_EXPANDED_VISITS,
            "lexical_preflight": lexical,
            "scanner_preflight": scanner,
            **graph,
        },
        "yaml_dependency": dependency,
    }


def check_layout(
    base: Mapping[str, tuple[str, str, int]],
    target: Mapping[str, tuple[str, str, int]],
    declared: frozenset[str] = DECLARED_ADDITIONS,
) -> dict[str, object]:
    changed = sorted(path for path, identity in base.items() if target.get(path) != identity)
    if changed:
        raise SidecarAuditError("PR107_BLOB_CHANGED_OR_REMOVED: " + changed[0])
    additions = set(target) - set(base)
    if additions != set(declared):
        missing = sorted(set(declared) - additions)
        extra = sorted(additions - set(declared))
        raise SidecarAuditError(
            "ADDITIVE_SCOPE_MISMATCH missing=" + repr(missing) + " extra=" + repr(extra)
        )
    if any(target[path][0] != "100644" for path in additions):
        raise SidecarAuditError("ADDITION_MODE_MISMATCH")
    return {
        "pr107_blobs_preserved": len(base),
        "declared_additions": sorted(additions),
        "modified_or_deleted_pr107_blobs": 0,
        "unexpected_additions": 0,
    }


def normalize_self(raw: bytes) -> bytes:
    matches = list(_SELF_PATTERN.finditer(raw))
    if len(matches) != 1:
        raise SidecarAuditError("SELF_HASH_FIELD_MISSING_OR_AMBIGUOUS")
    return _SELF_PATTERN.sub(b'SELF_SHA256 = "' + b"0" * 64 + b'"', raw)


def check_declared_content(
    raw_by_path: Mapping[str, bytes],
    expected: Mapping[str, Mapping[str, object]] = DECLARED_CONTENT,
    self_sha256: str = SELF_SHA256,
) -> dict[str, dict[str, object]]:
    if set(raw_by_path) != set(DECLARED_ADDITIONS):
        raise SidecarAuditError("DECLARED_CONTENT_SET_MISMATCH")
    if type(self_sha256) is not str or re.fullmatch(r"[0-9a-f]{64}", self_sha256) is None:
        raise SidecarAuditError("INVALID_SELF_HASH_POLICY")
    calculated_self = sha256(normalize_self(raw_by_path[VERIFIER_PATH])).hexdigest()
    if calculated_self != self_sha256:
        raise SidecarAuditError("POLICY_SELF_EDIT_MISMATCH")
    result: dict[str, dict[str, object]] = {}
    for path in sorted(DECLARED_ADDITIONS):
        raw = raw_by_path[path]
        digest = sha256(raw).hexdigest()
        if path != VERIFIER_PATH:
            metadata = expected.get(path)
            if (
                type(metadata) is not dict
                or set(metadata) != {"bytes", "sha256"}
                or type(metadata["bytes"]) is not int
                or type(metadata["sha256"]) is not str
                or len(raw) != metadata["bytes"]
                or digest != metadata["sha256"]
            ):
                raise SidecarAuditError("DECLARED_FILE_CONTENT_MISMATCH: " + path)
        result[path] = {"bytes": len(raw), "sha256": digest}
    result[VERIFIER_PATH]["normalized_sha256"] = calculated_self
    return result


def check_contract_consumers(raw_python_by_path: Mapping[str, bytes]) -> list[str]:
    token = b"publisher_manifest_contract"
    consumers = sorted(path for path, raw in raw_python_by_path.items() if token in raw)
    unexpected = sorted(set(consumers) - set(ALLOWED_CONTRACT_CONSUMERS))
    missing = sorted({CONTRACT_PATH, CONTRACT_TEST_PATH, VERIFIER_PATH, TEST_PATH} - set(consumers))
    if unexpected or missing:
        raise SidecarAuditError(
            "CONTRACT_CONSUMER_SCOPE_MISMATCH missing=" + repr(missing)
            + " extra=" + repr(unexpected)
        )
    return consumers


def fresh_contract_replay(repo: Path) -> dict[str, object]:
    module = repo.resolve() / CONTRACT_PATH
    script = r'''import importlib.util,json,sys
p=sys.argv[1]
s=importlib.util.spec_from_file_location("_om_publisher_contract",p)
if s is None or s.loader is None: raise SystemExit(71)
m=importlib.util.module_from_spec(s)
sys.modules[s.name]=m
s.loader.exec_module(m)
v=object.__new__(m.PublisherManifestValidation)
print(json.dumps({"authority":m.CONTRACT_AUTHORITY,"status":m.CONTRACT_STATUS,
 "authenticated":v.authenticated,"accepted":v.accepted},sort_keys=True,separators=(",",":")))
'''
    environment = {
        "HOME": "/nonexistent",
        "LANG": "C.UTF-8",
        "LC_ALL": "C.UTF-8",
        "PATH": "/usr/bin:/bin",
        "PYTHONDONTWRITEBYTECODE": "1",
    }
    try:
        completed = subprocess.run(
            [sys.executable, "-I", "-S", "-B", "-c", script, str(module)],
            check=True,
            capture_output=True,
            timeout=30,
            env=environment,
        )
        value = json.loads(completed.stdout.decode("ascii"))
    except (OSError, subprocess.SubprocessError, UnicodeError, ValueError) as exc:
        raise SidecarAuditError("FRESH_CONTRACT_REPLAY_FAILED") from exc
    expected = {
        "accepted": False,
        "authenticated": False,
        "authority": "NON_AUTHENTICATING",
        "status": "CONTRACT_VALID_ONLY",
    }
    if completed.stderr or value != expected:
        raise SidecarAuditError("CONTRACT_BOUNDARY_CHANGED")
    return value


def require_clean_checkout(repo: Path) -> None:
    check_clean_status(
        git(repo, "status", "--porcelain=v1", "-z", "--untracked-files=all"),
        git(repo, "ls-files", "--others", "--ignored", "--exclude-standard", "-z"),
    )


def verify(repo: Path, requested_ref: str) -> dict[str, object]:
    requested_ref = require_sha(requested_ref)
    resolved_head = git(repo, "rev-parse", "--verify", "HEAD").decode("ascii").strip()
    head = check_checkout_head(requested_ref, resolved_head)
    parent_line = git(repo, "rev-list", "--parents", "-n", "1", head).decode("ascii").strip().split()
    if not parent_line or parent_line[0] != head:
        raise SidecarAuditError("COMMIT_PARENT_READ_FAILED")
    check_commit_shape(head, parent_line[1:])
    parent_tree = git(repo, "rev-parse", EXPECTED_PARENT + "^{tree}").decode("ascii").strip()
    if parent_tree != EXPECTED_PARENT_TREE:
        raise SidecarAuditError("PR107_TREE_IDENTITY_MISMATCH")
    require_clean_checkout(repo)

    base = tree(repo, EXPECTED_PARENT)
    target = tree(repo, head)
    layout = check_layout(base, target)
    raw_additions = {path: read_blob(repo, target[path][1]) for path in DECLARED_ADDITIONS}
    content = check_declared_content(raw_additions)
    workflow_context = check_workflow_context_scope(raw_additions[WORKFLOW_PATH])

    python_blobs = {
        path: read_blob(repo, identity[1])
        for path, identity in target.items()
        if path.endswith(".py")
    }
    consumers = check_contract_consumers(python_blobs)
    boundary = fresh_contract_replay(repo)
    # Capture provenance last, after every material in-process import and policy
    # operation has occurred, so the receipt binds the complete loaded closure.
    yaml_dependency = check_yaml_dependency_provenance(target)
    post_run_source_baseline, _, post_run_startup_baseline = _execution_evidence()
    require_clean_checkout(repo)
    if git(repo, "rev-parse", "HEAD").decode("ascii").strip() != head:
        raise SidecarAuditError("HEAD_MOVED_DURING_AUDIT")

    additions = {
        path: {
            "mode": target[path][0],
            "git_blob_sha1": target[path][1],
            "bytes": target[path][2],
            **content[path],
        }
        for path in sorted(DECLARED_ADDITIONS)
    }
    target_tree = git(repo, "rev-parse", head + "^{tree}").decode("ascii").strip()
    return {
        "schema": "project-om-pr107-additive-sidecar-ci/v1",
        "result": "PASS_BOUNDED_ADDITIVE_SIDECAR_ONLY",
        "candidate_commit": head,
        "candidate_tree": require_sha(target_tree),
        "exact_parent_commit": EXPECTED_PARENT,
        "exact_parent_tree": EXPECTED_PARENT_TREE,
        **layout,
        "addition_identities": additions,
        "workflow_context_policy": workflow_context,
        "yaml_dependency_provenance": yaml_dependency,
        "trusted_bootstrap_source_baseline": post_run_source_baseline,
        "trusted_bootstrap_post_run_match": True,
        "trusted_startup_source_baseline": post_run_startup_baseline,
        "contract_consumers": consumers,
        "fresh_process_contract_boundary": boundary,
        "tracked_and_untracked_checkout_clean": True,
        "independent_review": False,
        "authority": "NON_AUTHENTICATING",
        "source_body_authenticated": False,
        "evidence_promoted": False,
        "vishnu_gate_granted": False,
        "mahesh_physical_authorization": False,
        "phase1_complete": False,
    }


def reject_report(reason: str) -> dict[str, object]:
    """Return the immutable fail-closed boundary for every bounded failure."""
    return {
        "schema": "project-om-pr107-additive-sidecar-ci/v1",
        "result": "REJECT",
        "reason": reason,
        "authority": "NON_AUTHENTICATING",
        "source_body_authenticated": False,
        "evidence_promoted": False,
        "vishnu_gate_granted": False,
        "mahesh_physical_authorization": False,
        "phase1_complete": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path("."))
    parser.add_argument("--ref", required=True)
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    repository = arguments.repo.resolve()
    output = arguments.output.resolve()
    if output == repository or repository in output.parents:
        parser.error("output must be outside the repository checkout")
    try:
        report = verify(repository, arguments.ref)
    except RecursionError:
        report = reject_report("YAML_PARSER_RECURSION_REJECTED")
    except MemoryError:
        report = reject_report("YAML_PARSER_RESOURCE_EXHAUSTED")
    except (SidecarAuditError, OSError, ValueError, subprocess.SubprocessError) as exc:
        report = reject_report(str(exc))
    output.parent.mkdir(parents=True, exist_ok=True)
    encoded = json.dumps(report, ensure_ascii=True, sort_keys=True, indent=2, allow_nan=False) + "\n"
    output.write_text(encoded, encoding="utf-8")
    print(encoded, end="")
    return 0 if report["result"].startswith("PASS_") else 1


if __name__ == "__main__":
    raise SystemExit(main())
