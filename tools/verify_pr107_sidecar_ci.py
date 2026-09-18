#!/usr/bin/env python3
"""Fail-closed, non-authenticating additive CI audit for the PR107 sidecar.

This tool only proves a narrow Git layout and replays the already bounded
publisher-manifest contract in a fresh Python process.  It does not authenticate
a publisher or source body, promote evidence, grant a scientific/safety gate,
or authorize physical work.  Run it only from an inspected trusted checkout.
"""
from __future__ import annotations

import argparse
from hashlib import sha1, sha256
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
from typing import Mapping

try:
    import yaml
    from yaml.nodes import MappingNode
except (ImportError, AttributeError):  # Fail closed when the declared dependency is absent.
    yaml = None
    MappingNode = None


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
YAML_REQUIREMENT = "PyYAML>=6.0,<7.0"
YAML_RUNTIME_VERSION = "6.0.3"
YAML_REQUIREMENTS_PATH = "requirements.txt"
YAML_REQUIREMENTS_BLOB = "7656d7b21d8eec8fe452fede6681ae02b668815a"
YAML_REQUIREMENTS_BYTES = 102
SELF_SHA256 = "71a4f7dc6013f6944786c81331c2f5df53477dc882d921273a823eb91fdfacbe"
DECLARED_CONTENT = {
    TEST_PATH: {
        "bytes": 16495,
        "sha256": "eeb25d955d487fe2e1bed812d7a47a391c9d4f61270ad7fd08cbea780f3dd98f",
    },
    WORKFLOW_PATH: {
        "bytes": 3617,
        "sha256": "08d811b05ebcd5e7f138a37f87bc8ff9232bcfb82e68165ab5f3b5e6bd3009ac",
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


def check_yaml_dependency_provenance(
    target: Mapping[str, tuple[str, str, int]],
) -> dict[str, str]:
    expected = ("100644", YAML_REQUIREMENTS_BLOB, YAML_REQUIREMENTS_BYTES)
    if target.get(YAML_REQUIREMENTS_PATH) != expected:
        raise SidecarAuditError("PYYAML_REQUIREMENTS_PROVENANCE_MISMATCH")
    return require_yaml_dependency()


def _iter_yaml_scalars(value: object, seen: set[int] | None = None):
    if seen is None:
        seen = set()
    if type(value) is str:
        yield value
        return
    if isinstance(value, (dict, list)):
        identity = id(value)
        if identity in seen:
            raise SidecarAuditError("CYCLIC_YAML_ALIAS_REJECTED")
        seen.add(identity)
        try:
            if isinstance(value, dict):
                for key, child in value.items():
                    if type(key) is not str:
                        raise SidecarAuditError("YAML_SCALAR_MAPPING_KEYS_REQUIRED")
                    yield key
                    yield from _iter_yaml_scalars(child, seen)
            else:
                for child in value:
                    yield from _iter_yaml_scalars(child, seen)
        finally:
            seen.remove(identity)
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


def check_workflow_context_scope(raw: bytes) -> dict[str, object]:
    """Decode YAML scalars, reject duplicate keys, then inspect GitHub expressions."""
    if type(raw) is not bytes:
        raise SidecarAuditError("INVALID_WORKFLOW_BYTES")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise SidecarAuditError("INVALID_WORKFLOW_UTF8") from exc
    if "\x00" in text:
        raise SidecarAuditError("INVALID_WORKFLOW_NUL")
    dependency = require_yaml_dependency()
    try:
        decoded = yaml.load(text, Loader=UniqueSemanticBaseLoader)
    except SidecarAuditError:
        raise
    except yaml.YAMLError as exc:
        raise SidecarAuditError("INVALID_WORKFLOW_YAML") from exc
    expression_count = sum(_check_expression_scalar(value) for value in _iter_yaml_scalars(decoded))
    return {
        "forbidden_workflow_runner_contexts": 0,
        "github_expressions_checked": expression_count,
        "yaml_scalars_checked": sum(1 for _ in _iter_yaml_scalars(decoded)),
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
            [sys.executable, "-I", "-B", "-c", script, str(module)],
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
    yaml_dependency = check_yaml_dependency_provenance(target)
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
    except (SidecarAuditError, OSError, ValueError, subprocess.SubprocessError) as exc:
        report = {
            "schema": "project-om-pr107-additive-sidecar-ci/v1",
            "result": "REJECT",
            "reason": str(exc),
            "authority": "NON_AUTHENTICATING",
            "source_body_authenticated": False,
            "evidence_promoted": False,
            "phase1_complete": False,
        }
    output.parent.mkdir(parents=True, exist_ok=True)
    encoded = json.dumps(report, ensure_ascii=True, sort_keys=True, indent=2, allow_nan=False) + "\n"
    output.write_text(encoded, encoding="utf-8")
    print(encoded, end="")
    return 0 if report["result"].startswith("PASS_") else 1


if __name__ == "__main__":
    raise SystemExit(main())
